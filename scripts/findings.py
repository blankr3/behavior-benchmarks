"""Turn findings.json into FINDINGS.md and a visual board (visuals/findings/index.html).

To add a finding: add one record to findings.json, then run  python scripts/findings.py
and  node scripts/findings_shot.js  (refreshes the picture)
Fields: id, theme, claim, number, detail, basis (our data | exploratory | literature),
status (holds | one study | mixed | not detected | open), source (path of the document
with the full account), added (date).
"""
import collections
import html
import json
import os

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
STATUS = ['holds', 'one study', 'mixed', 'not detected', 'open']
BASIS = ['our data', 'exploratory', 'literature']
MEANING = {
    'holds': 'repeated across datasets or studies',
    'one study': 'seen once; needs a repeat',
    'mixed': 'differs between datasets or studies',
    'not detected': 'looked for and not seen; the detail says what is ruled out',
    'open': 'nobody has tested it',
}
BASIS_MEANING = {
    'our data': 'computed here from the rebuilt datasets, by the fixed protocol',
    'exploratory': 'computed here, outside the protocol (the physics line)',
    'literature': 'published by others',
}
REQUIRED = ['id', 'theme', 'claim', 'number', 'detail', 'basis', 'status', 'source', 'added']


def load():
    items = json.load(open(os.path.join(R, 'findings.json'), encoding='utf-8'))
    seen = set()
    for f in items:
        for k in REQUIRED:
            assert f.get(k), '%s: missing %s' % (f.get('id'), k)
        assert f['status'] in STATUS, f['id']
        assert f['basis'] in BASIS, f['id']
        assert f['id'] not in seen, 'duplicate id ' + f['id']
        assert os.path.exists(os.path.join(R, f['source'])), f['id'] + ': no ' + f['source']
        seen.add(f['id'])
    return items


def themes(items):
    out = collections.OrderedDict()
    for f in items:
        out.setdefault(f['theme'], []).append(f)
    return out


TAKEAWAYS = [
    ('Who, not which day', 'Engagement (rho 0.61) and self-set follow-through (AUROC 0.76) are stable differences between people even after removing dropouts—yet day-to-day persistence is tiny (14 of 15 studies < 0.25) and within-person day prediction sits at chance (0.42).'),
    ('Programs fade when switched off', 'Incentives (d 0.46 → −0.09), gym programs (45% → 8%), and one-off nudges mostly vanish once stopped; lasting change requires an ongoing structure.'),
    ('Dropout risk peaks early', 'Hazard of going silent falls with tenure (Weibull k < 1 in 4 of 5 studies) with no critical slowing-down warning before silence.'),
    ('Action beats reflection alone', 'In clinical trials, behavioral activation by junior workers matched full CBT (8.4 vs 8.4), and activity scheduling drove iCBT gains (−1.8 pts) while thought restructuring did not (+0.3).'),
    ('Human presence keeps people in; AI behavior change is still untested', 'Human guidance lifts adherence (76% vs 54%); no randomized trial yet shows an AI coach improving objectively measured action completion.'),
]


def md(items):
    n = collections.Counter(f['status'] for f in items)
    L = ['# Findings', '',
         '![The findings board](visuals/findings/board.png)', '',
         'Every finding of this project in one place: %d so far. '
         'The picture above is the same list as a board; the [live board]'
         '(https://blankr3.github.io/behavior-benchmarks/visuals/findings/) can be filtered. '
         'See also: [Physics visual essay](https://blankr3.github.io/behavior-benchmarks/visuals/physics/) · '
         '[Interactive streaks model](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/).' % len(items), '',
         '## High-level takeaways (the 5 patterns that hold)', '']
    for title, body in TAKEAWAYS:
        L.append('- **%s:** %s' % (title, body))
    L += ['',
          'This page is written by `scripts/findings.py` from `findings.json`. To add a finding, add one '
          'record there, run `python3 -I scripts/findings.py`, and refresh `visuals/findings/board.png`.', '',
          '| Status | Count | Meaning |', '|---|---|---|']
    for s in STATUS:
        L.append('| %s | %d | %s |' % (s, n[s], MEANING[s]))
    L += ['', '| Basis | Meaning |', '|---|---|']
    for b in BASIS:
        L.append('| %s | %s |' % (b, BASIS_MEANING[b]))
    for t, fs in themes(items).items():
        L += ['', '## ' + t, '', '| Finding | Number | Status | Basis | Detail |', '|---|---|---|---|---|']
        for f in fs:
            claim = f['claim']
            L.append('| %s | **%s** | %s | [%s](%s) | %s |' % (
                claim, f['number'].replace('|', '/'), f['status'], f['basis'], f['source'], f['detail']))
    return '\n'.join(L) + '\n'


PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Findings board</title>
<style>
:root{--bg:#f6f3ee;--card:#fffdf9;--ink:#26231f;--soft:#6b655c;--line:#e3ddd2;
--holds:#2f7d5b;--one:#3567a8;--mixed:#a8721a;--nd:#7a756c;--open:#8a4fa0;
--holds-bg:#dff0e6;--one-bg:#dfe8f5;--mixed-bg:#f6e8cc;--nd-bg:#e9e6e0;--open-bg:#efe1f4}
@media (prefers-color-scheme:dark){:root{--bg:#1b1a18;--card:#252320;--ink:#ece8e1;--soft:#a39c90;--line:#3a3732;
--holds:#7fd0a6;--one:#8fb6ea;--mixed:#e2b869;--nd:#b3ada2;--open:#cf9fe0;
--holds-bg:#213a2e;--one-bg:#22324a;--mixed-bg:#40331a;--nd-bg:#34322e;--open-bg:#3a2942}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:32px 20px 64px}
h1{font:600 34px/1.1 ui-serif,Georgia,serif;margin:0 0 8px}
.lede{color:var(--soft);max-width:62ch;margin:0 0 22px}
.nav{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 18px}
.nav a{text-decoration:none;color:var(--soft);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:13px;font-weight:600}
.nav a:hover{color:var(--ink);border-color:var(--ink)}
.takeaways{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--holds);border-radius:12px;padding:16px 20px;margin:0 0 22px}
.takeaways h2{font:600 17px/1.2 ui-serif,Georgia,serif;margin:0 0 10px}
.takeaways ul{margin:0;padding-left:18px;display:grid;gap:6px;font-size:14.5px}
.takeaways li strong{color:var(--ink)}
.tiles{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:18px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;text-align:left;
cursor:pointer;color:inherit;font:inherit}
.tile b{display:block;font:600 28px/1 ui-serif,Georgia,serif}
.tile span{font-size:13px;font-weight:600}
.tile small{display:block;color:var(--soft);font-size:12px;line-height:1.3;margin-top:4px}
.tile[aria-pressed=true]{outline:2px solid var(--ink)}
.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:8px}
.bar em{font-style:normal;color:var(--soft);font-size:13px;margin-right:4px}
.pill{border:1px solid var(--line);background:var(--card);color:inherit;font:inherit;font-size:13px;
border-radius:999px;padding:5px 12px;cursor:pointer}
.pill[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
h2{font:600 22px/1.2 ui-serif,Georgia,serif;margin:34px 0 12px;display:flex;align-items:baseline;gap:10px}
h2 small{font:13px ui-sans-serif,system-ui,sans-serif;color:var(--soft)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--c);border-radius:12px;
padding:14px 16px;display:flex;flex-direction:column;gap:8px}
.num{font:600 26px/1.05 ui-serif,Georgia,serif;font-variant-numeric:tabular-nums}
.claim{margin:0;font-size:15px}
.detail{margin:0;color:var(--soft);font-size:13px}
.meta{display:flex;gap:6px;flex-wrap:wrap;margin-top:auto;align-items:center}
.chip{font-size:12px;font-weight:600;border-radius:999px;padding:2px 9px;background:var(--cb);color:var(--c)}
.tag{font-size:12px;color:var(--soft);border:1px solid var(--line);border-radius:999px;padding:1px 8px}
.src{font-size:12px;color:var(--soft);margin-left:auto;text-decoration:none}
.src:hover{text-decoration:underline;color:var(--ink)}
.s-holds{--c:var(--holds);--cb:var(--holds-bg)}.s-one{--c:var(--one);--cb:var(--one-bg)}
.s-mixed{--c:var(--mixed);--cb:var(--mixed-bg)}.s-nd{--c:var(--nd);--cb:var(--nd-bg)}
.s-open{--c:var(--open);--cb:var(--open-bg)}
.s-open.card{border-style:dashed;border-left-style:solid}
.none{color:var(--soft);padding:24px 0}
footer{margin-top:40px;color:var(--soft);font-size:13px;max-width:70ch}
@media (max-width:760px){.tiles{grid-template-columns:repeat(2,1fr)}h1{font-size:28px}}
</style></head><body><main>
<nav class="nav" aria-label="Visuals navigation">
<a href="../physics/">Physics visual essay</a>
<a href="../streaks/">Interactive streaks model</a>
<a href="../">All visuals</a>
<a href="https://github.com/blankr3/behavior-benchmarks">GitHub repo</a>
</nav>
<h1>What we know so far</h1>
<p class="lede">__N__ findings on getting people to act on what they intend: from 48 rebuilt datasets, from a physics-style
second look at them, and from the published trials on CBT, ACT, DBT and AI coaches.
Each card says how far it can be trusted.</p>
<section class="takeaways">
<h2>High-level takeaways (the 5 patterns that hold)</h2>
<ul>__TAKEAWAYS__</ul>
</section>
<div class="tiles" id="tiles"></div>
<div class="bar" id="basis"><em>Where it comes from</em></div>
<div id="board"></div>
<footer>A finding marked "not detected" was looked for and not seen at the size the data could show; its detail line gives the
range that remains possible. Literature numbers are as reported by the cited studies. Full accounts are in the repository
documents named on each card. Updated __DATE__.</footer>
</main>
<script>
const F=__DATA__;
const STATUS=__STATUS__,MEANING=__MEANING__,BASIS=__BASIS__;
const CLS={'holds':'s-holds','one study':'s-one','mixed':'s-mixed','not detected':'s-nd','open':'s-open'};
let st=null,ba=null;
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
function tiles(){const T=document.getElementById('tiles');T.textContent='';
 STATUS.forEach(s=>{const b=el('button','tile '+CLS[s]);b.setAttribute('aria-pressed',st===s);
  const n=el('b',null,F.filter(f=>f.status===s&&(!ba||f.basis===ba)).length);n.style.color='var(--c)';
  b.append(n,el('span',null,s),el('small',null,MEANING[s]));b.onclick=()=>{st=st===s?null:s;draw()};T.append(b)})}
function pills(){const B=document.getElementById('basis');B.querySelectorAll('button').forEach(b=>b.remove());
 [null].concat(BASIS).forEach(x=>{const b=el('button','pill',x||'all');b.setAttribute('aria-pressed',ba===x);
  b.onclick=()=>{ba=x;draw()};B.append(b)})}
function draw(){tiles();pills();const B=document.getElementById('board');B.textContent='';
 const themes=[...new Set(F.map(f=>f.theme))];let shown=0;
 themes.forEach(t=>{const fs=F.filter(f=>f.theme===t&&(!st||f.status===st)&&(!ba||f.basis===ba));if(!fs.length)return;
  shown+=fs.length;const h=el('h2',null,t);h.append(el('small',null,fs.length+(fs.length===1?' finding':' findings')));
  const g=el('div','grid');
  fs.forEach(f=>{const c=el('article','card '+CLS[f.status]);
   c.append(el('div','num',f.number),el('p','claim',f.claim),el('p','detail',f.detail));
   const m=el('div','meta');
   const a=el('a','src',f.source);a.href='https://github.com/blankr3/behavior-benchmarks/blob/main/'+f.source;
   m.append(el('span','chip',f.status),el('span','tag',f.basis),a);
   c.append(m);g.append(c)});
  B.append(h,g)});
 if(!shown)B.append(el('p','none','No findings match these filters.'))}
draw();
</script></body></html>
'''


def page(items):
    data = json.dumps(items, ensure_ascii=False).replace('</', '<\\/')
    tk = ''.join('<li><strong>%s:</strong> %s</li>' % (html.escape(t), html.escape(b)) for t, b in TAKEAWAYS)
    return (PAGE.replace('__DATA__', data)
            .replace('__STATUS__', json.dumps(STATUS))
            .replace('__MEANING__', json.dumps(MEANING))
            .replace('__BASIS__', json.dumps(BASIS))
            .replace('__TAKEAWAYS__', tk)
            .replace('__N__', str(len(items)))
            .replace('__DATE__', html.escape(max(f['added'] for f in items))))


if __name__ == '__main__':
    items = load()
    open(os.path.join(R, 'FINDINGS.md'), 'w', encoding='utf-8').write(md(items))
    out = os.path.join(R, 'visuals', 'findings', 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(page(items))
    print('%d findings -> FINDINGS.md, visuals/findings/index.html' % len(items))
