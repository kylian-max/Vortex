HTML_PANEL = """<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Vortex Guard — Pastel Live Panel</title>
  <style>
    :root {
      --bg: #0b0d1a;
      --bg-grad-1: rgba(184, 166, 255, 0.24);
      --bg-grad-2: rgba(155, 231, 255, 0.18);
      --bg-grad-3: rgba(244, 182, 216, 0.10);
      --card: rgba(22, 26, 48, 0.78);
      --card-elev: rgba(31, 37, 68, 0.85);
      --text: #f3f4ff;
      --muted: #aeb6da;
      --border: rgba(214, 206, 255, 0.18);
      --pastel-violet: #b8a6ff;
      --pastel-sky: #9be7ff;
      --pastel-rose: #f6b8d0;
      --pastel-mint: #9ef0d0;
      --high: #ff8fa3;
      --high-bg: rgba(255, 143, 163, 0.16);
      --med: #ffd180;
      --med-bg: rgba(255, 209, 128, 0.16);
      --low: #9be7ff;
      --low-bg: rgba(155, 231, 255, 0.16);
      --btn-text: #111326;
      --shadow: 0 18px 45px rgba(4, 6, 18, 0.45);
    }

    body.light {
      --bg: #f6f5ff;
      --bg-grad-1: rgba(167, 146, 255, 0.26);
      --bg-grad-2: rgba(130, 218, 255, 0.26);
      --bg-grad-3: rgba(255, 196, 222, 0.22);
      --card: rgba(255, 255, 255, 0.84);
      --card-elev: rgba(248, 247, 255, 0.96);
      --text: #181b33;
      --muted: #5d6487;
      --border: rgba(126, 112, 214, 0.22);
      --high: #c93b5b;
      --high-bg: rgba(255, 143, 163, 0.26);
      --med: #9c6200;
      --med-bg: rgba(255, 209, 128, 0.34);
      --low: #176c96;
      --low-bg: rgba(155, 231, 255, 0.35);
      --shadow: 0 14px 34px rgba(96, 84, 168, 0.12);
    }

    * { box-sizing: border-box; font-family: "Inter", system-ui, -apple-system, Segoe UI, sans-serif; }

    body {
      margin: 0;
      min-height: 100vh;
      color: var(--text);
      background:
        radial-gradient(circle at 10% 8%, var(--bg-grad-1), transparent 42%),
        radial-gradient(circle at 90% 12%, var(--bg-grad-2), transparent 40%),
        radial-gradient(circle at 50% 100%, var(--bg-grad-3), transparent 48%),
        var(--bg);
      padding: 28px 20px 48px;
      transition: background 0.25s ease, color 0.25s ease;
    }

    .wrap { max-width: 1180px; margin: 0 auto; }

    header {
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      align-items: center;
      justify-content: space-between;
      padding: 20px 24px;
      border-radius: 22px;
      background: var(--card);
      border: 1px solid var(--border);
      backdrop-filter: blur(14px);
      box-shadow: var(--shadow);
      margin-bottom: 20px;
    }

    .brand { display: flex; align-items: center; gap: 14px; }

    .logo {
      width: 48px;
      height: 48px;
      border-radius: 15px;
      background: linear-gradient(135deg, var(--pastel-violet), var(--pastel-sky), var(--pastel-rose));
      display: grid;
      place-items: center;
      color: #101224;
      font-weight: 900;
      font-size: 1.25rem;
      box-shadow: 0 8px 24px rgba(184, 166, 255, 0.35);
    }

    h1 { margin: 0; font-size: 1.35rem; letter-spacing: -0.02em; }

    .sub {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      margin-top: 5px;
      color: var(--muted);
      font-size: 0.88rem;
    }

    .status-pill {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding: 4px 11px;
      border-radius: 999px;
      font-weight: 700;
      font-size: 0.78rem;
      background: rgba(158, 240, 208, 0.18);
      color: var(--pastel-mint);
      border: 1px solid rgba(158, 240, 208, 0.35);
    }
    body.light .status-pill { color: #156d52; background: rgba(158, 240, 208, 0.38); }
    .status-pill.warn { background: var(--med-bg); color: var(--med); border-color: transparent; }
    .status-pill.alert { background: var(--high-bg); color: var(--high); border-color: transparent; }

    .dot {
      width: 8px; height: 8px; border-radius: 50%;
      background: currentColor;
      animation: pulse 1.8s infinite ease-in-out;
    }
    @keyframes pulse { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.45; transform: scale(0.8); } }

    .controls { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }

    input, select, button {
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--card-elev);
      color: var(--text);
      padding: 10px 14px;
      font-size: 0.9rem;
      outline: none;
      transition: transform 0.12s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }
    input:focus, select:focus { border-color: var(--pastel-violet); box-shadow: 0 0 0 3px rgba(184, 166, 255, 0.2); }
    button { cursor: pointer; font-weight: 600; }
    button:hover { transform: translateY(-1px); border-color: var(--pastel-sky); }

    button.primary {
      border: none;
      color: var(--btn-text);
      font-weight: 800;
      background: linear-gradient(135deg, var(--pastel-violet), var(--pastel-sky));
      box-shadow: 0 8px 22px rgba(155, 231, 255, 0.25);
    }

    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }

    .kpi-card {
      position: relative;
      overflow: hidden;
      padding: 18px 20px;
      border-radius: 20px;
      background: var(--card);
      border: 1px solid var(--border);
      backdrop-filter: blur(12px);
      box-shadow: var(--shadow);
    }
    .kpi-card::after {
      content: "";
      position: absolute;
      inset: 0 0 auto 0;
      height: 3px;
      background: var(--bar, linear-gradient(90deg, var(--pastel-violet), var(--pastel-sky)));
    }
    .kpi-label { color: var(--muted); font-size: 0.84rem; font-weight: 600; }
    .kpi-val { font-size: 2.15rem; font-weight: 900; margin-top: 6px; letter-spacing: -0.03em; }

    .ratio-card {
      padding: 16px 20px;
      border-radius: 18px;
      background: var(--card);
      border: 1px solid var(--border);
      margin-bottom: 18px;
      box-shadow: var(--shadow);
    }
    .ratio-head { display: flex; justify-content: space-between; font-size: 0.86rem; color: var(--muted); margin-bottom: 10px; }
    .ratio-bar {
      display: flex;
      height: 10px;
      border-radius: 999px;
      overflow: hidden;
      background: rgba(184, 166, 255, 0.14);
    }
    .seg-high { background: var(--high); transition: width 0.35s ease; }
    .seg-med { background: var(--med); transition: width 0.35s ease; }
    .seg-low { background: var(--low); transition: width 0.35s ease; }

    .table-card {
      border-radius: 22px;
      background: var(--card);
      border: 1px solid var(--border);
      backdrop-filter: blur(14px);
      box-shadow: var(--shadow);
      overflow: hidden;
    }

    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
    th {
      text-align: left;
      padding: 14px 16px;
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--muted);
      background: rgba(184, 166, 255, 0.07);
      border-bottom: 1px solid var(--border);
    }
    td { padding: 13px 16px; border-bottom: 1px solid var(--border); vertical-align: middle; }
    tr:last-child td { border-bottom: none; }
    tr:hover td { background: rgba(184, 166, 255, 0.06); }

    .badge {
      display: inline-block;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.76rem;
      font-weight: 800;
      letter-spacing: 0.03em;
    }
    .b-HIGH { background: var(--high-bg); color: var(--high); }
    .b-MEDIUM { background: var(--med-bg); color: var(--med); }
    .b-LOW { background: var(--low-bg); color: var(--low); }

    .hash-btn {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.8rem;
      padding: 5px 9px;
      border-radius: 8px;
    }

    .toast {
      position: fixed;
      right: 20px;
      bottom: 20px;
      padding: 11px 16px;
      border-radius: 14px;
      background: linear-gradient(135deg, var(--pastel-violet), var(--pastel-sky));
      color: #101224;
      font-weight: 800;
      font-size: 0.88rem;
      opacity: 0;
      transform: translateY(10px);
      transition: opacity 0.2s ease, transform 0.2s ease;
      pointer-events: none;
    }
    .toast.show { opacity: 1; transform: translateY(0); }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div class="brand">
        <div class="logo">V</div>
        <div>
          <h1>Vortex Guard <span style="color: var(--pastel-violet);">Pastel</span></h1>
          <div class="sub">
            <span class="status-pill" id="healthPill"><span class="dot"></span><span id="healthText">Initialisation</span></span>
            <span id="meta">Chargement...</span>
          </div>
        </div>
      </div>

      <div class="controls">
        <input id="searchInput" type="search" placeholder="Filtrer fichier, ZIP, motif..." oninput="render()" />
        <select id="sevFilter" onchange="render()">
          <option value="ALL">Toutes sévérités</option>
          <option value="HIGH">HIGH</option>
          <option value="MEDIUM">MEDIUM</option>
          <option value="LOW">LOW</option>
        </select>
        <button class="primary" onclick="triggerScan()">Scanner maintenant</button>
        <button onclick="toggleTheme()" id="themeBtn" aria-label="Changer de thème">🌙</button>
      </div>
    </header>

    <section class="kpis">
      <div class="kpi-card" style="--bar: linear-gradient(90deg, var(--pastel-violet), var(--pastel-sky));">
        <div class="kpi-label">Fichiers scannés</div>
        <div class="kpi-val" id="kFiles">0</div>
      </div>
      <div class="kpi-card" style="--bar: var(--high);">
        <div class="kpi-label">Alertes HIGH</div>
        <div class="kpi-val" style="color: var(--high);" id="kHigh">0</div>
      </div>
      <div class="kpi-card" style="--bar: var(--med);">
        <div class="kpi-label">Alertes MEDIUM</div>
        <div class="kpi-val" style="color: var(--med);" id="kMed">0</div>
      </div>
      <div class="kpi-card" style="--bar: var(--low);">
        <div class="kpi-label">Alertes LOW</div>
        <div class="kpi-val" style="color: var(--low);" id="kLow">0</div>
      </div>
    </section>

    <section class="ratio-card">
      <div class="ratio-head">
        <span>Répartition des alertes</span>
        <span id="ratioLabel">0 alerte</span>
      </div>
      <div class="ratio-bar">
        <div class="seg-high" id="segHigh" style="width:0%"></div>
        <div class="seg-med" id="segMed" style="width:0%"></div>
        <div class="seg-low" id="segLow" style="width:0%"></div>
      </div>
    </section>

    <section class="table-card">
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Sévérité</th>
              <th>Fichier / Entrée ZIP</th>
              <th>Détail</th>
              <th>SHA-256</th>
            </tr>
          </thead>
          <tbody id="rows"></tbody>
        </table>
      </div>
    </section>
  </div>

  <div class="toast" id="toast">SHA-256 copié</div>

  <script>
    let latestData = null;
    const themeKey = "vortex_panel_theme";

    function applyThemeIcon() {
      const isLight = document.body.classList.contains("light");
      document.getElementById("themeBtn").textContent = isLight ? "☀️" : "🌙";
    }

    if (localStorage.getItem(themeKey) === "light") {
      document.body.classList.add("light");
    }
    applyThemeIcon();

    function toggleTheme() {
      document.body.classList.toggle("light");
      localStorage.setItem(themeKey, document.body.classList.contains("light") ? "light" : "dark");
      applyThemeIcon();
    }

    function showToast(msg) {
      const t = document.getElementById("toast");
      t.textContent = msg;
      t.classList.add("show");
      setTimeout(() => t.classList.remove("show"), 1600);
    }

    async function copyHash(hash) {
      if (!hash) return;
      await navigator.clipboard.writeText(hash);
      showToast("SHA-256 copié");
    }

    async function fetchStatus() {
      const res = await fetch("/api/status");
      latestData = await res.json();
      render();
    }

    async function triggerScan() {
      document.getElementById("healthText").textContent = "Scan en cours";
      await fetch("/api/scan", { method: "POST" });
      await fetchStatus();
    }

    function render() {
      if (!latestData) return;
      const d = latestData;
      const c = d.counts || { HIGH: 0, MEDIUM: 0, LOW: 0 };
      const high = c.HIGH || 0, med = c.MEDIUM || 0, low = c.LOW || 0;
      const total = high + med + low;

      const pill = document.getElementById("healthPill");
      const healthText = document.getElementById("healthText");
      pill.className = "status-pill";
      if (d.scanning) {
        healthText.textContent = "Scan actif";
      } else if (high > 0) {
        pill.classList.add("alert");
        healthText.textContent = "Alerte critique";
      } else if (med > 0 || low > 0) {
        pill.classList.add("warn");
        healthText.textContent = "Surveillance";
      } else {
        healthText.textContent = "Protégé";
      }

      document.getElementById("meta").textContent =
        `Cible : ${d.target} · Dernier scan : ${d.last_run || "en attente"} · Auto-refresh : ${d.interval_sec}s`;

      document.getElementById("kFiles").textContent = d.scanned_files ?? 0;
      document.getElementById("kHigh").textContent = high;
      document.getElementById("kMed").textContent = med;
      document.getElementById("kLow").textContent = low;

      document.getElementById("ratioLabel").textContent =
        total ? `${high} HIGH · ${med} MEDIUM · ${low} LOW` : "Aucune alerte détectée";
      document.getElementById("segHigh").style.width = total ? `${(high / total) * 100}%` : "0%";
      document.getElementById("segMed").style.width = total ? `${(med / total) * 100}%` : "0%";
      document.getElementById("segLow").style.width = total ? `${(low / total) * 100}%` : "0%";

      const sev = document.getElementById("sevFilter").value;
      const q = document.getElementById("searchInput").value.trim().toLowerCase();
      const items = (d.findings || []).filter(f => {
        if (sev !== "ALL" && f.severity !== sev) return false;
        if (!q) return true;
        return `${f.file} ${f.reason} ${f.sha256 || ""}`.toLowerCase().includes(q);
      });

      const tbody = document.getElementById("rows");
      if (!items.length) {
        tbody.innerHTML = `<tr><td colspan="4" style="color: var(--muted); text-align:center; padding: 24px;">Aucune alerte correspondante.</td></tr>`;
        return;
      }

      tbody.innerHTML = items.map(f => `
        <tr>
          <td><span class="badge b-${f.severity}">${f.severity}</span></td>
          <td>${escapeHtml(f.file)}</td>
          <td>${escapeHtml(f.reason)}</td>
          <td>
            <button class="hash-btn" onclick="copyHash('${escapeHtml(f.sha256 || "")}')" title="Copier le SHA-256">
              ${(f.sha256 || "").slice(0, 12)}…
            </button>
          </td>
        </tr>
      `).join("");
    }

    function escapeHtml(s) {
      return String(s).replace(/[&<>"']/g, m => ({ "&":"&","<":"<",">":">",'"':""","'":"'" }[m]));
    }

    fetchStatus();
    setInterval(fetchStatus, 5000);
  </script>
</body>
</html>
'''
'''