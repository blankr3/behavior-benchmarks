"""Steph (Dierikx, Albers, Scheltinga, Brinkman 2024): a text-based virtual coach that set a daily step goal with each person in up
to five daily sessions; the first goal options were moved by a randomly chosen amount (-400..+400 steps)."""
import collections, csv, io, os, time, urllib.request, zipfile
from schema import ev

DS, DOMAIN = 'steph_coach', 'physical activity'
URL = 'https://data.4tu.nl/file/53f2d238-77fc-4045-89a9-fb7fa2871f1d/7dc40d52-aa64-48d4-8954-1823cae7dda3'
META = {'name': DS, 'title': 'Steph: collaboratively setting daily step goals with a virtual coach (randomized initial proposals)',
        'domain': DOMAIN, 'url': 'https://doi.org/10.4121/53f2d238-77fc-4045-89a9-fb7fa2871f1d.v1',
        'citation': ('Dierikx M, Albers N, Scheltinga BL, Brinkman W-P. Collaboratively Setting Daily Step Goals with a Virtual Coach: '
                     'Using Reinforcement Learning to Personalize Initial Proposals. Persuasive Technology (2024). Data and code: 4TU.ResearchData, '
                     'doi:10.4121/53f2d238-77fc-4045-89a9-fb7fa2871f1d.v1'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download (4TU.ResearchData)', 'people': 117,
        'design': 'randomized goal proposals within sessions (5 options, p = 0.2 each), up to 5 daily sessions',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': True, 'measure': True, 'turn': False},
        'notes': ('Prolific adults (18-65) who exercised under 150 min/week and intended to reach 10,000 steps a day (stage 2-3), '
                  'June-July 2023. 117 people had at least 2 sessions (77 all 5). Sessions are taken as daily: t = 9 + session - 1, '
                  'so t 0..8 are the nine days before session 1 (no dates in the data). Behavior physical_activity.steps is SELF-REPORTED '
                  'from a step tracker (source self): days before session 1 from session 1\'s "steps in the past 9 days" (when a person '
                  'gave only 5-8 days the authors filled the rest with their mean: repeated trailing values are that fill); the day of '
                  'session s from session s+1\'s "steps yesterday"; the day of session 5 from the post-questionnaire (75 people). '
                  'Intention: the goal chosen in each session, behavior physical_activity.steps, target = goal, horizon day, set_by bot '
                  '(Steph offered three options 100 steps apart, the person picked one or asked for others; initial_proposal = the lowest '
                  'first option, rejected_proposals, rejection_reason, chosen_vs_initial). Prompt: one per session, prompted true, '
                  'p_prompt 1, arm = the randomized change to the recommended goal (dec -400, sdec -200, nothing, sinc +200, inc +400; '
                  'p = 0.2 each), content = the initial proposal. Report: the invitation to each next session (answered = the session '
                  'happened); invitations beyond a missed session are not known and not written. Measures per session (0-10): '
                  'motivation (to walk today), self_efficacy (for a goal at one\'s recent average), sleep_quality, available_time; mood '
                  '(a word from a circumplex list) is on the motivation row. Next-session ratings of the previous goal (goal '
                  'achievability 0-10, self-efficacy feedback -5..5) are on the behavior row of that day. Baseline: stage_of_change (2 or 3, '
                  'Nigg short form for 10,000 steps a day) and activity_level (Godin leisure-time score 9*strenuous + 5*moderate + 3*mild). '
                  'The dialog transcripts are not in this release (only the coded answers).')}
TAXONOMY = {'behaviors': {}, 'constructs': {'sleep_quality': 'self-rated quality of last night\'s sleep',
                                            'available_time': 'self-rated time available today for the behavior'},
            'crosswalk': {}}
SHIFT = {'dec': -400, 'sdec': -200, 'nothing': 0, 'sinc': 200, 'inc': 400}

def fetch(raw):
    p = os.path.join(raw, 'data.zip')
    if os.path.exists(p): return
    for i in range(5):  # 4TU sometimes answers 502
        try:
            req = urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks'})
            with urllib.request.urlopen(req) as r, open(p + '.part', 'wb') as o: o.write(r.read())
            zipfile.ZipFile(p + '.part').testzip(); os.replace(p + '.part', p); return
        except Exception:
            if i == 4: raise
            time.sleep(10 * (i + 1))

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def build(raw):
    z = zipfile.ZipFile(os.path.join(raw, 'data.zip'))
    table = lambda f: list(csv.DictReader(io.TextIOWrapper(z.open('data/' + f), encoding='utf-8', newline='')))
    S = collections.defaultdict(dict)
    for r in table('cleaned_database_data.csv'): S[(r['ID'], int(r['Session number']))][r['Response type']] = r['Response value']
    post = {r['ID']: r for r in table('preprocessed_post_questionnaire_data.csv')}
    pre = {r['ID']: r for r in table('preprocessed_pre_screening_data.csv')}
    people = sorted({u for u, _ in S}, key=lambda u: int(u[1:]))
    rows = []
    for u in people:
        sess = sorted(s for v, s in S if v == u)
        first = [num(x) for x in S[(u, 1)].get('prev_activity', '').split(',') if x != '']
        for i, v in enumerate(first[:9]):  # most recent first: day before session 1 is t = 8
            if v is not None: rows.append(ev(DS, DOMAIN, u, 8 - i, 0, 'behavior', behavior='physical_activity.steps', value=int(v), unit_of_measure='steps',
                                             source='self', window='day', before_study=True))
        p = pre.get(u)
        if p:
            st = {'No. but I intend to in the next 6 months': 2, 'No. but I intend to in the next 30 days': 3}.get(p['TTM_stage'])
            if st: rows.append(ev(DS, DOMAIN, u, 9, 0, 'measure', construct='stage_of_change', instrument='Exercise: Stages of Change short form (10,000 steps a day)', value=st, range=[1, 5], when='prescreening'))
            g = [num(p[f'Godin{k}']) for k in (1, 2, 3)]
            if None not in g: rows.append(ev(DS, DOMAIN, u, 9, 0, 'measure', construct='activity_level', instrument='Godin leisure-time exercise score (9*strenuous + 5*moderate + 3*mild)',
                                             value=9 * g[0] + 5 * g[1] + 3 * g[2], when='prescreening', average_steps=num(p['Steps_on_average'])))
        for s in sess:
            d, t = S[(u, s)], 9 + s - 1
            E = lambda seq, kind, tt=t, **k: rows.append(ev(DS, DOMAIN, u, tt, seq, kind, session=s, **k))
            if s > 1: E(0, 'report', asked_by='bot', answered=True, latency=None, value=None, within='the next day (session invitation)', asked_index=s - 2)
            for key, con, ins in (('self_motivation', 'motivation', 'How motivated are you to go for a walk today? 0-10'),
                                  ('self_efficacy', 'self_efficacy', 'Confidence to reach a goal of your recent average steps today, 0-10'),
                                  ('rest', 'sleep_quality', 'How did you sleep last night? 0-10'),
                                  ('available_time', 'available_time', 'How much time do you have available today to go for a walk? 0-10')):
                v = num(d.get(key))
                if v is not None: E(1, 'measure', construct=con, instrument=ins, value=v, range=[0, 10], **({'mood_word': d.get('mood')} if key == 'self_motivation' else {}))
            act, ip, goal = d.get('rl_action'), num(d.get('initial_proposal')), num(d.get('goal'))
            if act: E(2, 'prompt', prompted=True, p_prompt=1.0, arm=act, p_arms={a: 0.2 for a in SHIFT}, content=f'initial goal options from {int(ip)} steps' if ip else None,
                      shift_steps=SHIFT.get(act), initial_proposal=ip)
            if goal is not None:
                E(3, 'intention', behavior='physical_activity.steps', target=int(goal), unit_of_measure='steps', horizon='day', set_by='bot', cue=None,
                  initial_proposal=ip, chosen_vs_initial=goal - ip if ip is not None else None, rl_action=act,
                  rejected_proposals=int(num(d.get('number_of_rejected_proposals')) or 0), rejection_reason=d.get('rejection_reason'))
            nx = S.get((u, s + 1))
            if nx is not None:
                y = [x for x in nx.get('prev_activity', '').split(',') if x != '']
                steps = num(y[0]) if y else None
                fb = {'goal_achievability': num(nx.get('goal_achievability')), 'self_efficacy_feedback': num(nx.get('self_efficacy_feedback'))}
            elif s == 5 and u in post:
                steps = num(post[u]['Steps']); fb = {'goal_achievability': num(post[u]['Goal_achievability']), 'self_efficacy_feedback': num(post[u]['Confidence_accuracy'])}
            else: steps = None
            if steps is not None:
                E(4, 'behavior', behavior='physical_activity.steps', value=int(steps), unit_of_measure='steps', source='self', window='day', **fb)
            if s < 5 and nx is None:
                E(5, 'report', tt=t + 1, asked_by='bot', answered=False, latency=None, value=None, within='the next day (session invitation)', asked_index=s - 1)
    return rows
