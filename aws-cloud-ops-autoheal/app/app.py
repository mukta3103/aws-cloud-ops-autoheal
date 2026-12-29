#!/usr/bin/env python3
"""Cloud Ops Service Health & Telemetry API.

Exposes operational endpoints for health probes, readiness checks,
safe error/latency simulation, and Prometheus-compatible metrics.
Built with the Python standard library for minimal container footprint.
"""

from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import threading
import time


class ServiceState:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.start_time = time.time()
        self.requests_total = 0
        self.errors_total = 0
        self.ready = True
        self.fault_mode = os.environ.get("FAULT_MODE", "off").lower() == "on"
        self.app_version = os.environ.get("APP_VERSION", "1.0.0")
        self.environment = os.environ.get("APP_ENV", "production")

    def record_request(self, is_error: bool = False) -> None:
        with self._lock:
            self.requests_total += 1
            if is_error:
                self.errors_total += 1

    def set_fault_mode(self, enabled: bool) -> None:
        with self._lock:
            self.fault_mode = enabled

    def set_ready(self, ready: bool) -> None:
        with self._lock:
            self.ready = ready

    def snapshot(self) -> dict:
        with self._lock:
            uptime = max(0.0, time.time() - self.start_time)
            return {
                "uptime_seconds": round(uptime, 2),
                "requests_total": self.requests_total,
                "errors_total": self.errors_total,
                "ready": self.ready,
                "fault_mode": self.fault_mode,
                "app_version": self.app_version,
                "environment": self.environment,
            }


def render_prometheus_metrics(state_snap: dict) -> str:
    fault_val = 1 if state_snap["fault_mode"] else 0
    ready_val = 1 if state_snap["ready"] else 0
    lines = [
        "# HELP cloud_ops_requests_total Total HTTP requests handled by the service.",
        "# TYPE cloud_ops_requests_total counter",
        f'cloud_ops_requests_total{{version="{state_snap["app_version"]}"}} {state_snap["requests_total"]}',
        "# HELP cloud_ops_errors_total Total HTTP 5xx responses emitted by the service.",
        "# TYPE cloud_ops_errors_total counter",
        f'cloud_ops_errors_total{{version="{state_snap["app_version"]}"}} {state_snap["errors_total"]}',
        "# HELP cloud_ops_service_ready Service readiness indicator (1=ready, 0=not ready).",
        "# TYPE cloud_ops_service_ready gauge",
        f"cloud_ops_service_ready {ready_val}",
        "# HELP cloud_ops_fault_mode Fault simulation flag (1=active, 0=inactive).",
        "# TYPE cloud_ops_fault_mode gauge",
        f"cloud_ops_fault_mode {fault_val}",
        "# HELP cloud_ops_uptime_seconds Process uptime in seconds.",
        "# TYPE cloud_ops_uptime_seconds gauge",
        f"cloud_ops_uptime_seconds {state_snap['uptime_seconds']}",
    ]
    return "\n".join(lines) + "\n"


def create_handler(state: ServiceState):
    class CloudOpsHandler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: dict) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _send_text(self, code: int, text: str, content_type: str = "text/plain; version=0.0.4") -> None:
            body = text.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]

            if path == "/":
                state.record_request(is_error=False)
                snap = state.snapshot()
                self._send_json(
                    200,
                    {
                        "service": "aws-cloud-ops-autoheal",
                        "status": "degraded" if snap["fault_mode"] else "healthy",
                        "version": snap["app_version"],
                        "environment": snap["environment"],
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    },
                )
                return

            if path == "/health":
                snap = state.snapshot()
                if snap["fault_mode"]:
                    state.record_request(is_error=True)
                    self._send_json(503, {"status": "unhealthy", "reason": "fault_mode_enabled"})
                else:
                    state.record_request(is_error=False)
                    self._send_json(200, {"status": "ok", "uptime_seconds": snap["uptime_seconds"]})
                return

            if path == "/ready":
                snap = state.snapshot()
                if snap["ready"] and not snap["fault_mode"]:
                    state.record_request(is_error=False)
                    self._send_json(200, {"ready": True})
                else:
                    state.record_request(is_error=True)
                    self._send_json(503, {"ready": False, "fault_mode": snap["fault_mode"]})
                return

            if path == "/metrics":
                state.record_request(is_error=False)
                self._send_text(200, render_prometheus_metrics(state.snapshot()))
                return

            if path == "/status":
                state.record_request(is_error=False)
                self._send_json(200, state.snapshot())
                return

            state.record_request(is_error=False)
            self._send_json(404, {"error": "not_found", "path": path})

        def do_POST(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path == "/simulate-error/on":
                state.set_fault_mode(True)
                self._send_json(200, {"fault_mode": True, "message": "Fault simulation enabled"})
                return
            if path == "/simulate-error/off":
                state.set_fault_mode(False)
                self._send_json(200, {"fault_mode": False, "message": "Fault simulation cleared"})
                return
            self._send_json(404, {"error": "not_found", "path": path})

        def log_message(self, fmt: str, *args) -> None:
            now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            print(f"{now} {self.client_address[0]} {fmt % args}", flush=True)

    return CloudOpsHandler


def main() -> None:
    host = os.environ.get("BIND_HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8080"))
    state = ServiceState()
    server = ThreadingHTTPServer((host, port), create_handler(state))
    print(f"Starting aws-cloud-ops-autoheal API on {host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
