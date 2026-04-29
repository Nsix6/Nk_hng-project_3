from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import threading

# Shared state (updated by detector)
METRICS = {
    "global_rate": 0,
    "mean": 0,
    "stddev": 0,
    "blocked_ips": 0
}


class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/metrics":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()

            self.wfile.write(json.dumps(METRICS).encode())
        else:
            self.send_response(404)
            self.end_headers()


def run_server():
    server = HTTPServer(("0.0.0.0", 5000), MetricsHandler)
    print("Metrics server running on port 5000...")
    server.serve_forever()


def start_metrics_server():
    thread = threading.Thread(target=run_server, daemon=True)
    thread.start()
