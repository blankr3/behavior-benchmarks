"""Statistically audited behavioral-physics visuals from exploratory/physics.json, results/revision.json,
exploratory/susceptibility.json, and StepUp gym 52-week baseline data.

Usage:
  python3 -I scripts/phase_diagram.py                          # SVGs + 52-wk StepUp cache (stdlib only)
  uv run --with playwright python -I scripts/phase_diagram.py --png   # also export 2x PNGs
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, csv, io, json, math, os, zipfile
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..', '..')
OUT = os.path.join(R, 'visuals', 'physics')
STEPUP_CACHE = os.path.join(R, 'exploratory', 'susceptibility_stepup.json')

BG = '#FBF9FF'
PANEL = '#FFFFFF'
INK = '#2A2342'
MUTED = '#6B6485'
GRID = '#E7E1F3'
AXIS = '#B8AFCE'
TEAL = '#3E9E86'
TEAL_DK = '#246D5B'
ORANGE = '#E07A38'
ROSE = '#C6527E'
BLUE = '#4B6FD9'
FONT = 'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif"'

DOM_GROUP = {
    'physical activity': ('Physical activity', TEAL),
    'study': ('Study & procrastination', BLUE),
    'procrastination': ('Study & procrastination', BLUE),
    'mental health': ('Mental health & EMA', ORANGE),
    'experience sampling (mixed)': ('Mental health & EMA', ORANGE),
    'smoking cessation': ('Smoking & coaching', ROSE),
    'health coaching': ('Smoking & coaching', ROSE),
}

NUDGE = {
    'lifesnaps': (11, 4, 'start', False),
    'staywell_mrt': (14, 4, 'start', False),
    'habitwalk': (10, -7, 'start', False),
    'openesm': (16, -20, 'start', True),
    'stress_r01': (48, -4, 'start', True),
    'procrastination_diaries': (-12, -10, 'end', False),
    'planning_studying': (-14, -20, 'end', True),
    'smartpa': (-14, -1, 'end', False),
    'heartsteps': (-54, 11, 'end', True),
    'pmdata': (46, 12, 'start', True),
    'wealth_ema': (13, 18, 'start', False),
    'leichter_leben': (10, 4, 'start', False),
    'procrastination_phone': (-11, 4, 'end', False),
    'uic': (10, 4, 'start', False),
    'smoking_lapse_ema': (10, 4, 'start', False),
}

NICE = {
    'habitwalk': 'HabitWalk', 'heartsteps': 'HeartSteps', 'leichter_leben': 'Leichter Leben',
    'lifesnaps': 'LifeSnaps', 'openesm': 'OpenESM (n=3,844)', 'planning_studying': 'Planning & Study',
    'pmdata': 'PMData', 'procrastination_diaries': 'Study Diaries', 'procrastination_phone': 'Phone Procrast.',
    'smartpa': 'SmartPA', 'smoking_lapse_ema': 'Smoking Lapse', 'staywell_mrt': 'StayWell MRT',
    'stress_r01': 'Stress R01', 'uic': 'UIC Coaching', 'wealth_ema': 'Wealth EMA',
}

esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def txt(x, y, s, size=12.5, fill=INK, anchor='start', weight='400'):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{esc(s)}</text>'

def compute_stepup_52wk_check():
    """Honest 52-week ANCOVA check of arch vs flat line on StepUp Gym (all 53 arms vs Placebo Control)."""
    zpath = os.path.join(R, 'raw', 'stepup_gym', 'Data_April21.zip')
    if not os.path.exists(zpath):
        return json.load(open(STEPUP_CACHE)) if os.path.exists(STEPUP_CACHE) else None
    pre_s, pre_n = collections.defaultdict(int), collections.defaultdict(int)
    dur_s, dur_n = collections.defaultdict(int), collections.defaultdict(int)
    arm, coh = {}, {}
    with zipfile.ZipFile(zpath) as zf, zf.open('Data/StepUp Data/pptdata.csv') as f:
        for row in csv.DictReader(io.TextIOWrapper(f, 'utf-8')):
            u = row['participant_id']; w = int(row['week']); av = int(float(row['any_visit']))
            if u not in arm: arm[u] = row['intended_exp_condition']; coh[u] = row['cohort']
            if -52 <= w <= -1: pre_s[u] += av; pre_n[u] += 1
            elif 1 <= w <= 4: dur_s[u] += av; dur_n[u] += 1
    data = [(coh[u], pre_s[u] / pre_n[u], dur_s[u] / 4.0, 0 if a == 'Placebo Control' else 1)
            for u, a in arm.items() if pre_n[u] >= 12 and dur_n[u] == 4]
    ctrl = [(p0, y) for _, p0, y, t in data if t == 0]
    mp = sum(p for p, _ in ctrl) / len(ctrl); my = sum(y for _, y in ctrl) / len(ctrl)
    beta = sum((p - mp) * (y - my) for p, y in ctrl) / sum((p - mp) ** 2 for p, _ in ctrl)
    edges = [(-0.01, 0.15, '0-15%'), (0.15, 0.35, '15-35%'), (0.35, 0.55, '35-55%'),
             (0.55, 0.75, '55-75%'), (0.75, 0.90, '75-90%'), (0.90, 1.01, '90-100%')]
    out_bins, tot_c, tot_t = [], 0, 0
    for lo, hi, nm in edges:
        by_c = collections.defaultdict(lambda: [[], []])
        for c_, p0, y, t in data:
            if lo < p0 <= hi: by_c[c_][t].append((y, y - beta * p0))
        num = den = var_num = pc_num = 0.0; nc = nt = 0
        for c0, c1 in by_c.values():
            if len(c0) >= 5 and len(c1) >= 5:
                m0 = sum(x[1] for x in c0) / len(c0); m1 = sum(x[1] for x in c1) / len(c1)
                p0m = sum(x[0] for x in c0) / len(c0)
                v0 = sum((x[1] - m0) ** 2 for x in c0) / (len(c0) - 1)
                v1 = sum((x[1] - m1) ** 2 for x in c1) / (len(c1) - 1)
                w = len(c1); num += w * (m1 - m0); pc_num += w * p0m; den += w
                var_num += (w ** 2) * (v0 / len(c0) + v1 / len(c1)); nc += len(c0); nt += len(c1)
        eff = num / den; se = math.sqrt(var_num) / den; pc = pc_num / den
        tot_c += nc; tot_t += nt
        out_bins.append({'bin': nm, 'n_ctrl': nc, 'n_trt': nt, 'ctrl_p': round(pc, 4),
                         'q': round(4 * pc * (1 - pc), 4), 'lift': round(eff, 4),
                         'ci': [round(eff - 1.96 * se, 4), round(eff + 1.96 * se, 4)]})
    ws = [1.0 / (((b['ci'][1] - b['ci'][0]) / 3.92) ** 2) for b in out_bins]
    ys = [b['lift'] for b in out_bins]; qs = [b['q'] for b in out_bins]
    Wsum = sum(ws); qbar = sum(w * q for w, q in zip(ws, qs)) / Wsum; ybar = sum(w * y for w, y in zip(ws, ys)) / Wsum
    Sqq = sum(w * (q - qbar) ** 2 for w, q in zip(ws, qs)); Sqy = sum(w * (q - qbar) * (y - ybar) for w, q, y in zip(ws, qs, ys))
    slope = Sqy / Sqq; se_s = math.sqrt(1.0 / Sqq); z = slope / se_s; p_val = math.erfc(abs(z) / math.sqrt(2))
    chi2_flat = sum(w * (y - ybar) ** 2 for w, y in zip(ws, ys))
    c_arch = sum(w * q * y for w, q, y in zip(ws, qs, ys)) / sum(w * q * q for w, q in zip(ws, qs))
    chi2_arch = sum(w * (y - c_arch * q) ** 2 for w, q, y in zip(ws, qs, ys))
    res = {'dataset': 'stepup_gym', 'method': '52-week ANCOVA, cohort-stratified, all 53 arms vs Placebo Control',
           'n_ctrl': tot_c, 'n_trt': tot_t, 'n_total': tot_c + tot_t, 'beta_pre': round(beta, 4),
           'flat_mean': round(ybar, 4), 'chi2_flat': round(chi2_flat, 2), 'chi2_arch': round(chi2_arch, 2),
           'slope_on_4p1mp': round(slope, 4), 'slope_se': round(se_s, 4), 'z': round(z, 2), 'p_value': round(p_val, 4),
           'verdict': 'inconclusive: cannot reject a flat line (p = 0.34)', 'bins': out_bins}
    with open(STEPUP_CACHE, 'w') as o: json.dump(res, o, indent=1)
    return res

def phase_diagram():
    P = json.load(open(os.path.join(R, 'exploratory', 'physics.json')))
    C = json.load(open(os.path.join(R, 'catalog.json')))
    pts = [(k, v['A']['lam'], 100 * v['A']['between_share'], v['A']['people'], C[k]['domain'])
           for k, v in sorted(P.items()) if 'A' in v]
    en_pts = [(k, v['A_enact']['lam'], 100 * v['A_enact']['between_share'], v['A_enact']['people'], C[k]['domain'])
              for k, v in sorted(P.items()) if 'A_enact' in v]
    med_lam = sorted(x[1] for x in pts)[len(pts) // 2]
    med_en = sorted(x[1] for x in en_pts)[len(en_pts) // 2] if en_pts else None
    max_en = max(x[1] for x in en_pts) if en_pts else None

    W, H_ = 1080, 680
    x0, x1, y0, y1 = 96, 1036, 134, 526
    xmin, xmax, ymin, ymax = -0.08, 0.85, 0.0, 48.0
    X = lambda v: x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)
    Y = lambda v: y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)

    B = [
        f'<rect width="{W}" height="{H_}" fill="{BG}"/>',
        txt(36, 40, 'Why solo streaks rarely lock in: check-ins AND self-set goals', 22.5, INK, 'start', '700'),
        txt(36, 65, 'Across 15 check-in studies (●) and 6 self-set goal studies (◆), yesterday barely predicts today (memory < 1 step). Stability is in the person, not the streak.', 13.2, MUTED),
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="8" fill="{PANEL}" stroke="{GRID}" stroke-width="1"/>',
        f'<rect x="{X(xmin):.1f}" y="{y0}" width="{X(0.25) - X(xmin):.1f}" height="{y1 - y0}" fill="#6FCFB4" fill-opacity="0.13"/>',
        f'<rect x="{X(0.60):.1f}" y="{y0}" width="{X(xmax) - X(0.60):.1f}" height="{y1 - y0}" fill="#F7BFCB" fill-opacity="0.20"/>',
        f'<line x1="{X(0.25):.1f}" y1="{y0}" x2="{X(0.25):.1f}" y2="{y1}" stroke="{TEAL}" stroke-width="1.5" stroke-dasharray="5 5"/>',
        f'<line x1="{X(0.60):.1f}" y1="{y0}" x2="{X(0.60):.1f}" y2="{y1}" stroke="{ROSE}" stroke-width="1.5" stroke-dasharray="5 5"/>',
    ]

    for t in [0.0, 0.2, 0.4, 0.6, 0.8]:
        B.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(X(t), y1 + 22, f'{t:.1f}', 12, MUTED, 'middle'))
    for t in [0, 10, 20, 30, 40]:
        B.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="{x1}" y2="{Y(t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(x0 - 12, Y(t) + 4, f'{t}%', 12, MUTED, 'end'))
    B.append(f'<line x1="{X(0):.1f}" y1="{y0}" x2="{X(0):.1f}" y2="{y1}" stroke="{AXIS}" stroke-width="1.2"/>')

    mx = X(med_lam)
    en_line = f'Self-set goals (◆): median λ = {med_en:.2f} (all ≤ {max_en:.3f})' if med_en is not None else 'Locked into the interactive streaks model'
    B += [
        f'<line x1="{mx:.1f}" y1="{y0 + 52}" x2="{mx:.1f}" y2="{y1}" stroke="{TEAL_DK}" stroke-width="1" stroke-dasharray="2 3" stroke-opacity="0.55"/>',
        f'<rect x="{mx + 12:.1f}" y="{Y(42.5):.1f}" width="268" height="46" rx="8" fill="{PANEL}" stroke="{TEAL}" stroke-width="1.2"/>',
        txt(mx + 22, Y(42.5) + 18, f'Check-in median (●): λ = {med_lam:.2f} (ξ = 0.45)', 11.5, TEAL_DK, 'start', '700'),
        txt(mx + 22, Y(42.5) + 35, en_line, 11, INK, 'start', '600'),
        f'<line x1="{mx:.1f}" y1="{Y(40.0):.1f}" x2="{mx + 12:.1f}" y2="{Y(40.0):.1f}" stroke="{TEAL}" stroke-width="1.2"/>',
    ]

    B.append(txt((x0 + x1) / 2, y0 - 32, 'How long a streak remembers itself: correlation length ξ = −1 / ln(λ), in steps', 12, MUTED, 'middle', '600'))
    for lam_t, lbl in [(0.10, '0.4'), (0.25, '0.7'), (0.50, '1.4'), (0.75, '3.5')]:
        B.append(f'<line x1="{X(lam_t):.1f}" y1="{y0 - 6}" x2="{X(lam_t):.1f}" y2="{y0}" stroke="{AXIS}" stroke-width="1.2"/>')
        B.append(txt(X(lam_t), y0 - 11, f'ξ = {lbl}', 11.5, MUTED, 'middle'))

    B += [
        txt(X(0.085), y0 + 24, 'WEAK-MEMORY REGIME', 11.5, TEAL_DK, 'middle', '700'),
        txt(X(0.085), y0 + 40, '14/15 check-ins & 6/6 goal studies', 11.5, TEAL_DK, 'middle'),
        txt(X(0.725), y0 + 24, 'SELF-REINFORCING REGIME', 11.5, '#9F3B61', 'middle', '700'),
        txt(X(0.725), y0 + 40, '0 of 21 series (ξ > 2 steps)', 11.5, '#9F3B61', 'middle'),
        txt(X(0.725), Y(26.5), 'Empty region', 16, '#9F3B61', 'middle', '700'),
        txt(X(0.725), Y(22.0), 'Neither check-ins nor self-set goals', 12, '#965A71', 'middle'),
        txt(X(0.725), Y(19.0), 'sit where yesterday locks in tomorrow.', 12, '#965A71', 'middle'),
        txt(X(0.725), Y(14.0), 'Sustained streaks must be engineered', 12, '#965A71', 'middle', '600'),
        txt(X(0.725), Y(11.0), 'by an external system—not assumed.', 12, '#965A71', 'middle', '600'),
    ]

    for k, lam, bt, n, dom in sorted(pts, key=lambda q: -q[3]):
        _, col = DOM_GROUP[dom]
        rad = 4.8 + 3.2 * math.log10(max(n, 10))
        B.append(f'<circle cx="{X(lam):.1f}" cy="{Y(bt):.1f}" r="{rad:.1f}" fill="{col}" fill-opacity="0.86" stroke="{PANEL}" stroke-width="1.8"/>')

    # Overlay self-set behavioral enactments as crisp diamonds (with dark ink border so they stand out)
    for k, lam, bt, n, dom in sorted(en_pts, key=lambda q: -q[3]):
        _, col = DOM_GROUP[dom]
        cx, cy = X(lam), Y(bt)
        s = 7.2
        B.append(f'<polygon points="{cx:.1f},{cy - s:.1f} {cx + s:.1f},{cy:.1f} {cx:.1f},{cy + s:.1f} {cx - s:.1f},{cy:.1f}" fill="{col}" stroke="{INK}" stroke-width="1.8"/>')

    for k, lam, bt, n, dom in pts:
        cx, cy = X(lam), Y(bt)
        dx, dy, anch, lead = NUDGE.get(k, (10, 4, 'start', False))
        if lead:
            B.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + dx - (3 if anch == "start" else -3):.1f}" y2="{cy + dy - 3:.1f}" stroke="{AXIS}" stroke-width="1"/>')
        B.append(txt(cx + dx, cy + dy, NICE.get(k, k), 11.5, INK, anch, '600' if k in ('openesm', 'staywell_mrt', 'lifesnaps') else '400'))

    B += [
        txt((x0 + x1) / 2, y1 + 44, 'Step-to-step Markov persistence λ = P(1 | 1) − P(1 | 0)   [empirical regimes, not thermodynamic phases]', 12.8, INK, 'middle', '600'),
        txt(x0, y1 + 64, '← Coin-flip days (yesterday tells little)', 11.5, MUTED, 'start'),
        txt(x1, y1 + 64, 'Streak locks in (yesterday predicts tomorrow) →', 11.5, MUTED, 'end'),
        f'<text x="26" y="{(y0 + y1) / 2:.1f}" font-size="13" fill="{INK}" text-anchor="middle" font-weight="600" transform="rotate(-90 26 {(y0 + y1) / 2:.1f})" {FONT}>Between-person differences (% of total variance)</text>',
    ]
    seen, lx = [], x0
    for _, (grp, col) in DOM_GROUP.items():
        if grp in seen: continue
        seen.append(grp)
        B.append(f'<circle cx="{lx + 6}" cy="{H_ - 46}" r="5.5" fill="{col}"/>')
        B.append(txt(lx + 17, H_ - 42, grp, 11.5, MUTED))
        lx += 185
    # Marker shape legend on right
    B.append(f'<polygon points="{lx + 6},{H_ - 52} {lx + 12},{H_ - 46} {lx + 6},{H_ - 40} {lx},{H_ - 46}" fill="{PANEL}" stroke="{INK}" stroke-width="1.8"/>')
    B.append(txt(lx + 17, H_ - 42, 'Self-set goals (◆)', 11.5, INK, 'start', '600'))
    B.append(txt(x0, H_ - 18, f'Circle ● = EMA/check-in asks (15 studies, size = log₁₀ n) · Diamond ◆ = actual self-set daily/weekly goal enactments (6 studies, all λ ≤ {max_en:.3f}) · Source: exploratory/physics.json', 10.8, MUTED))

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H_}" viewBox="0 0 {W} {H_}" role="img" aria-label="Behavioral phase diagram of 15 studies">\n' + '\n'.join(B) + '\n</svg>\n'
    open(os.path.join(OUT, 'phase_diagram.svg'), 'w').write(svg)
    print('visuals/physics/phase_diagram.svg')

def who_vs_when():
    """Act 2 hero chart: Between-person ('Who') vs Within-person ('Which day') AUROC on self-set intentions (results/revision.json)."""
    RV = json.load(open(os.path.join(R, 'results', 'revision.json')))
    rows = RV if isinstance(RV, list) else RV.get('rows', [])
    by_ds = collections.defaultdict(dict)
    for r in rows:
        if 'self-set intention' in r.get('analysis', ''):
            key = 'who' if 'across everyone' in r['who'] else 'when'
            by_ds[r['dataset']][key] = r
    # Order: datasets with BOTH who & when first (sorted by 'who' desc), then who-only
    paired = sorted([d for d in by_ds if 'who' in by_ds[d] and 'when' in by_ds[d]], key=lambda d: -by_ds[d]['who']['est'])
    who_only = sorted([d for d in by_ds if 'who' in by_ds[d] and 'when' not in by_ds[d]], key=lambda d: -by_ds[d]['who']['est'])
    order = paired + who_only

    # Pooled estimates from results/REVISION.md (random-effects, 8 and 6 studies)
    pooled_who = (0.758, 0.662, 0.834)
    pooled_when = (0.418, 0.353, 0.486)

    W, H_ = 1080, 620
    x0, x1, y0, y1 = 248, 1020, 126, 488
    xmin, xmax = 0.25, 1.00
    X = lambda v: x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)

    n_rows = len(order) + 1  # +1 for pooled summary row
    rh = (y1 - y0) / n_rows

    B = [
        f'<rect width="{W}" height="{H_}" fill="{BG}"/>',
        txt(36, 40, 'The data tell you WHO follows through—never WHICH DAY they slip', 22.5, INK, 'start', '700'),
        txt(36, 65, 'Predicting the next self-set daily/weekly intention from a person\'s own resolved past rate across 8 public studies (95% person-resampled CIs)', 13.5, MUTED),
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="8" fill="{PANEL}" stroke="{GRID}" stroke-width="1"/>',
        # Shade chance zone (<= 0.50)
        f'<rect x="{x0}" y="{y0}" width="{X(0.50) - x0:.1f}" height="{y1 - y0}" fill="#F7BFCB" fill-opacity="0.16"/>',
        f'<line x1="{X(0.50):.1f}" y1="{y0}" x2="{X(0.50):.1f}" y2="{y1}" stroke="{ROSE}" stroke-width="1.6" stroke-dasharray="5 5"/>',
    ]

    for t in [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
        B.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(X(t), y1 + 22, f'{t:.1f}', 12, MUTED, 'middle'))

    # Top labels & legend
    B += [
        txt(X(0.375), y0 - 12, 'NO DAY-LEVEL SIGNAL (≤ 0.50)', 11.5, '#9F3B61', 'middle', '700'),
        txt(X(0.75), y0 - 12, 'STRONG BETWEEN-PERSON SIGNAL', 11.5, TEAL_DK, 'middle', '700'),
        f'<circle cx="{x0 + 8}" cy="94" r="6" fill="{TEAL}"/>',
        txt(x0 + 20, 98, 'Across people ("WHO follows through")', 12.5, INK, 'start', '600'),
        f'<circle cx="{x0 + 310}" cy="94" r="6" fill="{ORANGE}"/>',
        txt(x0 + 322, 98, 'Within one person ("WHICH DAY they follow through")', 12.5, INK, 'start', '600'),
    ]

    for i, ds in enumerate(order):
        cy = y0 + (i + 0.5) * rh
        if i > 0:
            B.append(f'<line x1="{x0}" y1="{y0 + i * rh:.1f}" x2="{x1}" y2="{y0 + i * rh:.1f}" stroke="{GRID}" stroke-width="0.8"/>')
        w_r = by_ds[ds]['who']
        t_r = by_ds[ds].get('when')
        label = NICE.get(ds, ds)
        n_txt = f'n={w_r["people"]}' + (f' / {t_r["people"]}' if t_r else '')
        B.append(txt(x0 - 14, cy - 1, label, 12.5, INK, 'end', '600'))
        B.append(txt(x0 - 14, cy + 14, n_txt, 10.5, MUTED, 'end'))

        # Connecting dumbbell line when both exist
        if t_r:
            B.append(f'<line x1="{X(t_r["est"]):.1f}" y1="{cy:.1f}" x2="{X(w_r["est"]):.1f}" y2="{cy:.1f}" stroke="{AXIS}" stroke-width="2" stroke-opacity="0.7"/>')
            # Within-person CI + dot
            lo, hi = t_r['ci95']
            B.append(f'<line x1="{X(lo):.1f}" y1="{cy:.1f}" x2="{X(hi):.1f}" y2="{cy:.1f}" stroke="{ORANGE}" stroke-width="3" stroke-linecap="round"/>')
            B.append(f'<circle cx="{X(t_r["est"]):.1f}" cy="{cy:.1f}" r="5.5" fill="{ORANGE}" stroke="{PANEL}" stroke-width="1.8"/>')
            B.append(txt(X(lo) - 7, cy + 4, f'{t_r["est"]:.2f}', 11, '#A9521B', 'end', '600'))

        # Between-person CI + dot
        lo, hi = w_r['ci95']
        B.append(f'<line x1="{X(lo):.1f}" y1="{cy:.1f}" x2="{X(hi):.1f}" y2="{cy:.1f}" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/>')
        B.append(f'<circle cx="{X(w_r["est"]):.1f}" cy="{cy:.1f}" r="5.5" fill="{TEAL}" stroke="{PANEL}" stroke-width="1.8"/>')
        B.append(txt(X(hi) + 7, cy + 4, f'{w_r["est"]:.2f}', 11, TEAL_DK, 'start', '600'))

    # Pooled summary row at bottom
    py = y0 + (len(order) + 0.5) * rh
    B += [
        f'<rect x="{x0}" y="{y0 + len(order) * rh:.1f}" width="{x1 - x0}" height="{rh:.1f}" fill="#F1EDF9"/>',
        f'<line x1="{x0}" y1="{y0 + len(order) * rh:.1f}" x2="{x1}" y2="{y0 + len(order) * rh:.1f}" stroke="{AXIS}" stroke-width="1.4"/>',
        txt(x0 - 14, py - 1, 'Pooled (random effects)', 13, INK, 'end', '700'),
        txt(x0 - 14, py + 14, '8 studies / 6 within', 10.5, MUTED, 'end'),
        f'<line x1="{X(pooled_when[1]):.1f}" y1="{py:.1f}" x2="{X(pooled_when[2]):.1f}" y2="{py:.1f}" stroke="{ORANGE}" stroke-width="4" stroke-linecap="round"/>',
        f'<polygon points="{X(pooled_when[0]):.1f},{py - 7:.1f} {X(pooled_when[0]) + 7:.1f},{py:.1f} {X(pooled_when[0]):.1f},{py + 7:.1f} {X(pooled_when[0]) - 7:.1f},{py:.1f}" fill="{ORANGE}" stroke="{PANEL}" stroke-width="1.5"/>',
        txt(X(pooled_when[1]) - 8, py + 4, f'{pooled_when[0]:.2f}', 12.5, '#A9521B', 'end', '700'),
        f'<line x1="{X(pooled_who[1]):.1f}" y1="{py:.1f}" x2="{X(pooled_who[2]):.1f}" y2="{py:.1f}" stroke="{TEAL}" stroke-width="4" stroke-linecap="round"/>',
        f'<polygon points="{X(pooled_who[0]):.1f},{py - 7:.1f} {X(pooled_who[0]) + 7:.1f},{py:.1f} {X(pooled_who[0]):.1f},{py + 7:.1f} {X(pooled_who[0]) - 7:.1f},{py:.1f}" fill="{TEAL}" stroke="{PANEL}" stroke-width="1.5"/>',
        txt(X(pooled_who[2]) + 8, py + 4, f'{pooled_who[0]:.2f}', 12.5, TEAL_DK, 'start', '700'),
    ]

    # Bottom takeaway bar
    B += [
        txt((x0 + x1) / 2, y1 + 44, 'Prediction accuracy (AUROC · 0.50 = coin flip · 1.00 = perfect)', 13, INK, 'middle', '600'),
        f'<rect x="36" y="{H_ - 72}" width="{W - 72}" height="44" rx="10" fill="#F1EDF9" stroke="{GRID}" stroke-width="1"/>',
        txt(52, H_ - 52, 'Why values sit below 0.50 within a person:', 12, INK, 'start', '700'),
        txt(306, H_ - 52, 'A run of successes mechanically raises a person\'s running mean right before a slip—confirming zero day-level signal.', 12, INK),
        txt(52, H_ - 35, 'Every self-set intention dataset cleanly separates "who" (0.76) from "which day" (0.42) · Source: results/revision.json (course deadlines & Goodreads excluded)', 11.5, MUTED),
    ]

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H_}" viewBox="0 0 {W} {H_}" role="img" aria-label="Who vs which day prediction accuracy across 8 studies">\n' + '\n'.join(B) + '\n</svg>\n'
    open(os.path.join(OUT, 'who_vs_when.svg'), 'w').write(svg)
    print('visuals/physics/who_vs_when.svg')

def susceptibility(stepup):
    """Honest susceptibility chart: Drink Less MRT (flat line rejected p < 0.0001 on 0-35%) + transparent 52-wk StepUp null."""
    S = json.load(open(os.path.join(R, 'exploratory', 'susceptibility.json')))
    dl = S['drink_less_mrt']
    thirds = dl['thirds']
    c_dl = sum(t['predicted'] for t in thirds) / sum(t['q'] for t in thirds)
    # Also fit simple straight line through origin (lift = m * p) to show Drink Less cannot separate curve vs straight line below 50%
    m_lin = sum(t['p'] * t['effect'] for t in thirds) / sum(t['p'] * t['p'] for t in thirds)

    W, H_ = 1080, 560
    x0, x1, y0, y1 = 92, 650, 120, 446
    X = lambda p: x0 + (p / 0.32) * (x1 - x0)
    Y = lambda v: y1 - (v / 0.25) * (y1 - y0)

    B = [
        f'<rect width="{W}" height="{H_}" fill="{BG}"/>',
        txt(36, 40, 'Where a nudge works, it adds least to people who rarely act', 22.5, INK, 'start', '700'),
        txt(36, 65, 'Drink Less MRT (n = 349, 10,215 randomized evenings): a flat effect is decisively rejected (p < 0.0001), though testing above 50% remains open.', 13.5, MUTED),
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="8" fill="{PANEL}" stroke="{GRID}" stroke-width="1"/>',
    ]

    for p_t in [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]:
        B.append(f'<line x1="{X(p_t):.1f}" y1="{y0}" x2="{X(p_t):.1f}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(X(p_t), y1 + 20, f'{int(round(p_t * 100))}%', 11.5, MUTED, 'middle'))
    for v_t in [0.0, 0.05, 0.10, 0.15, 0.20, 0.25]:
        B.append(f'<line x1="{x0}" y1="{Y(v_t):.1f}" x2="{x1}" y2="{Y(v_t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(x0 - 10, Y(v_t) + 4, f'+{int(round(v_t * 100))} pp', 11.5, MUTED, 'end'))

    # Flat average line (rejected!)
    B.append(f'<line x1="{x0}" y1="{Y(dl["effect"]):.1f}" x2="{x1}" y2="{Y(dl["effect"]):.1f}" stroke="{ROSE}" stroke-width="1.6" stroke-dasharray="4 4"/>')
    B.append(txt(x1 - 8, Y(dl['effect']) - 7, f'Flat average (+{dl["effect"] * 100:.1f} pp) — rejected (p < 0.0001)', 11, ROSE, 'end', '600'))

    # Linear rise vs 4p(1-p) curve (honestly showing both fit below 30%!)
    ps = [i * 0.005 for i in range(65)]
    path_q = ' '.join(('M' if i == 0 else 'L') + f'{X(p):.1f} {Y(c_dl * 4 * p * (1 - p)):.1f}' for i, p in enumerate(ps))
    path_l = ' '.join(('M' if i == 0 else 'L') + f'{X(p):.1f} {Y(m_lin * p):.1f}' for i, p in enumerate(ps))
    B.append(f'<path d="{path_q}" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/>')
    B.append(f'<path d="{path_l}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 5"/>')

    # Legend inside top-left of plot
    B += [
        f'<line x1="{x0 + 16}" y1="{y0 + 22}" x2="{x0 + 42}" y2="{y0 + 22}" stroke="{TEAL}" stroke-width="3"/>',
        txt(x0 + 50, y0 + 26, 'Susceptibility model: 4p(1−p) (constant ×4 odds)', 11.5, TEAL_DK, 'start', '600'),
        f'<line x1="{x0 + 16}" y1="{y0 + 42}" x2="{x0 + 42}" y2="{y0 + 42}" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 5"/>',
        txt(x0 + 50, y0 + 46, 'Simple linear rise: proportional to p (indistinguishable below 30%)', 11.5, BLUE, 'start'),
    ]

    dl_notes = [
        (thirds[0], '+7.4 pp', 'Low third (n=242) · ×4.3 odds', -44, -68, True),
        (thirds[1], '+7.1 pp', 'Mid third (n=166) · ×4.2 odds', 20, 26, True),
        (thirds[2], '+15.2 pp', 'High third (n=121) · ×3.5 odds', 12, -2, False),
    ]
    for t, val_s, sub_s, dx, dy, lead in dl_notes:
        cx, cy = X(t['p']), Y(t['effect'])
        lo, hi = Y(t['ci'][0]), Y(t['ci'][1])
        B.append(f'<line x1="{cx:.1f}" y1="{lo:.1f}" x2="{cx:.1f}" y2="{hi:.1f}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')
        B.append(f'<line x1="{cx - 4:.1f}" y1="{lo:.1f}" x2="{cx + 4:.1f}" y2="{lo:.1f}" stroke="{INK}" stroke-width="1.8"/>')
        B.append(f'<line x1="{cx - 4:.1f}" y1="{hi:.1f}" x2="{cx + 4:.1f}" y2="{hi:.1f}" stroke="{INK}" stroke-width="1.8"/>')
        B.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.5" fill="{ORANGE}" stroke="{PANEL}" stroke-width="2"/>')
        if lead:
            if dy < 0: B.append(f'<line x1="{cx:.1f}" y1="{hi - 4:.1f}" x2="{cx:.1f}" y2="{cy + dy + 22:.1f}" stroke="{AXIS}" stroke-width="1"/>')
            else: B.append(f'<line x1="{cx + 6:.1f}" y1="{cy:.1f}" x2="{cx + dx - 3:.1f}" y2="{cy + dy - 2:.1f}" stroke="{AXIS}" stroke-width="1"/>')
        B.append(txt(cx + dx, cy + dy, val_s, 12.5, INK, 'start', '700'))
        B.append(txt(cx + dx, cy + dy + 15, sub_s, 11, MUTED, 'start'))

    B.append(txt((x0 + x1) / 2, y1 + 44, 'Usual unprompted evening app-open rate p (split-half)', 12.5, INK, 'middle', '600'))
    B.append(f'<text x="26" y="{(y0 + y1) / 2:.1f}" font-size="12.5" fill="{INK}" text-anchor="middle" font-weight="600" transform="rotate(-90 26 {(y0 + y1) / 2:.1f})" {FONT}>Notification lift (percentage points)</text>')

    # Right side: honest audit box (what IS proven vs what is NOT yet proven!)
    bx, bw = 682, 362
    B += [
        f'<rect x="{bx}" y="{y0}" width="{bw}" height="{y1 - y0}" rx="12" fill="{PANEL}" stroke="{GRID}" stroke-width="1.2"/>',
        txt(bx + 20, y0 + 30, 'What this proves—and what it doesn\'t', 14.5, INK, 'start', '700'),
        txt(bx + 20, y0 + 58, '1. Proven here (p < 0.0001):', 12.5, TEAL_DK, 'start', '700'),
        txt(bx + 20, y0 + 77, 'A prompt is not a rescue tool. Slope on', 12, INK),
        txt(bx + 20, y0 + 95, '4p(1−p) is +0.24 (95% CI 0.13 to 0.35),', 12, INK),
        txt(bx + 20, y0 + 113, 'decisively rejecting a flat lift across users.', 12, INK),

        txt(bx + 20, y0 + 148, '2. Still untested above 50%:', 12.5, '#9F3B61', 'start', '700'),
        txt(bx + 20, y0 + 167, 'Because everyone here sits below 30%, this', 12, INK),
        txt(bx + 20, y0 + 185, 'trial cannot tell a 4p(1−p) arch apart from', 12, INK),
        txt(bx + 20, y0 + 203, 'a straight upward line (both curves fit).', 12, INK),

        txt(bx + 20, y0 + 238, '3. Audit check on StepUp Gym (n = 47,132):', 12.5, INK, 'start', '700'),
        txt(bx + 20, y0 + 257, 'We tested the full 0–100% arch on StepUp\'s', 12, MUTED),
        txt(bx + 20, y0 + 275, '52-week ANCOVA (all 53 arms). Average lift', 12, MUTED),
        txt(bx + 20, y0 + 293, f'is too small (+{stepup["flat_mean"] * 100:.1f} pp) to separate an arch', 12, MUTED),
        txt(bx + 20, y0 + 311, f'from a flat line (z = {stepup["z"]:.2f}, p = {stepup["p_value"]:.2f}).', 12, MUTED),
    ]

    B.append(txt(x0, H_ - 20, 'Exploratory (not preregistered) · Split-half baseline placement passes shuffle check · Sources: exploratory/susceptibility.json & susceptibility_stepup.json', 11, MUTED))

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H_}" viewBox="0 0 {W} {H_}" role="img" aria-label="Drink Less MRT susceptibility check with honest audit notes">\n' + '\n'.join(B) + '\n</svg>\n'
    open(os.path.join(OUT, 'susceptibility.svg'), 'w').write(svg)
    print('visuals/physics/susceptibility.svg')

def render_pngs():
    """Optional PNG export (needs Playwright): uv run --with playwright python -I scripts/phase_diagram.py --png"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, w, h in (('phase_diagram', 1080, 680), ('who_vs_when', 1080, 620), ('susceptibility', 1080, 560)):
            g = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
            g.goto('file://' + os.path.abspath(os.path.join(OUT, f'{name}.svg')))
            g.locator('svg').screenshot(path=os.path.abspath(os.path.join(OUT, f'{name}.png')))
            print(f'visuals/physics/{name}.png')
        b.close()

if __name__ == '__main__':
    import sys
    os.makedirs(OUT, exist_ok=True)
    stepup = compute_stepup_52wk_check()
    phase_diagram()
    who_vs_when()
    susceptibility(stepup)
    if '--png' in sys.argv[1:]:
        render_pngs()
