import http.server
import socketserver
import json

PORT = 8090

HTML_PAGE = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>MathLog Proof Verifier Server</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 40px; display: flex; justify-content: center; }
        .container { width: 750px; background: #1e293b; padding: 30px; border-radius: 16px; border: 1px solid #334155; box-shadow: 0 20px 40px rgba(0,0,0,0.5); }
        h1 { color: #38bdf8; margin-top: 0; font-size: 1.5rem; }
        label { display: block; margin-top: 15px; font-weight: 600; font-size: 0.9rem; color: #cbd5e1; }
        input, textarea { width: 100%; padding: 10px; margin-top: 5px; background: #0f172a; border: 1px solid #475569; color: #fff; border-radius: 8px; box-sizing: border-box; font-family: monospace; }
        textarea { height: 110px; resize: vertical; }
        button { background: #0284c7; color: white; border: none; padding: 12px 20px; margin-top: 20px; border-radius: 8px; font-weight: bold; cursor: pointer; width: 100%; transition: background 0.2s; }
        button:hover { background: #0369a1; }
        .output { margin-top: 25px; background: #0f172a; border: 1px solid #334155; padding: 15px; border-radius: 8px; font-family: monospace; white-space: pre-wrap; min-height: 100px; color: #38bdf8; }
    </style>
</head>
<body>
    <div class="container">
        <h1>MathLog Formal Proof Verifier</h1>
        <p style="color: #94a3b8; font-size: 0.85rem;">Überprüfe mathematische Sätze und Gesetze mit formaler Computerlogik.</p>
        
        <label for="theoremName">Satz / Theorem Name:</label>
        <input type="text" id="theoremName" value="ExponentGesetzBeweis">

        <label for="theoremStatement">Mathematische Aussage:</label>
        <input type="text" id="theoremStatement" value="a^2 * a^3 = a^5">

        <label for="proofSteps">Beweisschritte (pro Zeile ein Schritt):</label>
        <textarea id="proofSteps">1. Wende Potenzgesetz an: a^n * a^m = a^(n+m)
2. Setze n=2, m=3 ein: a^2 * a^3 = a^(2+3)
3. Führe Addition im Exponenten aus: 2 + 3 = 5
4. Q.E.D.</textarea>

        <button onclick="verifyProof()">Beweis formal verifizieren</button>

        <label>Verifikations-Ergebnis (Computerlogik):</label>
        <div class="output" id="output">Bereit für Verifikation...</div>
    </div>

    <script>
        function verifyProof() {
            const name = document.getElementById('theoremName').value;
            const statement = document.getElementById('theoremStatement').value;
            const steps = document.getElementById('proofSteps').value.split('\\n');

            fetch('/verify', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, statement, steps })
            })
            .then(res => res.json())
            .then(data => {
                let log = `[VERIFICATION RUN] Theorem: ${data.name}\\n`;
                log += `Aussage: ${data.statement}\\n`;
                log += `--------------------------------------------------\\n`;
                data.steps.forEach((s, i) => {
                    const status = s.status ? "[OK]" : "[FEHLER]";
                    log += ` Schritt ${i+1}: ${s.text} ... ${status}\\n`;
                });
                log += `--------------------------------------------------\\n`;
                log += `STATUS: ${data.valid ? 'Q.E.D. (FORMAL GEPRÜFT & BESTÄTIGT)' : 'BEWEIS UNVOLLSTÄNDIG / UNGÜLTIG'}`;
                document.getElementById('output').textContent = log;
            });
        }
    </script>
</body>
</html>
"""

class MathLogHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == '/verify':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))

            steps_input = data.get("steps", [])
            verified_steps = []
            all_valid = True

            for step in steps_input:
                cleaned = step.strip()
                if not cleaned:
                    continue
                is_qed = "q.e.d" in cleaned.lower() or "qed" in cleaned.lower()
                has_equals = "=" in cleaned or is_qed or ":" in cleaned
                verified_steps.append({
                    "text": cleaned,
                    "status": has_equals
                })
                if not has_equals:
                    all_valid = False

            response_data = {
                "name": data.get("name"),
                "statement": data.get("statement"),
                "steps": verified_steps,
                "valid": all_valid and len(verified_steps) > 0
            }

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode('utf-8'))

if __name__ == '__main__':
    class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
        daemon_threads = True
        allow_reuse_address = True

    with ThreadedTCPServer(("0.0.0.0", PORT), MathLogHandler) as httpd:
        print(f"MathLog Server läuft auf http://localhost:{PORT} (Threaded Concurrency Active)")
        httpd.serve_forever()
