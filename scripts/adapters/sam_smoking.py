"""Sam (Albers, Neerincx, Brinkman 2021-23): a text-based virtual coach gave smokers a preparatory activity in each of up to five
sessions and persuaded them with one of five types (commitment, consensus, authority, action planning, none); the next session
asked how much effort they put into it. Includes the action plans and reflection texts people typed."""
import collections, csv, io, os, subprocess, time, urllib.request, zipfile
from schema import ev

DS, DOMAIN = 'sam_smoking', 'smoking cessation'
ZIPS = {'reflections.zip': 'https://data.4tu.nl/file/627f61c4-79e1-4a8b-9f2b-954c60d0537f/d691f43e-b838-4563-8d09-ddb5dcd865c4',
        'states.zip': 'https://data.4tu.nl/file/62c9f1b3-db2a-4c13-add7-8099d205cba6/090c80c2-35f2-4650-9474-169af631d1e9'}
SESSION_XLSX = 'Session_data_with_reflections_actionplans_anonym.xlsx'
META = {'name': DS, 'title': 'Sam: a virtual coach persuading smokers to do preparatory activities (persuasion type randomized in sessions 1-2)',
        'domain': DOMAIN, 'url': 'https://doi.org/10.4121/21905271.v1',
        'citation': ('Albers N, Neerincx MA, Brinkman W-P. Persuading to Prepare for Quitting Smoking with a Virtual Coach: Using States and '
                     'User Characteristics to Predict Behavior. AAMAS 2023. Data: 4TU.ResearchData doi:10.4121/22153898.v2 and '
                     '"Preparing for Quitting Smoking and Becoming More Physically Active with a Virtual Coach: Reflections for Persuasive '
                     'Messages and Action Plans", doi:10.4121/21905271.v1'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download (4TU.ResearchData)', 'people': 717,
        'design': 'randomized persuasion type per session (sessions 1-2 uniform over 5 types; sessions 3-5 a policy per study group), up to 5 sessions',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': True, 'measure': True, 'turn': True},
        'notes': ('Prolific smokers contemplating or preparing to quit, May-June 2021. Sessions were 2-5 days apart but their dates are not '
                  'in the data: t = session index - 1 (0..4), NOT days; the effort for session s\'s activity is reported in session s+1. '
                  'Each session Sam assigned a preparatory activity (24 activities, half about quitting smoking, half about becoming '
                  'more physically active; activity_index refers to Albers et al. 2022 PLOS ONE). Prompt: one per session, arm = the '
                  'persuasion type (commitment, consensus, authority, action_planning, none), prompted = any persuasion, message_index = the '
                  'message (repo PerfectFit-project/virtual_coach_rl_persuasion_algorithm all_messages.csv). p_prompt = 0.8 (p = 0.2 '
                  'per type) in sessions 1-2; in sessions 3-5 the type came from a deterministic policy that depended on the study group '
                  '(group on the row; 1 = always commitment, 2-4 state-based) so p_prompt is None. Intention: the assigned activity, '
                  'behavior smoking_cessation.prep_activity_effort, target 1 (any effort above "nothing"; the scale is 0-10, so use a '
                  'higher threshold if wanted), horizon day, placed at t = the next session (set_t = the session it was assigned), '
                  'set_by bot; on action-planning sessions text = the person\'s typed action plan (if-then). Behavior: the effort '
                  'rating (0 "nothing" to 10 "extremely strong", Hutchinson and Tenenbaum) at the next session, source self. Report: '
                  'one per session invitation from session 2, answered = the session is in the data; people who stopped are not '
                  'invited again, so the run ends at the first miss. Turns: the person\'s typed reflections (after commitment, '
                  'consensus, authority messages; native reflection) and action plans (native action_plan) as client turns with act '
                  'None; Sam\'s messages are not in this release. Measures per session from the state questions (0-4): self_efficacy '
                  '("thinking that they can do the activity"), motivation ("feeling like wanting to do the activity"), plus mood word '
                  'and all 10 state features on the row; baseline (pre-questionnaire): quitter_identity (3 items, Meijer), self_efficacy '
                  'for quitting (4 items, Schnoll), TIPI Big Five, stage_of_change for physical activity (recoded so 5 = maintenance). '
                  'Outcome activity_involvement = mean of 3 post-questionnaire items (-5..5). 717 people have session data (671 with '
                  'at least one effort rating). The 3.4 GB full release is not needed.')}
TAXONOMY = {'behaviors': {'smoking_cessation.prep_activity_effort': 'self-rated effort put into an assigned preparatory activity for quitting smoking, 0-10'},
            'constructs': {'quitter_identity': 'seeing oneself as someone who quits smoking (Meijer et al. 2016)',
                           'extraversion': 'Big Five extraversion', 'agreeableness': 'Big Five agreeableness',
                           'emotional_stability': 'Big Five emotional stability (low neuroticism)', 'openness': 'Big Five openness to experience'},
            'crosswalk': {}}
TYPES = ('commitment', 'consensus', 'authority', 'action_planning', 'none')
STATE = ('knows_why_important', 'has_time', 'has_reminders', 'part_of_group', 'wants_to', 'needs_to', 'good_thing', 'can_do', 'pa_identity', 'smoker_identity')

def get(url, p):
    for i in range(5):  # 4TU sometimes answers 502
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'behavior-benchmarks'})
            with urllib.request.urlopen(req) as r, open(p + '.part', 'wb') as o: o.write(r.read())
            zipfile.ZipFile(p + '.part').testzip(); os.replace(p + '.part', p); return
        except Exception:
            if i == 4: raise
            time.sleep(10 * (i + 1))

def fetch(raw):
    for f, url in ZIPS.items():
        if not os.path.exists(os.path.join(raw, f)): get(url, os.path.join(raw, f))
    out = os.path.join(raw, 'sessions.csv')
    if not os.path.exists(out):
        x = os.path.join(raw, SESSION_XLSX)
        with zipfile.ZipFile(os.path.join(raw, 'reflections.zip')) as z, open(x, 'wb') as o: o.write(z.read(SESSION_XLSX))
        here = os.path.dirname(os.path.abspath(__file__))
        subprocess.run(['uv', 'run', '-q', '--with', 'pandas', '--with', 'openpyxl', 'python', '-I', '-c',
                        'import sys, pandas as pd; pd.read_excel(sys.argv[1], dtype=str).to_csv(sys.argv[2], index=False)', x, out + '.part'], check=True, cwd=here)
        os.replace(out + '.part', out)

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def split(s): return [x for x in s.split('|')] if s else []

def build(raw):
    S = list(csv.DictReader(open(os.path.join(raw, 'sessions.csv'), newline='', encoding='utf-8')))
    z = zipfile.ZipFile(os.path.join(raw, 'states.zip'))
    table = lambda f: list(csv.DictReader(io.TextIOWrapper(z.open('Data_and_Analysis/Data/' + f), encoding='utf-8', newline='')))
    group = {r['rand_id']: r['Group'] for r in table('assignment_anonym.csv')}
    pre = {r['rand_id']: r for r in table('pre_questionnaire_anonym.csv')}
    post = {r['rand_id']: r for r in table('post_questionnaire_anonym.csv')}
    rows = []
    for r in S:
        u = r['rand_id']; mood = split(r['mood_list']); types = [int(x) for x in split(r['action_type_index_list'])]
        acts = [int(x) for x in split(r['activity_index_list'])]; msgs = [int(x) for x in split(r['action_index_list'])]
        effort = [num(x) for x in split(r['effort_list'])]; n = len(types)
        g = group.get(u)
        for s in range(n):
            E = lambda kind, seq, t=float(s), **k: rows.append(ev(DS, DOMAIN, u, t, seq, kind, session=s + 1, **k))
            if s > 0: E('report', 0, asked_by='bot', answered=True, latency=None, value=None, within='2-5 days (session invitation)', asked_index=s - 1)
            st = [num(x) for x in split(r.get(f'state_{s}', ''))]
            feats = dict(zip(STATE, st)) if len(st) == 10 else None
            if feats:
                E('measure', 1, construct='self_efficacy', instrument='Sam state question: thinking that I can do the activity (0-4)', value=feats['can_do'], range=[0, 4],
                  activity_index=acts[s] if s < len(acts) else None)
                E('measure', 1, construct='motivation', instrument='Sam state question: feeling like wanting to do the activity (0-4)', value=feats['wants_to'], range=[0, 4],
                  mood_word=mood[s] if s < len(mood) else None, state=feats)
            tp = TYPES[types[s]]
            E('prompt', 2, prompted=tp != 'none', p_prompt=0.8 if s < 2 else None, arm=tp, p_arms={k: 0.2 for k in TYPES} if s < 2 else None,
              content=tp, message_index=msgs[s] if s < len(msgs) else None, activity_index=acts[s] if s < len(acts) else None, group=g)
            plan = r.get(f'action_planning_answer{s}') or None
            refl = r.get(f'reflection_answer_{s}') or None
            for i, (native, txt) in enumerate((('action_plan', plan), ('reflection', refl))):
                if txt: E('turn', 3 + i, role='client', act=None, act_source=None, native=native, text=txt, persuasion=tp)
            E('intention', 5, t=float(s + 1), behavior='smoking_cessation.prep_activity_effort', target=1, unit_of_measure='effort 0-10', horizon='day',
              set_by='bot', set_t=float(s), cue=None, text=plan, activity_index=acts[s] if s < len(acts) else None, persuasion=tp)
            if s < len(effort) and effort[s] is not None:
                E('behavior', 6, t=float(s + 1), behavior='smoking_cessation.prep_activity_effort', value=effort[s], unit_of_measure='effort 0-10', source='self',
                  window='since the previous session', activity_index=acts[s] if s < len(acts) else None, persuasion=tp)
        if 0 < n < 5: rows.append(ev(DS, DOMAIN, u, float(n), 0, 'report', asked_by='bot', answered=False, latency=None, value=None,
                                     within='2-5 days (session invitation)', asked_index=n - 1, session=n + 1))
        p = pre.get(u)
        if p:
            M = lambda con, ins, v, rg: rows.append(ev(DS, DOMAIN, u, 0.0, -1, 'measure', construct=con, instrument=ins, value=round(v, 3), range=rg, when='pre-questionnaire')) if v is not None else None
            items = lambda stem, k: [num(p.get(f'{stem}_{i}')) for i in range(1, k + 1)]
            mean = lambda xs: sum(xs) / len(xs) if xs and None not in xs else None
            M('quitter_identity', 'Quitter self-identity, 3 items, mean (Meijer et al. 2016), 1-5', mean(items('Quitting_Self_Identity', 3)), [1, 5])
            M('self_efficacy', 'Quitting self-efficacy, 4 items, mean (Schnoll et al. 2011), 1-5', mean(items('Quitting_Self_Efficacy', 4)), [1, 5])
            t = items('Personality', 10)
            if None not in t:
                R = lambda x: 8 - x
                for con, a, b in (('extraversion', t[0], R(t[5])), ('agreeableness', R(t[1]), t[6]), ('conscientiousness', t[2], R(t[7])),
                                  ('emotional_stability', R(t[3]), t[8]), ('openness', t[4], R(t[9]))):
                    M(con, 'TIPI (Gosling et al. 2003), 2 items, mean, 1-7', (a + b) / 2, [1, 7])
            st = num(p.get('TTM_PA'))
            if st is not None: M('stage_of_change', 'TTM stage for becoming physically active (Norman et al., adapted), recoded 1 precontemplation .. 5 maintenance', 6 - st, [1, 5])
        q = post.get(u)
        if q:
            v = [num(q.get(f'Activity_Involvement_{i}')) for i in (1, 2, 3)]
            if None not in v: rows.append(ev(DS, DOMAIN, u, 5.0, 0, 'outcome', name='activity_involvement', value=round(sum(v) / 3, 3), range=[-5, 5]))
    return rows
