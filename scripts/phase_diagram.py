"""Static behavioral-physics visuals from exploratory/physics.json and exploratory/susceptibility.json.
python3 -I scripts/phase_diagram.py  ->  visuals/physics/phase_diagram.svg, visuals/physics/susceptibility.svg   (stdlib only)
"""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
OUT = os.path.join(R, 'visuals', 'physics')

BG = '#FBF9FF'
PANEL = '#FFFFFF'
INK = '#2A2342'
MUTED = '#6B6485'
GRID = '#E7E1F3'
AXIS = '#B8AFCE'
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

# Clean manual label positions (dx, dy, anchor, leader) so no two labels collide
NUDGE = {
    'lifesnaps': (11, 4, 'start', False),
    'staywell_mrt': (14, 4, 'start', False),
    'habitwalk': (10, -7, 'start', False),
    'openesm': (16, -18, 'start', True),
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
    'habitwalk': 'HabitWalk',
    'heartsteps': 'HeartSteps',
    'leichter_leben': 'Leichter Leben',
    'lifesnaps': 'LifeSnaps',
    'openesm': 'OpenESM (n=3,844)',
    'planning_studying': 'Planning & Study',
    'pmdata': 'PMData',
    'procrastination_diaries': 'Study Diaries',
    'procrastination_phone': 'Phone Procrast.',
    'smartpa': 'SmartPA',
    'smoking_lapse_ema': 'Smoking Lapse',
    'staywell_mrt': 'StayWell MRT',
    'stress_r01': 'Stress R01',
    'uic': 'UIC Coaching',
    'wealth_ema': 'Wealth EMA',
}

esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def txt(x, y, s, size=12.5, fill=INK, anchor='start', weight='400'):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{esc(s)}</text>'

def phase_diagram():
    P = json.load(open(os.path.join(R, 'exploratory', 'physics.json')))
    C = json.load(open(os.path.join(R, 'catalog.json')))
    pts = [(k, v['A']['lam'], 100 * v['A']['between_share'], v['A']['people'], C[k]['domain'])
           for k, v in sorted(P.items()) if 'A' in v]

    W, H_ = 1040, 640
    x0, x1, y0, y1 = 92, 996, 126, 518
    xmin, xmax, ymin, ymax = -0.08, 0.85, 0.0, 42.0
    X = lambda v: x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)
    Y = lambda v: y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)

    B = [
        f'<rect width="{W}" height="{H_}" fill="{BG}"/>',
        txt(36, 40, 'The behavioral phase diagram: 15 public studies', 22, INK, 'start', '700'),
        txt(36, 64, 'Real answer sequences sit deep in the paramagnetic regime (weak day-to-day memory, strong differences between people)', 13.5, MUTED),
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="8" fill="{PANEL}" stroke="{GRID}" stroke-width="1"/>',
        # Regime shadings
        f'<rect x="{X(xmin):.1f}" y="{y0}" width="{X(0.25) - X(xmin):.1f}" height="{y1 - y0}" fill="#6FCFB4" fill-opacity="0.12"/>',
        f'<rect x="{X(0.60):.1f}" y="{y0}" width="{X(xmax) - X(0.60):.1f}" height="{y1 - y0}" fill="#F7BFCB" fill-opacity="0.18"/>',
        f'<line x1="{X(0.25):.1f}" y1="{y0}" x2="{X(0.25):.1f}" y2="{y1}" stroke="#3E9E86" stroke-width="1.5" stroke-dasharray="5 5"/>',
        f'<line x1="{X(0.60):.1f}" y1="{y0}" x2="{X(0.60):.1f}" y2="{y1}" stroke="#C6527E" stroke-width="1.5" stroke-dasharray="5 5"/>',
    ]

    # Grid & axes
    for t in [0.0, 0.2, 0.4, 0.6, 0.8]:
        B.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(X(t), y1 + 22, f'{t:.1f}', 12, MUTED, 'middle'))
    for t in [0, 10, 20, 30, 40]:
        B.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="{x1}" y2="{Y(t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(x0 - 12, Y(t) + 4, f'{t}%', 12, MUTED, 'end'))
    B.append(f'<line x1="{X(0):.1f}" y1="{y0}" x2="{X(0):.1f}" y2="{y1}" stroke="{AXIS}" stroke-width="1.2"/>')

    # Top axis: correlation length xi = -1 / ln(lambda)
    B.append(txt((x0 + x1) / 2, y0 - 30, 'Correlation length ξ = −1 / ln(λ), in asks', 12, MUTED, 'middle', '600'))
    for lam_t, lbl in [(0.10, '0.4'), (0.25, '0.7'), (0.50, '1.4'), (0.75, '3.5')]:
        B.append(f'<line x1="{X(lam_t):.1f}" y1="{y0 - 6}" x2="{X(lam_t):.1f}" y2="{y0}" stroke="{AXIS}" stroke-width="1.2"/>')
        B.append(txt(X(lam_t), y0 - 11, f'ξ = {lbl}', 11.5, MUTED, 'middle'))

    # Regime annotations
    B += [
        txt(X(0.085), y0 + 24, 'DISORDERED PARAMAGNET', 11.5, '#2B7A66', 'middle', '700'),
        txt(X(0.085), y0 + 40, '14 of 15 studies (ξ < 1 ask)', 11.5, '#2B7A66', 'middle'),
        txt(X(0.725), y0 + 24, 'SELF-REINFORCING STREAKS', 11.5, '#9F3B61', 'middle', '700'),
        txt(X(0.725), y0 + 40, '0 of 15 studies (ξ > 2 asks)', 11.5, '#9F3B61', 'middle'),
        txt(X(0.725), Y(21), 'Empty region', 15, '#B86E89', 'middle', '600'),
        txt(X(0.725), Y(17.5), 'No dataset sits where yesterday\'s', 12, '#A56A80', 'middle'),
        txt(X(0.725), Y(14.8), 'action reliably locks in tomorrow\'s.', 12, '#A56A80', 'middle'),
    ]

    # Plot points (largest first so small dots sit cleanly on top)
    for k, lam, bt, n, dom in sorted(pts, key=lambda q: -q[3]):
        _, col = DOM_GROUP[dom]
        rad = 4.5 + 3.2 * math.log10(max(n, 10))
        cx, cy = X(lam), Y(bt)
        B.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.1f}" fill="{col}" fill-opacity="0.86" stroke="{PANEL}" stroke-width="1.8"/>')

    # Labels (with crisp leader lines for dense cluster points)
    for k, lam, bt, n, dom in pts:
        cx, cy = X(lam), Y(bt)
        dx, dy, anch, lead = NUDGE.get(k, (10, 4, 'start', False))
        if lead:
            B.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + dx - (3 if anch == "start" else -3):.1f}" y2="{cy + dy - 3:.1f}" stroke="{AXIS}" stroke-width="1"/>')
        B.append(txt(cx + dx, cy + dy, NICE.get(k, k), 11.5, INK, anch, '600' if k in ('openesm', 'staywell_mrt', 'lifesnaps') else '400'))

    # Axis titles & legend
    B += [
        txt((x0 + x1) / 2, y1 + 46, 'Day-to-day temporal persistence λ = P(answer | answered) − P(answer | missed)', 13, INK, 'middle', '600'),
        f'<text x="26" y="{(y0 + y1) / 2:.1f}" font-size="13" fill="{INK}" text-anchor="middle" font-weight="600" transform="rotate(-90 26 {(y0 + y1) / 2:.1f})" {FONT}>Between-person field variance (% of total)</text>',
    ]
    seen, lx = [], x0
    for _, (grp, col) in DOM_GROUP.items():
        if grp in seen: continue
        seen.append(grp)
        B.append(f'<circle cx="{lx + 6}" cy="{H_ - 44}" r="5.5" fill="{col}"/>')
        B.append(txt(lx + 17, H_ - 40, grp, 12, MUTED))
        lx += 196
    B.append(txt(x0, H_ - 16, 'Circle size scales with log₁₀(people) · Active sequences up to last answer · Source: exploratory/physics.json', 11.5, MUTED))

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H_}" viewBox="0 0 {W} {H_}" role="img" aria-label="Behavioral phase diagram of 15 studies">\n' + '\n'.join(B) + '\n</svg>\n'
    open(os.path.join(OUT, 'phase_diagram.svg'), 'w').write(svg)
    print('visuals/physics/phase_diagram.svg')

def susceptibility():
    S = json.load(open(os.path.join(R, 'exploratory', 'susceptibility.json')))
    dl = S['drink_less_mrt']
    thirds = dl['thirds']
    # Exact linear-response proportionality from exploratory/susceptibility.json: predicted = c * 4p(1-p)
    c_lin = sum(t['predicted'] for t in thirds) / sum(t['q'] for t in thirds)
    lift = lambda p: c_lin * 4.0 * p * (1.0 - p)

    W, H_ = 1040, 560
    x0, x1, y0, y1 = 92, 996, 108, 464
    xmin, xmax, ymin, ymax = 0.0, 1.0, 0.0, 0.32
    X = lambda v: x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)
    Y = lambda v: y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)

    B = [
        f'<rect width="{W}" height="{H_}" fill="{BG}"/>',
        txt(36, 40, 'Linear-response susceptibility: why nudges add least at the bottom', 22, INK, 'start', '700'),
        txt(36, 64, 'A constant field push scales lift as χ(p) ∝ 4p(1−p): largest near 50%, smallest where people rarely act (Drink Less MRT, n = 349)', 13.5, MUTED),
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="8" fill="{PANEL}" stroke="{GRID}" stroke-width="1"/>',
        # Untested right half p > 0.50
        f'<rect x="{X(0.50):.1f}" y="{y0}" width="{X(1.0) - X(0.50):.1f}" height="{y1 - y0}" fill="#E4DDF3" fill-opacity="0.35"/>',
        f'<line x1="{X(0.50):.1f}" y1="{y0}" x2="{X(0.50):.1f}" y2="{y1}" stroke="{AXIS}" stroke-width="1.4" stroke-dasharray="5 5"/>',
    ]

    for t in [0.0, 0.2, 0.4, 0.5, 0.6, 0.8, 1.0]:
        B.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(X(t), y1 + 22, f'{int(round(t * 100))}%', 12, MUTED, 'middle'))
    for t in [0.0, 0.10, 0.20, 0.30]:
        B.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="{x1}" y2="{Y(t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        B.append(txt(x0 - 12, Y(t) + 4, f'+{int(round(t * 100))} pp', 12, MUTED, 'end'))

    # Solid linear-response curve on tested range (p <= 0.50), dashed on untested (p > 0.50)
    def curve(ps):
        return ' '.join(('M' if i == 0 else 'L') + f'{X(p):.1f} {Y(lift(p)):.1f}' for i, p in enumerate(ps))
    p_left = [i * 0.005 for i in range(101)]
    p_right = [0.50 + i * 0.005 for i in range(101)]
    B.append(f'<path d="{curve(p_left)}" fill="none" stroke="#3E9E86" stroke-width="3" stroke-linecap="round"/>')
    B.append(f'<path d="{curve(p_right)}" fill="none" stroke="#3E9E86" stroke-width="2.5" stroke-dasharray="7 6" stroke-opacity="0.75"/>')

    # Observed Drink Less thirds + 95% CIs (with clean non-overlapping callouts)
    callouts = [
        (thirds[0], 'Low third (n=242): +7.4 pp', 'log-odds +1.45', -22, -108, True),
        (thirds[1], 'Middle third (n=166): +7.1 pp', 'log-odds +1.43', 38, 20, True),
        (thirds[2], 'High third (n=121): +15.2 pp', 'log-odds +1.25', 18, 6, False),
    ]
    for t, l1, l2, dx, dy, lead in callouts:
        cx, cy, lo, hi = X(t['p']), Y(t['effect']), Y(t['ci'][0]), Y(t['ci'][1])
        B.append(f'<line x1="{cx:.1f}" y1="{lo:.1f}" x2="{cx:.1f}" y2="{hi:.1f}" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')
        B.append(f'<line x1="{cx - 5:.1f}" y1="{lo:.1f}" x2="{cx + 5:.1f}" y2="{lo:.1f}" stroke="{INK}" stroke-width="2"/>')
        B.append(f'<line x1="{cx - 5:.1f}" y1="{hi:.1f}" x2="{cx + 5:.1f}" y2="{hi:.1f}" stroke="{INK}" stroke-width="2"/>')
        B.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.5" fill="#E07A38" stroke="{PANEL}" stroke-width="2"/>')
        if lead:
            if dy < 0:
                B.append(f'<line x1="{cx:.1f}" y1="{hi - 4:.1f}" x2="{cx:.1f}" y2="{cy + dy + 22:.1f}" stroke="{AXIS}" stroke-width="1"/>')
            else:
                B.append(f'<line x1="{cx + 6:.1f}" y1="{cy:.1f}" x2="{cx + dx - 4:.1f}" y2="{cy + dy - 2:.1f}" stroke="{AXIS}" stroke-width="1"/>')
        B.append(txt(cx + dx, cy + dy, l1, 12, INK, 'start', '600'))
        B.append(txt(cx + dx, cy + dy + 15, l2, 11, MUTED, 'start'))

    # Annotations
    B += [
        txt(X(0.25), y0 + 26, 'TESTED RANGE (Drink Less MRT)', 11.5, '#2B7A66', 'middle', '700'),
        txt(X(0.75), y0 + 26, 'UNTESTED BY THIS TRIAL', 11.5, MUTED, 'middle', '700'),
        txt(X(0.75), y0 + 44, 'Everyone in Drink Less acts under 50% at baseline;', 11.5, MUTED, 'middle'),
        txt(X(0.75), y0 + 60, 'confirming the drop above 50% needs a higher-rate MRT.', 11.5, MUTED, 'middle'),
        txt(X(0.47), Y(lift(0.47)) - 14, f'Linear-response prediction: {c_lin:.2f} × 4p(1−p)', 12, '#2B7A66', 'end', '600'),
        txt((x0 + x1) / 2, y1 + 48, 'Person\'s usual unprompted action rate p (estimated on split half)', 13, INK, 'middle', '600'),
        f'<text x="26" y="{(y0 + y1) / 2:.1f}" font-size="13" fill="{INK}" text-anchor="middle" font-weight="600" transform="rotate(-90 26 {(y0 + y1) / 2:.1f})" {FONT}>Prompt lift in probability (percentage points)</text>',
        txt(x0, H_ - 20, 'Exploratory analysis (not preregistered) · Split-half baseline placement passes shuffle check · Source: exploratory/susceptibility.json', 11.5, MUTED),
    ]

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H_}" viewBox="0 0 {W} {H_}" role="img" aria-label="Prompt susceptibility curve vs Drink Less MRT thirds">\n' + '\n'.join(B) + '\n</svg>\n'
    open(os.path.join(OUT, 'susceptibility.svg'), 'w').write(svg)
    print('visuals/physics/susceptibility.svg')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    phase_diagram()
    susceptibility()
