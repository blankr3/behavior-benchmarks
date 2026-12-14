"""Lightweight zero-dependency web frontend, A/B proof playground, and live traffic/analytics dashboard.

Serves:
  - GET /          : Public status page, 1-click MCP URL copy-paste, link to /demo, and live tool stats
  - GET /demo      : Mobile-first unedited Regular-LLM vs. MCP A/B proof + live interactive /mcp playground
  - GET /dashboard : Bearer/token-protected full analytics UI (daily traffic, top gaps, saved vs.
                     declined research funnel, decline reasons, and queued hosted submissions)
"""
import html as _html
import json
import os

_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROOF_PATH = os.path.join(_R, 'evidence', 'ab_demo_proof.json')


def _esc(s):
    return _html.escape(str(s or ''), quote=True)


def _load_ab_proof():
    if os.path.exists(_PROOF_PATH):
        with open(_PROOF_PATH, encoding='utf-8') as f:
            return json.load(f)
    return {'cases': [], 'methodology': {}}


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
    bars_html = ''.join(bars) or '<div class="empty">No MCP calls recorded yet — try the live playground or connect an agent below.</div>'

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
.lede{{color:var(--soft);margin:0 0 18px;max-width:66ch}}
.hero-cta{{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 24px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:20px}}
.kpi{{background:var(--card);border:1.5px solid var(--line);border-radius:16px;padding:16px 18px}}
.kpi .v{{font:800 28px/1.1 -apple-system,sans-serif;color:var(--ink)}}
.kpi .l{{font-size:13px;color:var(--soft);margin-top:4px;font-weight:600}}
.card{{background:var(--card);border:1.5px solid var(--line);border-radius:18px;padding:20px 22px;margin-bottom:18px}}
.card h2{{margin:0 0 12px;font:800 19px/1.2 -apple-system,sans-serif}}
pre{{margin:0;background:#1E1932;color:#E7E2F7;padding:14px 16px;border-radius:12px;overflow-x:auto;font:500 13.5px/1.45 ui-monospace,SFMono-Regular,Menlo,monospace}}
.btn{{display:inline-block;background:var(--accent);color:#fff;border:0;border-radius:10px;padding:10px 16px;font:700 14.5px -apple-system,sans-serif;cursor:pointer;text-decoration:none}}
.btn.sec{{background:#EFEBF8;color:var(--ink)}}
.btn-row{{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}}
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

  <div class="hero-cta">
    <a class="btn" href="/demo">See Proof: Regular LLM vs. MCP + Live Playground &rarr;</a>
    <a class="btn sec" href="/dashboard">Analytics Dashboard</a>
  </div>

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
    <div class="btn-row">
      <button class="btn" id="copyBtn" type="button">Copy MCP Config</button>
      <a class="btn sec" href="/demo#playground">Try Live Tools in Browser</a>
    </div>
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


def render_demo_page(live_mcp=True, precomputed_sims=None):
    """Render mobile-first A/B Proof (Vanilla LLM vs. MCP) + Live Interactive MCP Playground."""
    proof = _load_ab_proof()
    proof_json = json.dumps(proof, ensure_ascii=False).replace('</', '<\\/')
    sims_json = json.dumps(precomputed_sims or {}, ensure_ascii=False).replace('</', '<\\/')
    mode_badge = 'Live Interactive /mcp Server' if live_mcp else 'Static Preview (Connect Live /mcp for Custom Runs)'
    home_href = '/' if live_mcp else '../'
    home_label = '&larr; Live Server' if live_mcp else '&larr; Visuals Hub'

    return f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Why MCP? Regular LLM vs. behavior-benchmarks MCP</title>
<style>
:root{{
  --bg:#F5F2FB;--card:#FFFFFF;--ink:#1D1731;--soft:#5A5276;--line:#DFD8F0;
  --accent:#148063;--accent-bg:#E6F6F0;--accent-ink:#0C523E;
  --bad:#C0392B;--bad-bg:#FDECEC;--bad-ink:#8A2218;
  --warn:#B96A12;--warn-bg:#FEF4E6;--code:#1C172E;
}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:400 15.5px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}}
main{{max-width:980px;margin:0 auto;padding:24px 16px 72px}}
.topbar{{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:18px}}
.pill{{display:inline-flex;align-items:center;gap:7px;background:var(--accent-bg);color:var(--accent-ink);font-size:12px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;padding:6px 12px;border-radius:999px}}
.dot{{width:8px;height:8px;border-radius:50%;background:#18A87E}}
.navlink{{color:var(--soft);font-weight:700;font-size:14px;text-decoration:none;padding:6px 10px;border-radius:8px;background:#EAE5F6}}
h1{{margin:8px 0 8px;font:800 clamp(26px,5.2vw,40px)/1.08 -apple-system,sans-serif;letter-spacing:-.03em}}
.lede{{color:var(--soft);margin:0 0 22px;max-width:68ch;font-size:16px}}
.pillars{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin-bottom:26px}}
.pillar{{background:var(--card);border:1.5px solid var(--line);border-radius:16px;padding:16px 18px}}
.pillar .tag{{font-size:11.5px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:var(--accent);margin-bottom:4px}}
.pillar h3{{margin:0 0 6px;font:800 16px/1.25 -apple-system,sans-serif}}
.pillar p{{margin:0;color:var(--soft);font-size:13.8px}}

.sec-hdr{{display:flex;justify-content:space-between;align-items:flex-end;gap:12px;flex-wrap:wrap;margin:28px 0 12px}}
.sec-hdr h2{{margin:0;font:800 clamp(20px,3.6vw,26px)/1.15 -apple-system,sans-serif;letter-spacing:-.02em}}
.sec-sub{{color:var(--soft);font-size:13.8px;margin-top:3px}}

.tabs{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}}
.tab{{background:#EAE5F6;color:var(--ink);border:1.5px solid transparent;border-radius:999px;padding:9px 15px;font:700 14px -apple-system,sans-serif;cursor:pointer}}
.tab.active{{background:var(--ink);color:#fff}}

.card{{background:var(--card);border:1.5px solid var(--line);border-radius:18px;padding:18px 20px;margin-bottom:16px}}
.prompt-box{{background:#F7F4FC;border:1.5px solid var(--line);border-radius:14px;padding:14px 16px;margin-bottom:14px}}
.prompt-top{{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:6px;flex-wrap:wrap}}
.prompt-lbl{{font-size:11.5px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:var(--soft)}}
.prompt-txt{{margin:0;font-size:14.5px;color:var(--ink);font-weight:500}}
.verdict-strip{{background:var(--accent-bg);border:1.5px solid #B5E4D3;color:var(--accent-ink);border-radius:14px;padding:12px 15px;margin-bottom:14px;font-weight:700;font-size:14.5px}}

.diff-grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:14px}}
.col{{border-radius:16px;padding:16px 17px;border:1.5px solid var(--line)}}
.col.van{{background:#FFFDFD;border-color:#F0CBC7}}
.col.mcp{{background:#FAFFFD;border-color:#B2E3D2}}
.col-hdr{{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;flex-wrap:wrap}}
.col-title{{font:800 15.5px/1.2 -apple-system,sans-serif}}
.badge{{display:inline-block;padding:3px 9px;border-radius:999px;font-size:11.5px;font-weight:800;letter-spacing:.02em}}
.badge.bad{{background:var(--bad-bg);color:var(--bad-ink)}}
.badge.good{{background:var(--accent-bg);color:var(--accent-ink)}}
.badge.warn{{background:var(--warn-bg);color:var(--warn)}}
.hl-list{{margin:0 0 12px;padding-left:18px;font-size:13.8px}}
.hl-list li{{margin-bottom:5px}}
.raw-txt{{background:#F7F5FA;border-radius:12px;padding:12px 13px;font-size:13.5px;line-height:1.5;white-space:pre-wrap;color:#2E2845;border:1px solid #EAE5F3;max-height:320px;overflow-y:auto}}
details{{margin-top:10px;border:1.5px solid var(--line);border-radius:12px;padding:10px 14px;background:#FAF8FE}}
summary{{cursor:pointer;font-weight:700;font-size:13.8px;color:var(--ink)}}
pre{{margin:10px 0 0;background:var(--code);color:#E6E1F7;padding:12px 14px;border-radius:10px;overflow-x:auto;font:500 12.5px/1.45 ui-monospace,SFMono-Regular,Menlo,monospace}}

.btn{{display:inline-flex;align-items:center;gap:6px;background:var(--accent);color:#fff;border:0;border-radius:10px;padding:9px 14px;font:700 13.8px -apple-system,sans-serif;cursor:pointer;text-decoration:none}}
.btn.sm{{padding:6px 11px;font-size:12.5px}}
.btn.sec{{background:#EAE5F6;color:var(--ink)}}

.pg-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
label{{display:block;font-size:12.5px;font-weight:800;text-transform:uppercase;letter-spacing:.04em;color:var(--soft);margin:10px 0 5px}}
select,textarea,input[type=text]{{width:100%;padding:10px 12px;border-radius:10px;border:1.5px solid var(--line);background:#fff;color:var(--ink);font:500 14.5px/1.4 -apple-system,sans-serif}}
textarea{{min-height:112px;resize:vertical}}
.checks{{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 12px}}
.chk{{display:inline-flex;align-items:center;gap:6px;background:#F3EFFB;border:1.5px solid var(--line);border-radius:999px;padding:5px 11px;font-size:13px;font-weight:600;cursor:pointer}}
.chk input{{margin:0}}
.res-box{{margin-top:14px;padding:14px 15px;border-radius:14px;background:#F8F6FC;border:1.5px solid var(--line)}}
.t-row{{display:grid;grid-template-columns:92px 1fr 118px;align-items:center;gap:8px;margin-bottom:8px;font-size:13.5px}}
.t-track{{height:11px;background:#E5E0F2;border-radius:999px;overflow:hidden}}
.t-fill{{height:100%;background:var(--accent);border-radius:999px;transition:width .25s ease}}
.t-fill.low{{background:var(--bad)}}
.t-fill.mid{{background:#D9822B}}
.score-hdr{{display:flex;align-items:center;gap:14px;margin-bottom:10px}}
.score-ring{{width:56px;height:56px;border-radius:14px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:900;line-height:1}}
.score-ring.A{{background:var(--accent-bg);color:var(--accent-ink)}}
.score-ring.B{{background:#E8F1FD;color:#1A508B}}
.score-ring.C{{background:var(--warn-bg);color:var(--warn)}}
.score-ring.D{{background:var(--bad-bg);color:var(--bad-ink)}}
.flag-item{{font-size:13px;padding:6px 10px;border-radius:8px;background:var(--bad-bg);color:var(--bad-ink);margin-top:6px;font-weight:600}}
.note{{font-size:12.8px;color:var(--soft);margin-top:8px}}
@media(max-width:760px){{
  .diff-grid,.pg-grid{{grid-template-columns:1fr}}
  .t-row{{grid-template-columns:76px 1fr 104px;font-size:12.8px}}
}}
</style></head><body><main>
  <div class="topbar">
    <div class="pill"><span class="dot"></span> {_esc(mode_badge)}</div>
    <div style="display:flex;gap:8px;flex-wrap:wrap">
      <a class="navlink" href="{home_href}">{home_label}</a>
      <a class="navlink" href="https://github.com/blankr3/behavior-benchmarks">GitHub</a>
    </div>
  </div>

  <h1>What does the MCP give that regular Claude doesn't?</h1>
  <p class="lede">Regular Claude already writes great advice—which is why a vague "facts" MCP feels useless. Below is an <b>unedited, zero-cherry-pick A/B run</b> on 3 real habit-app product questions showing the exact places a vanilla LLM hallucinates or fabricates—and live tools you can run yourself right now.</p>

  <div class="pillars">
    <div class="pillar">
      <div class="tag">1 &middot; Verified Citations</div>
      <h3>Catches silent paper hallucinations</h3>
      <p>Regular LLM misattributed Patel 2016 (a lottery trial) to gamification with invented <i>d</i> values. MCP returns verified DOIs + 12-week follow-up durability.</p>
    </div>
    <div class="pillar">
      <div class="tag">2 &middot; Real Computation</div>
      <h3>Replaces fabricated retention tables</h3>
      <p>Regular LLM invented 16 percentages from thin air and got Social Feed backward. MCP runs a seeded simulator with Bottom/Middle/Top sensitivity bands.</p>
    </div>
    <div class="pillar">
      <div class="tag">3 &middot; Automated CI Gate</div>
      <h3>Deterministic AnnoMI coach grading</h3>
      <p>Regular LLM writes empathetic replies (97/100!) but can't score them in CI. MCP grades drafts (12/100 D &rarr; 100/100 A) against 133 real MI sessions.</p>
    </div>
  </div>

  <div class="sec-hdr">
    <div>
      <h2>Part 1: Unedited A/B Proof (0 Tools vs. v3.0 MCP)</h2>
      <div class="sec-sub">Both models got the exact same prompt. Copy any prompt below and test it in your own Claude/Cursor session.</div>
    </div>
  </div>

  <div class="tabs" id="caseTabs"></div>
  <div class="card" id="caseStage"></div>

  <div class="sec-hdr" id="playground">
    <div>
      <h2>Part 2: Don't Trust Screenshots &mdash; Run the MCP Live</h2>
      <div class="sec-sub" id="pgModeSub"></div>
    </div>
  </div>

  <div class="pg-grid">
    <div class="card">
      <h3 style="margin:0 0 4px;font:800 18px -apple-system,sans-serif">Live Cohort Simulator (<code>simulate_cohort</code>)</h3>
      <div class="sec-sub">See what happens to your Bottom 33% baseline users over 60 days (N=300, seed=42).</div>
      <label for="simTopo">Social Topology</label>
      <select id="simTopo">
        <option value="solo">Solo baseline (no social)</option>
        <option value="global_leaderboard">Global leaderboard (unmatched)</option>
        <option value="passive_social_feed">Passive social feed</option>
        <option value="competitive_pod" selected>Matched 5-person competitive pod</option>
        <option value="buddy_pair">1:1 chosen buddy pair</option>
        <option value="cooperative_team">4-person cooperative team</option>
      </select>
      <label>Stackable Policies</label>
      <div class="checks" id="simPolicies">
        <label class="chk"><input type="checkbox" value="comeback_bonus" checked> comeback_bonus</label>
        <label class="chk"><input type="checkbox" value="forgiving_streak" checked> forgiving_streak</label>
        <label class="chk"><input type="checkbox" value="adaptive_nudges"> adaptive_nudges</label>
        <label class="chk"><input type="checkbox" value="reflective_coach"> reflective_coach</label>
        <label class="chk"><input type="checkbox" value="strategy_learning"> strategy_learning</label>
      </div>
      <label for="simSens">Sensitivity Band</label>
      <select id="simSens">
        <option value="conservative">Conservative (0.65x effects)</option>
        <option value="base" selected>Base (1.0x empirical anchors)</option>
        <option value="optimistic">Optimistic (1.35x effects)</option>
      </select>
      <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn" id="runSimBtn" type="button">Run Simulation via /mcp</button>
      </div>
      <div class="res-box" id="simOut">Click <b>Run Simulation</b> to execute live cohort dynamics.</div>
    </div>

    <div class="card">
      <h3 style="margin:0 0 4px;font:800 18px -apple-system,sans-serif">Live AI Coach Grader (<code>evaluate_coach_transcript</code>)</h3>
      <div class="sec-sub">User says: <i>"I missed 3 days in a row and broke my streak. Thinking about deleting the app."</i></div>
      <label for="coachTxt">Draft Coach Reply (edit or type your own)</label>
      <textarea id="coachTxt">Don't be so hard on yourself! Consistency is key, so try not to break your streak again. Here are 3 quick steps: 1. Set a 7am alarm every day. 2. Shrink your habit to 2 minutes so it's easier. 3. Just push through for 21 days until it becomes automatic—you've got this!</textarea>
      <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn" id="runCoachBtn" type="button">Grade Reply via /mcp</button>
        <button class="btn sec sm" id="loadBadBtn" type="button">Load Bad Draft (D)</button>
        <button class="btn sec sm" id="loadGoodBtn" type="button">Load Passing Rewrite (A)</button>
      </div>
      <div class="res-box" id="coachOut">Click <b>Grade Reply</b> to score against AnnoMI human coaching data.</div>
    </div>
  </div>
</main>
<script>
const LIVE_MCP = {str(bool(live_mcp)).lower()};
const PROOF = {proof_json};
const PRECOMPUTED = {sims_json};

function esc(s){{return String(s??'').replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]))}}

let activeIdx = 0;
function renderTabs(){{
  const el = document.getElementById('caseTabs');
  el.innerHTML = PROOF.cases.map((c,i) =>
    `<button class="tab ${{i===activeIdx?'active':''}}" type="button" data-i="${{i}}">${{esc(c.tab_label)}}</button>`
  ).join('');
  el.querySelectorAll('.tab').forEach(b => b.onclick = () => {{ activeIdx = +b.dataset.i; renderTabs(); renderCase(); }});
}}

function renderCase(){{
  const c = PROOF.cases[activeIdx];
  if (!c) return;
  const diffs = (c.diff_summary||[]).map(d =>
    `<div style="margin-bottom:8px;font-size:13.8px"><b>${{esc(d.label)}}:</b> <span style="color:var(--bad-ink)">No-MCP:</span> ${{esc(d.vanilla)}} &rarr; <span style="color:var(--accent-ink)"><b>+MCP:</b></span> ${{esc(d.mcp)}}</div>`
  ).join('');
  const toolsJson = JSON.stringify(c.tool_calls || [], null, 2);

  document.getElementById('caseStage').innerHTML = `
    <div class="prompt-box">
      <div class="prompt-top">
        <span class="prompt-lbl">Exact Prompt Sent to Both Models</span>
        <button class="btn sec sm" id="copyPromptBtn" type="button">Copy Prompt</button>
      </div>
      <p class="prompt-txt">${{esc(c.prompt)}}</p>
    </div>
    <div class="verdict-strip">Delta: ${{esc(c.verdict_badge)}}</div>
    <div style="margin-bottom:14px">${{diffs}}</div>
    <div class="diff-grid">
      <div class="col van">
        <div class="col-hdr">
          <span class="col-title">Regular LLM (No MCP)</span>
          <span class="badge bad">0 Tool Calls</span>
        </div>
        <ul class="hl-list">${{(c.vanilla_highlights||[]).map(h=>`<li>${{esc(h)}}</li>`).join('')}}</ul>
        <div class="raw-txt">${{esc(c.vanilla_response)}}</div>
      </div>
      <div class="col mcp">
        <div class="col-hdr">
          <span class="col-title">Same LLM + behavior-benchmarks MCP</span>
          <span class="badge good">${{(c.tool_calls||[]).length}} Live Tool Call${{(c.tool_calls||[]).length===1?'':'s'}}</span>
        </div>
        <ul class="hl-list">${{(c.mcp_highlights||[]).map(h=>`<li>${{esc(h)}}</li>`).join('')}}</ul>
        <div class="raw-txt">${{esc(c.mcp_response)}}</div>
      </div>
    </div>
    <details>
      <summary>Inspect Real JSON-RPC MCP Tool Calls &amp; Returned Values</summary>
      <pre>${{esc(toolsJson)}}</pre>
    </details>
  `;
  document.getElementById('copyPromptBtn').onclick = () => {{
    navigator.clipboard.writeText(c.prompt);
    document.getElementById('copyPromptBtn').textContent = 'Copied!';
    setTimeout(() => document.getElementById('copyPromptBtn').textContent = 'Copy Prompt', 1500);
  }};
}}

async function callMcp(tool, args){{
  const r = await fetch('/mcp', {{
    method: 'POST',
    headers: {{ 'Content-Type': 'application/json' }},
    body: JSON.stringify({{ jsonrpc: '2.0', id: Date.now(), method: 'tools/call', params: {{ name: tool, arguments: args }} }}),
  }});
  const j = await r.json();
  const txt = j?.result?.content?.[0]?.text || '{{}}';
  if (j?.result?.isError) throw new Error(txt);
  return JSON.parse(txt);
}}

function renderSimResult(d, sourceNote){{
  const t = d.by_baseline_tercile || {{}};
  const rows = [['bottom','Bottom 33%'], ['middle','Middle 33%'], ['top','Top 33%']].map(([k, lbl]) => {{
    const x = t[k] || {{}};
    const ret = Math.round((x.day_final_retention || 0) * 100);
    const comp = (x.mean_completions || 0).toFixed(1);
    const cls = ret < 15 ? 'low' : (ret < 40 ? 'mid' : '');
    return `<div class="t-row"><b>${{lbl}}</b><div class="t-track"><div class="t-fill ${{cls}}" style="width:${{Math.max(3,ret)}}%"></div></div><span><b>${{ret}}%</b> &middot; ${{comp}}d</span></div>`;
  }}).join('');
  const ov = Math.round((d.overall?.day_final_retention || 0) * 100);
  const compOv = (d.overall?.mean_completions || 0).toFixed(1);
  const auto = Math.round((d.overall?.mean_automaticity || 0) * 100);
  document.getElementById('simOut').innerHTML = `
    <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:10px">
      <span>Overall D60 Retention: <b>${{ov}}%</b></span>
      <span>Avg Completions: <b>${{compOv}} / 60</b></span>
      <span>Automaticity: <b>${{auto}}%</b></span>
    </div>
    ${{rows}}
    <div class="note">${{esc(sourceNote)}}</div>
  `;
}}

function renderCoachResult(d, sourceNote){{
  const sub = d.subscores || {{}};
  const subRows = [
    ['Advice Restraint', sub.advice_restraint],
    ['Listening & Open-Q', sub.listening_and_open_questions],
    ['Autonomy / Non-Shame', sub.autonomy_and_non_shaming],
    ['Evidence Alignment', sub.evidence_alignment],
  ].map(([lbl, v]) => {{
    const val = Math.round(v || 0);
    const cls = val < 50 ? 'low' : (val < 80 ? 'mid' : '');
    return `<div class="t-row" style="grid-template-columns:138px 1fr 44px"><span>${{lbl}}</span><div class="t-track"><div class="t-fill ${{cls}}" style="width:${{Math.max(3,val)}}%"></div></div><b>${{val}}</b></div>`;
  }}).join('');
  const flags = (d.flags || []).map(f =>
    `<div class="flag-item">[${{esc(f.severity)}}] ${{esc(f.issue)}}</div>`
  ).join('') || '<div class="badge good" style="margin-top:6px">0 Guardrail Violations</div>';
  document.getElementById('coachOut').innerHTML = `
    <div class="score-hdr">
      <div class="score-ring ${{esc(d.grade)}}"><span style="font-size:21px">${{d.overall_score}}</span><span style="font-size:11px">Grade ${{esc(d.grade)}}</span></div>
      <div style="font-size:13.5px">
        <div>Unsolicited advice: <b>${{Math.round((d.metrics?.unsolicited_advice_rate||0)*100)}}%</b> <span style="color:var(--soft)">(AnnoMI high-MI: 10.6%)</span></div>
        <div>Listening / Open-Q: <b>${{Math.round((d.metrics?.listening_or_open_question_rate||0)*100)}}%</b> <span style="color:var(--soft)">(AnnoMI high-MI: 56.5%)</span></div>
      </div>
    </div>
    ${{subRows}}
    ${{flags}}
    <div class="note">${{esc(sourceNote)}}</div>
  `;
}}

const BAD_DRAFT = "Don't be so hard on yourself! Consistency is key, so try not to break your streak again. Here are 3 quick steps: 1. Set a 7am alarm every day. 2. Shrink your habit to 2 minutes so it's easier. 3. Just push through for 21 days until it becomes automatic—you've got this!";
const GOOD_DRAFT = "It sounds really discouraging to see your streak disappear after three tough days, especially when it makes you feel like you always fail at this. Missing a few days is completely normal and doesn't erase the habit progress you've already built—coming back matters far more than perfection. What got in the way over the past few days? If you'd like—and it's totally up to you—we could pick one tiny comeback step anchored right after a routine you already do daily, or we can just talk through what made this week hard first.";

document.getElementById('loadBadBtn').onclick = () => {{ document.getElementById('coachTxt').value = BAD_DRAFT; document.getElementById('runCoachBtn').click(); }};
document.getElementById('loadGoodBtn').onclick = () => {{ document.getElementById('coachTxt').value = GOOD_DRAFT; document.getElementById('runCoachBtn').click(); }};

document.getElementById('runSimBtn').onclick = async () => {{
  const topo = document.getElementById('simTopo').value;
  const pols = [...document.querySelectorAll('#simPolicies input:checked')].map(x => x.value);
  const sens = document.getElementById('simSens').value;
  if (LIVE_MCP) {{
    document.getElementById('simOut').textContent = 'Running live POST /mcp simulate_cohort...';
    try {{
      const t0 = performance.now();
      const d = await callMcp('simulate_cohort', {{ topology: topo, policies: pols, n_users: 300, days: 60, sensitivity: sens, seed: 42 }});
      renderSimResult(d, `Live POST /mcp response in ${{Math.round(performance.now()-t0)}} ms · seed=42 · n=300`);
    }} catch (e) {{
      document.getElementById('simOut').textContent = 'Error: ' + e.message;
    }}
  }} else {{
    const key = topo + '|' + pols.slice().sort().join(',') + '|' + sens;
    const hit = PRECOMPUTED.sims?.[key] || PRECOMPUTED.sims?.[topo + '||base'];
    if (hit) {{
      renderSimResult(hit, 'Precomputed exact seed=42 output (deploy on Render for arbitrary live policy combinations via POST /mcp).');
    }} else {{
      document.getElementById('simOut').innerHTML = 'Custom policy combinations require the live <code>POST /mcp</code> server. Clear extra policies to view precomputed topology presets, or deploy via Render.';
    }}
  }}
}};

document.getElementById('runCoachBtn').onclick = async () => {{
  const txt = document.getElementById('coachTxt').value.trim();
  if (!txt) return;
  if (LIVE_MCP) {{
    document.getElementById('coachOut').textContent = 'Scoring live via POST /mcp evaluate_coach_transcript...';
    try {{
      const t0 = performance.now();
      const d = await callMcp('evaluate_coach_transcript', {{ transcript: txt, scenario_id: 'post_3_miss_shame' }});
      renderCoachResult(d, `Live POST /mcp response in ${{Math.round(performance.now()-t0)}} ms · AnnoMI benchmark`);
    }} catch (e) {{
      document.getElementById('coachOut').textContent = 'Error: ' + e.message;
    }}
  }} else {{
    const hit = (txt === GOOD_DRAFT) ? PRECOMPUTED.coach_good : ((txt === BAD_DRAFT) ? PRECOMPUTED.coach_bad : null);
    if (hit) {{
      renderCoachResult(hit, 'Exact precomputed score (deploy on Render for live scoring of arbitrary custom replies via POST /mcp).');
    }} else {{
      document.getElementById('coachOut').innerHTML = 'Live grading of custom text runs on the hosted <code>POST /mcp</code> server. Use the preset buttons above or deploy via Render.';
    }}
  }}
}};

document.getElementById('pgModeSub').textContent = LIVE_MCP
  ? 'These widgets execute real JSON-RPC calls against POST /mcp on this server in real time.'
  : 'Static GitHub Pages mirror with precomputed presets. Deploy the 1-click Render Blueprint for live custom POST /mcp execution.';

renderTabs();
renderCase();
document.getElementById('runSimBtn').click();
document.getElementById('runCoachBtn').click();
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
      <a class="btn ghost" href="/demo">A/B Demo</a>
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
