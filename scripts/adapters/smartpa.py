"""SmartPA (Haag, Blechert; University of Salzburg and LBI-DHP): 52 adults, 21 days, 4 smartphone EMA prompts a day on
intention to be active, action planning, self-reported activity since the last prompt, plans for tomorrow, stress and mood."""
import collections, csv, os, urllib.request
from datetime import date, datetime
from schema import ev

DS, DOMAIN = 'smartpa', 'physical activity'
FILES = ('smartpa_data_merged_160523.csv', 'smartpa_pre_merged_110523.csv')
META = {'name': DS, 'title': 'SmartPA: EMA of physical activity intentions, plans, stress and mood (4 prompts a day, 21 days)',
        'domain': DOMAIN, 'url': 'https://zenodo.org/records/10960402',
        'citation': ('Haag D, Blechert J. Data for "The Role of Mood and Stress in Physical Activity Engagement: Insights from Ecological '
                     'Momentary Assessment". Zenodo (2024), doi:10.5281/zenodo.10960402. SmartPA study, University of Salzburg and '
                     'Ludwig Boltzmann Institute for Digital Health and Prevention.'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download (Zenodo)', 'people': 52,
        'design': 'observational EMA (4 prompts a day for 21 days), several cohorts 2020-2023',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': ('German-speaking adults (Austria), cohorts from June 2020 to May 2023; the file is a full grid of 52 people x 21 days x '
                  '4 signals (about 9:00, 13:00, 17:00, 21:00). No codebook is published: item meanings below are read from the item '
                  'names and their skip patterns. t = days since the person\'s first EMA date + the local clock time the prompt was '
                  'started (timestamps carry a Z but are local clock times), or the signal\'s nominal hour when not started. '
                  'report: one per signal, answered = started (date.started). latency (hours from the nominal hour) is given only where '
                  'date.sent sits exactly on the hour (the 2022-23 cohorts, where it is the scheduled time); in the 2020 cohorts '
                  'date.sent is the submit time, so latency is None. '
                  'Intentions: (1) every answered signal asks "Intention" (yes/no; read as intending to be active before the next '
                  'prompt). A yes becomes an intention row, behavior physical_activity.active_since_last_prompt, target 1, horizon '
                  'deadline, due_t = the next signal\'s time, link = this signal; strength None; action_planning = ActPlan (0-100, how '
                  'concretely planned; asked only after a yes) and plan_self_efficacy = ActPlanSE are on the row. Only intentions whose '
                  'next signal was answered are written (otherwise enactment is unknown; next_answered false rows are left out). Every '
                  'answer, yes or no, is also a measure intention_strength 1/0. (2) the evening signal asks "Plan_Tomorrow" (yes/no) and, '
                  'after a yes, planned intense and moderate minutes for tomorrow (IntenseMin_Plan, ModerateMin_Plan): an intention for '
                  'the next day on physical_activity.mvpa_minutes_self, target = planned intense + moderate minutes (None when no '
                  'minutes were given), horizon day; ExPlan_Tomorrow (0-100, meaning unknown) is kept as explan_tomorrow. '
                  'Behavior: at each answered signal, physical_activity.active_since_last_prompt (PA_retro_merged: any activity since the '
                  'last prompt, yes/no; the authors\' merge of retrospective and already-reported activity) and '
                  'physical_activity.mvpa_minutes_self = IntenseMin_merged + ModerateMin_merged (0 when no activity), window "since the '
                  'last prompt"; summed per day these give the daily minutes the day intention is matched to (unanswered signals '
                  'undercount a day; the 9:00 signal covers the previous evening). Activity types, enjoyment, company and FailPlan '
                  '(a planned activity did not happen; PlanBarr = why, free text) are on the behavior row. Measures per answered '
                  'signal: perceived_stress (mean of PSS1-2, 0-100), positive_affect (mean of happy, relaxed, active, energetic, '
                  '0-100), negative_affect (mean of irritated, concerned, depressed, nervous, stressed out), fatigue (tired), motivation '
                  '(MotPA) and perceived_barriers (BarrPA), all 0-100 sliders. The baseline questionnaire (smartpa_pre) has unlabeled '
                  'items (stage, self-efficacy, BREQ, SSPAS...) and links to only 29 of the 52 people by number: not converted. Free '
                  'text in the daily file lost its umlauts in the source (bytes replaced); read as latin-1 and kept as is.')}
TAXONOMY = {'behaviors': {'physical_activity.active_since_last_prompt': 'self-report of any physical activity since the previous EMA prompt, 1/0',
                          'physical_activity.mvpa_minutes_self': 'self-reported minutes of moderate plus vigorous activity in the window'},
            'constructs': {'motivation': 'how motivated the person feels to do the target behavior (single rating)',
                           'perceived_barriers': 'how much the person feels kept from the behavior right now (single rating)',
                           'action_planning': 'how concretely the person has planned when, where and how to act'},
            'crosswalk': {}}
HOURS = {'1': 9, '2': 13, '3': 17, '4': 21}

def fetch(raw):
    for f in FILES:
        p = os.path.join(raw, f)
        if os.path.exists(p): continue
        req = urllib.request.Request(f'https://zenodo.org/api/records/10960402/files/{f}/content', headers={'User-Agent': 'behavior-benchmarks'})
        with urllib.request.urlopen(req) as r, open(p + '.part', 'wb') as o: o.write(r.read())
        os.replace(p + '.part', p)

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def when(s): return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ') if s and s != 'NA' else None
def mean(xs): xs = [x for x in xs if x is not None]; return round(sum(xs) / len(xs), 2) if xs else None
def yes(s): return {'Ja': True, 'Nein': False}.get(s)

def build(raw):
    data = list(csv.DictReader(open(os.path.join(raw, FILES[0]), newline='', encoding='latin-1')))
    by = collections.defaultdict(list)
    for r in data: by[r['user.id']].append(r)
    rows = []
    for u, rs in sorted(by.items()):
        rs.sort(key=lambda r: (r['date'], int(r['signal'])))
        d0 = date.fromisoformat(rs[0]['date'])
        def tt(r):
            s = when(r['date.started']); day = (date.fromisoformat(r['date']) - d0).days
            return round(day + ((s.hour + s.minute / 60) if s else HOURS[r['signal']]) / 24, 4)
        for i, r in enumerate(rs):
            t, sig = tt(r), r['signal']; s = when(r['date.started'])
            E = lambda seq, kind, tm=t, **k: rows.append(ev(DS, DOMAIN, u, tm, seq, kind, signal=int(sig), **k))
            sent = when(r['date.sent']); lat = None
            if s and sent and sent.minute == 0 and sent.second == 0 and s >= sent: lat = round((s - sent).total_seconds() / 3600, 3)
            E(0, 'report', asked_by='app', answered=s is not None, latency=lat, value=None, within='until the next prompt', asked_index=i)
            if s is None: continue
            for con, ins, cols in (('perceived_stress', 'EMA perceived stress, mean of 2 PSS items (0-100 sliders)', ('PSS1', 'PSS2')),
                                   ('positive_affect', 'EMA mood: mean of happy, relaxed, active, energetic (0-100)', ('PANAS_01_happy', 'PANAS_02_relaxed', 'PANAS_03_active', 'PANAS_09_energetic')),
                                   ('negative_affect', 'EMA mood: mean of irritated, concerned, depressed, nervous, stressed out (0-100)',
                                    ('PANAS_04_irritated', 'PANAS_05_concerned', 'PANAS_06_depressed', 'PANAS_07_nervous', 'PANAS_08_stressed_out')),
                                   ('fatigue', 'EMA mood: tired (0-100)', ('PANAS_10_tired',)),
                                   ('motivation', 'EMA: motivation to be physically active (MotPA, 0-100)', ('MotPA',)),
                                   ('perceived_barriers', 'EMA: barriers to physical activity right now (BarrPA, 0-100)', ('BarrPA',))):
                v = mean([num(r[c]) for c in cols])
                if v is not None: E(1, 'measure', construct=con, instrument=ins, value=v, range=[0, 100])
            it = yes(r['Intention'])
            if it is not None:
                E(1, 'measure', construct='intention_strength', instrument='EMA: intend to be physically active (yes/no; read as before the next prompt)', value=int(it), range=[0, 1])
            nx = rs[i + 1] if i + 1 < len(rs) else None
            if it and nx is not None and when(nx['date.started']) is not None:
                E(2, 'intention', behavior='physical_activity.active_since_last_prompt', target=1, unit_of_measure='active (1/0)', horizon='deadline',
                  due_t=tt(nx), link=f'{r["date"]}#{sig}', set_by='self', cue=None, action_planning=num(r['ActPlan']), plan_self_efficacy=num(r['ActPlanSE']))
            pa = yes(r['PA_retro_merged'])
            if pa is not None:
                prev = rs[i - 1] if i > 0 else None
                link = f'{prev["date"]}#{prev["signal"]}' if pa and prev is not None else None
                extra = {k: yes(r[c + '_merged']) for k, c in (('cycling', 'Cycling'), ('running', 'Running'), ('workout', 'Workout'), ('walking', 'Walking'), ('hiking', 'Hiking'))}
                E(3, 'behavior', behavior='physical_activity.active_since_last_prompt', value=int(pa), unit_of_measure='active (1/0)', source='self',
                  window='since the last prompt', link=link, plan_failed=yes(r['FailPlan']), plan_barrier=r['PlanBarr'] if r['PlanBarr'] != 'NA' else None,
                  other_activity=r['OtherActivity_merged'] if r['OtherActivity_merged'] != 'NA' else None, **extra)
                im, mm = num(r['IntenseMin_merged']), num(r['ModerateMin_merged'])
                if not pa or im is not None or mm is not None:
                    E(3, 'behavior', behavior='physical_activity.mvpa_minutes_self', value=(im or 0) + (mm or 0) if pa else 0, unit_of_measure='minutes',
                      source='self', window='since the last prompt', intense_min=im if pa else 0, moderate_min=mm if pa else 0,
                      enjoyment=num(r['Enjoyment_merged']), satisfaction=num(r['satisfaction_merged']),
                      company=r['Company_merged'].strip('/') if r['Company_merged'] != 'NA' else None)
            pt = yes(r['Plan_Tomorrow'])
            if pt:
                ip, mp = num(r['IntenseMin_Plan']), num(r['ModerateMin_Plan'])
                tgt = (ip or 0) + (mp or 0) if ip is not None or mp is not None else None
                E(4, 'intention', tm=float(int(t) + 1), behavior='physical_activity.mvpa_minutes_self', target=tgt, unit_of_measure='minutes', horizon='day',
                  set_by='self', set_t=t, cue=None, planned_intense_min=ip, planned_moderate_min=mp, explan_tomorrow=num(r['ExPlan_Tomorrow']))
            if pt is not None:
                E(4, 'measure', construct='intention_strength', instrument='evening EMA: plan to be active tomorrow (yes/no)', value=int(pt), range=[0, 1], about='tomorrow')
    return rows
