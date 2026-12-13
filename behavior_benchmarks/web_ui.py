"""Lightweight zero-dependency web frontend & live traffic/analytics dashboard for hosted MCP.

Serves:
  - GET /          : Public status page, 1-click MCP URL copy-paste, and aggregate traffic/tool stats
  - GET /dashboard : Bearer/token-protected full analytics UI (hourly traffic, top gaps, saved vs.
                     declined research funnel, decline reasons, and queued hosted submissions)
"""
import html as _html


def _esc(s):
    return _html.escape(str(s or ''), quote=True)


def render_public_home(stats, hosted=False, tool_count=20):
    total = stats.get('total_calls', 0)
    avg_ms = stats.get('avg_duration_ms', 0.0)
    errs = stats.get('error_count', 0)
    by_tool = stats.get('by_tool') or {}
    cov = stats.get('coverage_counts') or {}
    rf = stats.get('research_funnel') or {}
    max_t = max(by_tool.values()) if by_tool else 1

    bars = []
    for t, c in list(by_tool.items())[:8]:
        w = max(4, round(100 * c / max_t))
        bars.append(
            f'<div class="bar-row"><span class="bname">{_esc(t)}</span>'
            f'<div class="btrack"><div class="bfill" style="width:{w}%"></div></div>'
            f'<span class="bval">{c}</span></div>'
        )
    bars_html = ''.join(bars) or '<div class="empty">No MCP calls recorded yet — connect an agent below to see live traffic.</div>'

    return f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>behavior-benchmarks MCP — Live Server & Traffic</title>
<style>
:root{{--bg:#F4F1FA;--card:#FFFFFF;--ink:#1F1933;--soft:#5C5478;--line:#DCD5EE;--accent:#178466;--accent-lt:#E6F6F0}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}}
main{{max-width:920px;margin:0 auto;padding:34px 18px 64px}}
.pill{{display:inline-flex;align-items:center;gap:8px;background:var(--accent-lt);color:#0E5B45;font-size:12.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;padding:6px 12px;border-radius:999px}}
.dot{{width:8px;height:8px;border-radius:50%;background:#18A87E}}
h1{{margin:12px 0 8px;font:800 clamp(28px,5vw,42px)/1.08 -apple-system,sans-serif;letter-spacing:-.03em}}
.lede{{color:var(--soft);margin:0 0 24px;max-width:66ch}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:20px}}
.kpi{{background:var(--card);border:1.5px solid var(--line);border-radius:16px;padding:16px 18px}}
.kpi .v{{font:800 28px/1.1 -apple-system,sans-serif;color:var(--ink)}}
.kpi .l{{font-size:13px;color:var(--soft);margin-top:4px;font-weight:600}}
.card{{background:var(--card);border:1.5px solid var(--line);border-radius:18px;padding:20px 22px;margin-bottom:18px}}
.card h2{{margin:0 0 12px;font:800 19px/1.2 -apple-system,sans-serif}}
pre{{margin:0;background:#1E1932;color:#E7E2F7;padding:14px 16px;border-radius:12px;overflow-x:auto;font:500 13.5px/1.45 ui-monospace,SFMono-Regular,Menlo,monospace}}
.btn{{display:inline-block;margin-top:10px;background:var(--accent);color:#fff;border:0;border-radius:10px;padding:9px 14px;font:700 14px -apple-system,sans-serif;cursor:pointer;text-decoration:none}}
.btn.sec{{background:#EFEBF8;color:var(--ink)}}
.bar-row{{display:grid;grid-template-columns:190px 1fr 48px;align-items:center;gap:10px;margin-bottom:8px;font-size:14px}}
.bname{{font:600 13px ui-monospace,SFMono-Regular,Menlo,monospace;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.btrack{{height:10px;background:#EFEBF8;border-radius:999px;overflow:hidden}}
.bfill{{height:100%;background:var(--accent);border-radius:999px}}
.bval{{text-align:right;font-weight:700;color:var(--soft)}}
.empty{{color:var(--soft);font-size:14.5px}}
.nav{{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}}
@media(max-width:560px){{.bar-row{{grid-template-columns:135px 1fr 38px}}}}
</style></head><body><main>
  <div class="pill"><span class="dot"></span> Online &middot; v3.0 &middot; {tool_count} MCP Tools &middot; {"Hosted Mode" if hosted else "Local Mode"}</div>
  <h1>behavior-benchmarks MCP</h1>
  <p class="lede">Open behavioral product engineering server: 53 harmonized studies, verified RCT mechanism comparisons, live OpenAlex/PubMed search, cohort &amp; group-learning simulator, and AnnoMI-calibrated AI coach evals.</p>

  <div class="kpis">
    <div class="kpi"><div class="v">{total:,}</div><div class="l">Total MCP Calls</div></div>
    <div class="kpi"><div class="v">{avg_ms:.1f} ms</div><div class="l">Avg Latency</div></div>
    <div class="kpi"><div class="v">{cov.get('gap', 0) + cov.get('partial', 0)}</div><div class="l">Coverage Gaps Found</div></div>
    <div class="kpi"><div class="v">{rf.get('recorded', 0)} / {rf.get('declined', 0)}</div><div class="l">Saved / Declined Findings</div></div>
  </div>

  <div class="card">
    <h2>Connect any MCP client (zero clone)</h2>
    <pre id="cfg">{{
  "mcpServers": {{
    "behavior-benchmarks": {{
      "url": "https://REPLACE_HOST/mcp"
    }}
  }}
}}</pre>
    <button class="btn" id="copyBtn" type="button">Copy MCP Config</button>
    <a class="btn sec" href="/dashboard">Open Full Analytics Dashboard &rarr;</a>
  </div>

  <div class="card">
    <h2>Live Tool Traffic (Errors: {errs})</h2>
    {bars_html}
  </div>

  <div class="nav">
    <a class="btn sec" href="/health">GET /health</a>
    <a class="btn sec" href="https://github.com/blankr3/behavior-benchmarks">GitHub Repo</a>
    <a class="btn sec" href="https://blankr3.github.io/behavior-benchmarks/visuals/findings/">Audited Findings Board</a>
  </div>
</main>
<script>
const el = document.getElementById('cfg');
el.textContent = el.textContent.replace('https://REPLACE_HOST', window.location.origin);
document.getElementById('copyBtn').onclick = () => {{
  navigator.clipboard.writeText(el.textContent);
  document.getElementById('copyBtn').textContent = 'Copied!';
  setTimeout(() => document.getElementById('copyBtn').textContent = 'Copy MCP Config', 1500);
}};
</script>
</body></html>'''


def render_dashboard_page():
    """Token-authenticated full analytics & traffic dashboard (reads GET /stats via Bearer token)."""
    return '''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>behavior-benchmarks — Analytics & Traffic Dashboard</title>
<style>
:root{--bg:#0F111A;--card:#181B29;--ink:#F2EFFB;--soft:#9B94B5;--line:#2A2E44;--accent:#36C59B;--warn:#F0A84B;--bad:#EC6B6B}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:400 15.5px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
main{max-width:1040px;margin:0 auto;padding:28px 18px 60px}
header{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:20px}
h1{margin:0;font:800 28px/1.1 -apple-system,sans-serif;letter-spacing:-.02em}
.sub{color:var(--soft);font-size:13.5px}
.auth{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:20px;max-width:460px;margin:40px auto}
.auth input{width:100%;padding:11px 13px;border-radius:10px;border:1px solid var(--line);background:#0F111A;color:var(--ink);font-size:15px;margin:10px 0 12px}
.btn{background:var(--accent);color:#09251D;border:0;border-radius:10px;padding:9px 15px;font:800 14px -apple-system,sans-serif;cursor:pointer;text-decoration:none}
.btn.ghost{background:#23273B;color:var(--ink)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:18px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:15px 17px}
.kpi .v{font:800 26px/1.1 -apple-system,sans-serif}
.kpi .l{font-size:12.5px;color:var(--soft);margin-top:4px;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin-bottom:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px}
.card h2{margin:0 0 12px;font:700 16.5px/1.2 -apple-system,sans-serif;color:#DCD6F2}
.bar-row{display:grid;grid-template-columns:175px 1fr 44px;align-items:center;gap:10px;margin-bottom:8px;font-size:13.5px}
.bname{font:600 12.5px ui-monospace,SFMono-Regular,Menlo,monospace;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.btrack{height:9px;background:#262A40;border-radius:999px;overflow:hidden}
.bfill{height:100%;background:var(--accent);border-radius:999px}
.bval{text-align:right;color:var(--soft);font-weight:700}
.spark{display:flex;align-items:flex-end;gap:4px;height:86px;padding-top:10px}
.sp-col{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;min-width:16px}
.sp-bar{width:100%;background:var(--accent);border-radius:4px 4px 0 0;min-height:3px}
.sp-lbl{font-size:10px;color:var(--soft);writing-mode:horizontal-tb;white-space:nowrap}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line)}
th{color:var(--soft);font-size:12px;text-transform:uppercase;letter-spacing:.05em}
.badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11.5px;font-weight:700}
.b-strong{background:#123B2F;color:#5AE2B7}
.b-partial{background:#3A2F15;color:#F6C468}
.b-gap{background:#3D1C22;color:#F28787}
.hide{display:none}
.err{color:var(--bad);font-size:13.5px;margin-top:8px}
</style></head><body><main>
  <header>
    <div>
      <h1>MCP Traffic &amp; Analytics</h1>
      <div class="sub" id="updated">Waiting for authentication...</div>
    </div>
    <div style="display:flex;gap:8px;align-items:center">
      <a class="btn ghost" href="/">&larr; Public Home</a>
      <button class="btn ghost hide" id="refreshBtn" type="button">Refresh</button>
      <button class="btn ghost hide" id="logoutBtn" type="button">Sign out</button>
    </div>
  </header>

  <section class="auth" id="authBox">
    <h2 style="margin:0 0 6px">Enter Stats Token</h2>
    <div class="sub">Matches <code>BB_MCP_STATS_TOKEN</code> in your Render / server environment. Stored only in this browser tab.</div>
    <input id="tokInput" type="password" placeholder="Paste BB_MCP_STATS_TOKEN..." autocomplete="off">
    <button class="btn" id="loginBtn" type="button">Load Analytics</button>
    <div class="err" id="authErr"></div>
  </section>

  <section id="dash" class="hide">
    <div class="kpis" id="kpis"></div>
    <div class="grid">
      <div class="card"><h2>Daily Call Traffic (Last 14 Days)</h2><div class="spark" id="spark"></div></div>
      <div class="card"><h2>Top Tools Called</h2><div id="tools"></div></div>
    </div>
    <div class="grid">
      <div class="card"><h2>Top Coverage Gaps (What Users Asked)</h2><div id="gaps"></div></div>
      <div class="card"><h2>Research Flywheel &amp; Refusals</h2><div id="funnel"></div></div>
    </div>
    <div class="card"><h2>Recent MCP Requests</h2><div style="overflow-x:auto"><table id="recent"></table></div></div>
  </section>
</main>
<script>
const qs = new URLSearchParams(location.search);
let token = qs.get('token') || sessionStorage.getItem('bb_stats_token') || '';
if (qs.get('token')) {
  sessionStorage.setItem('bb_stats_token', token);
  history.replaceState({}, '', '/dashboard');
}

function esc(s){return String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}

async function loadStats() {
  if (!token) return;
  document.getElementById('authErr').textContent = '';
  try {
    const r = await fetch('/stats', { headers: { 'Authorization': 'Bearer ' + token } });
    if (!r.ok) {
      sessionStorage.removeItem('bb_stats_token');
      token = '';
      document.getElementById('authBox').classList.remove('hide');
      document.getElementById('dash').classList.add('hide');
      document.getElementById('authErr').textContent = 'Invalid or unset BB_MCP_STATS_TOKEN (HTTP ' + r.status + ')';
      return;
    }
    const d = await r.json();
    document.getElementById('authBox').classList.add('hide');
    document.getElementById('dash').classList.remove('hide');
    document.getElementById('refreshBtn').classList.remove('hide');
    document.getElementById('logoutBtn').classList.remove('hide');
    document.getElementById('updated').textContent = 'Updated ' + new Date().toLocaleTimeString() + ' · ' + d.total_calls + ' total calls';

    const rf = d.research_funnel || {};
    const cov = d.coverage_counts || {};
    document.getElementById('kpis').innerHTML = [
      [d.total_calls, 'Total Calls'],
      [d.error_count, 'Errors'],
      [d.avg_duration_ms + ' ms', 'Avg Latency'],
      [(cov.strong||0) + ' / ' + ((cov.partial||0)+(cov.gap||0)), 'Strong / Gap Hits'],
      [rf.literature_searches || 0, 'Live PubMed/OA Searches'],
      [(rf.recorded||0) + ' saved · ' + (rf.declined||0) + ' declined', 'Evidence Flywheel'],
    ].map(([v,l]) => `<div class="kpi"><div class="v">${esc(v)}</div><div class="l">${esc(l)}</div></div>`).join('');

    const days = d.calls_by_day || [];
    const maxD = Math.max(1, ...days.map(x => x.calls));
    document.getElementById('spark').innerHTML = days.length ? days.map(x =>
      `<div class="sp-col" title="${esc(x.day)}: ${x.calls} calls"><div class="sp-bar" style="height:${Math.max(4, Math.round(64*x.calls/maxD))}px"></div><div class="sp-lbl">${esc(x.day.slice(5))}</div></div>`
    ).join('') : '<div class="sub">No daily traffic yet.</div>';

    const tools = Object.entries(d.by_tool || {});
    const maxT = Math.max(1, ...tools.map(([,c]) => c));
    document.getElementById('tools').innerHTML = tools.length ? tools.slice(0, 10).map(([t,c]) =>
      `<div class="bar-row"><span class="bname">${esc(t)}</span><div class="btrack"><div class="bfill" style="width:${Math.max(4,Math.round(100*c/maxT))}%"></div></div><span class="bval">${c}</span></div>`
    ).join('') : '<div class="sub">No calls yet.</div>';

    const gaps = d.top_gaps || [];
    document.getElementById('gaps').innerHTML = gaps.length ? gaps.map(g =>
      `<div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid var(--line)"><span>${esc(g.query)}</span><b>${g.count}x</b></div>`
    ).join('') : '<div class="sub">No coverage gaps recorded yet.</div>';

    const decs = rf.decline_reasons || [];
    document.getElementById('funnel').innerHTML =
      `<div class="sub" style="margin-bottom:10px">Live searches: <b>${rf.literature_searches||0}</b> &middot; Saved: <b>${rf.recorded||0}</b> &middot; Declined: <b>${rf.declined||0}</b> &middot; Queued hosted submissions: <b>${d.hosted_submissions_count||0}</b></div>` +
      (decs.length ? decs.map(x => `<div style="padding:5px 0;border-bottom:1px solid var(--line)"><b>${esc(x.query)}</b>: <span class="sub">${esc(x.reason||'(no reason)')}</span></div>`).join('') : '<div class="sub">No refusals logged yet.</div>');

    const rec = d.recent_calls || [];
    document.getElementById('recent').innerHTML = '<tr><th>Time</th><th>Tool</th><th>Query / Target</th><th>Coverage</th><th>Latency</th></tr>' +
      (rec.length ? rec.slice().reverse().map(r => {
        const target = r.query || r.dataset || r.topology || r.scenario_id || (r.mechanisms ? r.mechanisms.join(', ') : '—');
        const c = r.coverage ? `<span class="badge b-${esc(r.coverage)}">${esc(r.coverage)}</span>` : (r.decision ? `<span class="badge b-partial">${esc(r.decision)}</span>` : '—');
        return `<tr><td class="sub">${esc((r.ts||'').slice(11,19))}</td><td><code>${esc(r.tool)}</code></td><td>${esc(String(target).slice(0,65))}</td><td>${c}</td><td>${esc(r.duration_ms)} ms</td></tr>`;
      }).join('') : '<tr><td colspan="5" class="sub">No requests yet.</td></tr>');
  } catch (e) {
    document.getElementById('authErr').textContent = 'Failed to load /stats: ' + e;
  }
}

document.getElementById('loginBtn').onclick = () => {
  token = document.getElementById('tokInput').value.trim();
  if (token) { sessionStorage.setItem('bb_stats_token', token); loadStats(); }
};
document.getElementById('tokInput').addEventListener('keydown', e => { if (e.key === 'Enter') document.getElementById('loginBtn').click(); });
document.getElementById('refreshBtn').onclick = loadStats;
document.getElementById('logoutBtn').onclick = () => { sessionStorage.removeItem('bb_stats_token'); token = ''; location.reload(); };
if (token) loadStats();
</script>
</body></html>'''
