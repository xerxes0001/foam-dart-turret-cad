#!/usr/bin/env python3
"""Unit tests for the pure-Python wire protocol (no hardware/OpenCV needed).

Run from the project root:
    python3 software/test_protocol.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import turret_protocol as proto  # noqa: E402


class ProtocolTests(unittest.TestCase):
    def test_heartbeat_frame_matches_firmware_doc(self):
        self.assertEqual(proto.hb_frame(), "$HB*0A\n")

    def test_encode_decode_roundtrip_and_bad_checksum(self):
        for payload in ("SAFE", "MOVE,-12.50,4.25", "FIRE,120",
                        "STATUS", "MOVE,120.00,-10.00"):
            frame = proto.encode_frame(payload)
            self.assertEqual(proto.decode_frame(frame), payload)
            line = frame[:-1]  # strip newline
            bad = line[:-1] + ("0" if line[-1] != "0" else "1")
            with self.assertRaises(proto.ProtocolError):
                proto.decode_frame(bad)

    def test_rejects_malformed_frames(self):
        for bad in ("HB*0A", "$HB", "$HB*ZZ", "$HB*0", "$MOVE,1,2*00"):
            with self.assertRaises(proto.ProtocolError):
                proto.decode_frame(bad)

    def test_fire_pulse_limits(self):
        self.assertIn("FIRE,60", proto.decode_frame(proto.fire_frame(60)))
        self.assertIn("FIRE,350", proto.decode_frame(proto.fire_frame(350)))
        with self.assertRaises(ValueError):
            proto.fire_frame(59)
        with self.assertRaises(ValueError):
            proto.fire_frame(351)

    def test_move_nan_rejected(self):
        with self.assertRaises(ValueError):
            proto.move_frame(float("nan"), 0.0)

    def test_parse_status_and_errors(self):
        payload = "STATUS,ARMED,-12.5,4.0,1150,1,1,0,123456"
        reply = proto.parse_reply(payload)
        self.assertEqual(reply["type"], "status")
        self.assertEqual(reply["state"], proto.STATE_ARMED)
        self.assertAlmostEqual(reply["pan_deg"], -12.5)
        self.assertAlmostEqual(reply["tilt_deg"], 4.0)
        self.assertTrue(reply["fire_enable"])
        self.assertTrue(reply["estop_ok"])
        self.assertEqual(reply["fault"], 0)
        self.assertEqual(proto.parse_reply("ACK,FIRE"),
                         {"type": "ack", "cmd": "FIRE"})
        err = proto.parse_reply("ERR,5,COOLDOWN")
        self.assertEqual(err["type"], "err")
        self.assertEqual(err["fault_name"], "release_cooldown")
        with self.assertRaises(proto.ProtocolError):
            proto.parse_reply("STATUS,SAFE,0,0,0,0,0,0")

    def test_clamp_angles(self):
        self.assertEqual(proto.clamp_angles(500, -50), (120.0, -10.0))
        self.assertEqual(proto.clamp_angles(-500, 50), (-120.0, 10.0))
        self.assertEqual(proto.clamp_angles(12.3, -4.5), (12.3, -4.5))


if __name__ == "__main__":
    unittest.main(verbosity=2)
