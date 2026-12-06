"""Figures for PAPER.md, as SVG (stdlib only):  python3 -I scripts/figures.py  -> paper/fig*.svg
PNG copies for GitHub and phones:  node scripts/figures_png.js  (needs Playwright)
Numbers: literature figures are typed in below with their source; Figure 5 is read from synthesis.json."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); OUT = os.path.join(R, 'paper')
BLUE, ORANGE, INK, MUTED, GRID, SURF = '#257de0', '#f47230', '#191919', '#666666', '#e6e6e6', '#ffffff'
FONT = 'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif"'
esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;')

def text(x, y, s, size=13, fill=INK, anchor='start', weight='400'):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{esc(s)}</text>'

def frame(w, h, title, sub, body):
    return '\n'.join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">',
                      f'<rect width="{w}" height="{h}" fill="{SURF}"/>', text(24, 34, title, 17, weight='600'), text(24, 56, sub, 13, MUTED)] + body + ['</svg>'])

def axis(x0, x1, y0, y1, lo, hi, ticks, fmt):
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0); L = []
    for t in ticks:
        L.append(f'<line x1="{X(t):.1f}" y1="{y0}" x2="{X(t):.1f}" y2="{y1}" stroke="{GRID}" stroke-width="1"/>'); L.append(text(X(t), y1 + 18, fmt(t), 12, MUTED, 'middle'))
    return X, L

def save(name, svg):
    open(os.path.join(OUT, name), 'w').write(svg); print(name)

def fig_loop():
    steps = [('A specific goal', 'goal setting', '0.34 SD', '141 papers'), ('A concrete plan', 'when and where', '0.27 to 0.66 SD', '642 tests'),
             ('A scheduled ask', 'push check-in', '3.5x response', 'in the next hour'), ('Visible progress', 'tracking', '0.40 SD', '138 studies'),
             ('Someone notices', 'a guide or a group', '1.65x odds', 'of completing')]
    w, h, bw, bh, gap, x0, y0 = 980, 290, 164, 112, 24, 24, 86; B = []
    for i, (a, b, c, d) in enumerate(steps):
        x = x0 + i * (bw + gap)
        B += [f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="8" fill="{SURF}" stroke="{BLUE}" stroke-width="2"/>',
              text(x + bw / 2, y0 + 30, a, 15, weight='600', anchor='middle'), text(x + bw / 2, y0 + 50, b, 12, MUTED, 'middle'),
              text(x + bw / 2, y0 + 80, c, 16, weight='600', anchor='middle'), text(x + bw / 2, y0 + 98, d, 12, MUTED, 'middle')]
        if i < len(steps) - 1:
            ax = x + bw + 3; B.append(f'<path d="M{ax} {y0 + bh / 2} h{gap - 10} m-6 -5 l6 5 l-6 5" fill="none" stroke="{MUTED}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    xa, xb, yb = x0 + bw / 2, x0 + 4 * (bw + gap) + bw / 2, y0 + bh
    B.append(f'<path d="M{xb} {yb + 4} v26 H{xa} v-22 m-5 6 l5 -6 l5 6" fill="none" stroke="{MUTED}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    B.append(text((xa + xb) / 2, yb + 50, 'and it keeps running: effects stop when the loop stops', 13, MUTED, 'middle'))
    save('fig1_loop.svg', frame(w, h, 'The loop: five parts, each with evidence', 'Effect of each part in published meta-analyses and trials (SD = standard deviations; x = times as likely)', B))

def fig_effects():
    rows = [('Gamified program, while it runs', 0.42, (0.14, 0.69), '16 trials'), ('Tracking progress toward the goal', 0.40, (0.32, 0.48), '138 studies'),
            ('Workplace coaching', 0.36, None, '17 studies'), ('Raising intention by 0.66 SD (effect on behavior)', 0.36, None, '47 experiments'),
            ('Setting a specific goal', 0.34, (0.28, 0.41), '141 papers'), ('Text-message programs', 0.33, (0.27, 0.39), '19 trials'),
            ('AI coach, one conversation, 2 weeks later', 0.33, None, '1 trial, preprint'), ('Programs that support choice and competence', 0.23, None, '73 studies'),
            ('Incentives, after they end', 0.10, (0.02, 0.18), 'meta-analysis'), ('Nudges, corrected for selective publication', 0.04, (0.00, 0.14), '200+ studies')]
    w, rh, x0, x1, y0 = 1040, 34, 380, 860, 84; h = y0 + rh * len(rows) + 54
    X, B = axis(x0, x1, y0 - 6, y0 + rh * len(rows), 0, 0.8, [0, 0.2, 0.4, 0.6, 0.8], lambda t: f'{t:.1f}')
    B += [text(X(0.2), y0 - 12, 'small', 12, MUTED, 'middle'), text(X(0.5), y0 - 12, 'medium', 12, MUTED, 'middle'), f'<line x1="{X(0.5):.1f}" y1="{y0 - 6}" x2="{X(0.5):.1f}" y2="{y0 + rh * len(rows)}" stroke="{GRID}"/>']
    for i, (name, d, ci, n) in enumerate(rows):
        y = y0 + rh * i + rh / 2
        B.append(text(x0 - 14, y + 4, name, 13, anchor='end'))
        if ci: B.append(f'<line x1="{X(ci[0]):.1f}" y1="{y}" x2="{X(ci[1]):.1f}" y2="{y}" stroke="{BLUE}" stroke-width="2" stroke-linecap="round"/>')
        B.append(f'<circle cx="{X(d):.1f}" cy="{y}" r="5.5" fill="{BLUE}" stroke="{SURF}" stroke-width="2"/>')
        B.append(text(x1 + 14, y + 4, f'{d:.2f}', 13, weight='600')); B.append(text(x1 + 52, y + 4, n, 12, MUTED))
    B.append(text((x0 + x1) / 2, h - 12, 'Effect on behavior or goal attainment, in standard deviations. Line = 95% interval where the source gives one.', 12, MUTED, 'middle'))
    save('fig2_effects.svg', frame(w, h, 'How much each approach moves behavior', 'The core techniques are moderate and consistent; one-off nudges and ended incentives are near zero', B))

def fig_fade():
    rows = [('Step competition in small groups', '+920 steps a day, then +569', 62), ('Family step game', '+953 steps a day, then +494', 52), ('Incentives for steps', '0.25 SD, then 0.11', 44),
            ('Gamified activity programs', '0.42 SD, then 0.15 fourteen weeks on', 36), ('Incentives for gym visits', '0.46 SD, then 0.10', 22),
            ('53 gym programs', '45% worked during, 8% after', 18), ('A game on top of walking', '+955 steps in week 1, +130 in week 6', 14), ('Team gym incentive (our data)', '+0.68 visits a week, then -0.02', 0)]
    w, rh, x0, x1, y0 = 980, 46, 330, 860, 84; h = y0 + rh * len(rows) + 50
    X, B = axis(x0, x1, y0 - 6, y0 + rh * len(rows), 0, 100, [0, 25, 50, 75, 100], lambda t: f'{t}%')
    for i, (name, raw, v) in enumerate(rows):
        y = y0 + rh * i + rh / 2
        B += [text(x0 - 14, y - 2, name, 13, anchor='end'), text(x0 - 14, y + 14, raw, 11.5, MUTED, 'end')]
        if v > 0:
            x2 = X(v); B.append(f'<path d="M{x0} {y - 10} H{x2 - 4:.1f} a4 4 0 0 1 4 4 v12 a4 4 0 0 1 -4 4 H{x0} Z" fill="{BLUE}"/>')
        B.append(text(X(v) + 8, y + 5, f'{v}%', 13, weight='600'))
    B.append(text((x0 + x1) / 2, h - 12, 'Share of the effect still there after the program stopped (follow-up of 4 to 14 weeks)', 12, MUTED, 'middle'))
    save('fig3_fade.svg', frame(w, h, 'What is left after it stops', 'Across designs and outcomes, most of the effect goes when the mechanism is switched off', B))

def fig_retention():
    rows = [('Facebook', 'daily users / monthly users, 2023', 69), ('Duolingo', 'daily users / monthly users, 2025', 36),
            ('Peer-support apps', 'installers who open it on a given day', 17), ('Mental health apps, median of 93', 'installers who open it on a given day', 4)]
    w, rh, x0, x1, y0 = 980, 50, 330, 860, 84; h = y0 + rh * len(rows) + 50
    X, B = axis(x0, x1, y0 - 6, y0 + rh * len(rows), 0, 80, [0, 20, 40, 60, 80], lambda t: f'{t}%')
    for i, (name, raw, v) in enumerate(rows):
        y = y0 + rh * i + rh / 2; x2 = X(v)
        B += [text(x0 - 14, y - 2, name, 13, anchor='end'), text(x0 - 14, y + 14, raw, 11.5, MUTED, 'end'),
              f'<path d="M{x0} {y - 10} H{x2 - 4:.1f} a4 4 0 0 1 4 4 v12 a4 4 0 0 1 -4 4 H{x0} Z" fill="{BLUE}"/>', text(x2 + 8, y + 5, f'{v}%', 13, weight='600')]
    B.append(text((x0 + x1) / 2, h - 12, 'Share of users active on a given day. Sources measure this differently: compare orders of magnitude.', 12, MUTED, 'middle'))
    save('fig5_retention.svg', frame(w, h, 'The retention gap', 'Products where the behavior happens inside the app keep people; self-help apps do not, except those built around other people', B))

def fig_pooled():
    Q = {q['key']: q for q in json.load(open(os.path.join(R, 'synthesis.json')))['questions']}
    rows = [('report_early__report_late', 'Answering early vs answering later'), ('week1_rho', 'Week-1 answering vs weeks 2 to 4'), ('enact_early__enact_late', 'Follow-through early vs later'),
            ('report_early__active_late', 'Answering early vs still active later'), ('report_early__enact_late', 'Answering early vs follow-through later'),
            ('recovery_partial', 'Return after a miss, beyond follow-through'), ('strength_early__enact_late', 'Rated intention strength vs follow-through')]
    w, rh, x0, x1, y0 = 980, 40, 330, 800, 100; h = y0 + rh * len(rows) + 52
    X, B = axis(x0, x1, y0 - 6, y0 + rh * len(rows), -1, 1, [-1, -0.5, 0, 0.5, 1], lambda t: f'{t:g}')
    B.append(f'<line x1="{X(0):.1f}" y1="{y0 - 6}" x2="{X(0):.1f}" y2="{y0 + rh * len(rows)}" stroke="{MUTED}" stroke-width="1"/>')
    lx = 24; ly = 78
    B += [f'<line x1="{lx}" y1="{ly}" x2="{lx + 26}" y2="{ly}" stroke="{BLUE}" stroke-width="4" stroke-linecap="round"/>', f'<circle cx="{lx + 13}" cy="{ly}" r="5.5" fill="{BLUE}" stroke="{SURF}" stroke-width="2"/>',
          text(lx + 34, ly + 4, 'pooled estimate and its 95% interval', 12, MUTED), f'<line x1="{lx + 270}" y1="{ly}" x2="{lx + 296}" y2="{ly}" stroke="{ORANGE}" stroke-width="2" stroke-linecap="round"/>',
          text(lx + 304, ly + 4, 'where a new dataset would land (95% prediction interval)', 12, MUTED)]
    for i, (k, name) in enumerate(rows):
        q = Q[k]; y = y0 + rh * i + rh / 2; p = q['prediction95']
        B.append(text(x0 - 14, y + 4, name, 13, anchor='end'))
        B.append(f'<line x1="{X(p[0]):.1f}" y1="{y + 7}" x2="{X(p[1]):.1f}" y2="{y + 7}" stroke="{ORANGE}" stroke-width="2" stroke-linecap="round"/>')
        B.append(f'<line x1="{X(q["ci95"][0]):.1f}" y1="{y - 3}" x2="{X(q["ci95"][1]):.1f}" y2="{y - 3}" stroke="{BLUE}" stroke-width="4" stroke-linecap="round"/>')
        B.append(f'<circle cx="{X(q["pooled"]):.1f}" cy="{y - 3}" r="5.5" fill="{BLUE}" stroke="{SURF}" stroke-width="2"/>')
        B.append(text(x1 + 14, y + 4, f'{q["pooled"]:.2f}', 13, weight='600')); B.append(text(x1 + 56, y + 4, f'{q["k"]} datasets', 12, MUTED))
    B.append(text((x0 + x1) / 2, h - 12, 'Correlation across people (Spearman rho), pooled over datasets with a random-effects model', 12, MUTED, 'middle'))
    save('fig4_pooled.svg', frame(w, h, 'What our 49 datasets say, pooled', 'Who answers and who follows through is stable and holds in new datasets; rated intention strength is inconclusive (3 datasets)', B))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); fig_loop(); fig_effects(); fig_fade(); fig_retention(); fig_pooled()
