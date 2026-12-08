"""Exploratory: five things the physical analogies in exploratory/PHYSICS.md say to look for.
uv run --with numpy python -I scripts/predictions.py -> exploratory/PREDICTIONS.md, exploratory/predictions.json

 1. Spread without a mean shift: does a prompt change how variable the outcome is, apart from its mean? (within-person SD, prompted vs not)
 2. Power-law retention: time to going silent, exponential vs Weibull vs power law (Lomax), by AIC; is the exponent study-dependent?
 3. Growing memory: is persistence (lambda) higher in the second half of a person's sequence than in the first? Answering and follow-through.
 4. Coupling between people: do teammates' gym visits move together during a team incentive, beyond chance pairing?
 5. 1/f: slope of the low-frequency power spectrum of each person's answer sequence (0 = no memory, -1 = 1/f).
95% intervals by resampling people (teams in 4). Nothing is corrected for the number of things looked at.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import derive as dv, physics as ph
from t6 import SPECS, U
R = os.path.join(H, '..', '..'); rng = np.random.default_rng(0); r3 = lambda x: None if x is None or x != x else round(float(x), 3)

def boot(items, f, B=500):
    v = [f([items[i] for i in rng.integers(0, len(items), len(items))]) for _ in range(B)]
    v = [x for x in v if x is not None and x == x]
    return [r3(np.percentile(v, 2.5)), r3(np.percentile(v, 97.5))] if len(v) > B / 2 else None

# ---- 1. variance
NOISE = {'heartsteps': [('walking suggestion', SPECS['heartsteps']['outcome'], 'log steps in the next 30 minutes', None)],
         'procrastination_diaries': [('self-regulation prompt', lambda u, p: u.day('study.time', 'day', int(p['t'])), 'study time that day', None)],
         'habitwalk': [(f, lambda u, p: u.day('physical_activity.steps', 'day', int(p['t'])), 'steps that day', f) for f in ('commitment', 'prompts_and_cues')]}
def noise(units, outcome, factor):
    P = []
    for u in units:
        y = {0: [], 1: []}
        for p in u.ev:
            if p['kind'] != 'prompt' or p['t'] is None or (factor and p.get('arm') != factor): continue
            pi = p.get('p_prompt')
            if pi is not None and not 0 < pi < 1: continue
            v = outcome(u, p)
            if v is not None: y[int(bool(p['prompted']))].append(float(v))
        if min(len(y[0]), len(y[1])) >= 8 and np.std(y[0]) > 0 and np.std(y[1]) > 0:
            P.append((math.log(np.std(y[1], ddof=1) / np.std(y[0], ddof=1)), (np.mean(y[1]) - np.mean(y[0])) / np.std(y[0] + y[1], ddof=1)))
    if len(P) < 15: return None
    return {'people': len(P), 'log_sd_ratio': r3(np.mean([a for a, _ in P])), 'ci': boot(P, lambda q: np.mean([a for a, _ in q])),
            'mean_shift_sd': r3(np.mean([b for _, b in P])), 'mean_ci': boot(P, lambda q: np.mean([b for _, b in q]))}

# ---- 2. retention
def fits(T):
    """T = [(t, event)]. -> AIC of exponential, Weibull, Lomax S(t) = (1 + t/t0)^-theta; and their parameters."""
    t = np.array([x for x, _ in T], float); e = np.array([x for _, x in T], float); d = e.sum()
    if d < 20: return None
    ll_exp = d * math.log(d / t.sum()) - d
    k = ph.weibull(list(zip(t, e))); sc = (np.sum(t ** k) / d) ** (1 / k)
    ll_w = np.sum(e * (math.log(k / sc) + (k - 1) * np.log(t / sc))) - np.sum((t / sc) ** k)
    best = None
    for t0 in np.exp(np.linspace(math.log(.2), math.log(2000), 120)):
        L = np.log1p(t / t0); th = d / L.sum(); ll = d * math.log(th / t0) - np.sum(e * L) - th * L.sum()
        if best is None or ll > best[0]: best = (ll, th, t0)
    return {'aic_exp': r3(2 - 2 * ll_exp), 'aic_weibull': r3(4 - 2 * ll_w), 'aic_power': r3(4 - 2 * best[0]), 'k': r3(k), 'theta': r3(best[1]), 't0': r3(best[2])}

# ---- 3. memory growth
def lam1(s):
    n = [[.5, .5], [.5, .5]]
    for a, b in zip(s, s[1:]): n[a][b] += 1
    return n[1][1] / sum(n[1]) - n[0][1] / sum(n[0])

def halves(S, need=40):
    """Per person: lambda in each half of the sequence (0.5 added to each transition count); mean change across people.
    Per person, so differences between people do not enter."""
    P = [(lam1(s[:len(s) // 2]), lam1(s[len(s) // 2:])) for s in S if len(s) >= need]
    if len(P) < 15: return None
    g = lambda ps: float(np.mean([b - a for a, b in ps]))
    return {'people': len(P), 'first': r3(np.mean([a for a, _ in P])), 'second': r3(np.mean([b for _, b in P])), 'change': r3(g(P)), 'ci': boot(P, g)}

# ---- 5. spectrum
def spectrum(S, n=128):
    X = []
    for s in S:
        if len(s) < n: continue
        for i in range(0, len(s) - n + 1, n):
            x = np.array(s[i:i + n], float)
            if x.std() == 0: continue
            x = (x - x.mean()) / x.std(); X.append(np.abs(np.fft.rfft(x)[1:]) ** 2 / n)
    if len(X) < 15: return None
    f = np.fft.rfftfreq(n)[1:]; lo = f <= 1 / 8                       # periods of 8 asks and longer
    sl = lambda xs: np.polyfit(np.log(f[lo]), np.log(np.mean(xs, axis=0)[lo]), 1)[0]
    return {'segments': len(X), 'slope': r3(sl(X)), 'ci': boot(X, sl, 300)}

def gym():
    """4: mean pairwise correlation, within teams, of each person's weekly visits in a phase (standardized within arm)."""
    ev = dv.events({'gym_team'})['gym_team']; team = {}; v = collections.defaultdict(lambda: collections.defaultdict(list))
    for e in ev:
        if e['kind'] == 'prompt' and e.get('team'): team[e['unit']] = (e['arm'], e['experiment'], e['team'], e.get('colour'))
        elif e['kind'] == 'behavior' and e.get('behavior') == 'physical_activity.gym_visits': v[e['unit']][e['phase']].append(e['value'])
    out = []
    for arm in sorted({t[0] for t in team.values()}):
        us = [u for u, t in team.items() if t[0] == arm]; G = collections.defaultdict(list)
        for u in us: G[team[u]].append(u)
        G = [g for g in G.values() if len(g) >= 2]
        if len(G) < 10: continue
        row = {'arm': arm, 'teams': len(G), 'people': sum(map(len, G))}
        for phase in ('before', 'incentive', 'after'):
            m = {u: np.mean(v[u][phase]) for u in us}; mu, sd = np.mean(list(m.values())), np.std(list(m.values()))
            z = {u: (x - mu) / sd for u, x in m.items()}
            stat = lambda gs: np.mean([z[a] * z[b] for g in gs for i, a in enumerate(g) for b in g[i + 1:]])
            members = [u for g in G for u in g]; null = []
            for _ in range(2000):
                p = list(rng.permutation(members)); gs, i = [], 0
                for g in G: gs.append(p[i:i + len(g)]); i += len(g)
                null.append(stat(gs))
            row[phase] = {'r': r3(stat(G)), 'ci': boot(G, stat), 'p_perm': r3(np.mean(np.array(null) >= stat(G)))}
        out.append(row)
    return out

def run():
    X = {'noise': [], 'retention': [], 'memory': [], 'spectrum': [], 'teams': gym()}
    for ds, ev in dv.events().items():
        g = collections.defaultdict(list)
        if ds in NOISE:
            for e in ev: g[e['unit']].append(e)
            units = [U(x) for x in g.values()]
            for arm, oc, name, factor in NOISE[ds]:
                r = noise(units, oc, factor)
                if r: X['noise'].append({'dataset': ds, 'prompt': arm, 'outcome': name, **r})
        asks = dv.by_unit(dv.asks(ev)); P = []
        for u, a in asks.items():
            a = sorted(((x['day'], x['answered']) for x in a), key=lambda q: q[0]); t0 = a[0][0]; P.append([(d - t0, x) for d, x in a])
        T = ph.absorb(P)
        if len(T) >= 30:
            f = fits([(t, e) for t, e, _ in T])
            if f: X['retention'].append({'dataset': ds, 'people': len(T), 'gone': int(sum(e for _, e, _ in T)), **f})
        S = [[int(x) for _, x in a] for a in P]; S = [s[:len(s) - s[::-1].index(1)] for s in S if 1 in s]
        for kind, seqs in (('answering', S), ('follow-through', [[int(bool(r['enacted'])) for r in sorted(v, key=lambda r: r['t'])] for v in dv.by_unit(dv.enactments(ev)).values()])):
            h = halves(seqs)
            if h: X['memory'].append({'dataset': ds, 'sequence': kind, **h})
        sp = spectrum(S)
        if sp:
            sh = [list(rng.permutation(s)) for s in S]; X['spectrum'].append({'dataset': ds, **sp, 'shuffled': spectrum(sh)['slope']})
        print(ds, flush=True)
    json.dump(X, open(os.path.join(R, 'exploratory/predictions.json'), 'w'), indent=1)
    open(os.path.join(R, 'exploratory/PREDICTIONS.md'), 'w').write(md(X))
    return X

def md(X):
    ci = lambda c: f'{c[0]} to {c[1]}' if c else '-'; f = lambda v: '-' if v is None else f'{v:+.3f}'
    o = [TOP, '| Trial | Prompt | Outcome | People | Change in spread: log SD ratio (95%) | Change in mean, in SDs (95%) |', '|---|---|---|---|---|---|']
    o += [f"| {r['dataset']} | {r['prompt']} | {r['outcome']} | {r['people']} | {f(r['log_sd_ratio'])} ({ci(r['ci'])}) | {f(r['mean_shift_sd'])} ({ci(r['mean_ci'])}) |" for r in X['noise']]
    o += [T2, '| Dataset | People | Went silent | AIC: constant risk | AIC: stretched exponential (shape k) | AIC: power law (exponent) | Best |', '|---|---|---|---|---|---|---|']
    for r in X['retention']:
        a = {'constant risk': r['aic_exp'], 'stretched exponential': r['aic_weibull'], 'power law': r['aic_power']}; b = sorted(a, key=a.get)
        o.append(f"| {r['dataset']} | {r['people']} | {r['gone']} | {round(r['aic_exp'])} | {round(r['aic_weibull'])} (k = {r['k']}) | {round(r['aic_power'])} (θ = {r['theta']}) | {b[0]}" + (' (within 2 of ' + b[1] + ')' if a[b[1]] - a[b[0]] < 2 else '') + ' |')
    o += [T3, '| Dataset | Sequence | People | Persistence, first half | Second half | Change (95%) |', '|---|---|---|---|---|---|']
    o += [f"| {r['dataset']} | {r['sequence']} | {r['people']} | {r['first']} | {r['second']} | {f(r['change'])} ({ci(r['ci'])}) |" for r in X['memory']]
    o += [T4, '| Arm | Teams | People | Before the incentive: r (95%), chance p | During | After |', '|---|---|---|---|---|---|']
    o += [f"| {r['arm']} | {r['teams']} | {r['people']} | " + ' | '.join(f"{f(r[k]['r'])} ({ci(r[k]['ci'])}), p = {r[k]['p_perm']}" for k in ('before', 'incentive', 'after')) + ' |' for r in X['teams']]
    o += [T5, '| Dataset | Segments of 128 asks | Slope (95%) | Same sequences shuffled |', '|---|---|---|---|']
    o += [f"| {r['dataset']} | {r['segments']} | {f(r['slope'])} ({ci(r['ci'])}) | {f(r['shuffled'])} |" for r in X['spectrum']]
    return '\n'.join(o + [END]) + '\n'

TOP = """# Five things the physical analogies said to look for

*Exploratory, not pre-specified ([PROTOCOL.md](../docs/PROTOCOL.md)); nothing is corrected for the number of things looked at. Produced by `uv run --with numpy python -I scripts/predictions.py`; numbers in [predictions.json](predictions.json). Background: [PHYSICS.md](PHYSICS.md).*

"Not detected" below means the interval includes zero; the interval says how large an effect could still be there.

## 1. Spread without a mean shift: does a prompt change variability, apart from the mean?

Can a prompt make behavior more erratic (or more consistent) even when average behavior barely moves? Per person, the SD of the outcome at prompted decision points against unprompted ones (8 or more of each). Only trials with a continuous outcome can be used; trials with yes/no outcomes (StayWell, the planning prompt) have variance fixed by the mean.
"""
T2 = """
## 2. Is retention a power law?

A disordered system with an absorbing state loses activity as a power law, not at a constant rate. Time from first ask to going silent (14 or more further days of asks, none answered), fitted three ways; lower AIC is better, and a difference under 2 is a tie. A power law here is S(t) = (1 + t/t0)^-θ, which is also what a population of people with different constant risks gives.
"""
T3 = """
## 3. Does memory grow?

If a habit is a growing long-range coupling in time, persistence should rise as weeks pass. Per person, persistence λ = P(yes | yes last time) - P(yes | no last time) in the first and second half of their sequence (40 or more steps), for answering and for carrying out intentions. A slow decline in a person's rate inside one half also raises λ, so a rise is not by itself evidence of habit.
"""
T4 = """
## 4. Do teammates move together?

Order in more than one dimension needs coupling between chains: here, between people. In the gym team trial, the correlation between teammates' mean weekly visits, against chance pairings within the same arm (2,000 shuffles). Teams were paid only when all members went, so some coupling is built into the incentive.
"""
T5 = """
## 5. Is there slow noise?

Independent two-state units with a broad spread of timescales give a power spectrum that rises at low frequency (1/f noise: slope -1). No memory gives slope 0. Slope of the spectrum of answering over periods of 8 asks and longer.
"""
END = """
## Reading

1. **Spread without a mean shift: not detected.** In HeartSteps a prompt changes the spread of steps by under about 3% either way, so there the idea is close to ruled out; the other three intervals are wider (5 to 19%).
2. **Retention is heavy-tailed, and the data cannot tell a power law from a stretched exponential.** A constant risk fits worst in four of five datasets. The power-law exponent differs between studies (0.09 to 0.28 where the tail is heavy), as a disordered absorbing-state picture expects, but it has no interval here and a mix of different people gives the same curve.
3. **No general growth of memory.** Measured per person, persistence rises between the first and second half in three datasets, falls in three, and cannot be told from no change in the rest. In the one habit-formation study, persistence in doing the walk changes by -0.03 (-0.08 to +0.03; 27 people): growth larger than about +0.03 is ruled out there over the study's length.
4. **Pairs moved together during and after the incentive; teams of three are not shown to.** For pairs the correlation goes from about 0 before to 0.34 during (chance p = 0.047) and 0.33 after (p = 0.051), with 24 pairs. For teams of three it stays near zero with wide intervals. One arm of the second experiment was already correlated before the incentive, which suggests those pairs were not formed at random.
5. **There is slow noise.** The spectrum rises at low frequency in all six datasets (slopes -0.17 to -0.68; shuffled sequences give 0). So although one ask says little about the next, a person's level wanders slowly over many asks. Daily rhythm and gradual disengagement also produce this, and are not separated here.

**Together.** Short-range memory is weak, but there are slow modes: a person's propensity drifts over weeks, and people leave on a heavy-tailed clock. That is the signature of a disordered system with many timescales, not of a system near an ordering transition. The one hint of order from coupling is between two people, and it lasted after the money stopped; it rests on 24 pairs and one borderline test.

**For a coach.** Watch the slow level, not the last answer. Expect the early weeks to carry most of the loss. A prompt does not seem to buy anything hidden in the variance. Pairing people is the lead most worth a planned test.
"""

if __name__ == '__main__':
    X = run()
    for k, v in X.items():
        print('==', k)
        for r in v: print('  ', json.dumps(r))
