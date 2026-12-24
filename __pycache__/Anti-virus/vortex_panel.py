import argparse
import json
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import vortex_guard as vg


class GuardState:
    def __init__(self, target: Path, allowlist: Path | None, limits: dict, interval: int) -> None:
        self.target = target
        self.allowlist_path = allowlist
        self.limits = limits
        self.interval = interval
        self.lock = threading.Lock()
        self.scanning = False
        self.last_run = None
        self.report = {
            "target": str(target),
            "scanned_files": 0,
            "findings_count": 0,
            "findings": [],
        }

    def run_scan(self) -> dict:
        with self.lock:
            if self.scanning:
                return self.snapshot()
            self.scanning = True

        try:
            allowlist = vg.load_allowlist(self.allowlist_path)
            report = vg.scan_directory(self.target, allowlist, self.limits)
            timestamp = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")

            with self.lock:
                self.report = report
                self.last_run = timestamp
        finally:
            with self.lock:
                self.scanning = False

        return self.snapshot()

    def snapshot(self) -> dict:
        with self.lock:
            findings = self.report.get("findings", [])
            counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
            for item in findings:
                sev = item.get("severity", "LOW")
                counts[sev] = counts.get(sev, 0) + 1

            return {
                "target": self.report.get("target"),
                "last_run": self.last_run,
                "interval_sec": self.interval,
                "scanning": self.scanning,
                "scanned_files": self.report.get("scanned_files", 0),
                "findings_count": self.report.get("findings_count", 0),
                "counts": counts,
                "findings": findings,
            }


HTML_PANEL = """<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Vortex Guard — Live Panel</title>
  <style>
    :root {
      --bg: #070812;
      --card: #111428;
      --text: #eef1ff;
      --muted: #9aa3c7;
      --accent: #7c5cff;
      --accent2: #22d3ee;
      --border: rgba(255,255,255,.1);
      --high: #ff4d6d;
      --med: #ffb703;
      --low: #4ea8de;
    }
    body.light {
      --bg: #f4f6ff;
      --card: #ffffff;
      --text: #121629;
      --muted: #5a6282;
      --border: rgba(18,22,41,.12);
    }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body {
      margin: 0;
      background: radial-gradient(circle at top left, rgba(124,92,255,.22), transparent 45%),
                  radial-gradient(circle at top right, rgba(34,211,238,.14), transparent 40%),
                  var(--bg);
      color: var(--text);
      padding: 24px;
    }
    header {
      display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
      margin-bottom: 20px;
    }
    h1 { margin: 0; font-size: 1.4rem; }
    .meta { color: var(--muted); font-size: .9rem; }
    .actions { display: flex; gap: 10px; }
    button, select {
      background: var(--card); color: var(--text); border: 1px solid var(--border);
      padding: 8px 14px; border-radius: 10px; cursor: pointer;
    }
    button.primary {
      background: linear-gradient(135deg, var(--accent), var(--accent2));
      color: #070812; font-weight: 700; border: none;
    }
    .grid {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px; margin-bottom: 20px;
    }
    .card {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 14px; padding: 16px;
    }
    .kpi { font-size: 2rem; font-weight: 800; margin-top: 6px; }
    .high { color: var(--high); }
    .med { color: var(--med); }
    .low { color: var(--low); }
    table { width: 100%; border-collapse: collapse; font-size: .92rem; }
    th, td { text-align: left; padding: 10px; border-bottom: 1px solid var(--border); word-break: break-word; }
    .badge { padding: 3px 8px; border-radius: 999px; font-weight: 700; font-size: .78rem; }
    .b-HIGH { background: rgba(255,77,109,.18); color: var(--high); }
    .b-MEDIUM { background: rgba(255,183,3,.18); color: var(--med); }
    .b-LOW { background: rgba(78,168,222,.18); color: var(--low); }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Vortex Guard — Surveillance en direct</h1>
      <div class="meta" id="meta">Chargement...</div>
    </div>
    <div class="actions">
      <select id="sevFilter" onchange="render()">
        <option value="ALL">Toutes sévérités</option>
        <option value="HIGH">HIGH</option>
        <option value="MEDIUM">MEDIUM</option>
        <option value="LOW">LOW</option>
      </select>
      <button class="primary" onclick="triggerScan()">Scanner maintenant</button>
      <button onclick="toggleTheme()" id="themeBtn">☀️ / 🌙</button>
    </div>
  </header>

  <div class="grid">
    <div class="card"><div class="meta">Fichiers scannés</div><div class="kpi" id="kFiles">0</div></div>
    <div class="card"><div class="meta">Alertes HIGH</div><div class="kpi high" id="kHigh">0</div></div>
    <div class="card"><div class="meta">Alertes MEDIUM</div><div class="kpi med" id="kMed">0</div></div>
    <div class="card"><div class="meta">Alertes LOW</div><div class="kpi low" id="kLow">0</div></div>
  </div>

  <div class="card">
    <table>
      <thead>
        <tr><th>Sévérité</th><th>Fichier / Entrée ZIP</th><th>Détail</th><th>SHA-256</th></tr>
      </thead>
      <tbody id="rows"></tbody>
    </table>
  </div>

  <script>
    let latestData = null;
    const savedTheme = localStorage.getItem("vortex_panel_theme");
    if (savedTheme === "light") document.body.classList.add("light");

    function toggleTheme() {
      document.body.classList.toggle("light");
      localStorage.setItem("vortex_panel_theme", document.body.classList.contains("light") ? "light" : "dark");
    }

    async function fetchStatus() {
      const res = await fetch("/api/status");
      latestData = await res.json();
      render();
    }

    async function triggerScan() {
      document.getElementById("meta").textContent = "Scan en cours...";
      await fetch("/api/scan", { method: "POST" });
      await fetchStatus();
    }

    function render() {
      if (!latestData) return;
      const d = latestData;
      document.getElementById("meta").textContent =
        `Cible: ${d.target} | Dernier scan: ${d.last_run || "en attente"} | Auto-refresh: ${d.interval_sec}s` +
        (d.scanning ? " | SCAN ACTIF" : "");

      document.getElementById("kFiles").textContent = d.scanned_files;
      document.getElementById("kHigh").textContent = d.counts.HIGH || 0;
      document.getElementById("kMed").textContent = d.counts.MEDIUM || 0;
      document.getElementById("kLow").textContent = d.counts.LOW || 0;

      const filter = document.getElementById("sevFilter").value;
      const tbody = document.getElementById("rows");
      const items = (d.findings || []).filter(f => filter === "ALL" || f.severity === filter);

      if (!items.length) {
        tbody.innerHTML = `<tr><td colspan="4" class="meta">Aucune alerte pour ce filtre.</td></tr>`;
        return;
      }

      tbody.innerHTML = items.map(f => `
        <tr>
          <td><span class="badge b-${f.severity}">${f.severity}</span></td>
          <td>${escapeHtml(f.file)}</td>
          <td>${escapeHtml(f.reason)}</td>
          <td><code>${(f.sha256 || "").slice(0, 12)}...</code></td>
        </tr>
      `).join("");
    }

    function escapeHtml(s) {
      return String(s).replace(/[&<>"']/g, m => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[m]));
    }

    fetchStatus();
    setInterval(fetchStatus, 5000);
  </script>
</body>
</html>
"""


def make_handler(state: GuardState):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/":
                body = HTML_PANEL.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if path == "/api/status":
                body = json.dumps(state.snapshot()).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            self.send_response(404)
            self.end_headers()

        def do_POST(self):
            path = urlparse(self.path).path
            if path == "/api/scan":
                snap = state.run_scan()
                body = json.dumps(snap).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            self.send_response(404)
            self.end_headers()

        def log_message(self, format, *args):
            return

    return Handler


def main() -> int:
    parser = argparse.ArgumentParser(description="Vortex Guard Live Panel")
    parser.add_argument("target", type=Path, help="Dossier a surveiller")
    parser.add_argument("--allowlist", type=Path, default=None)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--interval", type=int, default=30, help="Intervalle de scan en secondes")
    parser.add_argument("--max-zip-entries", type=int, default=vg.DEFAULT_MAX_ZIP_ENTRIES)
    parser.add_argument("--max-zip-uncompressed-mb", type=int, default=250)
    parser.add_argument("--max-zip-ratio", type=float, default=vg.DEFAULT_MAX_ZIP_RATIO)
    parser.add_argument("--max-zip-depth", type=int, default=vg.DEFAULT_MAX_ZIP_DEPTH)
    args = parser.parse_args()

    limits = {
        "max_entries": args.max_zip_entries,
        "max_uncompressed_bytes": args.max_zip_uncompressed_mb * 1024 * 1024,
        "max_ratio": args.max_zip_ratio,
        "max_depth": args.max_zip_depth,
    }

    state = GuardState(args.target, args.allowlist, limits, args.interval)

    def background_loop():
        while True:
            try:
                state.run_scan()
            except Exception as exc:
                print(f"[ERROR] Scan boucle: {exc}")
            time.sleep(max(5, args.interval))

    threading.Thread(target=background_loop, daemon=True).start()

    server = ThreadingHTTPServer((args.host, args.port), make_handler(state))
    print(f"Vortex Guard Panel actif sur http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())