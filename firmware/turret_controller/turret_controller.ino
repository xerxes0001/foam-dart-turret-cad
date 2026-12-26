/*
 * Auto-fire foam-dart turret controller (ESP32 DevKitC-class, Arduino core)
 *
 * Responsibilities:
 *  - Drive two Feetech STS3215 bus servos (pan ID 1, tilt ID 2) over Serial2.
 *  - Drive an MG90S-class trigger servo on GPIO13 (50 Hz PWM).
 *  - Gate blaster drive power through an opto-isolated fire-enable module on
 *    GPIO26 (active level configurable; external pull-down required).  The
 *    MG90S trigger servo is powered from a separate fused 5 V BEC so the
 *    controller can actively hold/drive trigger release in SAFE/FAULT.
 *  - Monitor a dry NC E-stop/arming-loop contact on GPIO27 (INPUT_PULLUP).
 *  - Accept line-based ASCII commands from the laptop over USB Serial:
 *        $HB*XX
 *        $SAFE*XX
 *        $ARM*XX
 *        $MOVE,<pan_deg>,<tilt_deg>*XX
 *        $FIRE,<ms>*XX
 *        $STATUS*XX
 *    XX = XOR of all payload bytes (bytes before '*'), two uppercase hex digits.
 *
 * SAFETY: this firmware is a secondary layer. The hardware E-stop/contactor
 * and fire-enable module must remove blaster/servo power independently. Boot
 * state is SAFE: trigger release, fire-enable OFF. Heartbeat loss (300 ms)
 * actively commands trigger release, turns fire-enable OFF, stops further
 * motion and requires re-ARM.
 *
 * NOT COMPILED OR TESTED AGAINST HARDWARE IN THIS REPOSITORY. Flash and test
 * with trigger disconnected, blaster unpowered, and darts removed first.
 * Libraries: ESP32Servo by Kevin Harrington (Arduino Library Manager).
 */

#include <Arduino.h>
#include <ESP32Servo.h>
#include <math.h>
#include <string.h>

// ---------------- pin map / user calibration ----------------
static const int PIN_TRIGGER_SERVO = 13;
static const int PIN_FIRE_EN       = 26;
static const int PIN_ESTOP_MON     = 27;
static const int PIN_STATUS_LED    = 2;
static const int PIN_STS_TX        = 17;
static const int PIN_STS_RX        = 16;
static const int PIN_STS_DE        = 4;

// Set true if the opto-isolated fire-enable board is active HIGH. It MUST be
// pulled LOW externally at boot so blaster drive power stays off while the
// ESP32 is resetting.  For an active-LOW board set this false and fit a
// pull-up instead; verify with a meter before connecting the blaster.
static const bool FIRE_EN_ACTIVE_HIGH = true;
// NC E-stop + arming loop closure pulls this pin LOW against the internal pull-up.
static const int ESTOP_CLOSED_LEVEL = LOW;

// MG90S-class trigger servo endpoints. Calibrate these with the trigger
// disconnected so the horn just takes up slack at RELEASE and just pulls the
// trigger fully at PULL; the default is a starting point only.
static const int TRIGGER_RELEASE_US = 1150;
static const int TRIGGER_PULL_US    = 1850;

// STS3215 bus. Set both servos to 1 Mbaud, position mode, IDs 1 (pan) and
// 2 (tilt) using Feetech software before connecting them to this controller.
static const unsigned long STS_BAUD = 1000000UL;
static const uint8_t STS_PAN_ID = 1;
static const uint8_t STS_TILT_ID = 2;
static const uint8_t STS_REG_TORQUE_ENABLE = 40;  // 0x28
static const uint8_t STS_REG_GOAL_POSITION = 42;  // 0x2A, 2 bytes little-endian
static const float STS_COUNTS_PER_REV = 4096.0f;
static const float STS_PAN_ZERO_TICKS = 2048.0f;
static const float STS_TILT_ZERO_TICKS = 2048.0f;
// Reverse a sign if a positive commanded angle moves the axis the wrong way.
static const float STS_PAN_SIGN = 1.0f;
static const float STS_TILT_SIGN = 1.0f;

// Software limits (must also be configured/supported in servo limits where possible).
static const float PAN_LIMIT_DEG = 120.0f;
static const float TILT_LIMIT_DEG = 10.0f;
static const float PAN_RATE_DPS = 60.0f;   // conservative slew limit
static const float TILT_RATE_DPS = 20.0f;

// Fire timing and watchdog limits.
static const unsigned long HB_TIMEOUT_MS = 300UL;
static const unsigned long MIN_RELEASE_DWELL_MS = 250UL;
static const unsigned long MIN_FIRE_PULSE_MS = 60UL;
static const unsigned long MAX_FIRE_PULSE_MS = 350UL;
static const unsigned long STATUS_PERIOD_MS = 200UL;
static const unsigned long MOTION_PERIOD_MS = 20UL;

// ---------------- state ----------------
enum TurretState : uint8_t { ST_SAFE = 0, ST_ARMED = 1, ST_FIRING = 2, ST_FAULT = 3 };
static const char *STATE_NAMES[] = {"SAFE", "ARMED", "FIRING", "FAULT"};

enum FaultCode : uint8_t {
  FAULT_NONE = 0,
  FAULT_HEARTBEAT = 1,
  FAULT_ESTOP_OPEN = 2,
  FAULT_BAD_ARG = 3,
  FAULT_NOT_ARMED = 4,
  FAULT_COOLDOWN = 5,
  FAULT_NOT_INITIALISED = 6,
  FAULT_BUSY = 7
};

Servo triggerServo;
TurretState state = ST_SAFE;
uint8_t lastFault = FAULT_NONE;
bool hbSeen = false;
unsigned long lastHeartbeatMs = 0;
unsigned long lastReleaseMs = 0;
unsigned long fireStartMs = 0;
unsigned long fireDurationMs = 0;
unsigned long lastStatusMs = 0;
unsigned long lastMotionMs = 0;

bool motionInitialized = false;
float panCurrent = 0.0f;
float tiltCurrent = 0.0f;
float panTarget = 0.0f;
float tiltTarget = 0.0f;

char rxBuf[160];
uint8_t rxLen = 0;
bool rxCollecting = false;

// ---------------- helpers ----------------
static float clampf(float v, float lo, float hi) {
  if (v < lo) return lo;
  if (v > hi) return hi;
  return v;
}

static bool estopHealthy() {
  return digitalRead(PIN_ESTOP_MON) == ESTOP_CLOSED_LEVEL;
}

static void fireEnableSet(bool on) {
  bool level = FIRE_EN_ACTIVE_HIGH ? on : !on;
  digitalWrite(PIN_FIRE_EN, level ? HIGH : LOW);
}

static void triggerWrite(int us) {
  triggerServo.writeMicroseconds(us);
}

static uint8_t xorPayload(const char *s, size_t n) {
  uint8_t x = 0;
  for (size_t i = 0; i < n; ++i) x ^= (uint8_t)s[i];
  return x;
}

static int hexVal(char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  return -1;
}

static void sendFrame(const char *payload) {
  uint8_t x = xorPayload(payload, strlen(payload));
  char hdr[4];
  snprintf(hdr, sizeof(hdr), "*%02X", x);
  Serial.print('$');
  Serial.print(payload);
  Serial.println(hdr);
}

static void sendAck(const char *cmd) {
  char buf[48];
  snprintf(buf, sizeof(buf), "ACK,%s", cmd);
  sendFrame(buf);
}

static void sendErr(uint8_t code, const char *detail) {
  char buf[64];
  snprintf(buf, sizeof(buf), "ERR,%u,%s", (unsigned)code, detail ? detail : "");
  sendFrame(buf);
}

static void sendStatus() {
  char buf[128];
  snprintf(buf, sizeof(buf), "STATUS,%s,%.1f,%.1f,%d,%d,%d,%u,%lu",
           STATE_NAMES[(uint8_t)state], panCurrent, tiltCurrent,
           state == ST_FIRING ? TRIGGER_PULL_US : TRIGGER_RELEASE_US,
           (state == ST_ARMED || state == ST_FIRING) ? 1 : 0,
           estopHealthy() ? 1 : 0, (unsigned)lastFault, millis());
  sendFrame(buf);
}

// ---------------- Feetech STS3215 half-duplex write ----------------
// Packet: FF FF ID LEN INST ADDR LO HI CHK, LEN=5, INST=0x03 WRITE,
// CHK = ~(ID + LEN + INST + ADDR + LO + HI) & 0xFF.
static void stsWriteWord(uint8_t id, uint8_t addr, uint16_t value) {
  uint8_t pkt[8];
  pkt[0] = 0xFF;
  pkt[1] = 0xFF;
  pkt[2] = id;
  pkt[3] = 5;
  pkt[4] = 0x03;
  pkt[5] = addr;
  pkt[6] = (uint8_t)(value & 0xFF);
  pkt[7] = (uint8_t)((value >> 8) & 0xFF);
  uint8_t chk = (uint8_t)(~(id + pkt[3] + pkt[4] + pkt[5] + pkt[6] + pkt[7]));
  uint8_t pktFull[9];
  memcpy(pktFull, pkt, 8);
  pktFull[8] = chk;

  digitalWrite(PIN_STS_DE, HIGH);
  delayMicroseconds(10);
  Serial2.write(pktFull, sizeof(pktFull));
  Serial2.flush();
  delayMicroseconds(25);
  digitalWrite(PIN_STS_DE, LOW);
}

static uint16_t angleToTicks(float deg, float sign, float zeroTicks) {
  float ticks = zeroTicks + sign * deg * (STS_COUNTS_PER_REV / 360.0f);
  long v = lroundf(ticks);
  if (v < 0) v = 0;
  if (v > 4095) v = 4095;
  return (uint16_t)v;
}

static void stsEnableTorque(bool on) {
  uint16_t v = on ? 1 : 0;
  stsWriteWord(STS_PAN_ID, STS_REG_TORQUE_ENABLE, v);
  delay(2);
  stsWriteWord(STS_TILT_ID, STS_REG_TORQUE_ENABLE, v);
}

static void stsWriteOutputs() {
  stsWriteWord(STS_PAN_ID, STS_REG_GOAL_POSITION,
               angleToTicks(panCurrent, STS_PAN_SIGN, STS_PAN_ZERO_TICKS));
  delayMicroseconds(200);
  stsWriteWord(STS_TILT_ID, STS_REG_GOAL_POSITION,
               angleToTicks(tiltCurrent, STS_TILT_SIGN, STS_TILT_ZERO_TICKS));
}

// ---------------- safety transitions ----------------
static void enterSafe(uint8_t fault) {
  // Command trigger release first (the MG90S stays powered from its BEC in
  // SAFE), then remove blaster drive power through the fire-enable module.
  triggerWrite(TRIGGER_RELEASE_US);
  fireEnableSet(false);
  state = ST_SAFE;
  lastFault = fault;
  // Hold pan/tilt where they are; do not cut servo torque abruptly and drop
  // the cradle. SAFE holds the current pose until the next MOVE (host may keep
  // tracking while disarmed, but cannot ARM/FIRE until heartbeat/state allow).
  panTarget = panCurrent;
  tiltTarget = tiltCurrent;
  lastReleaseMs = millis();
}

static void enterFault(uint8_t fault) {
  triggerWrite(TRIGGER_RELEASE_US);
  fireEnableSet(false);
  state = ST_FAULT;
  lastFault = fault;
  panTarget = panCurrent;
  tiltTarget = tiltCurrent;
  lastReleaseMs = millis();
}

// ---------------- command handling ----------------
static bool parseFloatArg(const char *s, float *out) {
  if (!s || !*s) return false;
  char *end = nullptr;
  float v = strtof(s, &end);
  if (end == s || *end != '\0' || !isfinite(v)) return false;
  *out = v;
  return true;
}

static void handlePayload(char *payload) {
  char *save = nullptr;
  char *cmd = strtok_r(payload, ",", &save);
  if (!cmd || !*cmd) return;

  if (strcmp(cmd, "HB") == 0) {
    hbSeen = true;
    lastHeartbeatMs = millis();
    return;  // silent heartbeat, no ACK (avoids USB chatter at 10 Hz)
  }

  if (strcmp(cmd, "STATUS") == 0) {
    sendStatus();
    sendAck("STATUS");
    return;
  }

  if (strcmp(cmd, "SAFE") == 0) {
    enterSafe(FAULT_NONE);
    sendAck("SAFE");
    return;
  }

  if (strcmp(cmd, "MOVE") == 0) {
    char *p = strtok_r(nullptr, ",", &save);
    char *t = strtok_r(nullptr, ",", &save);
    float pan, tilt;
    if (!parseFloatArg(p, &pan) || !parseFloatArg(t, &tilt)) {
      sendErr(FAULT_BAD_ARG, "MOVE");
      return;
    }
    if (state == ST_FAULT) {
      // Latched E-stop/fault state: reject motion until E-stop is closed and
      // an explicit SAFE clears the fault.
      sendErr(FAULT_NOT_ARMED, "FAULT");
      return;
    }
    panTarget = clampf(pan, -PAN_LIMIT_DEG, PAN_LIMIT_DEG);
    tiltTarget = clampf(tilt, -TILT_LIMIT_DEG, TILT_LIMIT_DEG);
    if (!motionInitialized) {
      // First MOVE after boot/pre-arm initialisation. The commissioning
      // procedure requires this first target to match the physical pose
      // (normally 0,0 with the cradle level). Torque is enabled only here.
      panCurrent = panTarget;
      tiltCurrent = tiltTarget;
      stsEnableTorque(true);
      delay(2);
      stsWriteOutputs();
      motionInitialized = true;
      lastMotionMs = millis();
    }
    sendAck("MOVE");
    return;
  }

  if (strcmp(cmd, "ARM") == 0) {
    if (!estopHealthy()) {
      enterFault(FAULT_ESTOP_OPEN);
      sendErr(FAULT_ESTOP_OPEN, "ARM");
      return;
    }
    if (!hbSeen || (millis() - lastHeartbeatMs) > HB_TIMEOUT_MS) {
      sendErr(FAULT_HEARTBEAT, "ARM");
      return;
    }
    if (!motionInitialized) {
      sendErr(FAULT_NOT_INITIALISED, "ARM");
      return;
    }
    if (state == ST_FAULT) {
      // Explicit SAFE command must clear a latched fault first.
      sendErr(FAULT_NOT_ARMED, "FAULT");
      return;
    }
    if (state == ST_FIRING) {
      sendErr(FAULT_BUSY, "ARM");
      return;
    }
    state = ST_ARMED;
    lastFault = FAULT_NONE;
    triggerWrite(TRIGGER_RELEASE_US);
    fireEnableSet(true);
    // Do not reset lastReleaseMs here: the 250 ms release dwell is measured
    // from the last release/Safe entry, not from ARM, so a freshly armed unit
    // cannot bypass the dwell and a normal ARM does not add an extra delay.
    sendAck("ARM");
    return;
  }

  if (strcmp(cmd, "FIRE") == 0) {
    char *msArg = strtok_r(nullptr, ",", &save);
    float msf;
    if (!parseFloatArg(msArg, &msf) || msf < (float)MIN_FIRE_PULSE_MS ||
        msf > (float)MAX_FIRE_PULSE_MS) {
      sendErr(FAULT_BAD_ARG, "FIRE");
      return;
    }
    if (state != ST_ARMED) {
      sendErr(state == ST_FIRING ? FAULT_BUSY : FAULT_NOT_ARMED, "FIRE");
      return;
    }
    if (!estopHealthy()) {
      enterFault(FAULT_ESTOP_OPEN);
      sendErr(FAULT_ESTOP_OPEN, "FIRE");
      return;
    }
    if ((millis() - lastReleaseMs) < MIN_RELEASE_DWELL_MS) {
      sendErr(FAULT_COOLDOWN, "FIRE");
      return;
    }
    fireDurationMs = (unsigned long)lroundf(msf);
    fireStartMs = millis();
    triggerWrite(TRIGGER_PULL_US);
    state = ST_FIRING;
    sendAck("FIRE");
    return;
  }

  sendErr(FAULT_BAD_ARG, "UNKNOWN");
}

static void processFrame(char *payload) {
  // payload includes trailing "*XX" (no '$', no newline)
  size_t n = strlen(payload);
  if (n < 4 || payload[n - 3] != '*') {
    sendErr(FAULT_BAD_ARG, "FRAME");
    return;
  }
  int hi = hexVal(payload[n - 2]);
  int lo = hexVal(payload[n - 1]);
  if (hi < 0 || lo < 0) {
    sendErr(FAULT_BAD_ARG, "HEX");
    return;
  }
  uint8_t want = (uint8_t)((hi << 4) | lo);
  uint8_t got = xorPayload(payload, n - 3);
  if (want != got) {
    sendErr(FAULT_BAD_ARG, "CHECKSUM");
    return;
  }
  payload[n - 3] = '\0';
  handlePayload(payload);
}

// ---------------- Arduino entry points ----------------
void setup() {
  // Set safe output levels before configuring outputs.
  digitalWrite(PIN_FIRE_EN, FIRE_EN_ACTIVE_HIGH ? LOW : HIGH);
  pinMode(PIN_FIRE_EN, OUTPUT);
  pinMode(PIN_STATUS_LED, OUTPUT);
  pinMode(PIN_ESTOP_MON, INPUT_PULLUP);
  pinMode(PIN_STS_DE, OUTPUT);
  digitalWrite(PIN_STS_DE, LOW);

  Serial.begin(115200);  // laptop USB serial
  Serial2.begin(STS_BAUD, SERIAL_8N1, PIN_STS_RX, PIN_STS_TX);
  delay(50);
  triggerServo.setPeriodHertz(50);
  triggerServo.attach(PIN_TRIGGER_SERVO, 500, 2500);
  triggerWrite(TRIGGER_RELEASE_US);
  fireEnableSet(false);

  state = ST_SAFE;
  lastFault = estopHealthy() ? FAULT_NONE : FAULT_ESTOP_OPEN;
  lastHeartbeatMs = millis();
  lastReleaseMs = millis();
  lastStatusMs = millis();
  lastMotionMs = micros() / 1000UL;

  Serial.println("# turret_controller boot: state=SAFE trigger=release fire_en=OFF");
  sendStatus();
}

void loop() {
  unsigned long now = millis();

  // 1) Read and validate one or more ASCII frames from USB serial.
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '$') {
      rxLen = 0;
      rxCollecting = true;
      continue;
    }
    if (!rxCollecting) continue;
    if (c == '\r' || c == '\n') {
      if (rxLen > 0) {
        rxBuf[rxLen] = '\0';
        processFrame(rxBuf);
        rxLen = 0;
      }
      rxCollecting = false;
      continue;
    }
    if (rxLen < sizeof(rxBuf) - 1) {
      rxBuf[rxLen++] = c;
    } else {
      rxCollecting = false;
      sendErr(FAULT_BAD_ARG, "TOOLONG");
    }
  }

  // 2) Hardware E-stop/arming-loop monitor: highest priority.
  if (!estopHealthy()) {
    if (state != ST_FAULT || lastFault != FAULT_ESTOP_OPEN) {
      enterFault(FAULT_ESTOP_OPEN);
    }
  }

  // 3) Heartbeat watchdog: loss of laptop heartbeat releases trigger + cuts
  // fire-enable and drops out of ARMED/FIRING. Re-ARM is required.
  if ((state == ST_ARMED || state == ST_FIRING) &&
      (!hbSeen || (now - lastHeartbeatMs) > HB_TIMEOUT_MS)) {
    enterSafe(FAULT_HEARTBEAT);
  }

  // 4) Timed trigger pulse -> mandatory release.
  if (state == ST_FIRING && (now - fireStartMs) >= fireDurationMs) {
    triggerWrite(TRIGGER_RELEASE_US);
    lastReleaseMs = now;
    if (estopHealthy()) state = ST_ARMED;
  }
  // Extra hard cap in case of malformed state.
  if (state == ST_FIRING && (now - fireStartMs) > MAX_FIRE_PULSE_MS) {
    enterSafe(FAULT_BAD_ARG);
  }

  // 5) Slew-limited pan/tilt motion update.
  if (motionInitialized && (now - lastMotionMs) >= MOTION_PERIOD_MS) {
    float dt = (now - lastMotionMs) / 1000.0f;
    lastMotionMs = now;
    if (dt > 0.1f) dt = 0.1f;
    float dpan = panTarget - panCurrent;
    float dtilt = tiltTarget - tiltCurrent;
    float maxPanStep = PAN_RATE_DPS * dt;
    float maxTiltStep = TILT_RATE_DPS * dt;
    if (fabsf(dpan) > maxPanStep) dpan = copysignf(maxPanStep, dpan);
    if (fabsf(dtilt) > maxTiltStep) dtilt = copysignf(maxTiltStep, dtilt);
    if (fabsf(dpan) > 0.01f || fabsf(dtilt) > 0.01f) {
      panCurrent += dpan;
      tiltCurrent += dtilt;
      stsWriteOutputs();
    }
  }

  // 6) Periodic telemetry (host mirrors this into UI/logs).
  if ((now - lastStatusMs) >= STATUS_PERIOD_MS) {
    lastStatusMs = now;
    sendStatus();
  }

  // Status LED: solid SAFE, blink ARMED, fast blink FIRING, off FAULT.
  if (state == ST_SAFE) {
    digitalWrite(PIN_STATUS_LED, HIGH);
  } else if (state == ST_ARMED) {
    digitalWrite(PIN_STATUS_LED, (now / 250) % 2);
  } else if (state == ST_FIRING) {
    digitalWrite(PIN_STATUS_LED, (now / 60) % 2);
  } else {
    digitalWrite(PIN_STATUS_LED, LOW);
  }
}
