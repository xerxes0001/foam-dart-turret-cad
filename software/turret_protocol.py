"""Wire protocol shared by the laptop host and ESP32 auto-fire controller.

Frames are line-based ASCII: "$<payload>*<XX>\\n", where XX is the XOR of the
payload bytes as two uppercase hex digits.  Pure standard library so it can be
tested without OpenCV/pyserial/hardware.
"""
from __future__ import annotations

import re
from typing import Any, Dict

PAN_LIMIT_DEG = 120.0
TILT_LIMIT_DEG = 10.0
MIN_FIRE_MS = 60
MAX_FIRE_MS = 350
MIN_RELEASE_DWELL_MS = 250
HEARTBEAT_INTERVAL_S = 0.10
HEARTBEAT_TIMEOUT_MS = 300

STATE_SAFE = "SAFE"
STATE_ARMED = "ARMED"
STATE_FIRING = "FIRING"
STATE_FAULT = "FAULT"
VALID_STATES = (STATE_SAFE, STATE_ARMED, STATE_FIRING, STATE_FAULT)

FAULT_NAMES = {
    0: "none",
    1: "heartbeat_timeout",
    2: "estop_open",
    3: "bad_argument_or_frame",
    4: "not_armed",
    5: "release_cooldown",
    6: "motion_not_initialised",
    7: "busy",
}


class ProtocolError(ValueError):
    """Raised when an incoming line fails framing or checksum validation."""


def checksum(payload: str) -> int:
    x = 0
    for b in payload.encode("ascii"):
        x ^= b
    return x


def encode_frame(payload: str) -> str:
    payload.encode("ascii")  # reject non-ASCII
    return f"${payload}*{checksum(payload):02X}\n"


def decode_frame(line: str) -> str:
    line = line.strip()
    if not line.startswith("$"):
        raise ProtocolError("frame must start with '$'")
    body = line[1:]
    if "*" not in body:
        raise ProtocolError("missing checksum separator")
    payload, hex_sum = body.rsplit("*", 1)
    if len(hex_sum) != 2:
        raise ProtocolError("checksum must be two hex digits")
    try:
        want = int(hex_sum, 16)
    except ValueError as exc:
        raise ProtocolError("checksum is not hexadecimal") from exc
    try:
        got = checksum(payload)
    except UnicodeEncodeError as exc:
        raise ProtocolError("non-ASCII payload") from exc
    if want != got:
        raise ProtocolError(f"checksum mismatch (want {want:02X}, got {got:02X})")
    return payload


def hb_frame() -> str:
    return encode_frame("HB")


def safe_frame() -> str:
    return encode_frame("SAFE")


def status_frame() -> str:
    return encode_frame("STATUS")


def arm_frame() -> str:
    return encode_frame("ARM")


def move_frame(pan_deg: float, tilt_deg: float) -> str:
    if pan_deg != pan_deg or tilt_deg != tilt_deg:  # NaN check
        raise ValueError("pan/tilt must be finite")
    return encode_frame(f"MOVE,{pan_deg:.2f},{tilt_deg:.2f}")


def fire_frame(ms: int) -> str:
    ms = int(ms)
    if not (MIN_FIRE_MS <= ms <= MAX_FIRE_MS):
        raise ValueError(f"fire pulse must be {MIN_FIRE_MS}..{MAX_FIRE_MS} ms")
    return encode_frame(f"FIRE,{ms}")


_STATUS_RE = re.compile(
    r"^STATUS,(SAFE|ARMED|FIRING|FAULT),"
    r"(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?),"
    r"(\d+),([01]),([01]),(\d+),(\d+)$"
)


def parse_reply(payload: str) -> Dict[str, Any]:
    """Parse an ACK/ERR/STATUS payload into a typed dict."""
    parts = payload.split(",")
    kind = parts[0]
    if kind == "ACK" and len(parts) >= 2:
        return {"type": "ack", "cmd": parts[1]}
    if kind == "ERR" and len(parts) >= 3:
        code = int(parts[1])
        return {"type": "err", "code": code, "detail": ",".join(parts[2:]),
                "fault_name": FAULT_NAMES.get(code, "unknown")}
    if kind == "STATUS":
        match = _STATUS_RE.match(payload)
        if not match:
            raise ProtocolError(f"malformed STATUS payload: {payload!r}")
        state, pan, tilt, trig, fen, estop, fault, uptime = match.groups()
        return {
            "type": "status",
            "state": state,
            "pan_deg": float(pan),
            "tilt_deg": float(tilt),
            "trigger_us": int(trig),
            "fire_enable": bool(int(fen)),
            "estop_ok": bool(int(estop)),
            "fault": int(fault),
            "fault_name": FAULT_NAMES.get(int(fault), "unknown"),
            "uptime_ms": int(uptime),
        }
    return {"type": "unknown", "payload": payload}


def parse_line(line: str) -> Dict[str, Any]:
    """Decode and parse one line from the ESP32."""
    return parse_reply(decode_frame(line))


def clamp_angles(pan_deg: float, tilt_deg: float):
    return (max(-PAN_LIMIT_DEG, min(PAN_LIMIT_DEG, pan_deg)),
            max(-TILT_LIMIT_DEG, min(TILT_LIMIT_DEG, tilt_deg)))
