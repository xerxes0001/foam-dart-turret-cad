#!/usr/bin/env python3
"""Hardware-free unit tests for the host tracking/lock/fire gate logic.

These tests do not need OpenCV, a camera, pyserial or an ESP32.  They import
`auto_turret` (whose optional dependencies are allowed to be absent), replace
its `time` and logger with deterministic fakes, and drive `AutoTurret.step()`
with a fake target detector and a minimal fake firmware link.

Run from the project root:
    python3 software/test_autoturret_logic.py
"""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_turret  # noqa: E402
import turret_protocol as proto  # noqa: E402


class FakeClock:
    def __init__(self, start=1000.0):
        self.now = float(start)

    def monotonic(self):
        return self.now


class FakeFrame:
    shape = (480, 640, 3)


class FakeDetector:
    def __init__(self, target=None):
        self.target = target or auto_turret.Target(found=False)

    def detect(self, frame):
        return self.target


class FakeLink:
    """Minimal stand-in for SerialLink with just enough firmware state."""

    def __init__(self, clock):
        self.clock = clock
        self.state = proto.STATE_SAFE
        self.estop_ok = True
        self.fault = 0
        self.age = 0.0
        self.error_msg = None
        self.sent = []
        self.pulses = 0

    def status(self):
        return {
            "type": "status", "state": self.state,
            "pan_deg": 0.0, "tilt_deg": 0.0, "trigger_us": 1150,
            "fire_enable": self.state in (proto.STATE_ARMED, proto.STATE_FIRING),
            "estop_ok": self.estop_ok, "fault": self.fault,
            "fault_name": proto.FAULT_NAMES.get(self.fault, "unknown"),
            "uptime_ms": 0,
        }

    def status_age(self):
        return self.age

    def error(self):
        return self.error_msg

    def main_loop_alive(self):
        pass

    def send(self, frame):
        payload = proto.decode_frame(frame)
        self.sent.append(payload)
        if payload == "SAFE":
            self.state = proto.STATE_SAFE
            if self.estop_ok:
                self.fault = 0
        elif payload == "ARM":
            if self.state == proto.STATE_SAFE and self.estop_ok:
                self.state = proto.STATE_ARMED
        elif payload.startswith("FIRE,"):
            if self.state == proto.STATE_ARMED:
                self.state = proto.STATE_FIRING
                self.pulses += 1
        return payload

    def finish_pulse(self):
        if self.state == proto.STATE_FIRING:
            self.state = proto.STATE_ARMED


def centered_target():
    return auto_turret.Target(found=True, cx=320.0, cy=240.0,
                              area=1200.0, bbox=(300, 220, 40, 40))


class AutoTurretLogicTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.logs = []
        self.frame = FakeFrame()
        self.detector = FakeDetector(centered_target())
        self.link = FakeLink(self.clock)
        self._patches = [
            patch.object(auto_turret, "time", self.clock),
            patch.object(auto_turret, "log", self.logs.append),
        ]
        for p in self._patches:
            p.start()
        self.addCleanup(lambda: [p.stop() for p in reversed(self._patches)])
        self.setup_turret()

    def make_args(self, **overrides):
        args = auto_turret.build_parser().parse_args(["--dry-run"])
        args.arm = True
        args.lock_s = 0.5
        args.fire_ms = 120
        args.shot_cooldown = 0.8
        args.max_shots_per_lock = 3
        for key, value in overrides.items():
            setattr(args, key, value)
        return args

    def setup_turret(self, **overrides):
        self.turret = auto_turret.AutoTurret(
            self.make_args(**overrides), self.detector, self.link)

    def step(self, dt=0.05):
        self.clock.now += dt
        return self.turret.step(self.frame)

    def acquire_arm_fire(self):
        """Lock a centered target, arm, and fire one pulse."""
        self.step(0.05)          # lock_start
        for _ in range(11):      # > lock_s=0.5 -> ARM
            self.step(0.05)
        self.assertEqual(self.link.state, proto.STATE_ARMED)
        self.step(0.05)          # FIRE
        self.assertEqual(self.link.state, proto.STATE_FIRING)
        self.assertEqual(self.link.pulses, 1)

    def test_no_arm_never_arms_or_fires(self):
        self.setup_turret(arm=False)
        self.step(0.05)
        for _ in range(25):
            self.step(0.05)
        self.assertFalse(any(p == "ARM" or p.startswith("FIRE,")
                             for p in self.link.sent))
        self.assertIn("SAFE", self.link.sent)
        self.assertEqual(self.link.pulses, 0)

    def test_lock_dwell_then_arm_then_fire(self):
        self.step(0.05)  # target seen, lock starts
        self.assertIsNotNone(self.turret.lock_start)
        for _ in range(8):  # elapsed dwell ~0.4 s, still below 0.5 s
            self.step(0.05)
        self.assertFalse(any(p == "ARM" for p in self.link.sent))
        for _ in range(3):  # now past 0.5 s: ARM, not FIRE yet
            self.step(0.05)
        self.assertTrue(any(p == "ARM" for p in self.link.sent))
        self.assertEqual(self.link.pulses, 0)
        self.assertEqual(self.link.state, proto.STATE_ARMED)
        self.step(0.05)  # ARMED -> FIRE
        self.assertEqual(self.link.pulses, 1)
        self.assertEqual(self.turret.shots_this_lock, 1)

    def test_shot_cooldown_blocks_second_fire_until_elapsed(self):
        self.acquire_arm_fire()
        self.link.finish_pulse()
        self.step(0.05)
        self.assertEqual(self.link.pulses, 1)
        self.assertEqual(self.turret.shots_this_lock, 1)
        self.step(0.80)
        self.assertEqual(self.link.pulses, 2)
        self.assertEqual(self.turret.shots_this_lock, 2)

    def test_target_loss_sends_safe_and_requires_full_relock(self):
        self.acquire_arm_fire()
        mark = len(self.link.sent)
        self.detector.target = auto_turret.Target(found=False)
        self.step(0.05)
        new_frames = self.link.sent[mark:]
        self.assertIn("SAFE", new_frames)
        self.assertEqual(self.link.state, proto.STATE_SAFE)
        self.assertIsNone(self.turret.lock_start)
        self.assertEqual(self.turret.shots_this_lock, 0)

        # Re-acquire: cannot arm/fire until a complete new lock dwell.
        mark = len(self.link.sent)
        self.detector.target = centered_target()
        self.step(0.05)
        for _ in range(8):
            self.step(0.05)
        self.assertFalse(any(p in ("ARM",) or p.startswith("FIRE,")
                             for p in self.link.sent[mark:]))
        for _ in range(4):
            self.step(0.05)
        self.assertIn("ARM", self.link.sent[mark:])
        self.assertFalse(any(p.startswith("FIRE,") for p in self.link.sent[mark:]))

    def test_target_outside_aim_box_tracks_but_never_fires(self):
        self.detector.target = auto_turret.Target(
            found=True, cx=620.0, cy=240.0, area=1200.0, bbox=(600, 220, 40, 40))
        self.step(0.20)
        self.assertGreater(self.turret.pan_deg, 0.0)
        self.assertIsNone(self.turret.lock_start)
        for _ in range(25):
            self.step(0.10)
        self.assertFalse(any(p == "ARM" or p.startswith("FIRE,")
                             for p in self.link.sent))
        self.assertIn("SAFE", self.link.sent)
        self.assertTrue(any(p.startswith("MOVE,") for p in self.link.sent))

    def test_aiming_clamps_to_soft_limits(self):
        self.detector.target = auto_turret.Target(
            found=True, cx=639.0, cy=479.0, area=1200.0, bbox=(620, 460, 19, 19))
        for _ in range(40):
            self.step(0.20)
        self.assertAlmostEqual(self.turret.pan_deg, proto.PAN_LIMIT_DEG, places=6)
        self.assertAlmostEqual(self.turret.tilt_deg, -proto.TILT_LIMIT_DEG, places=6)
        self.assertFalse(any(p == "ARM" or p.startswith("FIRE,")
                             for p in self.link.sent))

    def test_estop_open_forces_safe_and_resets_lock(self):
        self.link.estop_ok = False
        self.step(0.05)
        self.assertIsNone(self.turret.lock_start)
        for _ in range(20):
            self.step(0.05)
        self.assertFalse(any(p == "ARM" or p.startswith("FIRE,")
                             for p in self.link.sent))
        self.assertIn("SAFE", self.link.sent)

        # Closing the E-stop loop does not resume an old lock: full dwell anew.
        self.link.estop_ok = True
        mark = len(self.link.sent)
        self.step(0.05)
        for _ in range(8):
            self.step(0.05)
        self.assertFalse(any(p == "ARM" for p in self.link.sent[mark:]))
        for _ in range(4):
            self.step(0.05)
        self.assertIn("ARM", self.link.sent[mark:])

    def test_stale_status_forces_safe_and_blocks_fire(self):
        self.acquire_arm_fire()
        self.link.finish_pulse()
        self.link.state = proto.STATE_ARMED
        self.link.age = self.turret.STATUS_STALE_S + 0.1
        self.step(0.05)
        self.assertEqual(self.link.sent[-1], "SAFE")
        self.assertEqual(self.link.state, proto.STATE_SAFE)
        self.assertIsNone(self.turret.lock_start)
        self.assertEqual(self.turret.shots_this_lock, 0)

        self.link.age = 0.0
        mark = len(self.link.sent)
        self.detector.target = centered_target()
        for _ in range(9):  # elapsed 0.45 s < 0.5 s dwell
            self.step(0.05)
        self.assertFalse(any(p == "ARM" for p in self.link.sent[mark:]))

    def test_fault_clears_lock_and_requires_reacquire(self):
        self.link.state = proto.STATE_FAULT
        self.link.fault = 2
        self.step(0.05)
        self.assertIn("SAFE", self.link.sent)
        self.assertIsNone(self.turret.lock_start)
        self.assertFalse(any(p == "ARM" or p.startswith("FIRE,")
                             for p in self.link.sent))
        # FakeLink clears to SAFE on SAFE; acquire must start over.
        mark = len(self.link.sent)
        for _ in range(9):
            self.step(0.05)
        self.assertFalse(any(p == "ARM" for p in self.link.sent[mark:]))
        for _ in range(4):
            self.step(0.05)
        self.assertIn("ARM", self.link.sent[mark:])

    def test_max_shots_finishes_last_pulse_then_disarms_until_reacquire(self):
        self.setup_turret(max_shots_per_lock=2, shot_cooldown=0.1, fire_ms=120)
        self.step(0.05)  # lock_start
        for _ in range(11):
            self.step(0.05)  # ARM
        self.assertEqual(self.link.state, proto.STATE_ARMED)
        self.step(0.05)  # FIRE 1
        self.assertEqual(self.link.pulses, 1)
        self.link.finish_pulse()
        self.step(0.15)  # cooldown elapsed -> FIRE 2 (last allowed)
        self.assertEqual(self.link.pulses, 2)
        self.assertEqual(self.turret.shots_this_lock, 2)
        self.assertTrue(self.turret.lock_exhausted)

        # Do not abort the final pulse by sending SAFE during its duration.
        self.link.finish_pulse()
        mark = len(self.link.sent)
        self.step(0.05)  # only 0.05 s after FIRE; 120 ms pulse must finish
        new_frames = self.link.sent[mark:]
        self.assertNotIn("SAFE", new_frames)
        self.assertFalse(any(p.startswith("FIRE,") for p in new_frames))

        # After the pulse, disarm. While target stays locked no re-arm/fire.
        self.step(0.15)
        self.assertEqual(self.link.state, proto.STATE_SAFE)
        self.assertIn("SAFE", self.link.sent[mark:])
        mark = len(self.link.sent)
        for _ in range(25):
            self.step(0.05)
        self.assertFalse(any(p == "ARM" or p.startswith("FIRE,")
                             for p in self.link.sent[mark:]))

        # Losing the target resets the lock/shot budget; a fresh lock is needed.
        self.detector.target = auto_turret.Target(found=False)
        self.step(0.05)
        self.assertFalse(self.turret.lock_exhausted)
        self.detector.target = centered_target()
        mark = len(self.link.sent)
        for _ in range(9):  # 0.45 s < 0.5 s
            self.step(0.05)
        self.assertFalse(any(p == "ARM" for p in self.link.sent[mark:]))
        for _ in range(4):
            self.step(0.05)
        self.assertIn("ARM", self.link.sent[mark:])

    def test_link_error_is_raised(self):
        self.link.error_msg = "serial write failed"
        with self.assertRaises(RuntimeError):
            self.step(0.05)

    def test_dry_run_without_link_never_arms(self):
        self.turret = auto_turret.AutoTurret(
            self.make_args(arm=False), self.detector, None)
        self.step(0.05)
        self.step(0.6)
        self.assertTrue(any("[dry-run] MOVE" in m for m in self.logs))
        self.assertTrue(any("[dry-run] SAFE" in m for m in self.logs))
        self.assertEqual(self.turret.shots_this_lock, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
