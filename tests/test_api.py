import unittest

from fastapi.testclient import TestClient

from aegisot.api import app


class API(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        self.assertFalse(self.client.get("/health").json()["control_authority"])

    def test_assets(self):
        self.assertEqual(len(self.client.get("/assets").json()["assets"]), 4)

    def test_dashboard(self):
        self.assertIn("AegisOT AI", self.client.get("/").text)

    def test_policy(self):
        self.assertFalse(self.client.get("/policy?source=unknown").json()["allowed"])

    def test_risk(self):
        self.assertIsNone(self.client.get("/risk").json()["score"])

    def test_invalid_risk(self):
        self.assertEqual(self.client.get("/risk?criticality=9").status_code, 422)

    def test_evidence(self):
        self.assertEqual(self.client.post("/investigate", json={}).status_code, 422)
