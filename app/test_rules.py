import unittest

from fastapi.testclient import TestClient

from main import RELEASE, REVISION, app


class RulesTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_version_and_health_endpoints(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["app"], "rules")
        self.assertEqual(response.json()["release"], RELEASE)
        self.assertEqual(response.json()["revision"], REVISION)
        self.assertEqual(self.client.get("/health/live").json(), {"status": "alive"})
        self.assertEqual(self.client.get("/health/ready").json(), {"status": "ready"})

    def test_rule_at_both_sides_of_threshold(self):
        for temperature, expected in ((29.9, False), (30.0, True), (43.0, True)):
            with self.subTest(temperature=temperature):
                response = self.client.post(
                    "/rules/evaluate", json={"device_id": "thermostat-03", "temperature_c": temperature}
                )
                self.assertEqual(response.status_code, 200)
                self.assertIs(response.json()["alert"], expected)

    def test_invalid_reading_is_rejected(self):
        response = self.client.post(
            "/rules/evaluate", json={"device_id": "", "temperature_c": 500.0}
        )
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
