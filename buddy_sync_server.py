import http.server
import socketserver
import json
import os
import datetime

PORT = 8088
PAYLOAD_PATH = "/home/kallegrass/Schreibtisch/buddy_device_sync_payload.json"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>Buddy Sync Server & Enrollment Dashboard</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 40px; }}
        .container {{ max-width: 900px; margin: 0 auto; background: #1e293b; padding: 30px; border-radius: 12px; box-shadow: 0 10px 25px rgba(0,0,0,0.3); border: 1px solid #334155; }}
        h1 {{ color: #38bdf8; margin-top: 0; font-size: 24px; display: flex; align-items: center; justify-content: space-between; }}
        .badge {{ background: #10b981; color: white; padding: 4px 12px; border-radius: 20px; font-size: 12px; text-transform: uppercase; font-weight: bold; }}
        p {{ color: #94a3b8; }}
        .card {{ background: #0f172a; border: 1px solid #334155; border-radius: 8px; padding: 20px; margin-top: 20px; }}
        pre {{ background: #090d16; color: #38bdf8; padding: 15px; border-radius: 6px; overflow-x: auto; font-size: 13px; border: 1px solid #1e293b; }}
        .btn {{ display: inline-block; background: #0284c7; color: white; padding: 10px 20px; border-radius: 6px; text-decoration: none; font-weight: bold; margin-top: 15px; transition: background 0.2s; }}
        .btn:hover {{ background: #0369a1; }}
        .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 15px; }}
        .metric {{ background: #1e293b; padding: 10px 15px; border-radius: 6px; border: 1px solid #334155; }}
        .metric-label {{ font-size: 12px; color: #94a3b8; text-transform: uppercase; }}
        .metric-value {{ font-size: 16px; color: #f8fafc; font-weight: bold; margin-top: 4px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>
            <span>🚀 Buddy Sync Server (HLRS Intelligence)</span>
            <span class="badge">Active</span>
        </h1>
        <p>F-Droid Enrollment & Device Synchronization Server running on port 8088.</p>
        
        <div class="card">
            <h3>Quick Actions</h3>
            <a href="/sync" class="btn" target="_blank">📥 Raw JSON Payload (/sync)</a>
        </div>

        <div class="card">
            <h3>System Summary</h3>
            <div class="grid" id="metrics-grid">
                <div class="metric">
                    <div class="metric-label">Source</div>
                    <div class="metric-value" id="val-source">Loading...</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Target System</div>
                    <div class="metric-value" id="val-target">Loading...</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Developer</div>
                    <div class="metric-value" id="val-dev">Loading...</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Timestamp</div>
                    <div class="metric-value" id="val-time">Loading...</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h3>Live Payload Viewer</h3>
            <pre id="json-viewer">Loading payload...</pre>
        </div>
    </div>

    <script>
        fetch('/sync')
            .then(res => res.json())
            .then(data => {{
                document.getElementById('json-viewer').textContent = JSON.stringify(data, null, 2);
                document.getElementById('val-source').textContent = data.source || 'N/A';
                document.getElementById('val-target').textContent = data.target || 'N/A';
                document.getElementById('val-dev').textContent = data.developer || 'N/A';
                document.getElementById('val-time').textContent = data.timestamp || new Date().toISOString();
            }})
            .catch(err => {{
                document.getElementById('json-viewer').textContent = 'Error loading payload: ' + err;
            }});
    </script>
</body>
</html>
"""

class BuddySyncHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
        elif self.path == "/sync" or self.path == "/buddy_device_sync_payload.json":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            if os.path.exists(PAYLOAD_PATH):
                with open(PAYLOAD_PATH, "rb") as f:
                    self.wfile.write(f.read())
            else:
                error_msg = json.dumps({"error": "Payload not found"}).encode("utf-8")
                self.wfile.write(error_msg)
        else:
            super().do_GET()

if __name__ == "__main__":
    os.chdir("/home/kallegrass/Schreibtisch")
    HOST = "192.168.0.169"
    class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
        daemon_threads = True
        allow_reuse_address = True

    with ThreadedTCPServer((HOST, PORT), BuddySyncHandler) as httpd:
        print(f"Buddy Sync Server (HLRS Intelligence F-Droid Enrollment) running at http://{HOST}:{PORT} (Threaded Concurrency Active)...")
        print(f"Dashboard available at root / and raw payload at /sync")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down sync server.")
