"""Jamie (Stefan, Albers, Brinkman; TU Delft 2023): 114 inactive adults each made a walking plan with a text virtual coach that applied
persuasive strategies (plan changes, explaining planning, identifying and dealing with barriers, testimonials) and re-asked confidence,
perceived usefulness and attitude after each one; commitment to the plan at the end. One session, no follow-up of the walking itself."""
import csv, io, os, re, urllib.request, zipfile
from schema import ev

DS, DOMAIN = 'jamie_coach', 'physical activity'
URL = 'https://data.4tu.nl/file/2796f502-0610-4a7d-a8ee-ebc36639e0b1/198e50c0-21f1-4386-b429-18e1d525df6f'
ZIP, D = 'data.zip', 'Analysis_code/data/anonymised_data/anonymised_data_'

META = {'name': DS, 'title': 'Jamie: dyadic walking-plan dialogue with a virtual coach using persuasive strategies (TU Delft)',
        'domain': DOMAIN, 'url': 'https://doi.org/10.4121/2796f502-0610-4a7d-a8ee-ebc36639e0b1',
        'citation': ('Stefan A, Albers N, Brinkman W-P. Data and analysis code for the Masters thesis "Dyadic Physical Activity Planning with a '
                     'Virtual Coach: Using Reinforcement Learning to Select Persuasive Strategies". 4TU.ResearchData (2023). '
                     'doi:10.4121/2796f502-0610-4a7d-a8ee-ebc36639e0b1'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download (4TU.ResearchData)', 'people': 114,
        'design': 'observational single-session study (data collection for a reinforcement-learning policy), Prolific, June-July 2023',
        'has': {'intention': True, 'behavior': False, 'report': False, 'prompt': True, 'measure': True, 'turn': False, 'outcome': True},
        'cannot_code': [],
        'notes': ('Prolific adults who exercise under 60 min a week, in the contemplation or preparation stage. unit = participant; one '
                  'conversation, all rows t = 0 in conversation order (seq). There is no later measure of walking, so the intentions cannot '
                  'be scored as enacted: they are here for intention strength, plan text and plan content, not for T1. Intentions: (1) the '
                  'step goal the person chose (10,000 / 11,000 / 12,000 steps a day, physical_activity.steps, horizon deadline, due_t = 182, '
                  'six months), strength = confidence in reaching it (0-10); (2) the final walking plan (the last of up to three versions, '
                  'text = full plan), physical_activity.walking_minutes, horizon week = week 1 of the plan, target = minutes per slot x number '
                  'of slots in week 1 (120 for everyone: 30 minutes x 4 slots; only the slots differ), cue = the week-1 time slots, set_by coach (the coach drafts the plan and the person edits it), strength '
                  '= commitment to the first two weeks (-10..10), commitment_full = commitment to the whole plan. Prompts: each persuasive '
                  'action the coach took (changes_to_plan, explain_planning, identify_barriers, deal_with_barriers, show_testimonials), '
                  'prompted True; p_prompt None because the data do not say how actions were chosen; response = what the person typed for that '
                  'action (testimonial takeaways, barrier and strategies, why planning helps, the plan version after a change). Measures: '
                  'self_efficacy (confidence to follow walking plans, 0-10), planning_usefulness (-10..10) and planning_attitude (-10..10) at '
                  'the start (prescreening values re-asked in the dialogue, seq 0) and after every action (before = the value before it); '
                  'stage_of_change from prescreening (2 contemplation, 3 preparation). Outcome dialog_satisfaction (-10..10). Left out: the '
                  'ASA agent-acceptance questionnaire, motivating/demotivating free text and its thematic codes, Godin activity score, and '
                  'the testimonial texts (only their numbers are in the data).')}
TAXONOMY = {'behaviors': {'physical_activity.walking_minutes': 'minutes spent walking for exercise in the window'},
            'constructs': {'planning_usefulness': 'perceived usefulness of planning for the behavior (helps vs hinders)',
                           'planning_attitude': 'attitude towards making plans for the behavior (bad vs good)'},
            'crosswalk': {}}

def fetch(raw):
    p = os.path.join(raw, ZIP)
    if not os.path.exists(p): urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)

def table(z, name, enc='utf-8'):
    return list(csv.DictReader(io.TextIOWrapper(z.open(D + name + '.csv'), encoding=enc, newline='')))

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def build(raw):
    z = zipfile.ZipFile(os.path.join(raw, ZIP))
    items = {r['prolific_id']: r for r in table(z, 'conversation_items', 'cp1252')}
    sas = table(z, 'state_action_state')
    pre = {r['Prolific id']: r for r in table(z, 'prescreening')}
    rows, step, ch = [], {}, {}
    def state(s): return [x.strip() for x in s.split(',')]
    def measures(u, seq, st, before=None, when=None):
        for k, c, ins, rg in ((1, 'self_efficacy', 'confidence to follow plans for taking walks (0-10)', [0, 10]),
                              (2, 'planning_usefulness', 'perceived usefulness of planning for walks (-10..10)', [-10, 10]),
                              (3, 'planning_attitude', 'attitude: making plans for taking walks is bad..good (-10..10)', [-10, 10])):
            rows.append(ev(DS, DOMAIN, u, 0, seq, 'measure', construct=c, instrument=ins, value=num(st[k]), range=rg, when=when,
                           before=num(before[k]) if before else None))
    for r in sas:
        u = r['prolific_id']; it = items.get(u, {})
        if u not in step:
            step[u] = 0; measures(u, 0, state(r['state_before']), when='start')
        step[u] += 1; i = step[u]; a = r['action']
        if a == 'changes_to_plan': ch[u] = ch.get(u, 0) + 1; resp = it.get(f'plan_{ch[u] + 1}') or None
        elif a == 'show_testimonials': resp = ' | '.join(x for x in (it.get('takeaway_1'), it.get('takeaway_2')) if x) or None
        elif a == 'identify_barriers': resp = ': '.join(x for x in (it.get('identified_barrier'), it.get('barrier_description')) if x) or None
        elif a == 'deal_with_barriers': resp = ' | '.join(x for x in (it.get('barrier_strategy_1'), it.get('barrier_strategy_2')) if x) or None
        else: resp = ': '.join(x for x in (it.get('planning_relevance'), it.get('planning_importance_explanation')) if x) or None
        rows.append(ev(DS, DOMAIN, u, 0, i, 'prompt', prompted=True, p_prompt=None, content=a, response=resp, step=i))
        measures(u, i, state(r['state_after']), before=state(r['state_before']), when=f'after {a}')
    for u, it in items.items():
        rw = dict(re.findall(r'(\w+) = (-?\d+)', it.get('reward', '')))
        end = 10 ** 6
        goal = num(it['goal'])
        if goal:
            rows.append(ev(DS, DOMAIN, u, 0, end, 'intention', behavior='physical_activity.steps', target=goal, unit_of_measure='steps per day',
                           horizon='deadline', due_t=182, set_by='self', strength=num(rw.get('confidence_goal')), strength_range=[0, 10],
                           text=f'take {int(goal)} steps per day in six months'))
        plan = it.get('plan_3') or it.get('plan_2') or it.get('plan_1')
        if plan:
            m = re.search(r'Week 1 - (\d+) minutes at these time slots: \[([^\]]*)\]', plan)
            slots = [s.strip(" '") for s in m.group(2).split(',') if s.strip(" '")] if m else []
            rows.append(ev(DS, DOMAIN, u, 0, end + 1, 'intention', behavior='physical_activity.walking_minutes',
                           target=int(m.group(1)) * len(slots) if m else None, unit_of_measure='minutes', horizon='week', set_by='coach',
                           cue=slots or None, minutes_per_slot=int(m.group(1)) if m else None, text=plan,
                           strength=num(rw.get('commitment_1')), strength_range=[-10, 10], commitment_full=num(rw.get('commitment_f')),
                           plan_versions=sum(1 for k in ('plan_1', 'plan_2', 'plan_3') if it.get(k))))
        if rw.get('satifaction') is not None:
            rows.append(ev(DS, DOMAIN, u, None, end, 'outcome', name='dialog_satisfaction', value=num(rw['satifaction']), range=[-10, 10]))
        p = pre.get(u)
        if p and p['TTM stage'] in ('Preparing', 'Contemplating'):
            rows.append(ev(DS, DOMAIN, u, 0, -1, 'measure', construct='stage_of_change', instrument='exercise stage of change (prescreening)',
                           value=3 if p['TTM stage'] == 'Preparing' else 2, when='prescreening'))
    return rows
