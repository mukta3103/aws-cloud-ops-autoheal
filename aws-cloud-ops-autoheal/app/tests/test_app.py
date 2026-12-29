import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app as cloud_ops_app  # noqa: E402


class TestCloudOpsService(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.state = cloud_ops_app.ServiceState()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), cloud_ops_app.create_handler(cls.state))
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self) -> None:
        self.state.set_fault_mode(False)
        self.state.set_ready(True)

    def _get(self, path: str):
        url = f"http://127.0.0.1:{self.port}{path}"
        try:
            with urllib.request.urlopen(url, timeout=3) as resp:
                return resp.status, resp.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            return err.code, err.read().decode("utf-8")

    def _post(self, path: str):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method="POST")
        with urllib.request.urlopen(req, timeout=3) as resp:
            return resp.status, resp.read().decode("utf-8")

    def test_root_returns_healthy_json(self) -> None:
        status, body = self._get("/")
        data = json.loads(body)
        self.assertEqual(status, 200)
        self.assertEqual(data["service"], "aws-cloud-ops-autoheal")
        self.assertEqual(data["status"], "healthy")

    def test_health_and_readiness(self) -> None:
        status, body = self._get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["status"], "ok")

        ready_status, ready_body = self._get("/ready")
        self.assertEqual(ready_status, 200)
        self.assertTrue(json.loads(ready_body)["ready"])

    def test_fault_mode_triggers_503(self) -> None:
        post_status, _ = self._post("/simulate-error/on")
        self.assertEqual(post_status, 200)

        status, body = self._get("/health")
        self.assertEqual(status, 503)
        self.assertEqual(json.loads(body)["status"], "unhealthy")

    def test_metrics_exposition_format(self) -> None:
        self._get("/")
        status, body = self._get("/metrics")
        self.assertEqual(status, 200)
        self.assertIn("cloud_ops_requests_total", body)
        self.assertIn("cloud_ops_service_ready 1", body)


if __name__ == "__main__":
    unittest.main()
