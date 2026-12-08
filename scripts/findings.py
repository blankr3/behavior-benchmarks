"""Render FINDINGS.md and visuals/findings/index.html directly from machine-audited results/evidence_pack.json.

Zero hand-typed statistics and zero WIP literature cards:
  python3 -I scripts/digest.py && python3 -I scripts/findings.py

Optionally merges verified plain-English interpretations from `results/interpretations.json` ONLY if
its `evidence_pack_sha256` matches `results/evidence_pack.json`.
"""
import collections
import html
import json
import os

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PACK_PATH = os.path.join(R, 'results', 'evidence_pack.json')
INTERP_PATH = os.path.join(R, 'results', 'interpretations.json')

CONF_ORDER = ['high', 'moderate', 'exploratory', 'inconclusive']
CONF_LABEL = {
    'high': 'High (Replicated)',
    'moderate': 'Moderate',
    'exploratory': 'Exploratory',
    'inconclusive': 'Inconclusive',
}
CONF_SHORT = {
    'high': '≥5 studies, ≥3 domains, CI & prediction interval clear',
    'moderate': '≥3 studies pooled CI clear, or large RCT (N ≥ 1,000)',
    'exploratory': 'Not preregistered; mechanism or single-cohort analysis',
    'inconclusive': 'CI spans null, k < 3, bimodal by setting, or artifact',
}
COMPARTMENTS = [
    ('benchmark', 'Compartment 1 · Benchmark & Randomized Trial Findings',
     'Pooled cross-dataset benchmarks and randomized trials computed under fixed rules (dropout-conditioned, self-set daily/weekly goals separated from deadlines and wishlists).'),
    ('exploratory', 'Compartment 2 · Exploratory Dynamics & Social Networks (not preregistered)',
     'Hypothesis-generating analyses of step-to-step Markov persistence, real-graph Fitbit peer coupling, nudge susceptibility, and dropout hazards. Clearly separated from confirmatory benchmarks.'),
]


def load():
    with open(PACK_PATH, encoding='utf-8') as f:
        pack = json.load(f)
    seen = set()
    for item in pack['findings']:
        for k in ('id', 'compartment', 'theme', 'confidence', 'claim', 'number', 'detail', 'caveat', 'source_file', 'source_key'):
            assert item.get(k), f"{item.get('id')}: missing {k}"
        assert item['confidence'] in CONF_ORDER, item['id']
        assert item['compartment'] in ('benchmark', 'exploratory'), item['id']
        assert item['id'] not in seen, 'duplicate id ' + item['id']
        assert os.path.exists(os.path.join(R, item['source_file'])), item['id'] + ': missing ' + item['source_file']
        seen.add(item['id'])
    return pack


def _load_verified_interp(pack):
    if not os.path.exists(INTERP_PATH):
        return {}
    with open(INTERP_PATH, encoding='utf-8') as f:
        data = json.load(f)
    if data.get('evidence_pack_sha256') != pack.get('content_sha256'):
        return {}
    return {x['id']: x for x in data.get('interpretations', [])}


def _fmt_est(v):
    if v is None:
        return '—'
    if isinstance(v, float):
        return f'{v:.3f}'
    return str(v)


def _fmt_ci(ci):
    if not ci or len(ci) != 2 or ci[0] is None or ci[1] is None:
        return '—'
    return f'{ci[0]:.3f} to {ci[1]:.3f}'


def md(pack):
    items = pack['findings']
    c = pack['corpus']
    cnt = collections.Counter(f['confidence'] for f in items)
    L = [
        '# Audited Empirical Findings',
        '',
        '![Audited findings board](visuals/findings/board.png)',
        '',
        f'> **100% machine-audited from `results/evidence_pack.json` (`sha256: {pack["content_sha256"]}`).** '
        f'Covers **{c["datasets"]} harmonized datasets** across **{c["domains"]} domains** ({c["units"]:,} units, {c["events"]/1e6:.2f}M events; {c["commercial_ok"]} commercial-cleared). '
        'Every number is pulled programmatically from computed JSON outputs — zero hand-typed stats, and **WIP literature notes (`literature/`) are quarantined off this board**.',
        '',
        '**Interactive pages:** [Audited Findings Board](https://blankr3.github.io/behavior-benchmarks/visuals/findings/) · '
        '[4-Act Visual Essay](https://blankr3.github.io/behavior-benchmarks/visuals/physics/) · '
        '[Interactive Streaks Model](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/) · '
        '[All Visuals Index](visuals/README.md)',
        '',
        '## Deterministic confidence rubric',
        '',
        '| Confidence tier | Count | Exact rule |',
        '|---|---|---|',
    ]
    for tier in CONF_ORDER:
        L.append(f'| **{CONF_LABEL[tier]}** | {cnt[tier]} | {pack["rubric"][tier]} |')

    for comp_key, comp_title, comp_desc in COMPARTMENTS:
        sub = [f for f in items if f['compartment'] == comp_key]
        L += ['', f'## {comp_title}', '', comp_desc, '',
              '| Finding | Number | Confidence | Detail | What it does NOT say | Source |',
              '|---|---|---|---|---|---|']
        for f in sub:
            L.append(f"| {f['claim']} | **{f['number'].replace('|', '/')}** | {CONF_LABEL[f['confidence']]} | {f['detail']} | {f['caveat']} | [{f['source_file']}]({f['source_file']}) |")

    L += [
        '',
        '## Quarantined WIP Literature (not included above)',
        '',
        'Unregistered literature notes on CBT, ACT, DBT, retention, and AI coaching live separately in [`literature/README.md`](literature/README.md) and are intentionally excluded from this audited empirical board.',
        '',
        '*Regenerate: `python3 -I scripts/digest.py && python3 -I scripts/findings.py`.*',
    ]
    return '\n'.join(L) + '\n'


PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Audited Empirical Findings — behavior-benchmarks</title>
<style>
:root{
  --bg:#F7F5FB;--card:#FFFFFF;--ink:#231D38;--soft:#645D7E;--line:#DFD9EE;
  --high:#1E7B61;--high-bg:#DFF4EC;
  --mod:#2F5EB8;--mod-bg:#E1EBFA;
  --exp:#7C3FAD;--exp-bg:#EFE3FA;
  --inc:#6B657C;--inc-bg:#ECEAF3;
  --warn-bg:#FBF6EA;--warn-line:#E6D2A2;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15.5px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}
main{max-width:1180px;margin:0 auto;padding:28px 20px 64px}
.nav{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 18px}
.nav a{text-decoration:none;color:var(--soft);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:6px 13px;font-size:13px;font-weight:600}
.nav a:hover{color:var(--ink);border-color:var(--ink)}
.kicker{font-size:12px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:var(--high);margin:0 0 6px}
h1{font:800 clamp(28px,4vw,40px)/1.08 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;letter-spacing:-.025em;margin:0 0 10px}
.lede{color:var(--soft);max-width:74ch;margin:0 0 18px;font-size:16px}
.meta-pills{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 20px}
.meta-pills span{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:12.5px;color:var(--soft)}
.meta-pills b{color:var(--ink)}

.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:0 0 16px}
.tile{background:var(--card);border:1.5px solid var(--line);border-radius:14px;padding:13px 15px;text-align:left;cursor:pointer;color:inherit;font:inherit;transition:border-color .12s,transform .1s}
.tile:hover{border-color:var(--ink)}
.tile.on{border-color:var(--ink);box-shadow:0 0 0 2px rgba(35,29,56,.10)}
.tile b{display:block;font:800 30px/1 -apple-system,sans-serif;font-variant-numeric:tabular-nums;margin-bottom:4px}
.tile span{display:inline-block;font-size:12.5px;font-weight:700;padding:2px 8px;border-radius:999px}
.tile small{display:block;color:var(--soft);font-size:12px;line-height:1.35;margin-top:6px}
.tile[data-c="high"] b{color:var(--high)} .tile[data-c="high"] span{color:var(--high);background:var(--high-bg)}
.tile[data-c="moderate"] b{color:var(--mod)} .tile[data-c="moderate"] span{color:var(--mod);background:var(--mod-bg)}
.tile[data-c="exploratory"] b{color:var(--exp)} .tile[data-c="exploratory"] span{color:var(--exp);background:var(--exp-bg)}
.tile[data-c="inconclusive"] b{color:var(--inc)} .tile[data-c="inconclusive"] span{color:var(--inc);background:var(--inc-bg)}

.filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:0 0 26px;font-size:13.5px;color:var(--soft)}
.filters button{background:var(--card);border:1.5px solid var(--line);border-radius:999px;padding:6px 14px;cursor:pointer;font:600 13px/1 inherit;color:var(--ink)}
.filters button.on{background:var(--ink);color:#fff;border-color:var(--ink)}

.comp-head{margin:30px 0 14px;padding-top:18px;border-top:2px solid var(--line)}
.comp-head h2{font:800 21px/1.2 -apple-system,sans-serif;letter-spacing:-.015em;margin:0 0 5px}
.comp-head p{margin:0;color:var(--soft);font-size:14.5px;max-width:78ch}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:14px}

.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;display:flex;flex-direction:column;gap:9px;border-top:4px solid var(--line)}
.card[data-c="high"]{border-top-color:var(--high)}
.card[data-c="moderate"]{border-top-color:var(--mod)}
.card[data-c="exploratory"]{border-top-color:var(--exp)}
.card[data-c="inconclusive"]{border-top-color:var(--inc)}
.card-top{display:flex;justify-content:space-between;align-items:flex-start;gap:10px}
.num{font:800 24px/1.1 -apple-system,sans-serif;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.badge{font-size:11.5px;font-weight:700;padding:3px 9px;border-radius:999px;white-space:nowrap}
.card[data-c="high"] .badge{color:var(--high);background:var(--high-bg)}
.card[data-c="moderate"] .badge{color:var(--mod);background:var(--mod-bg)}
.card[data-c="exploratory"] .badge{color:var(--exp);background:var(--exp-bg)}
.card[data-c="inconclusive"] .badge{color:var(--inc);background:var(--inc-bg)}
.claim{font-size:15px;font-weight:700;line-height:1.35;margin:0}
.detail{font-size:13.5px;color:var(--soft);margin:0}
.caveat{font-size:12.5px;background:var(--warn-bg);border:1px solid var(--warn-line);border-radius:8px;padding:7px 10px;color:#4C3C1B;margin:0}
.caveat b{color:#2E230E}
details{margin-top:auto;border-top:1px solid var(--line);padding-top:8px;font-size:12.5px}
summary{cursor:pointer;font-weight:600;color:var(--soft);user-select:none}
summary:hover{color:var(--ink)}
.drill{margin-top:8px}
.rubric-note{font-size:12px;color:var(--soft);margin:0 0 8px}
.stbl{width:100%;border-collapse:collapse;font-size:12px;font-variant-numeric:tabular-nums}
.stbl th,.stbl td{text-align:left;padding:4px 6px;border-bottom:1px solid var(--line)}
.stbl th{color:var(--soft);font-weight:600}
.prov{margin-top:8px;font-size:11.5px;color:var(--soft);display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}
.prov a{color:var(--ink);font-weight:600;text-decoration:none}
.prov a:hover{text-decoration:underline}

.wip-box{margin-top:34px;background:var(--card);border:1px dashed var(--line);border-radius:14px;padding:16px 20px;color:var(--soft);font-size:14px}
.wip-box b{color:var(--ink)}
.wip-box a{color:var(--ink);font-weight:600}
.hide{display:none!important}
@media(max-width:780px){.tiles{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}}
</style></head><body><main>
<div class="nav">
  <a href="../physics/">4-Act Visual Essay</a>
  <a href="../streaks/">Interactive Streaks Model</a>
  <a href="../">All Visuals Index</a>
  <a href="https://github.com/blankr3/behavior-benchmarks">GitHub Repo</a>
</div>
<div class="kicker">100% Machine-Audited Empirical Digest &middot; Zero WIP Literature Mixed In</div>
<h1>What the data actually show</h1>
<p class="lede">Every number below is computed directly from our harmonized longitudinal datasets and pulled verbatim from <code>results/evidence_pack.json</code>. Click <strong>Verify studies</strong> on any card to inspect the exact per-dataset breakdown, confidence rule, and source JSON key.</p>
<div class="meta-pills">
  <span><b>__DATASETS__</b> harmonized studies</span>
  <span><b>__DOMAINS__</b> domains</span>
  <span><b>__UNITS__</b> units &middot; <b>__EVENTS__</b> events</span>
  <span><b>__COUNT__</b> audited empirical findings</span>
  <span>pack sha256: <code>__SHA__</code></span>
</div>

<div class="tiles" role="group" aria-label="Filter by confidence tier">__TILES__</div>

<div class="filters" role="group" aria-label="Filter by compartment">
  <span>Compartment:</span>
  <button type="button" class="on" data-comp="all">All audited data (__COUNT__)</button>
  <button type="button" data-comp="benchmark">Benchmark &amp; RCTs (__NBENCH__)</button>
  <button type="button" data-comp="exploratory">Exploratory dynamics (__NEXP__)</button>
</div>

__SECTIONS__

<div class="wip-box">
  <b>Where did the literature cards go?</b> Unregistered working literature notes on CBT, ACT, DBT, retention, and AI coaching are intentionally quarantined in <a href="https://github.com/blankr3/behavior-benchmarks/blob/main/literature/README.md">literature/ (WIP)</a> so unverified search snippets are never mixed with audited dataset results.
</div>
</main>
<script>
let confFilter = null, compFilter = 'all';
const tiles = document.querySelectorAll('.tile');
const compBtns = document.querySelectorAll('.filters button');
const cards = document.querySelectorAll('.card');
const blocks = document.querySelectorAll('.comp-block');

function apply() {
  cards.forEach(c => {
    const ok = (!confFilter || c.dataset.c === confFilter) && (compFilter === 'all' || c.dataset.comp === compFilter);
    c.classList.toggle('hide', !ok);
  });
  blocks.forEach(b => {
    b.classList.toggle('hide', !b.querySelector('.card:not(.hide)'));
  });
  tiles.forEach(t => t.classList.toggle('on', t.dataset.c === confFilter));
  compBtns.forEach(b => b.classList.toggle('on', b.dataset.comp === compFilter));
}
tiles.forEach(t => t.addEventListener('click', () => {
  confFilter = confFilter === t.dataset.c ? null : t.dataset.c;
  apply();
}));
compBtns.forEach(b => b.addEventListener('click', () => {
  compFilter = b.dataset.comp;
  apply();
}));
</script></body></html>
'''


def page(pack):
    e = html.escape
    items = pack['findings']
    interp = _load_verified_interp(pack)
    c = pack['corpus']
    cnt = collections.Counter(f['confidence'] for f in items)
    tiles_html = ''.join(
        f'<button type="button" class="tile" data-c="{t}"><b>{cnt[t]}</b><span>{e(CONF_LABEL[t])}</span><small>{e(CONF_SHORT[t])}</small></button>'
        for t in CONF_ORDER
    )

    sections_html = []
    for comp_key, comp_title, comp_desc in COMPARTMENTS:
        sub = [f for f in items if f['compartment'] == comp_key]
        cards_html = []
        for f in sub:
            st_rows = ''.join(
                f'<tr><td>{e(str(s["dataset"]))}</td><td>{e(str(s["n"]) if s.get("n") is not None else "—")}</td>'
                f'<td>{e(_fmt_est(s.get("est")))}</td><td>{e(_fmt_ci(s.get("ci95")))}</td></tr>'
                for s in f.get('studies', [])
            )
            st_table = (
                f'<table class="stbl"><thead><tr><th>Study / stratum</th><th>n</th><th>Est</th><th>95% CI</th></tr></thead><tbody>{st_rows}</tbody></table>'
                if st_rows else ''
            )
            extra = interp.get(f['id'])
            imp_html = f'<p class="detail"><b>Implication (verified LLM):</b> {e(extra["implication"])}</p>' if extra else ''
            gh_src = 'https://github.com/blankr3/behavior-benchmarks/blob/main/' + f['source_file']
            cards_html.append(
                f'<article class="card" data-c="{f["confidence"]}" data-comp="{f["compartment"]}">'
                f'<div class="card-top"><div class="num">{e(f["number"])}</div><span class="badge">{e(CONF_LABEL[f["confidence"]])}</span></div>'
                f'<p class="claim">{e(f["claim"])}</p>'
                f'<p class="detail">{e(f["detail"])}</p>'
                f'{imp_html}'
                f'<p class="caveat"><b>Does NOT say:</b> {e(f["caveat"])}</p>'
                f'<details><summary>Verify studies ({len(f.get("studies", []))} rows) &amp; provenance</summary>'
                f'<div class="drill"><p class="rubric-note"><b>Confidence rule:</b> {e(f["confidence_reason"])}</p>{st_table}'
                f'<div class="prov"><span>Key: <code>{e(f["source_key"])}</code></span><a href="{e(gh_src)}">{e(f["source_file"])} &rarr;</a></div></div></details>'
                f'</article>'
            )
        sections_html.append(
            f'<section class="comp-block"><div class="comp-head"><h2>{e(comp_title)}</h2><p>{e(comp_desc)}</p></div>'
            f'<div class="grid">{"".join(cards_html)}</div></section>'
        )

    out = PAGE
    reps = {
        '__DATASETS__': str(c['datasets']),
        '__DOMAINS__': str(c['domains']),
        '__UNITS__': f"{c['units']:,}",
        '__EVENTS__': f"{c['events'] / 1e6:.2f}M",
        '__COUNT__': str(len(items)),
        '__SHA__': pack['content_sha256'],
        '__TILES__': tiles_html,
        '__NBENCH__': str(sum(f['compartment'] == 'benchmark' for f in items)),
        '__NEXP__': str(sum(f['compartment'] == 'exploratory' for f in items)),
        '__SECTIONS__': ''.join(sections_html),
    }
    for k, v in reps.items():
        out = out.replace(k, v)
    return out


if __name__ == '__main__':
    pack = load()
    with open(os.path.join(R, 'FINDINGS.md'), 'w', encoding='utf-8') as o:
        o.write(md(pack))
    p = os.path.join(R, 'visuals', 'findings', 'index.html')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as o:
        o.write(page(pack))
    print(f'{len(pack["findings"])} machine-audited findings -> FINDINGS.md, visuals/findings/index.html')
