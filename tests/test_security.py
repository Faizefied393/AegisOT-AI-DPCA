import struct
import threading
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from aegisot.advisor import Evidence, advise
from aegisot.modbus_lab import Server, collect, reply
from aegisot.policy import downstream, evaluate, inventory
from aegisot.risk import business, prioritize

E = {"incident_id": "SIM-001", "residual_l": 25.0, "policy_allowed": True}


class Security(unittest.TestCase):
    def test_read(self):
        self.assertEqual(
            reply(struct.pack(">BHH", 4, 0, 3), (1, 2, 3)), struct.pack(">BBHHH", 4, 6, 1, 2, 3)
        )

    def test_unsupported(self):
        self.assertEqual(reply(b"\x03", (1, 2, 3)), b"\x83\x01")

    def test_bad_address(self):
        self.assertEqual(reply(b"\x04\x00\x01\x00\x03", (1, 2, 3)), b"\x84\x02")

    def test_loopback(self):
        with Server(0) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                value = collect(server.server_address[1])
                self.assertGreater(value["volume_l"], 400)
            finally:
                server.shutdown()
                thread.join()

    def test_inventory(self):
        self.assertEqual(len(inventory()["assets"]), 4)

    def test_dependency(self):
        self.assertEqual(downstream("plc-01"), ["analyst-01", "collector-01"])

    def test_policy(self):
        self.assertTrue(
            evaluate(
                {
                    "source": "collector-01",
                    "destination": "plc-01",
                    "protocol": "modbus",
                    "operation": "read",
                }
            )["allowed"]
        )

    def test_denied(self):
        self.assertFalse(evaluate({})["allowed"])

    def test_risk(self):
        self.assertEqual(prioritize(5, 5, 5, True, True)["score"], 100)

    def test_unverified(self):
        self.assertIsNone(prioritize(5, 5, 5, False, True)["score"])

    def test_unknown_kev(self):
        self.assertIsNone(prioritize(5, 5, 5, True, None)["score"])

    def test_business(self):
        self.assertEqual(business(300, 25, 75, 40, 10000, 6000)["first_year_net"], 29000)

    def test_extra_evidence(self):
        with self.assertRaises(ValidationError):
            Evidence.model_validate({**E, "command": "untrusted"})

    def test_bad_evidence(self):
        with self.assertRaises(ValidationError):
            Evidence.model_validate({**E, "residual_l": -2.0})

    def test_fallback(self):
        with patch("aegisot.advisor.urlopen", side_effect=OSError):
            self.assertEqual(advise(E, True)["source"], "deterministic")

    def test_default(self):
        self.assertTrue(advise(E)["human_review_required"])
