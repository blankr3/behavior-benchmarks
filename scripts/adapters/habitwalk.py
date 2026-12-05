"""HabitWalk (Baretta, Gillmann, Edgren, Inauen 2024): 105 days of a daily 15-minute brisk walk tied to a self-chosen cue
(if-then plan), with two behavior change techniques micro-randomized daily (commitment; prompts and cues), a daily habit
diary (SRBAI) and Garmin steps and recorded walks."""
import csv, os, urllib.request
from datetime import date, datetime, timezone
from schema import ev

DS, DOMAIN = 'habitwalk', 'physical activity'
FILES = {'umnq6': 'daily.csv', 'fw5r7': 'baseline.csv', 'sryca': 'README.txt'}
META = {'name': DS, 'title': 'HabitWalk: micro-randomized trial of commitment and prompts for forming a daily brisk-walk habit',
        'domain': DOMAIN, 'url': 'https://osf.io/58pbr/',
        'citation': ('Baretta D, Gillmann N, Edgren R, Inauen J. HabitWalk: A micro-randomized trial to understand and promote habit '
                     'formation in physical activity. Applied Psychology: Health and Well-Being 17(1), e12607 (2025). '
                     'doi:10.1111/aphw.12607. Data: OSF https://osf.io/58pbr/'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (OSF)', 'people': 40,
        'design': 'micro-randomized trial (daily, two BCTs each with p = 0.5, 2x2) over 105 days after a 7-day preparatory phase',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': True, 'measure': True, 'turn': False},
        'notes': ('Swiss German-speaking adults (University of Bern, May-Oct 2023). 40 people have daily data (45 in the baseline '
                  'file, 5 never started); the paper analyses 24 after excluding people with >20% missing diaries. t = days since the '
                  'start of the preparatory phase (start_baseline); the experimental days int_day 1..105 begin ~6 days later. '
                  'Intention: every experimental day, the person\'s own if-then plan from the preparatory phase (text = plan_fin, '
                  'cue = chosen_cue, German), behavior physical_activity.brisk_walk_minutes, target 15 (the plan is a 15-minute brisk '
                  'walk), horizon day, set_by self. The paper\'s main cue-behavior repetition (CBR.1) is any recorded walk >= 1 minute; '
                  'use target 1 on the same rows for that reading. Behavior physical_activity.brisk_walk_minutes = duration of the walk '
                  'the person recorded on the Garmin that day; when several were recorded, the one closest to the cue time is kept '
                  '(as the paper), others are counted in walks_recorded. A 0 row is written only on worn days (Garmin daily steps >= 500, '
                  'the paper\'s wear rule), so non-wear is not read as no walk; steps_per_min and local start time are on the row. '
                  'physical_activity.steps = Garmin daily steps on worn days (raw: the paper also winsorizes at each person\'s 5th/95th '
                  'percentile; not done here). physical_activity.cue_walk_self = evening diary: the cue happened and the walk followed '
                  '(ema.cbr.1 != 0 and ema.cbr.2 == 1, the paper\'s rule). Prompts: two rows per day, arm "commitment" (a morning '
                  'commitment task: write why it matters and rate it) and arm "prompts_and_cues" (a push notification near the cue '
                  'time); each p = 0.5 independently (paper), prompted = delivered (bct_* = 1), t = the delivery time, or the person\'s '
                  'set time when not delivered. Reports: the daily evening diary (answered = SRBAI or cue items filled, t = the set '
                  'diary time) and the commitment task when delivered (answered = done, latency = hours from delivery to completion, '
                  'value = the statement and the two 1-5 ratings, items not labeled in the README). Measures: SRBAI total (mean of 4 '
                  'items, 1-5) daily as habit_automaticity; IPAQ-SF total MET-minutes/week at baseline as activity_level. Garmin '
                  'timestamps are UTC, converted to Europe/Zurich. The source file repeats each day once per recorded walk (and some '
                  'rows exactly); rows are de-duplicated.')}
TAXONOMY = {'behaviors': {'physical_activity.brisk_walk_minutes': 'minutes of a planned brisk walk the person recorded on the activity tracker that day (sensor)',
                          'physical_activity.cue_walk_self': 'self-report that the planned walk followed its cue that day, 1/0'},
            'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    for k, out in FILES.items():
        p = os.path.join(raw, out)
        if os.path.exists(p): continue
        req = urllib.request.Request(f'https://osf.io/download/{k}/', headers={'User-Agent': 'behavior-benchmarks'})
        with urllib.request.urlopen(req) as r, open(p + '.part', 'wb') as o: o.write(r.read())
        os.replace(p + '.part', p)

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def hours(s):
    if not s or s == 'NA': return None
    h, m, *sec = s.split(':'); return int(h) + int(m) / 60 + (int(sec[0]) / 3600 if sec else 0)

def build(raw):
    from zoneinfo import ZoneInfo
    zurich = ZoneInfo('Europe/Zurich')
    base = {b['id']: b for b in csv.DictReader(open(os.path.join(raw, 'baseline.csv'), newline='', encoding='utf-8'))}
    days = {}
    for r in csv.DictReader(open(os.path.join(raw, 'daily.csv'), newline='', encoding='utf-8')):
        k = (r['id'], int(r['int_day']))
        d = days.setdefault(k, {'row': r, 'walks': {}})
        if r['start_time'] != 'NA': d['walks'][r['start_time']] = r
    rows, asked = [], {}
    first = {}
    for (u, n), d in days.items():
        dt = date.fromisoformat(d['row']['date'])
        b = base.get(u, {})
        s0 = date.fromisoformat(b['start_baseline']) if b.get('start_baseline', 'NA') != 'NA' else dt
        first[u] = min(first.get(u, s0), s0, dt)
    for (u, n), d in sorted(days.items()):
        r, b = d['row'], base.get(u, {})
        day = (date.fromisoformat(r['date']) - first[u]).days
        E = lambda t, seq, kind, **k: rows.append(ev(DS, DOMAIN, u, round(t, 4), seq, kind, study_day=n, **k))
        cue_h = hours(b.get('time_reminder'))
        plan = b.get('plan_fin') if b.get('plan_fin') not in (None, 'NA') else None
        E(day, 0, 'intention', behavior='physical_activity.brisk_walk_minutes', target=15, unit_of_measure='minutes', horizon='day',
          set_by='self', text=plan, cue=b.get('chosen_cue') if b.get('chosen_cue') not in (None, 'NA') else None)
        for seq, col, tcol, own, arm, what in ((1, 'bct_commitment', 'day_time_commitment', 'time_commitment', 'commitment', 'morning commitment task'),
                                                (2, 'bct_reminder', 'day_time_reminder', 'time_reminder', 'prompts_and_cues', 'push notification near the cue time')):
            sent = r[col] == '1'
            h = hours(r[tcol]) if sent else hours(b.get(own))
            t = day + (h / 24 if h is not None else 0)
            E(t, seq, 'prompt', prompted=sent, p_prompt=0.5, arm=arm, p_arms={arm: 0.5, 'none': 0.5}, content=what)
            if arm == 'commitment' and sent:
                done = hours(r['time_task_commitment'])
                lat = done - h if done is not None and h is not None else None
                i = asked.get(u, 0); asked[u] = i + 1
                E(t, seq, 'report', asked_by='app', answered=done is not None, latency=round(lat, 3) if lat is not None and lat >= 0 else None,
                  value={'statement': r['task.commitment.1'], 'rating_2': num(r['task.commitment.2']), 'rating_3': num(r['task.commitment.3'])} if done is not None else None,
                  within='the day (commitment task)', asked_index=i)
        eh = hours(b.get('time_ema')); te = day + (eh / 24 if eh is not None else 0.875)
        srbai = num(r['ema.srbai.tot']); c1, c2 = num(r['ema.cbr.1']), num(r['ema.cbr.2'])
        i = asked.get(u, 0); asked[u] = i + 1
        E(te, 3, 'report', asked_by='app', answered=srbai is not None or c1 is not None, latency=None,
          value={'srbai': srbai, 'cue_happened': c1, 'walked_after_cue': c2} if srbai is not None or c1 is not None else None,
          within='the evening (daily diary)', asked_index=i)
        if srbai is not None:
            E(te, 3, 'measure', construct='habit_automaticity', instrument='SRBAI, 4 items, mean (daily diary, brisk walking after the cue)', value=srbai, range=[1, 5])
        if c1 is not None:
            E(te, 4, 'behavior', behavior='physical_activity.cue_walk_self', value=int(c1 != 0 and c2 == 1), unit_of_measure='walked after the cue (1/0)',
              source='self', window='day')
        steps = num(r['steps_daily'])
        worn = steps is not None and steps >= 500
        if worn:
            E(day, 5, 'behavior', behavior='physical_activity.steps', value=int(steps), unit_of_measure='steps', source='sensor', window='day')
        walks = []
        for st, w in d['walks'].items():
            loc = datetime.strptime(st, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).astimezone(zurich)
            lh = loc.hour + loc.minute / 60 + loc.second / 3600
            walks.append((abs(lh - cue_h) if cue_h is not None else 0, lh, w))
        if walks:
            _, lh, w = min(walks, key=lambda x: x[0])
            dur = num(w['duration']); sa = num(w['steps_activity'])
            E(day + lh / 24, 6, 'behavior', behavior='physical_activity.brisk_walk_minutes', value=round(dur / 60, 2) if dur is not None else None,
              unit_of_measure='minutes', source='sensor', window='day', walks_recorded=len(walks), local_start_hour=round(lh, 3),
              steps_per_min=round(sa / (dur / 60), 1) if sa is not None and dur else None, distance_m=num(w['distance']))
        elif worn:
            E(day, 6, 'behavior', behavior='physical_activity.brisk_walk_minutes', value=0, unit_of_measure='minutes', source='sensor', window='day', walks_recorded=0)
    for u, b in base.items():
        if u not in first: continue
        v = num(b.get('met.tot.2'))
        if v is not None:
            rows.append(ev(DS, DOMAIN, u, 0, 0, 'measure', construct='activity_level', instrument='IPAQ-SF total MET-minutes/week (baseline)', value=v,
                           when='intake', age=num(b.get('age')), sex=b.get('sex')))
    return rows
