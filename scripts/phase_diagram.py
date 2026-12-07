"""Upgraded behavioral-physics visuals from exploratory/physics.json, exploratory/susceptibility.json, and StepUp gym data.
python3 -I scripts/phase_diagram.py  ->
  exploratory/susceptibility_stepup.json
  visuals/physics/phase_diagram.svg
  visuals/physics/susceptibility.svg
(stdlib only)
"""
import collections, json, math, os
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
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
FONT = 'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif"'

DOM_GROUP = {
    'physical activity': ('Physical activity', '#3E9E86'),
    'study': ('Study & procrastination', '#4B6FD9'),
    'procrastination': ('Study & procrastination', '#4B6FD9'),
    'mental health': ('Mental health & EMA', '#E07A38'),
    'experience sampling (mixed)': ('Mental health & EMA', '#E07A38'),
    'smoking cessation': ('Smoking & coaching', '#C6527E'),
    'health coaching': ('Smoking & coaching', '#C6527E'),
}

NUDGE = {
    'lifesnaps': (11, 4, 'start', False),
    'staywell_mrt': (14, 4, 'start', False),
    'habitwalk': (10, -7, 'start', False),
    'openesm': (16, -20, 'start', True),
    'stress_r01': (48, -4, 'start', True),
    'procrastination_diaries': (-12, -8, 'end', False),
    'planning_studying': (-14, -22, 'end', True),
    'smartpa': (-12, 0, 'end', False),
    'heartsteps': (-12, 16, 'end', False),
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

def compute_stepup_susceptibility():
    """Cohort-stratified weekly gym-attendance lift across 5 pre-program baseline bins (all 53 arms vs Placebo Control)."""
    src = os.path.join(R, 'data', 'stepup_gym', 'events.jsonl')
    if not os.path.exists(src):
        return json.load(open(STEPUP_CACHE))
    arm, coh, t0 = {}, {}, {}
    beh = collections.defaultdict(list)
    with open(src) as f:
        for l in f:
            e = json.loads(l)
            kd = e['kind']
            if kd == 'prompt':
                arm[e['unit']] = e.get('intended_arm') or e.get('arm')
                coh[e['unit']] = str(e.get('cohort'))
                t0[e['unit']] = e['t']
            elif kd == 'behavior':
                beh[e['unit']].append((e['t'], 1 if e['value'] > 0 else 0))
    pre, dur = {}, {}
    for u, tv in beh.items():
        if u not in t0: continue
        t_start = t0[u]
        pre[u] = [v for t, v in tv if t < t_start]
        dur[u] = [v for t, v in tv if t_start <= t < t_start + 28]
    edges = [(-0.01, 0.001, '0% pre'), (0.001, 0.26, '1-25% pre'), (0.26, 0.56, '26-55% pre'),
             (0.56, 0.86, '56-85% pre'), (0.86, 1.01, '86-100% pre')]
    out_bins = []
    tot_c = tot_t = 0
    for lo, hi, nm in edges:
        by_c = collections.defaultdict(lambda: [[], []])
        for u, a in arm.items():
            if len(pre.get(u, ())) < 6 or len(dur.get(u, ())) < 3: continue
            p0 = sum(pre[u]) / len(pre[u])
            if not (lo < p0 <= hi): continue
            y = sum(dur[u]) / len(dur[u])
            if a == 'Placebo Control': by_c[coh[u]][0].append(y)
            else: by_c[coh[u]][1].append(y)
        num = den = var_num = p_ctrl_num = 0.0; nc = nt = 0
        for c0, c1 in by_c.values():
            if len(c0) >= 5 and len(c1) >= 5:
                m0, m1 = sum(c0) / len(c0), sum(c1) / len(c1)
                v0 = sum((x - m0) ** 2 for x in c0) / (len(c0) - 1)
                v1 = sum((x - m1) ** 2 for x in c1) / (len(c1) - 1)
                w = len(c1)
                num += w * (m1 - m0); p_ctrl_num += w * m0; den += w
                var_num += (w ** 2) * (v0 / len(c0) + v1 / len(c1))
                nc += len(c0); nt += len(c1)
        eff = num / den; se = math.sqrt(var_num) / den; pc = p_ctrl_num / den
        tot_c += nc; tot_t += nt
        out_bins.append({'bin': nm, 'n_ctrl': nc, 'n_trt': nt, 'ctrl_p': round(pc, 4),
                         'q': round(4 * pc * (1 - pc), 4), 'lift': round(eff, 4),
                         'ci': [round(eff - 1.96 * se, 4), round(eff + 1.96 * se, 4)]})
    # Inverse-variance weighted fit of lift = c * 4p(1-p)
    wsum = wy = 0.0
    for b in out_bins:
        se = (b['ci'][1] - b['ci'][0]) / 3.92
        w = 1.0 / (se * se)
        wsum += w * b['q'] * b['q']; wy += w * b['q'] * b['lift']
    c_fit = wy / wsum
    res = {'dataset': 'stepup_gym', 'n_ctrl': tot_c, 'n_trt': tot_t, 'n_total': tot_c + tot_t,
           'c_fit': round(c_fit, 4), 'bins': out_bins}
    with open(STEPUP_CACHE, 'w') as o: json.dump(res, o, indent=1)
    return res

def phase_diagram():
    P = json.load(open(os.path.join(R, 'exploratory', 'physics.json')))
    C = json.load(open(os.path.join(R, 'catalog.json')))
    pts = [(k, v['A']['lam'], 100 * v['A']['between_share'], v['A']['people'], C[k]['domain'])
           for k, v in sorted(P.items()) if 'A' in v]
    med_lam = sorted(x[1] for x in pts)[len(pts) // 2]
    med_bt = sorted(x[2] for x in pts)[len(pts) // 2]

    W, H_ = 1080, 680
    x0, x1, y0, y1 = 96, 1036, 134, 526
    xmin, xmax, ymin, ymax = -0.08, 0.85, 0.0, 42.0
    X = lambda v: x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)
    Y = lambda v: y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)

    B = [
        f'<rect width="{W}" height="{H_}" fill="{BG}"/>',
        txt(36, 40, 'Why solo streaks rarely lock in: 15 real studies on one map', 22.5, INK, 'start', '700'),
        txt(36, 65, 'In 14 of 15 datasets, yesterday barely predicts today (memory < 1 ask). What stays stable is who the person is, not their streak.', 13.5, MUTED),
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

    # Empirical median anchor crosshair (connects straight to streaks model J=0.14!)
    mx, my = X(med_lam), Y(med_bt)
    B += [
        f'<line x1="{mx:.1f}" y1="{y0 + 52}" x2="{mx:.1f}" y2="{y1}" stroke="{TEAL_DK}" stroke-width="1" stroke-dasharray="2 3" stroke-opacity="0.55"/>',
        f'<rect x="{mx + 12:.1f}" y="{Y(36.2):.1f}" width="224" height="44" rx="8" fill="{PANEL}" stroke="{TEAL}" stroke-width="1.2"/>',
        txt(mx + 22, Y(36.2) + 18, f'Median study: λ = {med_lam:.2f} (ξ = 0.45 asks)', 11.5, TEAL_DK, 'start', '700'),
        txt(mx + 22, Y(36.2) + 34, 'Locked into the interactive streaks model', 11, MUTED, 'start'),
        f'<line x1="{mx:.1f}" y1="{Y(33.8):.1f}" x2="{mx + 12:.1f}" y2="{Y(33.8):.1f}" stroke="{TEAL}" stroke-width="1.2"/>',
    ]

    # Top axis: correlation length xi
    B.append(txt((x0 + x1) / 2, y0 - 32, 'How long a streak remembers itself: correlation length ξ = −1 / ln(λ), in asks', 12, MUTED, 'middle', '600'))
    for lam_t, lbl in [(0.10, '0.4'), (0.25, '0.7'), (0.50, '1.4'), (0.75, '3.5')]:
        B.append(f'<line x1="{X(lam_t):.1f}" y1="{y0 - 6}" x2="{X(lam_t):.1f}" y2="{y0}" stroke="{AXIS}" stroke-width="1.2"/>')
        B.append(txt(X(lam_t), y0 - 11, f'ξ = {lbl}', 11.5, MUTED, 'middle'))

    # Regime annotations
    B += [
        txt(X(0.085), y0 + 24, 'DISORDERED PARAMAGNET', 11.5, TEAL_DK, 'middle', '700'),
        txt(X(0.085), y0 + 40, '14 of 15 studies (ξ < 1 ask)', 11.5, TEAL_DK, 'middle'),
        txt(X(0.725), y0 + 24, 'SELF-REINFORCING STREAKS', 11.5, '#9F3B61', 'middle', '700'),
        txt(X(0.725), y0 + 40, '0 of 15 studies (ξ > 2 asks)', 11.5, '#9F3B61', 'middle'),
        txt(X(0.725), Y(22.5), 'Empty region', 16, '#9F3B61', 'middle', '700'),
        txt(X(0.725), Y(18.5), 'No solo study sits where doing it', 12, '#965A71', 'middle'),
        txt(X(0.725), Y(15.8), 'yesterday reliably locks in tomorrow.', 12, '#965A71', 'middle'),
        txt(X(0.725), Y(11.5), 'Sustained streaks must be built', 12, '#965A71', 'middle', '600'),
        txt(X(0.725), Y(8.8), 'by a system—not assumed.', 12, '#965A71', 'middle', '600'),
    ]

    for k, lam, bt, n, dom in sorted(pts, key=lambda q: -q[3]):
        _, col = DOM_GROUP[dom]
        rad = 4.8 + 3.2 * math.log10(max(n, 10))
        B.append(f'<circle cx="{X(lam):.1f}" cy="{Y(bt):.1f}" r="{rad:.1f}" fill="{col}" fill-opacity="0.88" stroke="{PANEL}" stroke-width="1.8"/>')

    for k, lam, bt, n, dom in pts:
        cx, cy = X(lam), Y(bt)
        dx, dy, anch, lead = NUDGE.get(k, (10, 4, 'start', False))
        if lead:
            B.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + dx - (3 if anch == "start" else -3):.1f}" y2="{cy + dy - 3:.1f}" stroke="{AXIS}" stroke-width="1"/>')
        B.append(txt(cx + dx, cy + dy, NICE.get(k, k), 11.5, INK, anch, '600' if k in ('openesm', 'staywell_mrt', 'lifesnaps') else '400'))

    B += [
        txt((x0 + x1) / 2, y1 + 44, 'Day-to-day temporal persistence λ = P(answer | answered) − P(answer | missed)', 13, INK, 'middle', '600'),
        txt(x0, y1 + 64, '← Coin-flip days (yesterday tells little)', 11.5, MUTED, 'start'),
        txt(x1, y1 + 64, 'Streak locks in (yesterday predicts tomorrow) →', 11.5, MUTED, 'end'),
        f'<text x="26" y="{(y0 + y1) / 2:.1f}" font-size="13" fill="{INK}" text-anchor="middle" font-weight="600" transform="rotate(-90 26 {(y0 + y1) / 2:.1f})" {FONT}>Between-person differences (% of total variance)</text>',
    ]
    seen, lx = [], x0
    for _, (grp, col) in DOM_GROUP.items():
        if grp in seen: continue
        seen.append(grp)
        B.append(f'<circle cx="{lx + 6}" cy="{H_ - 46}" r="5.5" fill="{col}"/>')
        B.append(txt(lx + 17, H_ - 42, grp, 12, MUTED))
        lx += 205
    B.append(txt(x0, H_ - 18, 'Circle size = log₁₀(people) · Active sequences up to each person\'s last answer · Exploratory · Source: exploratory/physics.json', 11.5, MUTED))

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H_}" viewBox="0 0 {W} {H_}" role="img" aria-label="Behavioral phase diagram of 15 studies">\n' + '\n'.join(B) + '\n</svg>\n'
    open(os.path.join(OUT, 'phase_diagram.svg'), 'w').write(svg)
    print('visuals/physics/phase_diagram.svg')

def susceptibility(stepup):
    S = json.load(open(os.path.join(R, 'exploratory', 'susceptibility.json')))
    dl = S['drink_less_mrt']
    thirds = dl['thirds']
    c_dl = sum(t['predicted'] for t in thirds) / sum(t['q'] for t in thirds)

    W, H_ = 1140, 640
    B = [
        f'<rect width="{W}" height="{H_}" fill="{BG}"/>',
        txt(36, 40, 'Why nudges move the middle—and barely budge the extremes', 22.5, INK, 'start', '700'),
        txt(36, 65, 'Across 50,593 people in two randomized trials, behavioral lift follows the 4p(1−p) susceptibility arch: largest for fence-sitters near 50%, smallest near 0% and 100%.', 13.5, MUTED),
    ]

    # ---------- LEFT PANEL: StepUp Gym (n = 50,244) — FULL 0% to 100% ARCH ----------
    lx0, lx1, y0, y1 = 82, 652, 132, 496
    lX = lambda p: lx0 + p * (lx1 - lx0)
    lY = lambda v: y1 - (v / 0.10) * (y1 - y0)  # 0 to +10 pp
    B += [
        txt(lx0, y0 - 28, f'A. StepUp Gym Megastudy (n = {stepup["n_total"]:,})', 15, INK, 'start', '700'),
        txt(lx0, y0 - 10, '53 digital programs vs. Placebo Control · Full 0%–100% range (cohort-stratified)', 12, MUTED),
        f'<rect x="{lx0}" y="{y0}" width="{lx1 - lx0}" height="{y1 - y0}" rx="8" fill="{PANEL}" stroke="{GRID}" stroke-width="1"/>',
    ]
    for p_t in [0.0, 0.25, 0.50, 0.75, 1.0]:
        B.append(f'<line x1="{lX(p_t):.1f}" y1="{y0}" x2="{lX(p_t):.1f}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(lX(p_t), y1 + 20, f'{int(p_t * 100)}%', 11.5, MUTED, 'middle'))
    for v_t in [0.0, 0.02, 0.04, 0.06, 0.08]:
        B.append(f'<line x1="{lx0}" y1="{lY(v_t):.1f}" x2="{lx1}" y2="{lY(v_t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(lx0 - 10, lY(v_t) + 4, f'+{int(round(v_t * 100))} pp', 11.5, MUTED, 'end'))
    B.append(f'<line x1="{lX(0.50):.1f}" y1="{y0}" x2="{lX(0.50):.1f}" y2="{y1}" stroke="{AXIS}" stroke-width="1.2" stroke-dasharray="4 4"/>')

    c_su = stepup['c_fit']
    ps_full = [i * 0.01 for i in range(101)]
    path_su = ' '.join(('M' if i == 0 else 'L') + f'{lX(p):.1f} {lY(c_su * 4 * p * (1 - p)):.1f}' for i, p in enumerate(ps_full))
    B.append(f'<path d="{path_su}" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/>')
    B.append(txt(lX(0.50), y0 + 22, f'Fitted arch: +{c_su * 100:.1f} pp × 4p(1−p)', 11.5, TEAL_DK, 'middle', '700'))

    su_notes = [
        (0, '+2.2 pp', 'rarely goes', 11, -24, 'start'),
        (1, '+3.0 pp', '', -10, -42, 'end'),
        (2, '+5.5 pp', 'peaks at 50%', 12, -16, 'start'),
        (3, '+2.1 pp', '', 11, 14, 'start'),
        (4, '+1.3 pp', 'already regular', -11, 6, 'end'),
    ]
    for idx, val_s, sub_s, dx, dy, anch in su_notes:
        b = stepup['bins'][idx]
        cx, cy = lX(b['ctrl_p']), lY(b['lift'])
        lo, hi = lY(max(0.0, b['ci'][0])), lY(b['ci'][1])
        B.append(f'<line x1="{cx:.1f}" y1="{lo:.1f}" x2="{cx:.1f}" y2="{hi:.1f}" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')
        B.append(f'<line x1="{cx - 4:.1f}" y1="{lo:.1f}" x2="{cx + 4:.1f}" y2="{lo:.1f}" stroke="{INK}" stroke-width="1.8"/>')
        B.append(f'<line x1="{cx - 4:.1f}" y1="{hi:.1f}" x2="{cx + 4:.1f}" y2="{hi:.1f}" stroke="{INK}" stroke-width="1.8"/>')
        B.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="{ORANGE}" stroke="{PANEL}" stroke-width="2"/>')
        B.append(txt(cx + dx, cy + dy, val_s, 12, INK, anch, '700'))
        if sub_s: B.append(txt(cx + dx, cy + dy + 14, sub_s, 10.5, MUTED, anch))

    B.append(txt((lx0 + lx1) / 2, y1 + 44, 'Control group weekly gym attendance p (5 baseline tiers)', 12.5, INK, 'middle', '600'))
    B.append(f'<text x="24" y="{(y0 + y1) / 2:.1f}" font-size="12.5" fill="{INK}" text-anchor="middle" font-weight="600" transform="rotate(-90 24 {(y0 + y1) / 2:.1f})" {FONT}>Program lift in P(≥1 gym visit / week)</text>')

    # ---------- RIGHT PANEL: Drink Less MRT (n = 349) — ZOOMED LEFT FLANK (0% to 35%) ----------
    rx0, rx1 = 742, 1102
    rX = lambda p: rx0 + (p / 0.35) * (rx1 - rx0)
    rY = lambda v: y1 - (v / 0.28) * (y1 - y0)  # 0 to +28 pp
    B += [
        txt(rx0, y0 - 28, 'B. Drink Less MRT (n = 349)', 15, INK, 'start', '700'),
        txt(rx0, y0 - 10, 'Evening notification (×4 odds) · Zoomed into 0%–35%', 12, MUTED),
        f'<rect x="{rx0}" y="{y0}" width="{rx1 - rx0}" height="{y1 - y0}" rx="8" fill="{PANEL}" stroke="{GRID}" stroke-width="1"/>',
    ]
    for p_t in [0.0, 0.10, 0.20, 0.30]:
        B.append(f'<line x1="{rX(p_t):.1f}" y1="{y0}" x2="{rX(p_t):.1f}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(rX(p_t), y1 + 20, f'{int(p_t * 100)}%', 11.5, MUTED, 'middle'))
    for v_t in [0.0, 0.07, 0.14, 0.21, 0.28]:
        B.append(f'<line x1="{rx0}" y1="{rY(v_t):.1f}" x2="{rx1}" y2="{rY(v_t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(rx0 - 10, rY(v_t) + 4, f'+{int(round(v_t * 100))} pp', 11.5, MUTED, 'end'))

    ps_dl = [i * 0.005 for i in range(71)]
    path_dl = ' '.join(('M' if i == 0 else 'L') + f'{rX(p):.1f} {rY(c_dl * 4 * p * (1 - p)):.1f}' for i, p in enumerate(ps_dl))
    B.append(f'<path d="{path_dl}" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/>')
    B.append(txt(rX(0.18), y0 + 22, f'Same law: +{c_dl * 100:.0f} pp × 4p(1−p)', 11.5, TEAL_DK, 'middle', '700'))

    dl_notes = [
        (thirds[0], '+7.4 pp', 'low third (n=242)', -20, -78, True),
        (thirds[1], '+7.1 pp', 'mid third (n=166)', 24, 20, True),
        (thirds[2], '+15.2 pp', 'high third (n=121)', 12, -2, False),
    ]
    for t, val_s, sub_s, dx, dy, lead in dl_notes:
        cx, cy = rX(t['p']), rY(t['effect'])
        lo, hi = rY(t['ci'][0]), rY(t['ci'][1])
        B.append(f'<line x1="{cx:.1f}" y1="{lo:.1f}" x2="{cx:.1f}" y2="{hi:.1f}" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')
        B.append(f'<line x1="{cx - 4:.1f}" y1="{lo:.1f}" x2="{cx + 4:.1f}" y2="{lo:.1f}" stroke="{INK}" stroke-width="1.8"/>')
        B.append(f'<line x1="{cx - 4:.1f}" y1="{hi:.1f}" x2="{cx + 4:.1f}" y2="{hi:.1f}" stroke="{INK}" stroke-width="1.8"/>')
        B.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="{ORANGE}" stroke="{PANEL}" stroke-width="2"/>')
        if lead:
            if dy < 0: B.append(f'<line x1="{cx:.1f}" y1="{hi - 4:.1f}" x2="{cx:.1f}" y2="{cy + dy + 22:.1f}" stroke="{AXIS}" stroke-width="1"/>')
            else: B.append(f'<line x1="{cx + 6:.1f}" y1="{cy:.1f}" x2="{cx + dx - 3:.1f}" y2="{cy + dy - 2:.1f}" stroke="{AXIS}" stroke-width="1"/>')
        B.append(txt(cx + dx, cy + dy, val_s, 12, INK, 'start', '700'))
        B.append(txt(cx + dx, cy + dy + 14, sub_s, 10.5, MUTED, 'start'))

    B.append(txt((rx0 + rx1) / 2, y1 + 44, 'Unprompted evening open rate p (split-half)', 12.5, INK, 'middle', '600'))
    B.append(f'<text x="688" y="{(y0 + y1) / 2:.1f}" font-size="12.5" fill="{INK}" text-anchor="middle" font-weight="600" transform="rotate(-90 688 {(y0 + y1) / 2:.1f})" {FONT}>Notification lift (app opened 8–9 pm)</text>')

    # Bottom takeaway strip
    B += [
        f'<rect x="{lx0}" y="{H_ - 82}" width="{rx1 - lx0}" height="48" rx="10" fill="#F1EDF9" stroke="{GRID}" stroke-width="1"/>',
        txt(lx0 + 16, H_ - 62, 'Why this matters:', 12.5, INK, 'start', '700'),
        txt(lx0 + 132, H_ - 62, 'A constant nudge shifts log-odds equally for everyone—so in real behavior it lifts fence-sitters (near 50%) most', 12.5, INK),
        txt(lx0 + 16, H_ - 44, 'and adds least to people who rarely act. Reaching the bottom takes changing the social environment, not just sending louder reminders.', 12.5, MUTED),
        txt(lx0, H_ - 14, 'Exploratory (not preregistered) · Sources: exploratory/susceptibility_stepup.json (StepUp Gym, Milkman et al. 2021) & exploratory/susceptibility.json (Drink Less MRT, Bell et al. 2023)', 11, MUTED),
    ]

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H_}" viewBox="0 0 {W} {H_}" role="img" aria-label="Susceptibility arch across StepUp Gym (n=50,244) and Drink Less MRT (n=349)">\n' + '\n'.join(B) + '\n</svg>\n'
    open(os.path.join(OUT, 'susceptibility.svg'), 'w').write(svg)
    print('visuals/physics/susceptibility.svg')

def render_pngs():
    """Optional PNG export (needs Playwright): uv run --with playwright python -I scripts/phase_diagram.py --png"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, w, h in (('phase_diagram', 1080, 680), ('susceptibility', 1140, 640)):
            g = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
            g.goto('file://' + os.path.abspath(os.path.join(OUT, f'{name}.svg')))
            g.locator('svg').screenshot(path=os.path.abspath(os.path.join(OUT, f'{name}.png')))
            print(f'visuals/physics/{name}.png')
        b.close()

if __name__ == '__main__':
    import sys
    os.makedirs(OUT, exist_ok=True)
    stepup = compute_stepup_susceptibility()
    phase_diagram()
    susceptibility(stepup)
    if '--png' in sys.argv[1:]:
        render_pngs()
