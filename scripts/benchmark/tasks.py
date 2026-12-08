"""Tasks T1-T5 with baselines (DESIGN.md). Needs numpy and scikit-learn:
uv run --with numpy --with scikit-learn python -I scripts/tasks.py  -> tasks.json, TASKS.md

Evaluation: 5-fold cross-validation grouped by person (fold = hash of the person id), so every person is tested once by a
model that never saw them; 95% intervals by resampling people. Cross-domain: train on other datasets, test on all of this one.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, hashlib, json, math, os, sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, f1_score, cohen_kappa_score
from sklearn.feature_extraction.text import TfidfVectorizer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import derive as dv
from taxonomy import ACTS, cannot_code
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
rng = np.random.default_rng(0)
fold = lambda u: int(hashlib.sha256(u.encode()).hexdigest()[:8], 16) % 5
r3 = lambda x: None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 3)

def boot_people(units, y, s, f, B=1000):
    """95% interval for metric f(y, s), resampling people."""
    g = collections.defaultdict(list)
    for i, u in enumerate(units): g[u].append(i)
    keys = list(g); v = []
    if len(y) > 50000: B = 200  # big datasets: intervals are narrow anyway
    for _ in range(B):
        idx = [i for k in rng.choice(keys, len(keys)) for i in g[k]]
        yy, ss = y[idx], s[idx]
        if len(set(yy)) > 1: v.append(f(yy, ss))
    return [r3(np.percentile(v, 2.5)), r3(np.percentile(v, 97.5))] if v else None

def score_bin(units, y, s):
    return {'auroc': r3(roc_auc_score(y, s)), 'auroc_95': boot_people(units, y, s, roc_auc_score),
            'auprc': r3(average_precision_score(y, s)), 'positives': r3(y.mean()), 'brier': r3(brier_score_loss(y, np.clip(s, 0, 1))) if s.min() >= 0 and s.max() <= 1 else None}

def cv(units, X, y, make):
    """Grouped 5-fold: out-of-fold scores for every row."""
    f = np.array([fold(u) for u in units]); s = np.zeros(len(y))
    for k in range(5):
        tr, te = f != k, f == k
        if te.sum() == 0: continue
        if len(set(y[tr])) < 2: s[te] = y[tr].mean(); continue
        m = make().fit(X[tr], y[tr]); s[te] = m.predict_proba(X[te])[:, 1]
    return s

LR = lambda: LogisticRegression(max_iter=1000)
GB = lambda: HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15)

# ---------- T1 enactment: will this intention be carried out? ----------
FEATURES_T1 = ['past enactment rate', 'has history', 'last intention enacted', 'intentions so far', 'log target',
               'intention strength (0-1)', 'strength given', 'weekday', 'day', 'set by self']
FEATURES_JITAI = ['lag1_enacted', 'rolling7_rate', 'has_rolling7', 'weekday_sin', 'weekday_cos',
                  'days_since_prev', 'has_prev_measure', 'prev_measure_z']

def _within_person_auroc(units, y, s, min_rows=10):
    g = collections.defaultdict(list)
    for u, yy, ss in zip(units, y, s):
        g[u].append((yy, ss))
    vals = []
    for rows in g.values():
        if len(rows) < min_rows:
            continue
        yy = np.array([r[0] for r in rows]); ss = np.array([r[1] for r in rows])
        if len(set(yy)) < 2:
            continue
        vals.append(float(roc_auc_score(yy, ss)))
    return (r3(np.mean(vals)), len(vals)) if len(vals) >= 10 else (None, len(vals))

def t1_within_jitai_rows(ev):
    """Time-varying within-person JITAI features on resolved self-set daily/weekly intentions (no cumulative-mean bias)."""
    # Index prior/same-day numeric measures per unit (standardized within person using only past observations)
    meas = collections.defaultdict(list)
    for e in ev:
        if e['kind'] == 'measure' and e['t'] is not None and isinstance(e.get('value'), (int, float)):
            meas[e['unit']].append((int(e['t']), float(e['value'])))
    for u in meas:
        meas[u].sort()
    rows = [r for r in dv.enactments(ev) if r.get('intention_class') == 'self_goal']
    U, X, y = [], [], []
    hist = collections.defaultdict(list)
    for r in rows:
        u = r['unit']; d = r['t']; w = 1 if r['horizon'] == 'day' else 7
        h = hist[(u, r['behavior'])]
        resolved = [x for x in h if x['t'] + (1 if x['horizon'] == 'day' else 7) <= d]
        lag1 = float(resolved[-1]['enacted']) if resolved else 0.5
        rec7 = [x['enacted'] for x in resolved if d - x['t'] <= 7]
        r7 = float(np.mean(rec7)) if rec7 else 0.5
        gap = float(min(d - resolved[-1]['t'], 14)) if resolved else 7.0
        # Prior-day / same-day measure z-score using only strictly earlier measures for this person
        m_past = [v for td, v in meas.get(u, []) if td <= d]
        if len(m_past) >= 3:
            mu, sd = float(np.mean(m_past[:-1])), float(np.std(m_past[:-1]))
            mz = (m_past[-1] - mu) / sd if sd > 1e-6 else 0.0
            has_m = 1.0
        else:
            mz, has_m = 0.0, 0.0
        ang = 2 * math.pi * (d % 7) / 7.0
        X.append([lag1, r7, float(bool(rec7)), math.sin(ang), math.cos(ang), gap / 14.0, has_m, float(np.clip(mz, -3, 3))])
        U.append(u); y.append(int(r['enacted'])); h.append(r)
    return U, np.array(X) if X else np.zeros((0, len(FEATURES_JITAI))), np.array(y)

def t1_rows(ev):
    rows = dv.enactments(ev); U, X, y, persist, strength = [], [], [], [], []
    hist = collections.defaultdict(list)
    for r in rows:
        h = hist[(r['unit'], r['behavior'])]
        past = float(np.mean([x['enacted'] for x in h])) if h else np.nan
        st = r['strength']
        log_t = math.log1p(max(0.0, float(r['target'])))
        X.append([past if h else 0.5, float(bool(h)), float(h[-1]['enacted']) if h else 0.5, len(h), log_t,
                  st if st is not None else 0.5, float(st is not None), r['t'] % 7, r['t'], float(r['set_by'] == 'self')])
        persist.append(past); strength.append(st if st is not None else np.nan); U.append(r['unit']); y.append(int(r['enacted'])); h.append(r)
    return U, np.array(X), np.array(y), np.array(persist), np.array(strength)

def t1(E):
    out, pooled = {}, {}
    for ds, ev in E.items():
        U, X, y, persist, strength = t1_rows(ev)
        if len(y) < 100 or len(set(y)) < 2: continue
        pooled[ds] = (U, X, y)
        # Fit fallback rate on non-test splits only (uses splits.json rule uniformly)
        is_test = np.array([dv.split_of(u) == 'test' for u in U])
        fallback = float(y[~is_test].mean()) if (~is_test).any() else float(y.mean())
        persist = np.where(np.isnan(persist), fallback, persist)
        b = {"person's own past rate": score_bin(U, y, persist), 'logistic regression': score_bin(U, y, cv(U, X, y, LR)),
             'gradient boosting': score_bin(U, y, cv(U, X, y, GB))}
        if is_test.sum() >= 30 and (~is_test).sum() >= 50 and len(set(y[is_test])) == 2 and len(set(y[~is_test])) == 2:
            m_tr = LR().fit(X[~is_test], y[~is_test])
            b['logistic regression (locked test split)'] = score_bin([u for u, k in zip(U, is_test) if k], y[is_test], m_tr.predict_proba(X[is_test])[:, 1])
        # Honest within-person JITAI time-varying baseline (weekday + lag-1 + 7-day rolling + prior measures)
        Uj, Xj, yj = t1_within_jitai_rows(ev)
        if len(yj) >= 150 and len(set(yj)) == 2:
            sj = cv(Uj, Xj, yj, LR)
            wp_auc, wp_n = _within_person_auroc(Uj, yj, sj)
            if wp_auc is not None:
                b['within-person JITAI baseline (weekday+lags+measures)'] = {'within_person_auroc': wp_auc, 'people': wp_n, 'features': FEATURES_JITAI}
        if not np.isnan(strength).all():
            m = ~np.isnan(strength); b['intention strength alone'] = score_bin([u for u, k in zip(U, m) if k], y[m], strength[m])
        out[ds] = {'intentions': len(y), 'people': len(set(U)), 'enacted': r3(y.mean()), 'baselines': b, 'features': FEATURES_T1}
    for ds in out:  # cross-domain: train on every other dataset with intentions
        o = [k for k in pooled if k != ds]
        if not o: continue
        Xo = np.vstack([pooled[k][1] for k in o]); yo = np.concatenate([pooled[k][2] for k in o]); U, X, y = pooled[ds]
        out[ds]['baselines']['logistic regression, trained on the other datasets'] = score_bin(U, y, LR().fit(Xo, yo).predict_proba(X)[:, 1])
    return out

# ---------- T2 disengagement: from week 1, will this person answer under half in weeks 2-4? ----------
def week_features(E):
    P = {}
    for ds, ev in E.items():
        g = dv.by_unit(dv.asks(ev))
        for u, a in g.items():
            w1 = [x for x in a if x['day'] < 7]; later = [x for x in a if 7 <= x['day'] < 28]
            if len(w1) < 3 or len(later) < 5: continue
            r1 = np.mean([x['answered'] for x in w1]); first3 = [x['answered'] for x in w1 if x['day'] < 3]
            last = max([x['day'] for x in w1 if x['answered']], default=-1)
            P[u] = (ds, [r1, np.mean(first3) if first3 else r1, last / 6, len(w1)], int(np.mean([x['answered'] for x in later]) < 0.5))
    return P

def t2(E):
    P = week_features(E); out = {}
    dss = sorted({v[0] for v in P.values()})
    for ds in dss:
        U = [u for u in P if P[u][0] == ds]; X = np.array([P[u][1] for u in U]); y = np.array([P[u][2] for u in U])
        if len(set(y)) < 2: continue
        row = {'people': len(U), 'quiet_later': r3(y.mean()), 'week-1 answer rate (no training)': score_bin(U, y, 1 - X[:, 0]),
               'logistic regression, in-domain': score_bin(U, y, cv(U, X, y, LR))}
        o = [u for u in P if P[u][0] != ds]; Xo = np.array([P[u][1] for u in o]); yo = np.array([P[u][2] for u in o])
        if len(set(yo)) > 1:
            m = LR().fit(Xo, yo); row['logistic regression, trained on the other datasets'] = score_bin(U, y, m.predict_proba(X)[:, 1])
        out[ds] = row
    return out

# ---------- T3 prompt effect (micro-randomized data only) ----------
def t3(E):
    out = {}
    for ds, ev in E.items():
        pr = {(e['unit'], e['seq']): e for e in ev if e['kind'] == 'prompt'}
        rows = [(e, pr[(e['unit'], e['seq'])]) for e in ev if e['kind'] == 'behavior' and (e['unit'], e['seq']) in pr and e.get('before') is not None]
        if len(rows) < 200: continue
        units = [e['unit'] for e, _ in rows]
        raw_y = np.array([e['value'] for e, _ in rows], float); raw_pre = np.array([e['before'] for e, _ in rows], float)
        binary = set(np.unique(raw_y)) <= {0.0, 1.0}
        # binary outcome: risk difference (percentage points); counts/amounts: ratio on the log scale
        y, pre = (raw_y, raw_pre) if binary else (np.log(raw_y + .5), np.log(raw_pre + .5))
        tr = (lambda v: v) if binary else (lambda v: math.exp(v) - 1)
        a = np.array([p['prompted'] for _, p in rows], float); pp = np.array([p['p_prompt'] for _, p in rows]); wk = np.array([int(e['t']) // 7 + 1 for e, _ in rows])
        def eff(idx):
            X = np.column_stack([np.ones(len(idx)), pre[idx], a[idx] - pp[idx]]); return float(np.linalg.lstsq(X, y[idx], rcond=None)[0][2])
        g = collections.defaultdict(list)
        for i, u in enumerate(units): g[u].append(i)
        def ci(sel):
            keys = [k for k in g if any(sel[i] for i in g[k])]; v = []
            for _ in range(500):
                idx = [i for k in rng.choice(keys, len(keys)) for i in g[k] if sel[i]]
                v.append(eff(np.array(idx)))
            return [r3(tr(np.percentile(v, 2.5))), r3(tr(np.percentile(v, 97.5)))]
        allx = np.ones(len(y), bool); early = wk <= 3; late = (wk >= 4) & (wk <= 6)
        out[ds] = {'decision_points': len(y), 'scale': 'difference in probability' if binary else 'ratio - 1',
                   'outcome': rows[0][0]['behavior'] + ', ' + rows[0][0]['window'], 'base_rate_unprompted': r3(raw_y[a == 0].mean()),
                   'effect_ratio_minus_1': r3(tr(eff(np.where(allx)[0]))), 'ci95': ci(allx),
                   'weeks_1_3': r3(tr(eff(np.where(early)[0]))) if early.sum() > 50 else None, 'weeks_1_3_ci95': ci(early) if early.sum() > 50 else None,
                   'weeks_4_6': r3(tr(eff(np.where(late)[0]))) if late.sum() > 50 else None, 'weeks_4_6_ci95': ci(late) if late.sum() > 50 else None,
                   'estimator': 'centered least squares on log behavior, controlling for the window before (Boruvka et al. 2018)'}
    return out

# ---------- T4 helper acts: what does this helper turn do? ----------
def t4(E):
    data = {}
    for ds, ev in E.items():
        t = [e for e in ev if e['kind'] == 'turn' and e['role'] == 'helper' and e['act']]
        if t: data[ds] = t
    out = {}
    def fit(tr):
        v = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True); X = v.fit_transform([e['text'] for e in tr])
        return v, LogisticRegression(max_iter=2000, C=4).fit(X, [e['act'] for e in tr])
    for ds, t in data.items():
        can = [a for a in ACTS if a not in cannot_code(ds)]
        if len(can) < 2: continue
        fix = lambda p: [x if x in can else 'other' for x in p]  # an act this scheme cannot code counts as its 'other'
        tr = [e for e in t if dv.split_of(e['unit']) != 'test']; te = [e for e in t if dv.split_of(e['unit']) == 'test']
        gold = [e['act'] for e in te]
        if len(te) < 100 or len({e['unit'] for e in te}) < 3: continue  # too few coded test turns to score
        maj = collections.Counter(e['act'] for e in tr).most_common(1)[0][0]
        res = {'test_turns': len(te), 'coded_by': te[0]['act_source'], 'acts_this_scheme_can_code': can,
               'majority class': {'macro_f1': r3(f1_score(gold, [maj] * len(gold), average='macro', labels=can)), 'kappa': 0.0}}
        v, m = fit(tr); p = fix(m.predict(v.transform([e['text'] for e in te])))
        res['bag of words, in-domain'] = {'macro_f1': r3(f1_score(gold, p, average='macro', labels=can)), 'kappa': r3(cohen_kappa_score(gold, p))}
        other = [e for o, x in data.items() if o != ds for e in x if dv.split_of(e['unit']) != 'test']
        v, m = fit(other); p = fix(m.predict(v.transform([e['text'] for e in te])))
        res['bag of words, trained on the other datasets'] = {'macro_f1': r3(f1_score(gold, p, average='macro', labels=can)), 'kappa': r3(cohen_kappa_score(gold, p))}
        if ds == 'annomi':
            res['reference: LLM panel (Claude Opus + Sonnet), 416 turns, copilot repo'] = {'kappa': 0.774}
            res['ceiling: one expert vs the other experts (10 coders, 7 conversations)'] = {'kappa': 0.812}
        out[ds] = res
    return out

# ---------- T5 forecast: tomorrow's behavior ----------
def t5(E):
    out = {}
    for ds, ev in E.items():
        s = collections.defaultdict(dict)
        for e in ev:
            if e['kind'] == 'behavior' and e.get('window') == 'day' and e['t'] is not None: s[e['unit']][int(e['t'])] = e['value']
        if not s: continue
        rows = []
        for u, d in s.items():
            for t in sorted(d):
                lags = [d.get(t - k) for k in range(1, 8)]
                if lags[0] is None or sum(v is not None for v in lags) < 4: continue
                lv = [v for v in lags if v is not None]
                rows.append((u, d[t], lags[0], float(np.mean(lv)), [lags[0], float(np.mean(lv)), float(np.std(lv)), t % 7]))
        if len(rows) < 100: continue
        U = [r[0] for r in rows]; y = np.array([r[1] for r in rows]); yest = np.array([r[2] for r in rows]); m7 = np.array([r[3] for r in rows])
        X = np.array([r[4] for r in rows]); f = np.array([fold(u) for u in U]); lin = np.zeros(len(y))
        from sklearn.linear_model import Ridge
        for k in range(5):
            tr, te = f != k, f == k
            if te.sum(): lin[te] = Ridge(alpha=1.0).fit(X[tr], y[tr]).predict(X[te])
        scale = np.mean(np.abs(y - yest))
        mase = lambda p: r3(np.mean(np.abs(y - p)) / scale)
        out[ds] = {'person_days': len(y), 'people': len(set(U)), 'mase (1.0 = yesterday\'s value)': {'yesterday': mase(yest), '7-day mean': mase(m7), 'ridge on lags': mase(lin)}}
    return out

def md(T):
    L = ['# Tasks', '', 'Grouped 5-fold cross-validation by person; 95% intervals by resampling people. Code: `scripts/tasks.py`. Design: [DESIGN.md](../docs/DESIGN.md).', '',
         '## T1 Enactment: will this intention (a goal for the day, or a course deadline) be carried out?', '', '| Dataset | Intentions | People | Enacted | Baseline | AUROC (95%) | AUPRC | Brier |', '|---|---|---|---|---|---|---|---|']
    for ds, v in T['t1'].items():
        for b, s in v['baselines'].items():
            if b == 'base_rate' or 'auroc' not in s: continue
            L.append(f'| {ds} | {v["intentions"]} | {v["people"]} | {v["enacted"]} | {b} | {s["auroc"]} ({(s["auroc_95"] or ["-", "-"])[0]}–{(s["auroc_95"] or ["-", "-"])[1]}) | {s["auprc"]} | {s["brier"]} |')
    jitai_rows = [(ds, v['baselines']['within-person JITAI baseline (weekday+lags+measures)'])
                  for ds, v in T['t1'].items() if 'within-person JITAI baseline (weekday+lags+measures)' in v['baselines']]
    if jitai_rows:
        L += ['', '### T1b Within-person JITAI baseline (self-set daily/weekly intentions, time-varying features only)', '',
              'Uses weekday (sin/cos), lag-1 enactment, resolved 7-day rolling rate, gap since last intention, and prior-day standardized `measure` values (avoiding cumulative-mean negative bias).', '',
              '| Dataset | People (10+ goals, both outcomes) | Mean within-person AUROC |', '|---|---|---|']
        for ds, s in jitai_rows:
            L.append(f'| {ds} | {s["people"]} | {s["within_person_auroc"]} |')
    L += ['', '## T2 Disengagement: from week 1, will this person answer under half in weeks 2–4?', '', '| Dataset | People | Quiet later | Method | AUROC (95%) |', '|---|---|---|---|---|']
    for ds, v in T['t2'].items():
        for k, s in v.items():
            if isinstance(s, dict): L.append(f'| {ds} | {v["people"]} | {v["quiet_later"]} | {k} | {s["auroc"]} ({s["auroc_95"][0] if s["auroc_95"] else "-"}–{s["auroc_95"][1] if s["auroc_95"] else "-"}) |')
    L += ['', '## T3 Prompt effect (micro-randomized data)', '', 'Binary outcomes: difference in probability (points); counts: change in ratio.', '',
          '| Dataset | Outcome | Decision points | Base rate unprompted | Effect (95%) | Weeks 1–3 | Weeks 4–6 |', '|---|---|---|---|---|---|---|']
    for ds, v in T['t3'].items():
        bin_ = v['scale'].startswith('difference')
        p = (lambda x: '-' if x is None else f'{x * 100:+.1f} pts') if bin_ else (lambda x: '-' if x is None else f'{x:+.0%}')
        ci = lambda c: f' ({p(c[0])} to {p(c[1])})' if c else ''
        L.append(f'| {ds} | {v["outcome"]} | {v["decision_points"]} | {v["base_rate_unprompted"]} | {p(v["effect_ratio_minus_1"])}{ci(v["ci95"])} | {p(v["weeks_1_3"])}{ci(v["weeks_1_3_ci95"])} | {p(v["weeks_4_6"])}{ci(v["weeks_4_6_ci95"])} |')
    L += ['', '## T4 Helper acts: what does this helper turn do?', '', '| Dataset | Coded by | Test turns | Method | Macro-F1 | Kappa |', '|---|---|---|---|---|---|']
    for ds, v in T['t4'].items():
        for k, s in v.items():
            if isinstance(s, dict): L.append(f'| {ds} | {v["coded_by"]} | {v["test_turns"]} | {k} | {s.get("macro_f1", "-")} | {s.get("kappa", "-")} |')
    L += ['', '## T5 Forecast: tomorrow\'s behavior', '', '| Dataset | Person-days | People | Yesterday | 7-day mean | Ridge on lags |', '|---|---|---|---|---|---|']
    for ds, v in T['t5'].items():
        m = list(v.values())[2]
        L.append(f'| {ds} | {v["person_days"]} | {v["people"]} | {m["yesterday"]} | {m["7-day mean"]} | {m["ridge on lags"]} |')
    L += ['', 'MASE: mean absolute error divided by that of "same as yesterday"; under 1 beats it.', '',
          '## Notes', '', '- T1: for a person\'s first intention, the past-rate baseline falls back to the overall rate, computed on all data (a small leak; it affects only first days).',
          '- T4: macro-F1 is over the acts the dataset\'s scheme can code; acts it cannot code count as its "other". The LLM row is a different sample of turns (copilot repo), shown for scale.',
          '- Small datasets give wide intervals; read the intervals first.']
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    E = dv.events()
    T = {'t1': t1(E), 't2': t2(E), 't3': t3(E), 't4': t4(E), 't5': t5(E)}
    json.dump(T, open(os.path.join(R, 'results/tasks.json'), 'w'), indent=1)
    open(os.path.join(R, 'results/TASKS.md'), 'w').write(md(T)); print(md(T))
