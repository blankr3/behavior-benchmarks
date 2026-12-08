"""Exploratory test of one prediction from PHYSICS.md: a prompt moves people most when their chance of acting is near one half.
uv run --with numpy python -I scripts/susceptibility.py -> SUSCEPTIBILITY.md, susceptibility.json

In a two-state chain a small push to the field shifts the log-odds by a constant, so the change in probability is proportional to
q = 4 p (1 - p): largest at p = 0.5, zero at 0 and 1. Test, in micro-randomized trials with a yes/no outcome:
  - p for each person: their outcome rate at unprompted decision points, taken from every second decision point (odd or even);
    the effect is then estimated on the other half, and the halves are swapped. No outcome is used for both p and the effect.
  - effect of a prompt by thirds of p, and the slope of the effect on q (and, as a rival, on p itself).
Effects are differences in probability, weighted by the recorded randomization probability; 95% intervals by resampling people.
Only decision points with a recorded probability strictly between 0 and 1.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import derive as dv
from t6 import SPECS, U
R = os.path.join(H, '..', '..'); rng = np.random.default_rng(0); r3 = lambda x: None if x is None or x != x else round(float(x), 3)

def steps100(u, p):
    e = u.rows.get(('physical_activity.walk_after_prompt', '30 min after the decision point', p['t']))
    return None if e is None else float(e['value'] >= 100)
TRIALS = {  # dataset: (outcome 0/1, its name)
    'drink_less_mrt': (SPECS['drink_less_mrt']['outcome'], 'opened the app in the hour after 8pm'),
    'planning_studying': (SPECS['planning_studying']['outcome'], 'used the vocabulary app the next day'),
    'staywell_mrt': (SPECS['staywell_mrt']['outcome'], 'answered the next mood question'),
    'heartsteps': (steps100, '100+ steps in the 30 minutes after (our cut-off; the trial\'s outcome is the step count)'),
}

def rows_of(units, outcome):
    """-> per person [(y, a, pi)] in time order."""
    P = []
    for u in units:
        r = []
        for p in sorted((e for e in u.ev if e['kind'] == 'prompt' and e['t'] is not None), key=lambda e: e['t']):
            pi = p.get('p_prompt')
            if pi is None or not 0 < pi < 1: continue
            y = outcome(u, p)
            if y is not None: r.append((float(y > 0), float(bool(p['prompted'])), pi))
        if r: P.append(r)
    return P

def crossfit(P, need=3):
    """-> per person, a list of blocks (one per half): arrays of (y, a, pi, p_hat), p_hat from the unprompted rows of the other half.
    A block is placed in a band or third by its own p_hat, never by a rate that its own outcomes went into."""
    out = []
    for r in P:
        halves = (r[0::2], r[1::2]); rows = []
        for i in (0, 1):
            c = [y for y, a, _ in halves[1 - i] if a == 0]
            if len(c) < need: continue
            ph = (sum(c) + .5) / (len(c) + 1)
            rows.append(np.array([(y, a, pi, ph) for y, a, pi in halves[i]]))
        if rows: out.append(rows)
    return out

def effect(D):
    """Weighted difference in probability, prompt minus none."""
    y, a, pi = D[:, 0], D[:, 1], D[:, 2]; w = np.where(a == 1, 1 / pi, 1 / (1 - pi))
    if a.min() == a.max(): return None
    return np.average(y[a == 1], weights=w[a == 1]) - np.average(y[a == 0], weights=w[a == 0])

def slope(D, col):
    """Y ~ 1 + m + (A - pi) (b0 + b1 (m - mean)), weighted; returns b1: change in the effect per unit of the moderator m."""
    y, a, pi = D[:, 0], D[:, 1], D[:, 2]; m = col(D[:, 3]); w = np.where(a == 1, 1 / pi, 1 / (1 - pi)) * pi * (1 - pi)   # centered weights: all ones when pi is constant
    X = np.column_stack([np.ones(len(y)), m, a - pi, (a - pi) * (m - np.average(m, weights=w))]); sw = np.sqrt(w)
    try: return np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0][3]
    except np.linalg.LinAlgError: return None

Q = lambda p: 4 * p * (1 - p)
def boot(G, f, B=500):
    v = [f(np.concatenate([G[i] for i in rng.integers(0, len(G), len(G))])) for _ in range(B)]
    v = [x for x in v if x is not None and x == x]
    return [r3(np.percentile(v, 2.5)), r3(np.percentile(v, 97.5))] if len(v) > B / 2 else None

def run():
    X = {}
    for ds, ev in dv.events(set(TRIALS)).items():
        g = collections.defaultdict(list)
        for e in ev: g[e['unit']].append(e)
        B = crossfit(rows_of([U(v) for v in g.values()], TRIALS[ds][0]))
        if len(B) < 20: continue
        G = [np.concatenate(b) for b in B]; D = np.concatenate(G); ph = np.array([x[0, 3] for b in B for x in b]); c1, c2 = np.quantile(ph, [1 / 3, 2 / 3])
        pick = lambda keep: [np.concatenate(k) for k in ([x for x in b if keep(x[0, 3])] for b in B) if k]   # per person: only the blocks in the band
        r = {'outcome': TRIALS[ds][1], 'people': len(G), 'decision_points': len(D), 'p_range': [r3(ph.min()), r3(np.median(ph)), r3(ph.max())],
             'effect': r3(effect(D)), 'effect_ci': boot(G, effect), 'thirds': []}
        for nm, keep in (('low', lambda p: p <= c1), ('middle', lambda p: (p > c1) & (p <= c2)), ('high', lambda p: p > c2)):
            Gk = pick(keep)
            if len(Gk) < 5: continue
            Dk = np.concatenate(Gk)
            r['thirds'].append({'third': nm, 'people': len(Gk), 'p': r3(np.mean(Dk[:, 3])), 'q': r3(np.mean(Q(Dk[:, 3]))), 'effect': r3(effect(Dk)), 'ci': boot(Gk, effect),
                                'log_odds': r3((lambda p1, p0: np.log(p1 / (1 - p1)) - np.log(p0 / (1 - p0)))(*[np.clip(np.average(Dk[Dk[:, 1] == k, 0], weights=np.where(k, 1 / Dk[Dk[:, 1] == k, 2], 1 / (1 - Dk[Dk[:, 1] == k, 2]))), .001, .999) for k in (1, 0)]))})
        r['bands'] = []
        for nm, lo, hi in (('under 0.25', 0, .25), ('0.25 to 0.75', .25, .75), ('over 0.75', .75, 1.01)):
            Gk = pick(lambda p: lo <= p < hi)
            if len(Gk) >= 15: r['bands'].append({'band': nm, 'people': len(Gk), 'p': r3(np.mean(np.concatenate(Gk)[:, 3])), 'effect': r3(effect(np.concatenate(Gk))), 'ci': boot(Gk, effect)})
        mq = np.average([t['q'] for t in r['thirds']], weights=[t['people'] for t in r['thirds']])
        for t in r['thirds']: t['predicted'] = r3(r['effect'] * t['q'] / mq)
        r['slope_q'] = r3(slope(D, Q)); r['slope_q_ci'] = boot(G, lambda d: slope(d, Q)); r['slope_p'] = r3(slope(D, lambda p: p)); r['slope_p_ci'] = boot(G, lambda d: slope(d, lambda p: p))
        r['corr_p_q'] = r3(np.corrcoef(ph, Q(ph))[0, 1])
        X[ds] = r; print(ds, json.dumps(r)[:900], flush=True)
    json.dump(X, open(os.path.join(R, 'exploratory/susceptibility.json'), 'w'), indent=1)
    open(os.path.join(R, 'exploratory/SUSCEPTIBILITY.md'), 'w').write(md(X))
    return X

def md(X):
    ci = lambda c: f'{c[0]} to {c[1]}' if c else '-'; f = lambda v: '-' if v is None else f'{v:+.3f}'
    o = [TOP, '| Trial | Outcome (yes/no) | People | Usual rate without a prompt: lowest / median / highest | Effect of a prompt, everyone (95%) |', '|---|---|---|---|---|']
    o += [f"| {d} | {r['outcome']} | {r['people']} | {r['p_range'][0]} / {r['p_range'][1]} / {r['p_range'][2]} | {f(r['effect'])} ({ci(r['effect_ci'])}) |" for d, r in X.items()]
    o += [BANDS, '| Trial | Usual rate | People | Mean rate | Effect of a prompt (95%) |', '|---|---|---|---|---|']
    o += [f"| {d} | {b['band']} | {b['people']} | {b['p']} | {f(b['effect'])} ({ci(b['ci'])}) |" for d, r in X.items() for b in r['bands']]
    o += [THIRDS, '| Trial | Third | People | Mean rate p | 4p(1-p) | Effect seen (95%) | Effect the prediction gives | Effect in log-odds |', '|---|---|---|---|---|---|---|---|']
    o += [f"| {d} | {t['third']} | {t['people']} | {t['p']} | {t['q']} | {f(t['effect'])} ({ci(t['ci'])}) | {f(t['predicted'])} | {f(t['log_odds'])} |" for d, r in X.items() for t in r['thirds']]
    o += [SLOPES, '| Trial | Slope of the effect on 4p(1-p) (95%) | Slope of the effect on p itself (95%) | Correlation of the two across people |', '|---|---|---|---|']
    o += [f"| {d} | {f(r['slope_q'])} ({ci(r['slope_q_ci'])}) | {f(r['slope_p'])} ({ci(r['slope_p_ci'])}) | {r['corr_p_q']} |" for d, r in X.items()]
    return '\n'.join(o + [END]) + '\n'

TOP = """# Does a prompt move people most when they are near one half?

*Exploratory, not pre-specified ([PROTOCOL.md](../docs/PROTOCOL.md)). Produced by `uv run --with numpy python -I scripts/susceptibility.py`; numbers in [susceptibility.json](susceptibility.json).*

**The prediction** ([PHYSICS.md](PHYSICS.md)). If a prompt acts like a small push on the field of a two-state chain, it shifts the log-odds of acting by a constant. The change in probability is then proportional to 4p(1-p): largest for a person who acts half the time, small for people who rarely or nearly always act, and never negative.

**The result: it holds in the one trial that can test it, and the other three cannot test it.** In drink_less_mrt, the only trial here with a clear effect, the effect grows with a person's usual rate much as predicted (about +7 points for people who open the app 6 to 9% of evenings, +15 at 22%), and the effect in log-odds is nearly the same in every third (1.5, 1.4, 1.3). But everyone in that trial is under one half, so it cannot separate "largest near one half" from "larger the more often you act anyway". In the two trials whose people span the whole range (staywell_mrt, planning_studying) the overall effect cannot be told from zero (within about 2 to 3 points either way), so the prediction expects almost nothing to see there, and nothing is seen. That is no information, not evidence of no effect. In heartsteps everyone sits near one half.

**How it was tested.** Each person's usual rate p is their outcome rate at unprompted decision points, taken from every second decision point; the effect of a prompt is estimated on the other half, then the halves are swapped. Each half of a person's data is placed in a band or third by the rate from the other half, so no outcome is used both to place a person and to measure the effect. A check with prompt labels shuffled within each person gives effects of zero in every band (a first version that placed both halves by one rate did not pass this check and showed a false change of sign). Effects are differences in probability, weighted by the recorded randomization probabilities; intervals by resampling people.
"""
BANDS = """
## Effect by fixed bands of the usual rate

The same cut-offs for every trial. Bands with fewer than 15 people are left out.
"""
THIRDS = """
## Effect by thirds, against the prediction

"The prediction gives" scales the trial's overall effect by each third's 4p(1-p). A constant push would also give the same log-odds effect in every third.
"""
SLOPES = """
## Slopes

Change in the effect per unit of the moderator, from one weighted regression per trial. Where the two moderators are highly correlated (everyone under one half, as in drink_less_mrt) the data cannot tell them apart.
"""
END = """
## Reading

- **drink_less_mrt** fits a constant push in log-odds: the prompt multiplies the odds of opening the app by about four whatever the person's usual rate, so in points it adds more for people who open it more. Seen: +0.074, +0.071, +0.152 by thirds; predicted: +0.059, +0.083, +0.166.
- **staywell_mrt** and **planning_studying**: not informative. With an average effect near zero the prediction gives effects of under 1 point in every third, far below what these samples can detect (intervals of 2 to 6 points either way). A real pattern of that size, or opposite effects in different people that cancel, would both look like this. The planning prompt shows +9 points for the 18 children who rarely used the app, with an interval from -5 to +21.
- **heartsteps**: the effect on this yes/no outcome rises with the usual rate (slope on p +0.30, 0.09 to 0.58; the top third +6 points). Since 4p(1-p) barely varies here, this is not evidence for the prediction; it says the suggestion works better for people who already walk more. The outcome is our cut-off, not the trial's.
- Together: where a prompt works, it works in proportion to how often the person already acts, over the range under one half. Nothing here can show whether the effect falls again above one half, which is the part of the prediction that would matter most for design. Testing it needs a trial with a real effect and people on both sides of one half.
- Limits: four trials, three kinds of outcome, thirds and bands chosen by us, nothing corrected for the number of looks, and each usual rate is measured with error, which blurs differences between groups. People counted in a band are those with at least one half of their data in it, so a person can appear in two.
- For a coach, with that caution: a prompt is not a rescue tool. In the trial where it worked, it added least for the people who almost never acted.
"""

if __name__ == '__main__': run()
