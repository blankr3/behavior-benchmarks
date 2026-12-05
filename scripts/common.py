"""One format for every dataset: data/<dataset>/events.jsonl, built from the dataset's own files.

Every row has the same core:
  dataset   name
  domain    physical activity | counselling | emotional support | health coaching
  unit      the person (or, where people are unknown, the conversation), as "<dataset>:<id>"
  day       days since the unit's first event (null where the data has no time)
  seq       order within the unit
  kind      one of the kinds below, with its own fields

  ask       the person was asked to respond (a prompt, a coach text, a daily check-in)
            fields: asked_by (app | person), answered (bool), within (how long counted as an answer),
            exposure_day (days the person has been asked so far, so pauses in a study do not count as time)
  goal      the person set a goal for the day: goal_met (bool), goal, measured
  outcome   a measured result: name, value, before (optional)
  turn      a turn in a helping conversation: role (helper | client), act (shared code, see ACTS), act_source
            (experts | crowd | model), native (the dataset's own code), text

Shared helper acts (ACTS) map each dataset's codes to five: question, reflection, advice_or_information,
affirmation, other. The map is in CROSSWALK and is the place to argue with.
python3 -I scripts/common.py   (after standardize.py)
"""
import collections, json, os
from datetime import datetime
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = os.path.join(R, 'data')
DOMAIN = {'heartsteps': 'physical activity', 'lifesnaps': 'physical activity', 'uic': 'health coaching',
          'annomi': 'counselling', 'esconv': 'emotional support'}
ACTS = ('question', 'reflection', 'advice_or_information', 'affirmation', 'other')
CROSSWALK = {
    'annomi': {'question': 'question', 'reflection': 'reflection', 'therapist_input': 'advice_or_information', 'other': 'other'},
    'esconv': {'Question': 'question', 'Restatement or Paraphrasing': 'reflection', 'Reflection of feelings': 'reflection',
               'Providing Suggestions': 'advice_or_information', 'Information': 'advice_or_information',
               'Affirmation and Reassurance': 'affirmation', 'Self-disclosure': 'other', 'Others': 'other'},
    'uic': {'set_question': 'question', 'propositional_question': 'question', 'inform': 'advice_or_information',
            'directives': 'advice_or_information', 'feedback': 'affirmation', 'salutation': 'other', 'thanking': 'other',
            'answer': 'advice_or_information', 'commissives': 'other'}}
SOURCE = {'annomi': 'experts', 'esconv': 'crowd', 'uic': 'model'}

def read(ds, f):
    p = os.path.join(D, ds, f)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else None

def write(ds, rows):
    with open(os.path.join(D, ds, 'events.jsonl'), 'w') as o:
        for r in rows: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    c = collections.Counter(r['kind'] for r in rows); print(ds, dict(c))

def core(ds, unit, day, seq, kind, **k):
    return {'dataset': ds, 'domain': DOMAIN[ds], 'unit': f'{ds}:{unit}', 'day': day, 'seq': seq, 'kind': kind, **k}

def heartsteps():
    P = read('heartsteps', 'decision_points.jsonl')
    if not P: return
    rows = []
    for p in P:
        if p['sent']:
            rows.append(core('heartsteps', p['person'], p['day'], p['point'], 'ask', asked_by='app', answered=bool(p['answered']), within='until the next prompt', exposure_day=p['day']))
        if p['available'] and p['sent'] is not None and p['outcome'] is not None:
            rows.append(core('heartsteps', p['person'], p['day'], p['point'], 'outcome', name='steps_30min_after', value=p['outcome'],
                             before=p['outcome_before'], prompted=bool(p['sent']), p_prompt=p['p_send']))
    write('heartsteps', rows)

def lifesnaps():
    P = read('lifesnaps', 'days.jsonl')
    if not P: return
    # The study ran its daily surveys in two rounds (about May-July 2021 and mid-November 2021 to January 2022) and none
    # in between. A day counts as asked only when the survey was running: at least 10% of people with data reported that date.
    on = collections.defaultdict(list)
    for p in P: on[p['day']].append(p['any_report'])
    running = {d for d, v in on.items() if sum(v) / len(v) >= 0.10}
    rows, n = [], collections.Counter()
    for p in P:
        if p['day'] in running:
            rows.append(core('lifesnaps', p['person'], p['day_index'], p['day_index'], 'ask', asked_by='app', answered=bool(p['any_report']),
                             within='the same day', exposure_day=n[p['person']]))
            n[p['person']] += 1
        if p['goal_met'] is not None:
            rows.append(core('lifesnaps', p['person'], p['day_index'], p['day_index'], 'goal', goal_met=p['goal_met'], goal=p['step_goal'], measured=p['steps']))
        if p['steps'] is not None:
            rows.append(core('lifesnaps', p['person'], p['day_index'], p['day_index'], 'outcome', name='steps_day', value=p['steps']))
    write('lifesnaps', rows)

def turns(ds):
    T = read(ds, 'turns.jsonl')
    if not T: return
    by = collections.defaultdict(list)
    for t in T: by[t['conversation']].append(t)
    rows = []
    parse = lambda s: datetime.strptime(s.strip(), '%Y-%m-%d %H:%M:%S') if s else None
    for c, ts in by.items():
        ts.sort(key=lambda t: t['turn'])
        t0 = parse(ts[0].get('time')) if ds == 'uic' else None
        for i, t in enumerate(ts):
            when = parse(t.get('time')) if ds == 'uic' else None
            day = (when - t0).days if when and t0 else None
            native = [v for k, v in t['codes'].items() if k not in ('human_stage', 'model_phase')]
            if ds == 'uic': native = [t['codes'].get('model_act')] if t['codes'].get('model_act') else []
            # several coders: majority code
            nat = collections.Counter(native).most_common(1)[0][0] if native else None
            act = CROSSWALK[ds].get(nat) if t['speaker'] == 'helper' else None
            rows.append(core(ds, c, day, i, 'turn', role=t['speaker'], act=act, act_source=SOURCE[ds] if act else None, native=nat, text=t['text']))
            if ds == 'uic' and t['speaker'] == 'helper' and when:
                nxt = next((u for u in ts[i + 1:]), None)
                ok = nxt is not None and nxt['speaker'] == 'client' and parse(nxt['time']) and (parse(nxt['time']) - when).total_seconds() < 86400
                rows.append(core(ds, c, day, i, 'ask', asked_by='person', answered=bool(ok), within='24 hours', exposure_day=day))
    if ds == 'esconv':
        for c in read('esconv', 'conversations.jsonl') or []:
            if c['distress_before'] is not None and c['distress_after'] is not None:
                rows.append(core(ds, c['conversation'], None, 10 ** 6, 'outcome', name='distress_1_to_5', value=c['distress_after'], before=c['distress_before']))
    if ds == 'annomi':
        q = {t['conversation']: t['quality'] for t in T}
        for c, v in q.items(): rows.append(core(ds, c, None, 10 ** 6, 'outcome', name='mi_quality_high', value=1 if v == 'high' else 0))
    write(ds, rows)

if __name__ == '__main__':
    heartsteps(); lifesnaps()
    for ds in ('uic', 'annomi', 'esconv'): turns(ds)
