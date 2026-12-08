"""Exploratory: answer sequences read as spin chains. Not part of the pre-specified analysis (PROTOCOL.md); nothing here is graded.
python3 -I scripts/physics.py -> PHYSICS.md, physics.json   (stdlib only)

Each person is a chain in time: s_t = +1 when an ask was answered, -1 when not.
 A. Field and coupling. Per person, a nearest-neighbour chain (1D Ising in a field = two-state Markov chain): field h (propensity),
    coupling J (persistence), lambda = P(1|1) - P(1|0) (second eigenvalue of the transfer matrix), correlation length xi = -1/ln(lambda) asks.
 B. Memory. Within-person autocorrelation C(tau) against the chain's lambda^tau; runs of 10+ misses against the chain's prediction.
 C. Dropout as an absorbing state. Time of the last answer, Weibull shape k (k = 1: constant hazard; k < 1: hazard falls with time),
    for everyone and within thirds of the first-week answer rate (does heterogeneity between people explain a falling hazard?).
 D. Slowing down before the absorbing state. lambda in the 14 asks before the last answer vs the 14 before that, against people who stayed.
 E. Two channels (answering, sensed behavior): shared activity (a + b) vs. divergence (a - b). Their lag-1 autocorrelations
    differ by exactly X_ab + X_ba (the two cross-lag correlations); X_ba - X_ab says which channel leads.
95% intervals by resampling people.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, json, math, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import derive as dv
R = os.path.join(H, '..', '..'); rnd = random.Random(0); r3 = lambda x: None if x is None or x != x else round(x, 3)
med = lambda v: sorted(v)[len(v) // 2] if v else None

def boot(items, f, B=200):
    v = [x for x in (f([items[rnd.randrange(len(items))] for _ in items]) for _ in range(B)) if x is not None and x == x]
    if len(v) < B / 2: return None
    v.sort(); return [r3(v[int(.025 * len(v))]), r3(v[int(.975 * len(v)) - 1])]

def trans(seqs):
    """Pooled transition counts over sequences -> (p11, p01, lambda)."""
    n = [[0, 0], [0, 0]]
    for s in seqs:
        for a, b in zip(s, s[1:]): n[a][b] += 1
    if not sum(n[1]) or not sum(n[0]): return None
    p11, p01 = n[1][1] / sum(n[1]), n[0][1] / sum(n[0]); return p11, p01, p11 - p01

def chains(S, min_len=30):
    """A: per-person directed logistic drift h and Markov coupling J (0.5 added to each transition count)."""
    out = []
    for s in S:
        if len(s) < min_len or min(sum(s), len(s) - sum(s)) < 3: continue
        n = [[.5, .5], [.5, .5]]
        for a, b in zip(s, s[1:]): n[a][b] += 1
        p11, p01 = n[1][1] / sum(n[1]), n[0][1] / sum(n[0]); p10, p00 = 1 - p11, 1 - p01
        out.append({'J': .25 * math.log(p11 * p00 / (p10 * p01)), 'h': .25 * math.log(p11 * p01 / (p00 * p10)), 'lam': p11 - p01, 'rate': sum(s) / len(s), 's': s})
    return out

def autocorr(S, lags=(1, 2, 4, 8, 16)):
    """B: within-person autocorrelation, person mean removed, pooled over people (weights: number of pairs)."""
    out = {}
    for L in lags:
        num = den = 0
        for s in S:
            m = sum(s) / len(s); v = m * (1 - m)
            if v == 0 or len(s) <= L + 5: continue
            c = sum((a - m) * (b - m) for a, b in zip(s, s[L:])) / (len(s) - L)
            num += c / v * (len(s) - L); den += len(s) - L
        out[L] = num / den if den else None
    return out

def detrended(S):
    """Each sequence cut in thirds, each third as its own sequence: removes slow drift in the rate before the autocorrelation."""
    return [s[i * len(s) // 3:(i + 1) * len(s) // 3] for s in S if len(s) >= 90 for i in range(3)]

def long_runs(C, K=10):
    """B: miss runs of K+ (not counting the run that ends the data) observed vs expected from each person's own chain."""
    obs = exp = 0
    for c in C:
        s = c['s']; n0 = [0, 0]; runs = []; i = 0
        for a, b in zip(s, s[1:]):
            if a == 0: n0[b] += 1
        while i < len(s):
            if s[i] == 0:
                j = i
                while j < len(s) and s[j] == 0: j += 1
                if j < len(s): runs.append(j - i)
                i = j
            else: i += 1
        if not runs or not sum(n0): continue
        p00 = n0[0] / sum(n0); obs += sum(r >= K for r in runs); exp += len(runs) * p00 ** (K - 1)
    return obs, exp

def weibull(T):
    """C: Weibull shape by maximum likelihood with right-censoring. T = [(time > 0, event 1/0)]."""
    d = sum(e for _, e in T)
    if d < 10: return None
    lt = [(math.log(t), t, e) for t, e in T]
    def score(k):
        a = sum(t ** k * l for l, t, _ in lt); b = sum(t ** k for _, t, _ in lt)
        return 1 / k + sum(l for l, _, e in lt if e) / d - a / b
    lo, hi = .05, 10
    if score(lo) < 0 or score(hi) > 0: return None
    for _ in range(50):
        mid = (lo + hi) / 2
        if score(mid) > 0: lo = mid
        else: hi = mid
    return (lo + hi) / 2

def absorb(P):
    """-> [(last answer day + 1, gone 1/0, first-week rate)]. Gone: 14+ more days of asks after the last answer, none answered."""
    out = []
    for a in P:
        ans = [d for d, x in a if x]
        if not ans: continue
        last, end = max(ans), a[-1][0]; w1 = [x for d, x in a if d < 7]
        out.append((last + 1, 1 if end - last >= 14 else 0, sum(w1) / len(w1) if len(w1) >= 3 else None))
    return out

WN = 14

def slowing(P):
    """D: pooled lambda in the WN asks before the last answer (late) and the WN before those (early); for people who stayed, the same
    windows before a random answered ask that has 14+ later asks with an answer among them."""
    W = {'gone': ([], []), 'stay': ([], [])}
    for a in P:
        s = [int(x) for _, x in a]; ans = [i for i, x in enumerate(s) if x]
        if not ans: continue
        L = ans[-1]; gone = a[-1][0] - a[L][0] >= 14 and len(s) - L > 14
        if gone: k, at = 'gone', L
        else:
            ok = [i for i in ans if i >= 2 * WN and len(s) - i > 14 and any(s[i + 1:])]
            if not ok: continue
            k, at = 'stay', ok[rnd.randrange(len(ok))]
        if at < 2 * WN: continue
        W[k][0].append(s[at - 2 * WN:at - WN]); W[k][1].append(s[at - WN:at])
    out = {}
    for k, (early, late) in W.items():
        if len(early) < 15: return None
        pairs = list(zip(early, late))
        f = lambda ps, i: (trans([p[i] for p in ps]) or (None,) * 3)[2]
        g = lambda ps: None if f(ps, 0) is None or f(ps, 1) is None else f(ps, 1) - f(ps, 0)
        rt = lambda ps, i: sum(map(sum, (p[i] for p in ps))) / (WN * len(ps))
        out[k] = {'people': len(pairs), 'lam_early': r3(f(pairs, 0)), 'lam_late': r3(f(pairs, 1)), 'change': r3(g(pairs)), 'ci95': boot(pairs, g),
                  'rate_early': r3(rt(pairs, 0)), 'rate_late': r3(rt(pairs, 1))}
    return out

def modes(ev):
    """E: per person-day, a = share of asks answered, b = log sensed daily behavior; both standardized within person."""
    A = collections.defaultdict(lambda: collections.defaultdict(list)); Bv = collections.defaultdict(dict); name = collections.Counter()
    for e in ev:
        if e['kind'] == 'behavior' and e.get('source') == 'sensor' and e.get('window') == 'day' and isinstance(e.get('value'), (int, float)): name[e['behavior']] += 1
    if not name: return None
    beh = name.most_common(1)[0][0]
    for e in ev:
        if e['kind'] == 'behavior' and e.get('behavior') == beh and e.get('source') == 'sensor' and isinstance(e.get('value'), (int, float)): Bv[e['unit']][int(e['t'])] = math.log1p(max(e['value'], 0))
    for x in dv.asks(ev): A[x['unit']][int(x['day'])].append(x['answered'])
    Z = []
    for u in set(A) & set(Bv):
        days = sorted(set(A[u]) & set(Bv[u]))
        if len(days) < 20: continue
        a = [sum(A[u][d]) / len(A[u][d]) for d in days]; b = [Bv[u][d] for d in days]
        z = []
        for v in (a, b):
            m = sum(v) / len(v); sd = (sum((x - m) ** 2 for x in v) / len(v)) ** .5
            if sd == 0: break
            z.append([(x - m) / sd for x in v])
        if len(z) == 2: Z.append((days, z[0], z[1]))
    if len(Z) < 15: return None
    def lag(ps, i, j):
        s = n = 0
        for days, *z in ps:
            for k in range(len(days) - 1):
                if days[k + 1] - days[k] == 1: s += z[i][k] * z[j][k + 1]; n += 1
        return s / n if n else None
    same = lambda ps: sum(sum(x * y for x, y in zip(a, b)) for _, a, b in ps) / sum(len(a) for _, a, b in ps)
    st = {'aa': lambda p: lag(p, 0, 0), 'bb': lambda p: lag(p, 1, 1), 'ab': lambda p: lag(p, 0, 1), 'ba': lambda p: lag(p, 1, 0), 'same_day': same,
          'splitting': lambda p: lag(p, 0, 1) + lag(p, 1, 0), 'chirality': lambda p: lag(p, 1, 0) - lag(p, 0, 1)}
    out = {'behavior': beh, 'people': len(Z)}
    for k, f in st.items(): out[k] = r3(f(Z)); out[k + '_ci'] = boot(Z, f)
    c0 = (out['aa'] + out['bb']) / 2
    # lag-1 autocorrelation of each mode = (aa + bb +- (ab + ba)) / (2 (1 +- same_day))
    out['charge_r1'] = r3((2 * c0 + out['splitting']) / (2 * (1 + out['same_day']))); out['neutral_r1'] = r3((2 * c0 - out['splitting']) / (2 * (1 - out['same_day'])))
    return out

def run():
    X = {}
    for ds, ev in dv.events().items():
        asks = dv.by_unit(dv.asks(ev)); P = []
        for u, a in asks.items():
            a = sorted(((x['day'], x['answered']) for x in a), key=lambda q: q[0]); t0 = a[0][0]   # stable sort: keeps the order of asks within a day
            P.append([(d - t0, x) for d, x in a])
        S = [[int(x) for _, x in a] for a in P]
        S = [s[:len(s) - s[::-1].index(1)] for s in S if 1 in s]   # the active phase: up to the last answer (the absorbing run is analysis C)
        C = chains(S); r = {}
        if len(C) >= 15:
            sh = [];
            for c in C:
                t = c['s'][:]; rnd.shuffle(t); sh.append(t)
            ac = autocorr([c['s'] for c in C]); lam = med([c['lam'] for c in C]); obs, exp = long_runs(C)
            r['A'] = {'people': len(C), 'J': r3(med([c['J'] for c in C])), 'J_ci': boot(C, lambda cs: med([c['J'] for c in cs])), 'lam': r3(lam),
                      'xi': r3(-1 / math.log(lam)) if lam and 0 < lam < 1 else None, 'share_J_pos': r3(sum(c['J'] > 0 for c in C) / len(C)),
                      'sd_h': r3((sum((c['h'] - sum(q['h'] for q in C) / len(C)) ** 2 for c in C) / len(C)) ** .5),
                      'between_share': r3(1 - sum(c['rate'] * (1 - c['rate']) * len(c['s']) for c in C) / max(1e-9, (lambda p: p * (1 - p))(sum(sum(c['s']) for c in C) / sum(len(c['s']) for c in C)) * sum(len(c['s']) for c in C)))}
            r['B'] = {'C': {k: r3(v) for k, v in ac.items()}, 'chain': {k: r3(ac[1] ** k) if ac[1] and ac[1] > 0 else None for k in ac}, 'shuffled_C1': r3(autocorr(sh)[1]), 'detrended': {k: r3(v) for k, v in autocorr(detrended([c['s'] for c in C])).items()},
                      'runs10_obs': obs, 'runs10_exp': r3(exp)}
        T = absorb(P)
        if len(T) >= 30 and sum(e for _, e, _ in T) >= 20:
            k = weibull([(t, e) for t, e, _ in T]); w = sorted(x for *_, x in T if x is not None); r['C'] = {'people': len(T), 'gone': sum(e for _, e, _ in T), 'k': r3(k), 'k_ci': boot(T, lambda ts: weibull([(t, e) for t, e, _ in ts])), 'thirds': []}
            if len(w) >= 60:
                o = sorted((x for x in T if x[2] is not None), key=lambda x: x[2])
                for i, nm in enumerate(('low', 'middle', 'high')):
                    g = [(t, e) for t, e, _ in o[i * len(o) // 3:(i + 1) * len(o) // 3]]; r['C']['thirds'].append({'third': nm, 'people': len(g), 'gone': sum(e for _, e in g), 'k': r3(weibull(g)) if g else None, 'k_ci': boot(g, weibull) if g else None})
        d = slowing(P)
        if d: r['D'] = d
        m = modes(ev)
        if m: r['E'] = m
        # Actual self-set behavioral enactments (daily/weekly goals, not EMA check-in compliance)
        en_u = dv.by_unit([e for e in dv.enactments(ev) if e['set_by'] == 'self' and e['horizon'] in ('day', 'week')])
        S_en = [[int(x['enacted']) for x in sorted(v, key=lambda q: q['t'])] for v in en_u.values()]
        Ce = chains(S_en, min_len=15)
        if len(Ce) >= 15:
            lam_e = med([c['lam'] for c in Ce])
            r['A_enact'] = {'people': len(Ce), 'J': r3(med([c['J'] for c in Ce])), 'J_ci': boot(Ce, lambda cs: med([c['J'] for c in cs])),
                            'lam': r3(lam_e), 'lam_ci': boot(Ce, lambda cs: med([c['lam'] for c in cs])),
                            'xi': r3(-1 / math.log(lam_e)) if lam_e and 0 < lam_e < 1 else None,
                            'share_J_pos': r3(sum(c['J'] > 0 for c in Ce) / len(Ce)),
                            'between_share': r3(1 - sum(c['rate'] * (1 - c['rate']) * len(c['s']) for c in Ce) / max(1e-9, (lambda p: p * (1 - p))(sum(sum(c['s']) for c in Ce) / sum(len(c['s']) for c in Ce)) * sum(len(c['s']) for c in Ce)))}
        if r: X[ds] = r; print(ds, list(r), flush=True)
    json.dump(X, open(os.path.join(R, 'exploratory/physics.json'), 'w'), indent=1)
    open(os.path.join(R, 'exploratory/PHYSICS.md'), 'w').write(md(X))
    return X

def md(X):
    ci = lambda c: f'{c[0]} to {c[1]}' if c else '-'
    f = lambda v: '-' if v is None else f'{v:+.2f}'
    A = [(d, r) for d, r in X.items() if 'A' in r]; lam = sorted(r['A']['lam'] for _, r in A); bt = sorted(r['A']['between_share'] for _, r in A)
    Ae = [(d, r) for d, r in X.items() if 'A_enact' in r]
    emax = max((r['A_enact']['lam'] for _, r in Ae), default=0.0)
    emid = sorted(r['A_enact']['lam'] for _, r in Ae)[len(Ae) // 2] if Ae else 0.0
    o = [INTRO.format(n=len(A), lo=lam[0], hi=lam[-1], mid=lam[len(lam) // 2], weak=sum(l < .25 for l in lam), blo=round(100 * bt[0]), bhi=round(100 * bt[-1]), ne=len(Ae), emax=emax, emid=emid)]
    o += ['| Dataset | People | Coupling J (95%) | Persistence λ | Share of people with J > 0 | Variance between people |', '|---|---|---|---|---|---|']
    o += [f"| {d} | {r['A']['people']} | {r['A']['J']} ({ci(r['A']['J_ci'])}) | {r['A']['lam']} | {round(100 * r['A']['share_J_pos'])}% | {round(100 * r['A']['between_share'])}% |" for d, r in A]
    Ae = [(d, r) for d, r in X.items() if 'A_enact' in r]
    if Ae:
        o += ['', '### 1b. Self-set behavioral enactments (actual goals, not EMA answering)', '',
              'To verify that weak persistence is not merely an artifact of survey/EMA compliance, we run the exact same two-state Markov persistence model on **self-set daily/weekly behavioral enactments** (`set_by == "self"`, `horizon in ("day", "week")`, people with 15+ intentions and at least 3 enacted and 3 missed). Enactment persistence is **even weaker** than EMA answering across all studies.', '',
              '| Dataset | People | Coupling J (95%) | Persistence λ (95%) | Share of people with J > 0 | Variance between people |', '|---|---|---|---|---|---|']
        o += [f"| {d} | {r['A_enact']['people']} | {r['A_enact']['J']} ({ci(r['A_enact']['J_ci'])}) | {r['A_enact']['lam']} ({ci(r['A_enact']['lam_ci'])}) | {round(100 * r['A_enact']['share_J_pos'])}% | {round(100 * r['A_enact']['between_share'])}% |" for d, r in Ae]
    o += [B_TXT, '| Dataset | Lag 1 | Lag 2 | Lag 4 | Lag 8 | Lag 16 | Lag 8, drift removed | Runs of 10+ misses: seen / expected from the chain |', '|---|---|---|---|---|---|---|---|']
    g = lambda d_, k: d_[k] if k in d_ else d_[str(k)]
    o += [f"| {d} | " + ' | '.join(f(g(r['B']['C'], k)) for k in (1, 2, 4, 8, 16)) + f" | {f(g(r['B']['detrended'], 8))} | {r['B']['runs10_obs']} / {round(r['B']['runs10_exp'])} |" for d, r in A]
    o += [C_TXT, '| Dataset | People | Went silent | Shape k (95%) | k in the low / middle / high third of first-week answering |', '|---|---|---|---|---|']
    for d, r in X.items():
        if 'C' in r:
            c = r['C']; o.append(f"| {d} | {c['people']} | {c['gone']} | {c['k']} ({ci(c['k_ci'])}) | " + (' / '.join('-' if t['k'] is None else f"{t['k']} ({ci(t['k_ci'])})" for t in c['thirds']) or '-') + ' |')
    o += [D_TXT, '| Dataset | Who | People | Answer rate, earlier → later window | Persistence λ, earlier → later | Change in λ (95%) |', '|---|---|---|---|---|---|']
    for d, r in X.items():
        for k, nm in (('gone', 'about to go silent'), ('stay', 'stayed')):
            if 'D' in r: q = r['D'][k]; o.append(f"| {d} | {nm} | {q['people']} | {q['rate_early']} → {q['rate_late']} | {q['lam_early']} → {q['lam_late']} | {f(q['change'])} ({ci(q['ci95'])}) |")
    o += [E_TXT, '| Dataset | Sensed behavior | People | Answering today → behavior tomorrow | Behavior today → answering tomorrow | Cross-lag sum (95%) | Which leads (95%) | Day-to-day persistence: sum / diff |', '|---|---|---|---|---|---|---|---|']
    for d, r in X.items():
        if 'E' in r: e = r['E']; o.append(f"| {d} | {e['behavior'].split('.')[-1]} | {e['people']} | {f(e['ab'])} | {f(e['ba'])} | {f(e['splitting'])} ({ci(e['splitting_ci'])}) | {f(e['chirality'])} ({ci(e['chirality_ci'])}) | {f(e['charge_r1'])} / {f(e['neutral_r1'])} |")
    return '\n'.join(o + [END]) + '\n'

INTRO = """# Answer sequences as spin chains: an exploratory reading

*Exploratory. None of this was pre-specified ([PROTOCOL.md](../docs/PROTOCOL.md)), nothing is pooled or graded, and several tables rest on one to five datasets. Produced by `python3 -I scripts/physics.py` from the rebuilt datasets; numbers in [physics.json](physics.json).*

**The mapping.** Each person is a binary sequence in time: +1 if answered (section 1) or enacted (section 1b), -1 if not. Modeled as a two-state Markov chain (closely analogous to a 1D Ising chain in a field, with the caveat that `h = 0.25 ln(p11 p01 / (p00 p10))` is a directed logistic drift parameter rather than an equilibrium Ising field), each person has two parameters: a drift *h* (their general propensity) and a nearest-neighbor coupling *J* (how much one success makes the next more likely). The persistence λ = P(1 | 1) - P(1 | 0) is the second eigenvalue of the transition matrix; Markov correlations decay as λ^lag. Because a 1D nearest-neighbor chain has no finite-*J* thermodynamic phase transition, λ < 0.25 and λ > 0.60 are **empirical persistence regimes** (weak-memory vs. self-reinforcing), not thermodynamic phases. Going silent for good is an absorbing state, treated separately (section 3). Sections 1 and 2 use each person's sequence up to their last answer.

**What it shows, in short.**
1. **Weak-memory regime dominated by person-level drift.** Coupling is weak on both EMA answering (median λ is {lo} to {hi} across {n} datasets; middle {mid}; under 0.25 in {weak} of {n}) and **just as weak on actual self-set behavioral enactments** (section 1b: median λ = {emid}, all {ne} longitudinal goal studies ≤ {emax}; notably LifeSnaps drops from λ = 0.396 on check-ins to 0.000 on daily step-goal enactment). What differs is the person-level baseline: {blo} to {bhi}% of variance in answering lies between people. One miss says little about the next step beyond what the person's usual rate already says.
2. **No heavy tails while people are active.** Long runs of misses occur about as often as the chain predicts. Correlations at long lags mostly disappear once slow drift in a person's rate is removed (LifeSnaps is the exception): the field moves slowly; the coupling is not long-ranged.
3. **The risk of going silent falls with time** in four of five datasets (Weibull shape under 1), consistent with frailty / unobserved heterogeneity (stratifying `staywell_mrt` by week-1 rate pushes *k* above 1 to 1.22–1.30).
4. **No slowing down detected before people go silent**, in the one dataset that can show it (52 people). The change in persistence is +0.02 with an interval from -0.12 to +0.14, so a moderate change is not ruled out. What clearly differs is the level, and it was already low 28 asks earlier.
5. **Two channels, no leader detected.** Answering and sensed behavior are weakly locked together day to day. Which one leads is within about 0.06 of zero either way in each of four datasets: a strong lead is ruled out, a weak one is not.

## 1. Field and coupling

People with 30+ asks and at least 3 answers and 3 misses.
"""
B_TXT = """
## 2. Memory beyond the chain

Within-person autocorrelation of answering (person mean removed, lag in asks). A chain predicts lag-1 raised to the power of the lag, so near zero by lag 4 for every dataset here. "Drift removed" recomputes it within thirds of each person's sequence (people with 90+ asks). Datasets with several asks a day carry a time-of-day rhythm in these lags. Runs of misses exclude the final run.
"""
C_TXT = """
## 3. Going silent as an absorbing state

Time is days from the first ask to the last answer. "Went silent" means at least 14 more days of asks followed, none answered; everyone else is censored at their last answer. Shape k = 1 is a constant risk per day; k under 1 means the risk falls the longer a person has stayed. If a falling risk came only from mixing people with different constant risks (the fragile leave first), k would return to about 1 within groups of similar people. Thirds are by first-week answer rate, which uses part of the follow-up; a third with fewer than 10 events has no estimate.
"""
D_TXT = """
## 4. Is there a warning in the dynamics?

Near a transition, systems often slow down: fluctuations last longer before the change. Here: persistence in the 14 asks before a person's last answer, against the 14 before those; for people who stayed, the same windows before a random answered ask. Only datasets with 15+ people in each group.
"""
E_TXT = """
## 5. Two channels: shared activity vs. divergence

For each person-day: a = share of asks answered, b = log of the sensed behavior, each standardized within the person. The sum a + b (shared day-to-day activity) and difference a - b (answering without acting, or acting without answering) have lag-1 autocorrelations whose numerators differ by exactly X_ab + X_ba, the two cross-lag correlations ("coupling"). X_ba - X_ab says which channel leads ("which leads": positive means behavior leads answering).
"""
END = """
## What this adds, and what it does not

- It restates the paper's main dataset finding in a sharper form: stability is in the field (who), not in the coupling (which day). That fits the within-person result in [REVISION.md](../results/REVISION.md), where a person's past rate does not tell which day they follow through.
- It gives the survival result that [GAPS.md](../docs/GAPS.md) item 6 left open, in a simple form: the risk of going silent is highest early.
- For a coach: a single miss is weak evidence; a low or falling rate over two weeks is the signal. Streak mechanics would have to create persistence; they would not be building on persistence that is already there.
- Not detected: any critical behavior, glassiness, or a directional lead between self-reporting and sensed behavior. "Not detected" here means the samples would have shown a large effect and did not; small ones are open.
- Limits: drift and time-of-day rhythm are handled crudely; the chain ignores uneven gaps between asks; section 4 is one dataset; nothing is corrected for the number of things looked at.
- One prediction worth testing next: in a chain like this the response to a small push is largest where the answer probability is near one half (susceptibility goes as p(1-p)). Tested in [SUSCEPTIBILITY.md](SUSCEPTIBILITY.md): it fits the one trial with a clear effect, where everyone is under one half; the other trials cannot test it.
"""

if __name__ == '__main__': run()
