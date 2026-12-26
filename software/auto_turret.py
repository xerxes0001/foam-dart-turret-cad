#!/usr/bin/env python3
"""Laptop host for automatic target detection, aiming and fire gating.

Adapted from the ORCAS tracking concept (HSV target mask + PID aiming + lock
dwell before firing) but built for our laptop + USB webcam + ESP32 + STS3215
pan/tilt + MG90S trigger-servo architecture.  Safety is deliberately layered:

* The host only arms/fires when `--arm` is explicitly supplied, a target is
  continuously inside the aim box for the lock dwell, the ESP32 telemetry is
  fresh, the E-stop/arming loop is healthy and the firmware is in SAFE/ARMED.
* Losing the target or losing the lock disarms (`SAFE`) immediately.
* A background heartbeat thread stops sending `HB` if the main vision loop
  stalls, so the ESP32 watchdog releases the trigger and cuts fire-enable.
* The ESP32 enforces its own watchdog, pulse length, release dwell, soft limits
  and E-stop monitor; the hardware E-stop/contactor must independently remove
  power.  This software is not a substitute for those hardware layers.

Requires: Python 3.9+, opencv-python, numpy, pyserial.
Run `python3 software/test_protocol.py` and
`python3 software/test_autoturret_logic.py` for hardware-free tests.

Example (dry run, no hardware):
    python3 software/auto_turret.py --dry-run --camera 0
Example (armed, be sure the range is safe and the hardware interlocks tested):
    python3 software/auto_turret.py --port /dev/ttyACM0 --camera 0 --arm
"""
from __future__ import annotations

import argparse
import math
import sys
import threading
import time
from dataclasses import dataclass
from typing import Optional

try:
    import cv2
    import numpy as np
except ImportError:  # pragma: no cover - handled in main()
    cv2 = None
    np = None

try:
    import serial
except ImportError:  # pragma: no cover - handled in main()
    serial = None

import turret_protocol as proto


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", file=sys.stderr, flush=True)


@dataclass
class Target:
    found: bool
    cx: float = 0.0
    cy: float = 0.0
    area: float = 0.0
    bbox: tuple = (0, 0, 0, 0)


class PID:
    def __init__(self, kp: float, ki: float, kd: float, out_limit: float,
                 integral_limit: float = 1.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.out_limit = out_limit
        self.integral_limit = integral_limit
        self.integral = 0.0
        self.prev_error: Optional[float] = None

    def reset(self) -> None:
        self.integral = 0.0
        self.prev_error = None

    def update(self, error: float, dt: float) -> float:
        if dt <= 0.0:
            return 0.0
        self.integral += error * dt
        self.integral = max(-self.integral_limit,
                            min(self.integral_limit, self.integral))
        derivative = 0.0 if self.prev_error is None else (error - self.prev_error) / dt
        self.prev_error = error
        out = self.kp * error + self.ki * self.integral + self.kd * derivative
        return max(-self.out_limit, min(self.out_limit, out))


class Detector:
    """HSV blob detector for a bright orange/printed target on a dull range."""

    def __init__(self, hsv_low, hsv_high, min_area: float):
        self.hsv_low = np.array(hsv_low, dtype=np.uint8)
        self.hsv_high = np.array(hsv_high, dtype=np.uint8)
        self.min_area = float(min_area)
        self.kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    def detect(self, frame) -> Target:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self.hsv_low, self.hsv_high)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self.kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, self.kernel, iterations=2)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return Target(found=False)
        biggest = max(contours, key=cv2.contourArea)
        area = float(cv2.contourArea(biggest))
        if area < self.min_area:
            return Target(found=False)
        m = cv2.moments(biggest)
        if m["m00"] <= 0:
            return Target(found=False)
        cx = float(m["m10"] / m["m00"])
        cy = float(m["m01"] / m["m00"])
        x, y, w, h = cv2.boundingRect(biggest)
        return Target(found=True, cx=cx, cy=cy, area=area, bbox=(x, y, w, h))


class SerialLink:
    """Threaded serial link with heartbeat watchdog tied to main-loop liveness."""

    def __init__(self, port: str, baud: int = 115200):
        self._serial = serial.Serial(port, baudrate=baud, timeout=0.05, write_timeout=0.3)
        self._serial.reset_input_buffer()
        self._write_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._status = None
        self._status_time = 0.0
        self._last_ack = None
        self._last_err = None
        self._invalid_lines = 0
        self._main_beat = time.monotonic()
        self._stop = threading.Event()
        self._error = None
        self._reader = threading.Thread(target=self._read_loop, daemon=True,
                                        name="turret-serial-rx")
        self._heartbeat = threading.Thread(target=self._heartbeat_loop, daemon=True,
                                           name="turret-heartbeat")
        self._reader.start()
        self._heartbeat.start()

    def _send_raw(self, frame: str) -> None:
        data = frame.encode("ascii")
        with self._write_lock:
            self._serial.write(data)
            self._serial.flush()

    def send(self, frame: str) -> None:
        if self._error:
            raise RuntimeError(self._error)
        self._send_raw(frame)

    def main_loop_alive(self) -> None:
        self._main_beat = time.monotonic()

    def _heartbeat_loop(self) -> None:
        while not self._stop.is_set():
            # If the vision loop has stalled, stop heartbeating on purpose so
            # the ESP32 watchdog releases the trigger.
            if time.monotonic() - self._main_beat < 0.30:
                try:
                    self._send_raw(proto.hb_frame())
                except Exception as exc:  # serial write error is fatal
                    with self._state_lock:
                        self._error = f"heartbeat write failed: {exc}"
                    return
            self._stop.wait(proto.HEARTBEAT_INTERVAL_S)

    def _read_loop(self) -> None:
        while not self._stop.is_set():
            try:
                raw = self._serial.readline()
            except Exception as exc:
                with self._state_lock:
                    self._error = f"serial read failed: {exc}"
                return
            if not raw:
                continue
            try:
                line = raw.decode("ascii", errors="ignore").strip()
            except Exception:
                continue
            if not line or line.startswith("#"):
                continue
            try:
                parsed = proto.parse_line(line)
            except proto.ProtocolError:
                with self._state_lock:
                    self._invalid_lines += 1
                continue
            now = time.monotonic()
            with self._state_lock:
                if parsed["type"] == "status":
                    self._status = parsed
                    self._status_time = now
                elif parsed["type"] == "ack":
                    self._last_ack = parsed["cmd"]
                elif parsed["type"] == "err":
                    self._last_err = parsed
                    log(f"ESP32 ERR {parsed['code']} ({parsed['fault_name']}): "
                        f"{parsed['detail']}")

    def status(self) -> Optional[dict]:
        with self._state_lock:
            return dict(self._status) if self._status else None

    def status_age(self) -> float:
        with self._state_lock:
            if self._status_time == 0.0:
                return float("inf")
            return time.monotonic() - self._status_time

    def last_error(self) -> Optional[dict]:
        with self._state_lock:
            return dict(self._last_err) if self._last_err else None

    def error(self) -> Optional[str]:
        with self._state_lock:
            return self._error

    def close(self) -> None:
        if self._stop.is_set():
            return
        # Best effort final SAFE before stopping threads/closing the port.
        try:
            self._send_raw(proto.safe_frame())
        except Exception:
            pass
        self._stop.set()
        self._reader.join(timeout=0.5)
        self._heartbeat.join(timeout=0.5)
        try:
            self._serial.close()
        except Exception:
            pass


class AutoTurret:
    """Host-side tracking, lock and fire-gate state machine.

    Lock/timeout state is deliberately independent from SAFE-command
    throttling: sending SAFE while waiting for the lock dwell must not reset
    the lock timer (otherwise the host could never finish the dwell).
    """

    STATUS_STALE_S = 0.6
    SAFE_REPEAT_S = 0.5
    SAFE_URGENT_REPEAT_S = 0.05
    ARM_REPEAT_S = 0.15
    FINAL_PULSE_MARGIN_S = 0.05

    def __init__(self, args, detector: Detector, link: Optional[SerialLink]):
        self.args = args
        self.detector = detector
        self.link = link
        self.pan_deg = 0.0
        self.tilt_deg = 0.0
        self.pan_pid = PID(args.pan_kp, args.pan_ki, args.pan_kd,
                           out_limit=args.max_pan_rate)
        self.tilt_pid = PID(args.tilt_kp, args.tilt_ki, args.tilt_kd,
                            out_limit=args.max_tilt_rate)
        self.last_loop = time.monotonic()
        self.lock_start = None
        self.shots_this_lock = 0
        self.lock_exhausted = False
        self.last_shot_time = -1e9
        self._last_safe_sent = -1e9
        self._last_arm_sent = -1e9
        self._last_safe_log_reason = None
        self._last_safe_log_time = -1e9
        self._startup_move_sent = False
        # Dry-run simulated telemetry.
        self._dry_status = {
            "state": proto.STATE_SAFE, "pan_deg": 0.0, "tilt_deg": 0.0,
            "trigger_us": 1150, "fire_enable": False, "estop_ok": True,
            "fault": 0, "fault_name": "none", "uptime_ms": 0,
        }

    # ---- link helpers -------------------------------------------------
    def _status(self) -> Optional[dict]:
        if self.link is not None:
            return self.link.status()
        return dict(self._dry_status)

    def _status_age(self) -> float:
        return 0.0 if self.link is None else self.link.status_age()

    def _send(self, frame: str, what: str) -> None:
        if self.link is None:
            log(f"[dry-run] {what}")
            return
        self.link.send(frame)

    def _reset_lock(self) -> None:
        self.lock_start = None
        self.shots_this_lock = 0
        self.lock_exhausted = False

    def _request_safe(self, why: str, force: bool = False) -> None:
        """Ask firmware for SAFE without disturbing lock timing."""
        now = time.monotonic()
        status = self._status()
        state = status["state"] if status else None
        repeat = (self.SAFE_REPEAT_S if state == proto.STATE_SAFE
                  else self.SAFE_URGENT_REPEAT_S)
        if force or (now - self._last_safe_sent) >= repeat:
            urgent = state not in (proto.STATE_SAFE, None)
            changed = why != self._last_safe_log_reason
            if (force or (urgent and changed) or
                    (changed and (now - self._last_safe_log_time) >= 1.0)):
                log(f"SAFE: {why}")
                self._last_safe_log_time = now
            self._last_safe_log_reason = why
            self._send(proto.safe_frame(), "SAFE")
            self._last_safe_sent = now

    def _send_move(self) -> None:
        self._send(proto.move_frame(self.pan_deg, self.tilt_deg),
                   f"MOVE {self.pan_deg:.1f},{self.tilt_deg:.1f}")

    def _target_errors(self, target: Target, frame_w: int, frame_h: int):
        # Normalised errors in [-1, 1]; +x = target right, +y = target below.
        ex = (target.cx - frame_w / 2.0) / (frame_w / 2.0)
        ey = (target.cy - frame_h / 2.0) / (frame_h / 2.0)
        return ex, ey

    # ---- main update ---------------------------------------------------
    def step(self, frame) -> Target:
        now = time.monotonic()
        dt = now - self.last_loop
        self.last_loop = now
        dt = max(0.005, min(0.20, dt))
        if self.link is not None:
            self.link.main_loop_alive()

        h, w = frame.shape[:2]
        target = self.detector.detect(frame)
        aim_ok = False
        if target.found:
            ex, ey = self._target_errors(target, w, h)
            aim_ok = math.hypot(ex, ey) <= self.args.aim_radius
            # Closed-loop steering; sign flags calibrate mechanical direction.
            pan_rate = self.pan_pid.update(ex, dt)
            tilt_rate = self.tilt_pid.update(ey, dt)
            self.pan_deg += self.args.pan_sign * pan_rate * dt
            self.tilt_deg += self.args.tilt_sign * tilt_rate * dt
            self.pan_deg, self.tilt_deg = proto.clamp_angles(self.pan_deg,
                                                             self.tilt_deg)
        else:
            self.pan_pid.reset()
            self.tilt_pid.reset()

        # Lock timer: continuous target inside aim box. Losing the target or
        # letting it leave the aim box ends this lock and re-arms the shot
        # budget for the next fresh acquisition.
        if target.found and aim_ok:
            if self.lock_start is None:
                self.lock_start = now
        else:
            self._reset_lock()

        # Link/telemetry health first: never send MOVE/ARM/FIRE when the
        # firmware state is unknown, stale, faulted or the E-stop loop is open.
        status = self._status()
        link_err = self.link.error() if self.link else None
        if link_err:
            raise RuntimeError(link_err)
        healthy_link = (status is not None and
                        (self.link is None or
                         self._status_age() <= self.STATUS_STALE_S))
        if not healthy_link:
            self._reset_lock()
            self.pan_pid.reset()
            self.tilt_pid.reset()
            self._request_safe("no telemetry" if status is None else "stale telemetry",
                               force=True)
            return target

        estop_ok = bool(status["estop_ok"])
        state = status["state"]
        if state == proto.STATE_FAULT or not estop_ok:
            self._reset_lock()
            self.pan_pid.reset()
            self.tilt_pid.reset()
            why = ("E-stop loop open" if not estop_ok else
                   f"firmware FAULT ({status.get('fault_name', 'unknown')})")
            self._request_safe(why)
            return target

        # Motion is allowed in SAFE (tracking without firing) and ARMED; the
        # first MOVE initialises the firmware's torque/goal state. On FAULT or
        # stale telemetry we returned above and send no motion commands.
        if (not self._startup_move_sent) or target.found:
            self._send_move()
            self._startup_move_sent = True

        dwell_ok = (self.lock_start is not None and
                    (now - self.lock_start) >= self.args.lock_s)
        eligible = (
            self.args.arm and target.found and aim_ok and dwell_ok and
            state != proto.STATE_FAULT and
            not self.lock_exhausted and
            (self.args.max_shots_per_lock <= 0 or
             self.shots_this_lock < self.args.max_shots_per_lock)
        )

        if not eligible:
            # Let the final allowed pulse finish before disarming; target loss,
            # E-stop or fault still sends SAFE immediately above/below.
            if self.lock_exhausted and target.found and aim_ok:
                pulse_done = (self.last_shot_time +
                              self.args.fire_ms / 1000.0 +
                              self.FINAL_PULSE_MARGIN_S)
                if now < pulse_done:
                    return target
            reasons = []
            if not self.args.arm:
                reasons.append("manual-safe (no --arm)")
            if not target.found:
                reasons.append("no target")
            elif not aim_ok:
                reasons.append("target outside aim box")
            elif not dwell_ok:
                reasons.append("locking")
            if self.lock_exhausted:
                reasons.append("max shots per lock reached; require target reacquire")
            self._request_safe("; ".join(reasons) or "not eligible")
            return target

        # Eligible to fire: bring up ARMED first, then request pulses.
        if state == proto.STATE_SAFE:
            if now - self._last_arm_sent >= self.ARM_REPEAT_S:
                self._send(proto.arm_frame(), "ARM")
                self._last_arm_sent = now
            return target
        if state == proto.STATE_ARMED:
            if now - self.last_shot_time >= self.args.shot_cooldown:
                self._send(proto.fire_frame(self.args.fire_ms), "FIRE")
                self.last_shot_time = now
                self.shots_this_lock += 1
                if (self.args.max_shots_per_lock > 0 and
                        self.shots_this_lock >= self.args.max_shots_per_lock):
                    self.lock_exhausted = True
            return target
        if state == proto.STATE_FIRING:
            return target
        self._request_safe(f"unexpected firmware state {state!r}")
        return target

    def force_safe(self, why: str) -> None:
        self._reset_lock()
        try:
            self._request_safe(why, force=True)
        except Exception:
            pass


def parse_hsv(text: str):
    parts = [p.strip() for p in text.split(",")]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("HSV value must be H,S,V")
    vals = tuple(int(float(p)) for p in parts)
    if any(v < 0 or v > 255 for v in vals):
        raise argparse.ArgumentTypeError("HSV values must be 0..255 (H 0..179 for OpenCV)")
    if vals[0] > 179:
        raise argparse.ArgumentTypeError("OpenCV hue must be 0..179")
    return vals


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--port", help="ESP32 USB serial port, e.g. /dev/ttyACM0 or COM5")
    p.add_argument("--baud", type=int, default=115200)
    p.add_argument("--camera", default="0", help="USB webcam index or video path (default 0)")
    p.add_argument("--dry-run", action="store_true",
                   help="no serial link; simulate SAFE telemetry and log actions")
    p.add_argument("--arm", action="store_true",
                   help="explicitly allow automatic ARM/FIRE when target is locked")
    p.add_argument("--preview", action="store_true", help="show annotated camera window")
    p.add_argument("--hsv-low", type=parse_hsv, default=(5, 120, 80),
                   help="target HSV lower threshold (default 5,120,80 orange)")
    p.add_argument("--hsv-high", type=parse_hsv, default=(25, 255, 255),
                   help="target HSV upper threshold (default 25,255,255)")
    p.add_argument("--min-area", type=float, default=300.0,
                   help="minimum target contour area in pixels (default 300)")
    p.add_argument("--aim-radius", type=float, default=0.15,
                   help="normalised radial aim box half-size (default 0.15)")
    p.add_argument("--lock-s", type=float, default=0.6,
                   help="continuous aim-box dwell before arming (default 0.6 s)")
    p.add_argument("--fire-ms", type=int, default=120,
                   help="trigger pull pulse ms, 60..350 (default 120)")
    p.add_argument("--shot-cooldown", type=float, default=0.8,
                   help="minimum seconds between host FIRE requests (default 0.8 s)")
    p.add_argument("--max-shots-per-lock", type=int, default=3,
                   help="shots before SAFE per continuous lock; 0=unlimited (default 3)")
    p.add_argument("--max-pan-rate", type=float, default=45.0,
                   help="host pan rate limit deg/s (default 45; firmware max 60)")
    p.add_argument("--max-tilt-rate", type=float, default=15.0,
                   help="host tilt rate limit deg/s (default 15; firmware max 20)")
    p.add_argument("--pan-kp", type=float, default=40.0)
    p.add_argument("--pan-ki", type=float, default=2.0)
    p.add_argument("--pan-kd", type=float, default=3.0)
    p.add_argument("--tilt-kp", type=float, default=22.0)
    p.add_argument("--tilt-ki", type=float, default=1.0)
    p.add_argument("--tilt-kd", type=float, default=1.5)
    p.add_argument("--pan-sign", type=int, choices=(-1, 1), default=1,
                   help="multiply pan PID rate by this sign (default +1)")
    p.add_argument("--tilt-sign", type=int, choices=(-1, 1), default=-1,
                   help="multiply tilt PID rate by this sign (default -1)")
    p.add_argument("--max-fps", type=float, default=20.0)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if cv2 is None or np is None:
        log("OpenCV/numpy missing. Install with: python3 -m pip install -r software/requirements.txt")
        return 2
    if not args.dry_run and serial is None:
        log("pyserial missing. Install with: python3 -m pip install -r software/requirements.txt")
        return 2
    if not args.dry_run and not args.port:
        log("--port is required unless --dry-run is used")
        return 2
    if not (proto.MIN_FIRE_MS <= args.fire_ms <= proto.MAX_FIRE_MS):
        log(f"--fire-ms must be {proto.MIN_FIRE_MS}..{proto.MAX_FIRE_MS}")
        return 2
    if args.lock_s < 0.0 or args.aim_radius <= 0.0 or args.max_fps <= 0.0:
        log("invalid timing/aim parameters")
        return 2
    if args.arm and args.dry_run:
        log("dry-run never arms/fires; --arm is ignored in dry-run")
        args.arm = False

    try:
        camera = int(args.camera)
    except ValueError:
        camera = args.camera  # allow video path
    cap = cv2.VideoCapture(camera)
    if not cap.isOpened():
        log(f"could not open camera/source: {args.camera!r}")
        return 3
    # Ask the webcam for a modest frame size; actual size is read per frame.
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, args.max_fps)

    detector = Detector(args.hsv_low, args.hsv_high, args.min_area)
    link = None
    try:
        if not args.dry_run:
            link = SerialLink(args.port, args.baud)
        else:
            log("dry-run: simulating SAFE telemetry; no serial commands are sent")
    except Exception as exc:
        log(f"failed to open serial port: {exc}")
        cap.release()
        return 4

    turret = AutoTurret(args, detector, link)
    period = 1.0 / args.max_fps
    log(f"started: armed_allowed={args.arm}, aim_radius={args.aim_radius}, "
        f"lock={args.lock_s}s, fire_ms={args.fire_ms}, max_shots={args.max_shots_per_lock}")
    last_log = 0.0
    last_phase = None
    try:
        while True:
            loop_start = time.monotonic()
            ok, frame = cap.read()
            if not ok or frame is None:
                log("camera frame read failed; forcing SAFE")
                turret.force_safe("camera failure")
                return 5
            target = turret.step(frame)
            status = turret._status()
            now = time.monotonic()
            if now - last_log >= 1.0 or last_phase != (status["state"] if status else None):
                last_log = now
                last_phase = status["state"] if status else None
                st = status["state"] if status else "NO-LINK"
                tgt = (f"target area={target.area:.0f} at ({target.cx:.0f},{target.cy:.0f})"
                       if target.found else "no target")
                lock = 0.0 if turret.lock_start is None else now - turret.lock_start
                log(f"{st} pan={turret.pan_deg:.1f} tilt={turret.tilt_deg:.1f} "
                    f"lock={lock:.2f}s shots={turret.shots_this_lock} {tgt}")
            if args.preview:
                vis = frame
                h, w = vis.shape[:2]
                cv2.drawMarker(vis, (int(w / 2), int(h / 2)), (255, 255, 0),
                               cv2.MARKER_CROSS, 20, 2)
                r = int(min(w, h) / 2 * args.aim_radius)
                cv2.circle(vis, (int(w / 2), int(h / 2)), r, (255, 255, 0), 2)
                if target.found:
                    x, y, bw, bh = target.bbox
                    cv2.rectangle(vis, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
                    cv2.circle(vis, (int(target.cx), int(target.cy)), 4, (0, 0, 255), -1)
                cv2.imshow("auto_turret (q to quit)", vis)
                if (cv2.waitKey(1) & 0xFF) == ord("q"):
                    break
            sleep_for = period - (time.monotonic() - loop_start)
            if sleep_for > 0:
                time.sleep(sleep_for)
    except KeyboardInterrupt:
        log("interrupted by user")
    except Exception as exc:
        log(f"fatal runtime error: {exc}")
        turret.force_safe("host exception")
        return 6
    finally:
        turret.force_safe("host shutdown")
        if link is not None:
            link.close()
        cap.release()
        if args.preview:
            cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
