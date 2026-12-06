"""One page per dataset: where it comes from, how it maps into the standard format, and what it shows.
python3 -I scripts/profiles.py -> catalog.json, datasets/README.md, datasets/<name>.md, datasets/profiles.json  (stdlib only)

Cards come from datasets.json (adapters) and LEGACY below. The format summary of a dataset is computed when its
events.jsonl is on this machine and kept in datasets/profiles.json otherwise, so the pages do not depend on which
datasets this machine could fetch. Results come from tasks.json, cards.json, cross.json, validity.json, t6.json.
"""
import collections, json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
R = os.path.join(H, '..'); OUT = os.path.join(R, 'datasets')
import schema, taxonomy

LEGACY = {  # the five datasets built by standardize.py + common.py (no adapter file yet)
    'heartsteps': dict(title='HeartSteps V1: micro-randomized walking prompts', license='CC-BY-4.0', redistribute=True, design='micro-randomized trial (5 decision points a day, 42 days, prompt with probability 0.6 when available)',
                       citation='Klasnja P, Smith S, Seewald NJ, Lee A, Hall K, Luers B, Hekler EB, Murphy SA. Efficacy of contextually tailored suggestions for physical activity: a micro-randomized optimization trial of HeartSteps. Ann Behav Med 53:573 (2019).',
                       notes='Walking, not a behavior the person chose to work on. The behavior row is steps in the 30 minutes after the decision point, with the 30 minutes before in `before`. A report row exists only when a prompt was sent (thumbs up or down before the next prompt).'),
    'lifesnaps': dict(title='LifeSnaps: Fitbit, daily surveys, self-set step goals', license='CC-BY-4.0', redistribute=True, design='observational (wearable plus daily surveys, about 4 months)',
                      citation='Yfantidou S, Karagianni C, Efstathiou S, Vakali A, Palotti J, Giakatos DP, Marchioro T, Kazlouski A, Ferrari E, Girdzijauskas S. LifeSnaps, a 4-month multi-modal dataset capturing unobtrusive snapshots of our lives in the wild. Sci Data 9:663 (2022).',
                      notes='Daily surveys ran in two rounds with a pause of about three months: a day counts as an ask only when the survey was running. The step goal is the one the person chose that day (a range; the lower end is the target).'),
    'uic': dict(title='UIC health-coaching SMS', license='CC-BY-NC-4.0', redistribute=False, design='observational corpus (a human coach and a patient text for 8 weeks about a weekly walking goal)',
                citation='Gupta I, Di Eugenio B, Ziebart B, Baiju A, Liu B, Gerber B, Sharp L, Nabulsi N, Smart M. Human-human health coaching via text messages: corpus, annotation, and analysis. SIGDIAL 2020.',
                notes='Helper acts are a model\'s labels, not hand-coded, and the scheme has no reflection label. A report row is a coach text; answered = the patient replied within 24 hours.'),
    'annomi': dict(title='AnnoMI: expert-coded motivational interviewing', license='public domain per the paper; no license file', redistribute=False, design='observational corpus (staged demonstrations of high- and low-quality MI, transcribed from video)',
                   citation='Wu Z, Balloccu S, Kumar V, Helaoui R, Reiter E, Reforgiato Recupero D, Riboni D. Anno-MI: a dataset of expert-annotated counselling dialogues. ICASSP 2022; Future Internet 15:110 (2023).',
                   notes='Demonstrations chosen to contrast good and poor practice, not real sessions. No affirmation code: affirmations sit in "other". Seven conversations were coded by 10 experts each.'),
    'esconv': dict(title='ESConv: emotional-support chats with strategies', license='CC-BY-NC-4.0', redistribute=False, design='observational corpus (crowd workers as helper and seeker; the helper marks each turn\'s strategy)',
                   citation='Liu S, Zheng C, Demasi O, Sabour S, Li Y, Yu Z, Jiang Y, Huang M. Towards emotional support dialog systems. ACL 2021.',
                   notes='Strategy labels are the helper\'s own. Distress is rated by the seeker before and right after the chat. Observational: helpers choose strategies in response to the seeker.')}
SHARE = {'intention_strength': 'Intentions with a rated strength', 'available': 'Moments the person was available', 'prompted': 'Prompt rows where a prompt was sent',
         'answered': 'Asks answered', 'inferred': 'Asks reconstructed from the protocol, not logged'}
TASKS = {'t1': 'T1 enactment', 't2': 'T2 disengagement', 't3': 'T3 prompt effect', 't4': 'T4 helper acts', 't5': 'T5 forecast'}

def J(f):
    p = os.path.join(R, f); return json.load(open(p)) if os.path.exists(p) else {}

def catalog():
    """All cards. Counts are refreshed for datasets built here and kept as last recorded for the rest."""
    C = J('catalog.json'); meta = J('datasets.json')
    for n, m in meta.items(): C[n] = {**C.get(n, {}), **m, 'units': int(m['units']), 'rows': int(m['rows'])}
    for n, m in LEGACY.items(): C[n] = {**C.get(n, {}), **m, 'name': n, 'domain': taxonomy.DOMAIN[n]}
    return C

def top(c, n=6): return [[k, v] for k, v in c.most_common(n)] + ([['(other)', sum(c.values()) - sum(v for _, v in c.most_common(n))]] if len(c) > n else [])

def profile(name, sample):
    """How this dataset fills the standard format: per kind, what the fields hold."""
    p = os.path.join(R, 'data', name, 'events.jsonl')
    k = collections.Counter(); units = set(); span = {}; F = collections.defaultdict(collections.Counter); num = collections.defaultdict(list); first = {}; no_t = 0
    for l in open(p):
        r = json.loads(l); kd = r['kind']; k[kd] += 1; units.add(r['unit'])
        if r['t'] is None: no_t += 1
        else:
            s = span.setdefault(r['unit'], [r['t'], r['t']]); s[0] = min(s[0], r['t']); s[1] = max(s[1], r['t'])
        if kd not in first: first[kd] = r
        if kd == 'intention':
            F['intention: behavior, horizon, set by'][f'{r["behavior"]}, {r["horizon"]}, {r["set_by"]}'] += 1; num['intention_strength'].append(r.get('strength') is not None)
        elif kd == 'opportunity': num['available'].append(bool(r['available']))
        elif kd == 'prompt':
            num['prompted'].append(bool(r['prompted'])); F['prompt: probability of prompting'][str(r['p_prompt'])] += 1
            if r.get('arm') is not None: F['prompt: arm'][str(r['arm'])[:60]] += 1
        elif kd == 'report':
            F['report: asked by, counted as answered within'][f'{r["asked_by"]}, {r["within"]}'] += 1; num['answered'].append(r['answered']); num['inferred'].append(bool(r.get('inferred')))
        elif kd == 'behavior': F['behavior: name, unit, source, window'][f'{r["behavior"]}, {r["unit_of_measure"]}, {r["source"]}, {r["window"]}'] += 1
        elif kd == 'measure': F['measure: construct'][r['construct']] += 1
        elif kd == 'turn':
            F['turn: role'][str(r['role'])] += 1
            if r['act']: F['turn: helper act (shared vocabulary)'][r['act']] += 1; F['turn: act coded by'][str(r['act_source'])] += 1
        elif kd == 'outcome': F['outcome: name'][str(r['name'])] += 1
    days = sorted(b - a for a, b in span.values())
    P = {'units': len(units), 'events': sum(k.values()), 'kinds': {x: k[x] for x in schema.KINDS if k[x]},
         'median_days_observed': round(days[len(days) // 2], 1) if days else None, 'events_without_time': no_t,
         'fields': {f: top(c) for f, c in F.items()}, 'shares': {f: round(sum(v) / len(v), 3) for f, v in num.items() if v}}
    if sample:
        P['samples'] = {}
        for kd, r in first.items():
            r = {a: (b[:90] + '...' if isinstance(b, str) and len(b) > 90 else b) for a, b in r.items()}
            P['samples'][kd] = r
    return P

def committed():
    try: out = subprocess.run(['git', '-C', R, 'ls-files', 'data'], capture_output=True, text=True).stdout
    except OSError: return set()
    return {l.split('/')[1] for l in out.splitlines() if l.endswith('events.jsonl')}

pct = lambda x: '-' if x is None else f'{x * 100:.0f}%'
ci = lambda c: f' ({c[0]} to {c[1]})' if c else ''
pci = lambda c: f' ({c[0] * 100:.0f} to {c[1] * 100:.0f}%)' if c else ''

def results(name, T, K, X, V, S):
    """Everything the result files say about this dataset, as short lines."""
    L = []
    v = T.get('t1', {}).get(name)
    if v:
        b = v['baselines']; pr = b["person's own past rate"]; xd = b.get('logistic regression, trained on the other datasets'); best = max(('logistic regression', 'gradient boosting'), key=lambda m: b[m]['auroc'])
        s = f'- **Will an intention be carried out? (T1)** {v["intentions"]:,} intentions of {v["people"]:,} people, {pct(v["enacted"])} carried out. AUROC: the person\'s own past rate {pr["auroc"]}{ci(pr["auroc_95"])}; best model here ({best}) {b[best]["auroc"]}'
        if xd: s += f'; a model trained only on the other datasets {xd["auroc"]}{ci(xd["auroc_95"])}'
        if 'intention strength alone' in b: s += f'; rated intention strength alone {b["intention strength alone"]["auroc"]}'
        L.append(s + '.')
    v = T.get('t2', {}).get(name)
    if v:
        w = v['week-1 answer rate (no training)']; n_pos = round(v['people'] * v['quiet_later']); small = min(n_pos, v['people'] - n_pos) < 10
        L.append(f'- **Will this person go quiet? (T2)** {v["people"]:,} people, {pct(v["quiet_later"])} answer under half in weeks 2-4. Week-1 answer rate alone: AUROC {w["auroc"]}{ci(w["auroc_95"])}.' + (f' Only {min(n_pos, v["people"] - n_pos)} people in the smaller class: read the interval, not the number.' if small else ''))
    v = T.get('t3', {}).get(name)
    if v:
        binary = v['scale'].startswith('difference'); f = (lambda x: '-' if x is None else f'{x * 100:+.1f} points') if binary else (lambda x: '-' if x is None else f'{x:+.0%}')
        c = lambda z: f' ({f(z[0])} to {f(z[1])})' if z else ''
        L.append(f'- **What does a prompt change? (T3)** {v["outcome"]}; {v["decision_points"]:,} randomized moments; unprompted level {v["base_rate_unprompted"]}. Effect {f(v["effect_ratio_minus_1"])}{c(v["ci95"])}; weeks 1-3 {f(v["weeks_1_3"])}{c(v["weeks_1_3_ci95"])}; weeks 4-6 {f(v["weeks_4_6"])}{c(v["weeks_4_6_ci95"])}.')
    v = T.get('t4', {}).get(name)
    if v:
        L.append(f'- **What does a helper turn do? (T4)** {v["test_turns"]:,} test turns, coded by {v["coded_by"]}. Bag of words trained here: kappa {v["bag of words, in-domain"]["kappa"]}; trained on the other corpora: {v["bag of words, trained on the other datasets"]["kappa"]}.')
    v = T.get('t5', {}).get(name)
    if v:
        m = v["mase (1.0 = yesterday's value)"]
        L.append(f'- **Tomorrow\'s behavior (T5)** {v["person_days"]:,} person-days, {v["people"]:,} people. Error relative to "same as yesterday" (1.0): 7-day mean {m["7-day mean"]}, ridge on lags {m["ridge on lags"]}.')
    a = X.get('answering', {}).get(name)
    if a:
        s = f'- **Answering when asked** ({a["asked_by"]}; answered = {a["answer_window"]}): {pct(a["answered"])}{pci(a.get("answered_95"))} of {a.get("asks", 0):,} asks, {a["people"]:,} people.'
        if a.get('week1_to_week4') is not None: s += f' Week 4 is {a["week1_to_week4"]} of week 1.'
        if a.get('week1_predicts_weeks_2_4_rho') is not None: s += f' Week 1 vs weeks 2-4 across people: rho {a["week1_predicts_weeks_2_4_rho"]}{ci(a.get("week1_95"))}.'
        L.append(s)
    for key, v in X.get('acts', {}).items():
        if key.split(',')[0] == name:
            sh = ', '.join(f'{k} {pct(v[k])}' for k in taxonomy.ACTS if isinstance(v.get(k), (int, float)))
            L.append(f'- **What helpers do** ({key}; {v["conversations"]:,} conversations, coded by {v["coded_by"]}): {sh}.')
    v = X.get('listening', {}).get(name)
    if v: L.append(f'- **Listening and outcome** ({v["outcome"]}): share of questions and reflections vs outcome, rho {v["listening_vs_outcome_rho"]}{ci(v.get("listening_95"))}.')
    cards = [c for c in K.get('cards', []) if c['dataset'] == name and c.get('reliability') is not None]
    if cards:
        L.append('- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): ' +
                 '; '.join(f'{c["metric"]} {c["reliability"]} ({c["people_in_reliability"]:,} people' + (f', first vs second two weeks {c["test_retest"]}' if c.get('test_retest') is not None else '') + ')' for c in cards) + '.')
    for v in K.get('intention_behavior', []):
        if v['dataset'] == name:
            L.append(f'- **Rated intention vs doing it**: across people rho {v["between_people_rho"]}{ci(v.get("between_ci95"))}; within a person {v["within_person_rho"]}; {pct(v["gap_strong_not_done"])} of {v["strong_intentions"]:,} strong intentions were not carried out.')
    names_ = {'report_early': 'report rate', 'enact_early': 'enactment rate', 'recovery_early': 'return after a miss', 'strength_early': 'intention strength',
              'report_late': 'report rate', 'enact_late': 'enactment rate', 'active_late': 'still active'}
    vs = [v for v in V.get('validity', []) if v['dataset'] == name and v.get('rho') is not None]
    if vs:
        L.append('- **Do the first two weeks predict the next two?** ' + '; '.join(f'{names_[v["early"]]} → {names_[v["later"]]}: rho {v["rho"]}{ci(v.get("ci95"))}, {v["people"]:,} people' for v in vs) + '.')
    ts = [t for t in S if t['dataset'] == name]
    if ts:
        sig = [t for t in ts if t.get('effect_ci95') and (t['effect_ci95'][0] > 0 or t['effect_ci95'][1] < 0)]
        L.append(f'- **Randomized moves (T6)**: {len(ts)} comparisons, {len(sig)} with an interval that leaves out 0 (not adjusted for the number of comparisons). ' +
                 ('All in [T6.md](../results/T6.md).' if len(ts) > 8 else ''))
        L += [f'  - {t["arm"]} vs {t["control"]}, {t["outcome"]}: {t["effect"]:+}{ci(t["effect_ci95"])}' for t in (ts if len(ts) <= 8 else [])]
    return L

def page(name, c, P, res, here):
    L = [f'# {name}', '', c.get('title', ''), '',
         '| | |', '|---|---|', f'| Domain | {c["domain"]} |', f'| Design | {c.get("design", "-")} |', f'| Size | {c["units"]:,} units (people or conversations), {c["rows"]:,} events |',
         f'| Source | {c["url"]} |', f'| License | {c["license"]} |', f'| Access | {c.get("access", "open download")} |',
         f'| In this repo | {"yes: `data/" + name + "/events.jsonl`" if here else "no (license or size): `python3 -I scripts/build.py " + name + "` fetches and builds it"} |',
         f'| Cite | {c.get("citation", "see source")} |', '']
    L += ['## In the standard format', '']
    kinds = (P or {}).get('kinds') or c.get('kinds') or {}
    L += ['| Kind | Events |', '|---|---|'] + [f'| {k} | {kinds[k]:,} |' if kinds[k] is not None else f'| {k} | yes |' for k in schema.KINDS if k in kinds] + ['']
    if P:
        L.append(f'Each unit is observed for a median of {P["median_days_observed"]} days. ' + (f'{P["events_without_time"]:,} events have no time (the source gives none). ' if P['events_without_time'] else '') +
                 ' '.join(f'{SHARE[k]}: {pct(v)}.' for k, v in P['shares'].items() if not (k == 'inferred' and v == 0)))
        L.append('')
        for f, vals in P['fields'].items():
            L += [f'**{f}**', ''] + [f'- `{k}`: {v:,}' for k, v in vals] + ['']
        if P.get('samples'):
            L += ['First row of each kind, as stored:', '', '```json'] + [json.dumps(r, ensure_ascii=False) for r in P['samples'].values()] + ['```', '']
    else:
        L += ['Not built on the machine that wrote this page, so the field summary is missing. Build it and rerun `scripts/profiles.py`.', '']
    if c.get('notes'): L += ['## What a reader must know', '', c['notes'], '']
    L += ['## What it shows', ''] + (res or ['Nothing yet: this dataset is in the format but in none of the tasks or tables.']) + ['']
    L += ['Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).', '']
    return '\n'.join(L)

def main():
    os.makedirs(OUT, exist_ok=True)
    C = catalog(); json.dump(C, open(os.path.join(R, 'catalog.json'), 'w'), indent=1, ensure_ascii=False)
    pp = os.path.join(OUT, 'profiles.json'); PR = json.load(open(pp)) if os.path.exists(pp) else {}
    git = committed()
    for n in C:
        if os.path.exists(os.path.join(R, 'data', n, 'events.jsonl')):
            PR[n] = profile(n, sample=n in git and bool(C[n].get('redistribute')))
            C[n]['units'], C[n]['rows'], C[n]['kinds'] = PR[n]['units'], PR[n]['events'], PR[n]['kinds']
    json.dump(PR, open(pp, 'w'), indent=1, ensure_ascii=False); json.dump(C, open(os.path.join(R, 'catalog.json'), 'w'), indent=1, ensure_ascii=False)
    T, K, X, V, S = J('results/tasks.json'), J('results/cards.json'), J('results/cross.json'), J('results/validity.json'), J('results/t6.json') or []
    used = collections.defaultdict(list)
    for t, lab in TASKS.items():
        for n in T.get(t, {}): used[n].append(lab.split()[0])
    for t in S:
        if 'T6' not in used[t['dataset']]: used[t['dataset']].append('T6')
    for n, c in C.items():
        open(os.path.join(OUT, n + '.md'), 'w').write(page(n, c, PR.get(n), results(n, T, K, X, V, S), n in git))
    idx = ['# Datasets', '', f'{len(C)} datasets, {len({c["domain"] for c in C.values()})} domains, {sum(c["units"] for c in C.values()):,} units (people or conversations), {sum(c["rows"] for c in C.values()):,} events. '
           'One page each: source and license, how it fills the standard format, what it shows. ✓ = the dataset has events of that kind.', '',
           '| Domain | Dataset | Design | Units | Events | ' + ' | '.join(schema.KINDS) + ' | Used in |', '|---|---|---|---|---|' + '---|' * len(schema.KINDS) + '---|']
    for n, c in sorted(C.items(), key=lambda x: (x[1]['domain'], x[0])):
        d = c.get('design', '-'); d = d.split(' (')[0].split(':')[0].split(',')[0][:40]
        idx.append(f'| {c["domain"]} | [{n}]({n}.md) | {d} | {c["units"]:,} | {c["rows"]:,} | ' + ' | '.join('✓' if k in (c.get('kinds') or {}) else '' for k in schema.KINDS) + f' | {", ".join(sorted(used[n])) or "-"} |')
    k = collections.Counter(x for c in C.values() for x in (c.get('kinds') or {}))
    idx += ['', 'Datasets per kind: ' + ', '.join(f'{x} {k[x]}' for x in schema.KINDS) + '.', '', 'Written by `scripts/profiles.py`.', '']
    open(os.path.join(OUT, 'README.md'), 'w').write('\n'.join(idx)); print(len(C), 'pages;', len(PR), 'with a field summary')

if __name__ == '__main__':
    main()
