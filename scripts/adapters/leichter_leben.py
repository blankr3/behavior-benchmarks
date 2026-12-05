"""Leichter Leben (Salzburg): 8 weeks of evening EMA during a diabetes-prevention course: tomorrow's intentions for physical activity
and healthy eating, self-efficacy, and today's self-rated behavior, all on 0-100 sliders."""
import csv, json, os, urllib.request
from datetime import datetime, timedelta, timezone
from schema import ev

DS, DOMAIN = 'leichter_leben', 'physical activity'
META = {'name': DS, 'title': 'Leichter Leben: daily intentions, self-efficacy and self-rated activity and eating in a health promotion course',
        'domain': DOMAIN, 'url': 'https://osf.io/ubvn5/',
        'citation': ('Aulbach MB, Blechert J (2024). Positive associations between day-level physical activity and healthy eating in '
                     'participants of a health promotion course: an exploratory study. Preprint; data and materials: OSF https://osf.io/ubvn5/.'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download', 'people': 28,
        'design': 'observational EMA (one evening prompt a day) during a group health promotion course',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': (
            'Austrian adults (mostly women, mean age ~56) with high BMI, blood sugar or lipids in a 6-session diabetes-prevention course '
            '(Pre-dias, health insurer run), April-June 2023; German items, m-path app, one push prompt a day at 21:00 for 56-57 days. '
            'All 28 people in the file are kept; the paper analysed 25 (excluded people with fewer than 10 pairs of consecutive days). '
            'Each evening: "How physically active were you today for your health?" and "How healthily did you eat today?" '
            '(0-100 sliders; PA instructions: 0 = none, 100 = the most the person could do in their condition, work activity excluded), '
            'then intentions for tomorrow ("How much are you intending to be physically active for your health / eat healthily tomorrow?" '
            '0-100) and self-efficacy for those intentions (0-100). An intention row sits on the day it is FOR (answer day + 1). '
            'Strength = the intention rating; target = the same rating, so enacted = the next evening\'s behavior rating >= the intention, '
            'i.e. the paper\'s intention-behavior gap (IBG = intention - behavior) <= 0. Because target and strength are the same number, '
            'stronger intentions are harder to "enact" here; use the behavior value for graded analyses. Behavior and intention are '
            'self-rated perceptions, not measured amounts. '
            'Reports: one per prompt (sentBeepId). When a prompt was answered after a reminder, the file holds only the reminder row, '
            'pointing to the original beep; latency is measured from the original send. A few prompts were answered twice or a day '
            'late: answers are dated to the day of the answer (shifted 6 h so a just-after-midnight answer counts for the evening '
            'before) and only the first answer per person-day is used. Timestamps are local time stored as epoch seconds. '
            'Measures: daily self-efficacy, mood, tiredness, stress (time pressure, burden), sleep hours as a behavior; baseline WHO-5 '
            '(as given, 0-100), IPAQ MET-min/week (not truncated: one value is 61,560), implicit theory of willpower, transfer '
            'cognitions (TRACS) and compensatory health beliefs per behavior, AUDIT. Course session attendance items '
            '(participation_today_yesno) are not converted.')}
TAXONOMY = {
    'behaviors': {'physical_activity.health_activity_rating': 'self-rated physical activity for health that day, 0-100 slider',
                  'diet.healthy_eating_rating': 'self-rated healthiness of eating that day, 0-100 slider',
                  'sleep.hours': 'hours slept last night (self-report)'},
    'constructs': {'perceived_stress': 'how stressful life feels: PSS over the last month, or an EMA rating of the moment or the day (instrument says which)',
                   'mood': 'self-rated mood (valence), EMA', 'fatigue': 'self-rated tiredness, EMA',
                   'wellbeing': 'subjective well-being (WHO-5)', 'willpower_theory': 'implicit theory of willpower: limited vs non-limited resource (Job et al. 2010)',
                   'transfer_cognitions': 'beliefs that succeeding in one health behavior carries over to another (TRACS)',
                   'compensatory_health_beliefs': 'beliefs that a healthy act can make up for an unhealthy one',
                   'alcohol_use': 'hazardous drinking (AUDIT sum, 0-40)'},
    'crosswalk': {}}

NODE = 'https://api.osf.io/v2/nodes/ubvn5/files/osfstorage/'
FILE, OUT, MAX = 'LeichterLeben_all_22.02.24.csv', 'll.csv', 200 * 2 ** 20

def fetch(raw):
    p = os.path.join(raw, OUT)
    if os.path.exists(p): return
    req = urllib.request.Request(NODE, headers={'User-Agent': 'behavior-benchmarks'})
    for item in json.load(urllib.request.urlopen(req))['data']:
        a = item['attributes']
        if a['name'] == FILE:
            if a['size'] and a['size'] > MAX: raise SystemExit(f'{FILE} is over 200 MB')
            urllib.request.urlretrieve(item['links']['download'], p + '.part'); os.replace(p + '.part', p); return
    raise SystemExit(f'{DS}: {FILE} not found on OSF')

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def local(ts): return datetime.fromtimestamp(ts, timezone.utc)   # stored epochs are already local clock time

BEH = (('PA_today', 'PA_intentions_tmrw', 'PA_selfefficacy', 'physical_activity.health_activity_rating', 'physical activity'),
       ('eat_today', 'eat_intention_tmrw', 'eat_selfefficacy', 'diet.healthy_eating_rating', 'healthy eating'))
DAILY = (('mood_today', 'mood', 'EMA: how was your mood today? 0-100'), ('tired_day', 'fatigue', 'EMA: how tired were you today? 0-100'),
         ('stress_timepressure', 'perceived_stress', 'EMA: I had the feeling not to have enough time for my tasks today, 0-100'),
         ('stress_burden', 'perceived_stress', 'EMA: I feel very burdened today, 0-100'))
BASE = (('WHO5_pre_sum', 'wellbeing', 'WHO-5 well-being index, percentage score', [0, 100]),
        ('MET_total', 'activity_level', 'IPAQ, MET-minutes per week', None),
        ('willpower_mean', 'willpower_theory', 'implicit theories of willpower, 12 items, mean as scored by the authors', [1, 6]),
        ('TRACS_PA_mean', 'transfer_cognitions', 'TRACS, physical activity to eating, mean', [1, 6]),
        ('TRACS_EAT_mean', 'transfer_cognitions', 'TRACS, eating to physical activity, mean', [1, 6]),
        ('CHB_PA_mean', 'compensatory_health_beliefs', 'compensatory health beliefs, physical activity, 2 items, mean', [1, 5]),
        ('CHB_EAT_mean', 'compensatory_health_beliefs', 'compensatory health beliefs, eating, 2 items, mean', [1, 5]),
        ('AUDIT_sum', 'alcohol_use', 'AUDIT, 10 items, sum', [0, 40]))

def build(raw):
    rows, data = [], list(csv.DictReader(open(os.path.join(raw, OUT), newline='')))
    first, beeps, answers, base = {}, {}, {}, {}
    for r in data:
        u, sent = r['connectionId'], num(r['timeStampSent'])
        orig = num(r['originalTimeStampSent']) if num(r['reminderForOriginalSentBeepId']) else sent
        d0 = local(orig).date(); first[u] = min(first.get(u, d0), d0)
        b = beeps.setdefault((u, r['sentBeepId']), {'sent': orig, 'starts': [], 'reminded': bool(num(r['reminderForOriginalSentBeepId']))})
        start = num(r['timeStampStart'])
        if start is not None:
            b['starts'].append(start)
            ad = (local(start) - timedelta(hours=6)).date()
            if (u, ad) not in answers or start < num(answers[(u, ad)]['timeStampStart']): answers[(u, ad)] = r
        base.setdefault(u, r)
    asked = {}
    for (u, _), b in sorted(beeps.items(), key=lambda kv: (kv[0][0], kv[1]['sent'])):
        t = (local(b['sent']).date() - first[u]).days; n = asked.get(u, 0); asked[u] = n + 1
        lat = round((min(b['starts']) - b['sent']) / 3600, 3) if b['starts'] else None
        rows.append(ev(DS, DOMAIN, u, t, 0, 'report', asked_by='app', answered=bool(b['starts']), latency=lat, value=None,
                       within='the evening (21:00 push, reminder if unanswered)', asked_index=n, reminded=b['reminded']))
    for (u, ad), r in answers.items():
        t = (ad - first[u]).days
        for today, tmrw, se, name, label in BEH:
            v = num(r[today])
            if v is not None:
                rows.append(ev(DS, DOMAIN, u, t, 1, 'behavior', behavior=name, value=v, unit_of_measure='0-100 rating', source='self', window='day'))
            i = num(r[tmrw])
            if i is not None:
                rows.append(ev(DS, DOMAIN, u, t + 1, 0, 'intention', behavior=name, target=i, unit_of_measure='0-100 rating', horizon='day',
                               cue=None, set_by='self', strength=i, strength_range=[0, 100]))
            s = num(r[se])
            if s is not None:
                rows.append(ev(DS, DOMAIN, u, t, 2, 'measure', construct='self_efficacy', value=s, range=[0, 100],
                               instrument=f'EMA: how confident are you that you can implement this intention ({label}, tomorrow)? 0-100'))
        for col, con, inst in DAILY:
            v = num(r[col])
            if v is not None: rows.append(ev(DS, DOMAIN, u, t, 2, 'measure', construct=con, instrument=inst, value=v, range=[0, 100]))
        v = num(r['sleephours'])
        if v is not None:
            rows.append(ev(DS, DOMAIN, u, t, 1, 'behavior', behavior='sleep.hours', value=v, unit_of_measure='hours', source='self', window='night before'))
    for u, r in base.items():
        for col, con, inst, rng in BASE:
            v = num(r[col])
            if v is not None: rows.append(ev(DS, DOMAIN, u, 0, 3, 'measure', construct=con, instrument=inst, value=v, range=rng, when='baseline'))
    return rows
