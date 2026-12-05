"""Planning promotes studying (Schaaf, Brod, Breitwieser 2025): 357 German 5th-6th graders, 42 days; on randomized evenings
an app asked for an if-then plan for studying vocabulary the next day; the vocabulary app logged whether they studied."""
import collections, csv, os, urllib.request
from schema import ev

DS, DOMAIN = 'planning_studying', 'study'
META = {'name': DS, 'title': 'Planning promotes studying: micro-randomized trial of evening if-then planning prompts for vocabulary study (children)',
        'domain': DOMAIN, 'url': 'https://osf.io/bhmjx/',
        'citation': ('Schaaf M, Brod G, Breitwieser J. Planning promotes studying - the higher the plan quality the better: a '
                     'micro-randomized trial. PsyArXiv preprint (2025), doi:10.31234/osf.io/jsmq4_v2. Data: OSF https://osf.io/bhmjx/'),
        'license': 'CC-BY-4.0 (preprint; the OSF data project states no license)', 'redistribute': False, 'access': 'open download (OSF)',
        'people': 357, 'design': 'micro-randomized trial (daily evening planning prompt; p = 0.5 days 1-19, per-child 0.25-0.75 days 21-40)',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': True, 'measure': True, 'turn': False},
        'notes': ('German-speaking 5th and 6th graders (mean age 11.6), spring 2023. t = study day (0 = onboarding, when every child '
                  'made a first plan). The file is the paper\'s analysis file: days up to the last day a child used the intervention '
                  'app plus one (12,949 child-days); days 20 and 41 (vocabulary-test eve, no prompts) are not in it, and the follow-up '
                  'phase (days 43-63) is not shared. Each evening after 6 pm a push notification asked the child to open the '
                  'intervention app ("PROMPT"); report rows = that ask (answered = app used that day: "plan" or "prompt use"). '
                  'In the app the child answered four 1-5 items about tomorrow (importance, expectation, self-efficacy, commitment: '
                  'measure rows) and, if randomized, saw a planning prompt: "When I ___, then I will study with cabuu!". Prompt rows only '
                  'on days the app was opened (a scheduled prompt was not shown otherwise), prompted = plan seen and made (the file '
                  'cannot tell a seen prompt with no plan from no prompt). p_prompt = 0.5 on days 1-19 (phase 1); in phase 2 (days '
                  '21-40) each child had a probability between 0.25 and 0.75 that is not in the data: p_prompt is None there, and '
                  'p_prompt_child_share = the child\'s observed phase-2 share of plan days among app days. Day 0: p_prompt 1. '
                  'Intentions: one per app-use evening, for the NEXT day (t = study day + 1, set_t = the evening it was made), '
                  'behavior study.vocab_app_day target 1, horizon day, set_by self; strength = the expectation item ("How likely is it '
                  'that you will study vocabulary tomorrow?", 1-5: a behavioral expectation, as in stress_r01), has_plan; on plan days '
                  'cue = the child\'s if-part (plan_text, German), text = the whole sentence, plan_quality = rubric category (1 high, 2 '
                  'lower, 3 no usable situational cue, 4 fake plan; rated by the authors). Behavior study.vocab_app_day = studied in '
                  'the vocabulary app that day (learning_event; the day after a child\'s last row comes from lead.learning_event); '
                  'study.vocab_words = words studied that day (number_words, on study days). Paper: next-day study 76.6% after plan '
                  'days, 73.3% after app days without a plan, 61.9% after no app use; plan vs no plan OR 1.07 [0.92, 1.23].')}
TAXONOMY = {'behaviors': {'study.vocab_app_day': 'studied in a vocabulary learning app that day, 1/0 (app log)',
                          'study.vocab_words': 'vocabulary words studied in the learning app that day (app log)'},
            'constructs': {'goal_importance': 'how important the goal or tomorrow\'s behavior is to the person',
                           'behavioral_expectation': 'self-rated likelihood of doing the behavior (self-prediction)',
                           'goal_commitment': 'how bound to the goal the person feels (e.g. disappointment if missed)'},
            'crosswalk': {}}
URL = 'https://osf.io/download/bfcxv/'

def fetch(raw):
    p = os.path.join(raw, 'data.csv')
    if os.path.exists(p): return
    req = urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks'})
    with urllib.request.urlopen(req) as r, open(p + '.part', 'wb') as o: o.write(r.read())
    os.replace(p + '.part', p)

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

ITEMS = (('AA_importance', 'goal_importance', 'How important is it to you to study vocabulary tomorrow? 1-5'),
         ('AA_expectation', 'behavioral_expectation', 'How likely is it that you will study vocabulary tomorrow? 1-5'),
         ('AA_efficacy', 'self_efficacy', 'I think I can motivate myself to study vocabulary tomorrow. 1-5'),
         ('AA_commitment', 'goal_commitment', "How disappointed would you be if you didn't manage to study vocabulary tomorrow? 1-5"))

def build(raw):
    data = list(csv.DictReader(open(os.path.join(raw, 'data.csv'), newline='', encoding='utf-8-sig')))
    by = collections.defaultdict(dict)
    for r in data: by[r['user']][int(r['studyDay'])] = r
    rows = []
    for u, days in sorted(by.items(), key=lambda x: int(x[0])):
        used2 = [r for d, r in days.items() if d >= 21 and r['app_prompt_use'] != 'no prompt use']
        share2 = round(sum(r['plan'] == '1' for r in used2) / len(used2), 3) if used2 else None
        asked = 0
        for d in sorted(days):
            r = days[d]; used = r['app_prompt_use'] != 'no prompt use'; plan = r['plan'] == '1'
            E = lambda t, seq, kind, **k: rows.append(ev(DS, DOMAIN, u, t, seq, kind, phase=int(r['phase']), **k))
            te = round(d + 18 / 24, 4)
            if d > 0:
                E(te, 0, 'report', asked_by='app', answered=used, latency=None, within='the evening (intervention app after 6 pm)', asked_index=asked,
                  value={k: num(r[k]) for k, _, _ in ITEMS} if used and num(r['AA_importance']) is not None else None)
                asked += 1
            if used:
                p = 1.0 if d == 0 else 0.5 if d < 20 else None
                x = {} if d < 20 else {'p_prompt_child_share': share2}
                E(te, 1, 'prompt', prompted=plan, p_prompt=p, arm='planning_prompt' if plan else 'none', content='if-then plan for studying tomorrow' if plan else None,
                  p_arms={'planning_prompt': p, 'none': 1 - p} if p is not None else None, **x)
                for col, con, ins in ITEMS:
                    v = num(r[col])
                    if v is not None: E(te, 2, 'measure', construct=con, instrument=ins, value=v, range=[1, 5], about='tomorrow')
                q = num(r['score_rating_quality'])
                cue = r['plan_text'] if plan and r['plan_text'] not in ('', 'NA') else None
                E(d + 1, 3, 'intention', behavior='study.vocab_app_day', target=1, unit_of_measure='studied (1/0)', horizon='day', set_by='self',
                  set_t=te, strength=num(r['AA_expectation']), strength_range=[1, 5], has_plan=plan, cue=cue,
                  text=f'Wenn ich {cue}, dann lerne ich mit cabuu!' if cue else None, plan_quality=int(q) if q is not None else None,
                  plan_id=r['plan_id'] if plan else None)
            E(d, 4, 'behavior', behavior='study.vocab_app_day', value=int(r['learning_event']), unit_of_measure='studied (1/0)', source='log', window='day')
            w = num(r['number_words'])
            if w is not None and r['learning_event'] == '1':
                E(d, 5, 'behavior', behavior='study.vocab_words', value=int(w), unit_of_measure='words', source='log', window='day')
            if d + 1 not in days and d + 1 not in (20, 41) and r['lead.learning_event'] in ('0', '1'):
                E(d + 1, 4, 'behavior', behavior='study.vocab_app_day', value=int(r['lead.learning_event']), unit_of_measure='studied (1/0)',
                  source='log', window='day', from_lead=True)
    return rows
