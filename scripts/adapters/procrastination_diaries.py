"""Theobald et al. 2023: four of five intensive longitudinal studies of university students' learning diaries (competence and value
beliefs, procrastination, study time, goal achievement). Study 3 (medical exam preparation on a learning platform) has a daily goal
in practice questions checked against log files and micro-randomized self-regulation prompts."""
import collections, csv, hashlib, json, os, subprocess, urllib.request
from datetime import datetime
from schema import ev

DS, DOMAIN = 'procrastination_diaries', 'study'
FILES = {'8sxd7': 'data_project2.RData', 'evjcn': 'data_project3.RData', 'bv95n': 'data_project4.RData', 'abxnz': 'data_project5.RData'}

META = {'name': DS, 'title': 'Learning diaries of university students (4 studies): beliefs, procrastination, study time and goal achievement, '
                             'with a logged daily practice-question goal and randomized prompts in one study',
        'domain': DOMAIN, 'url': 'https://osf.io/wg9km/',
        'citation': ('Theobald M, Bäulke L, Bellhäuser H, Breitwieser J, Mattes B, Brod G, Daumiller M, Dresel M, Liborius P, Nückles M. '
                     'A multi-study examination of intra-individual feedback loops between competence and value beliefs, procrastination, '
                     'and goal achievement. Contemporary Educational Psychology 74, 102208 (2023). Data: OSF https://osf.io/wg9km/. '
                     'Study 3 design: Breitwieser J, Neubauer AB, Schmiedek F, Brod G. Self-regulation prompts promote the achievement of '
                     'learning goals - but only briefly. Learning and Instruction 80, 101560 (2022).'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (OSF)', 'people': 789,
        'design': 'daily / weekly learning diaries (observational); Study 3 adds a between-person control group and daily micro-randomized prompts',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': True, 'measure': True, 'turn': False},
        'notes': ('Four of the paper\'s five studies are shared (Study 1 is not on OSF). Units s<k>:<id>. The files are the complete grids '
                  '(every person x day or week, missing entries as NA) before the paper\'s exclusions; no rows are excluded here. '
                  'Study 2 (s2, 105 people in the file, 154 days, technical university): diary before studying (competence and value '
                  'beliefs) and after (study time in hours -> minutes, procrastination "Today, I have postponed unpleasant tasks" 1-6, goal '
                  'achievement = mean of "satisfied with my study-related achievements" and "achieved my study-related goals for today", '
                  '1-6). Study 3 (s3, 359 medical students preparing for the state exam on the AMBOSS platform, 40 days; rows exist only for '
                  'days with a pre-learning diary): before studying people set a goal in practice questions (goal_qs) -> intention '
                  'study.practice_questions, horizon day, target = goal_qs, set_by self (goal 0 = no study planned and 999 = missing: no '
                  'intention); the platform log gives questions answered (qs_achieved) -> behavior study.practice_questions, and time on '
                  'the platform (minutes) -> study.time. The logged behavior rows sit at the pre-learning diary time (same day as the goal). Enacted = answered >= goal, as the paper\'s objective goal achievement. The '
                  'experimental group (240) got a self-regulation prompt on a random half of days (prompt 1/0, p_prompt 0.5; the paper '
                  'calls it a daily self-regulation prompt before studying); the control group (119) never did (prompted False, p_prompt '
                  '0, arm_policy control). Self-rated goal achievement in s3 = mean of "Today, I studied as much as intended" and "I am '
                  'satisfied with today\'s study day" (1-5). Study 4 (s4, 198 forestry students, 19 weekly diaries): each week people '
                  'rated last week (beliefs, study hours -> minutes, placed on the week it describes; week 1\'s, about the week before the study, is left out; 4 procrastination items 1-5) and set up to three goals for next week; '
                  'the next diary rates each goal ("I have achieved my first/second/third goal", 1-5). Intention rows: one per week in '
                  'which goals were later rated, at the start of the planned week, behavior study.goal_achievement_self, horizon week, '
                  'target 4 (agree, on 1-5: our threshold, the paper uses the rating as continuous); the behavior row (mean rating of that '
                  'week\'s goals) sits at the start of the week it rates, window week. Study 5 (s5, 127 people, 36 days): as Study 2, '
                  'time in minutes, goal achievement "satisfied with my study-related achievements" 1-6; studyday 0 = did not study. '
                  'Goal achievement ratings in s2, s3 and s5 are behavior study.goal_achievement_self with no intention row (the goals '
                  'set in the morning are not in the data). Reports: s2, s3, s5 two asks a day (before / after studying), answered = the '
                  'part has data; s4 one ask a week, answered = entry. In s3 the pre-learning diary exists on every row, so missing days '
                  'are inferred asks over days 1-40; latency unknown everywhere. Measures: self_efficacy (competence beliefs; s3 = mean of 4 '
                  'items with the first reversed, as in the authors\' script), task_value (value beliefs), procrastination. t: s3 = days '
                  'since midnight of day 1 with the diary clock time; s2/s5 = day index; s4 = 7 x (week - 1). Sanity: s3 days with a goal '
                  '> 0 met per log 64.8%.')}
TAXONOMY = {'behaviors': {'study.practice_questions': 'practice questions answered on a learning platform in the window (log)',
                          'study.goal_achievement_self': 'self-rated achievement of one\'s own study goals for the period (rating; scale in unit_of_measure)'},
            'constructs': {'task_value': 'value beliefs: interest in and looking forward to the study content (expectancy-value theory)'},
            'crosswalk': {}}

CONVERT = r'''
import sys, rdata, pandas as pd
d = rdata.read_rda(sys.argv[1])['data']
for c in d.columns:
    if str(d[c].dtype).startswith('datetime'): d[c] = d[c].dt.strftime('%Y-%m-%d %H:%M:%S')
d.to_csv(sys.argv[2], index=False)
'''

def fetch(raw):
    for g, f in FILES.items():
        p = os.path.join(raw, f)
        if not os.path.exists(p):
            a = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.osf.io/v2/files/{g}/', headers={'User-Agent': 'behavior-benchmarks'})))['data']
            with urllib.request.urlopen(urllib.request.Request(a['links']['upload'], headers={'User-Agent': 'behavior-benchmarks'})) as r, open(p + '.part', 'wb') as o:
                o.write(r.read())
            want = a['attributes'].get('extra', {}).get('hashes', {}).get('sha256')
            if want and hashlib.sha256(open(p + '.part', 'rb').read()).hexdigest() != want: raise SystemExit(f'{DS}: {f} checksum differs')
            os.replace(p + '.part', p)
        c = p.replace('.RData', '.csv')
        if not os.path.exists(c):
            subprocess.run(['uv', 'run', '-q', '--python', '3.12', '--with', 'rdata', '--with', 'pandas', 'python', '-I', '-W', 'ignore', '-c', CONVERT, p, c + '.part'],
                           check=True, cwd=os.path.dirname(os.path.abspath(__file__)))
            os.replace(c + '.part', c)

def read(raw, k):
    with open(os.path.join(raw, f'data_project{k}.csv'), newline='', encoding='utf-8') as f: return list(csv.DictReader(f))

def num(s):
    try:
        v = float(s); return None if v != v else v
    except (TypeError, ValueError): return None

def mean(xs):
    xs = [x for x in xs if x is not None]; return round(sum(xs) / len(xs), 4) if xs else None

def iid(s): return str(int(float(s)))

def build(raw):
    rows = []
    def E(st, u, t, seq, kind, **k): rows.append(ev(DS, DOMAIN, f's{st}:{u}', t, seq, kind, study=st, **k))
    def beliefs(st, u, t, seq, comp, val, comp_inst, val_inst, crange, vrange):
        if comp is not None: E(st, u, t, seq, 'measure', construct='self_efficacy', instrument=comp_inst, value=comp, range=crange)
        if val is not None: E(st, u, t, seq, 'measure', construct='task_value', instrument=val_inst, value=val, range=vrange)
    # Study 2 and 5: daily, before and after studying
    for st, scale in ((2, [1, 6]), (5, [1, 6])):
        data = read(raw, st); asked = collections.Counter()
        for r in sorted(data, key=lambda r: (int(float(r['id'])), int(float(r['day'])))):
            u = iid(r['id']); d = int(float(r['day']))
            comp, val, proc = num(r['control_beliefs']), num(r['value_beliefs']), num(r['procrastination'])
            ga = num(r['goal_achiev']); tu = num(r['time_use'])
            pre, post = comp is not None or val is not None, proc is not None or ga is not None
            for i, (part, a) in enumerate((('before studying', pre), ('after studying', post))):
                E(st, u, d + (0.33 if i == 0 else 0.83), 2 * d + i, 'report', asked_by='app', answered=a, latency=None, value=None,
                  within=f'learning diary {part} (same day)', asked_index=asked[u]); asked[u] += 1
            beliefs(st, u, d + 0.33, 2 * d, comp, val, 'competence beliefs: Today, I am sure that I will be able to overcome all study-related challenges / know how to proceed (1-6)',
                    'value beliefs: Today, I am looking forward to my studies and its contents (1-6)', scale, scale)
            if proc is not None: E(st, u, d + 0.83, 2 * d + 1, 'measure', construct='procrastination', instrument='Today, I have postponed unpleasant tasks (1-6)', value=proc, range=scale)
            if ga is not None:
                E(st, u, d + 0.83, 2 * d + 1, 'behavior', behavior='study.goal_achievement_self', value=ga, unit_of_measure='rating 1-6', source='self', window='day')
            studied = (num(r.get('studyday')) == 1) if st == 5 else None
            if tu is not None and (post or tu > 0):
                E(st, u, d + 0.83, 2 * d + 1, 'behavior', behavior='study.time', value=round(tu * (60 if st == 2 else 1), 2), unit_of_measure='minutes',
                  source='self', window='day', **({'studied': studied} if st == 5 else {}))
    # Study 3: AMBOSS, logged practice-question goal
    data = read(raw, 3); asked = collections.Counter(); seen = collections.defaultdict(dict)
    for r in data: seen[iid(r['id'])][int(float(r['day']))] = r
    for u in sorted(seen, key=int):
        days = seen[u]; first = min(days); base = datetime.fromisoformat(days[first]['before_survey_time_stamp']).replace(hour=0, minute=0, second=0)
        base = base.fromordinal(base.toordinal() - (first - 1))       # midnight of study day 1
        for d in range(1, 41):
            r = days.get(d)
            bt = datetime.fromisoformat(r['before_survey_time_stamp']) if r else None
            at = datetime.fromisoformat(r['after_survey_time_stamp']) if r and r['after_survey_time_stamp'] not in ('', 'NA') else None
            tb = round((bt - base).total_seconds() / 86400, 4) if bt else d - 1 + 0.33
            ta = round((at - base).total_seconds() / 86400, 4) if at else (tb + 0.25 if bt else d - 1 + 0.83)
            for i, (part, a, t) in enumerate((('before studying', bt is not None, tb), ('after studying', at is not None, ta))):
                E(3, u, t, 2 * d + i, 'report', asked_by='app', answered=a, latency=None, value=None, within=f'learning diary {part} (same day)',
                  asked_index=asked[u], inferred=r is None); asked[u] += 1
            if not r: continue
            exp = r['group'] == 'experimental'
            E(3, u, tb, 2 * d, 'prompt', prompted=exp and r['prompt'] == '1', p_prompt=0.5 if exp else 0.0, arm='self-regulation prompt' if exp and r['prompt'] == '1' else 'none',
              arm_policy='experimental' if exp else 'control')
            g = num(r['goal_qs'])
            if g is not None and 0 < g < 999:
                E(3, u, tb, 2 * d, 'intention', behavior='study.practice_questions', target=g, unit_of_measure='questions', horizon='day', set_by='self', cue=None)
            c = [num(r[f'control_{k}']) for k in range(1, 5)]
            if c[0] is not None: c[0] = 6 - c[0]
            beliefs(3, u, tb, 2 * d, mean(c), mean([num(r[f'interest_topic{k}']) for k in (1, 2, 3)]),
                    'competence beliefs: 4 items (persist, mind wandering, satisfactory load, motivate myself), 1-5, first reversed',
                    'value beliefs: How interested are you in [today\'s topics]? 1-5, mean', [1, 5], [1, 5])
            q = num(r['qs_achieved'])
            if q is not None: E(3, u, tb, 2 * d + 1, 'behavior', behavior='study.practice_questions', value=q, unit_of_measure='questions', source='log', window='day')
            tu = num(r['time_use'])
            if tu is not None: E(3, u, tb, 2 * d + 1, 'behavior', behavior='study.time', value=round(tu, 2), unit_of_measure='minutes', source='log', window='day')
            p = num(r['procrastination'])
            if p is not None: E(3, u, ta, 2 * d + 1, 'measure', construct='procrastination', instrument='Today, I put off studying for a long time (1-5)', value=p, range=[1, 5])
            ga = mean([num(r['eval1']), num(r['eval2'])])
            if ga is not None: E(3, u, ta, 2 * d + 1, 'behavior', behavior='study.goal_achievement_self', value=ga, unit_of_measure='rating 1-5', source='self', window='day')
    # Study 4: weekly diary, goals for next week rated in the following diary
    data = read(raw, 4); asked = collections.Counter()
    for r in sorted(data, key=lambda r: (int(float(r['id'])), int(float(r['week'])))):
        u = iid(r['id']); w = int(float(r['week'])); t = 7 * (w - 1); on = num(r['entry']) == 1
        E(4, u, t, w, 'report', asked_by='app', answered=on, latency=None, value=None, within='weekly learning diary', asked_index=asked[u]); asked[u] += 1
        if not on: continue
        beliefs(4, u, t, w, mean([num(r['control1']), num(r['control2'])]), num(r['value_beliefs']),
                'competence beliefs about last week: 2 items, 1-5 (overwhelmed reversed by the authors)', 'value beliefs about last week: 1 item, 1-5 (reversed by the authors)', [1, 5], [1, 5])
        p = mean([num(r[f'proc{k}']) for k in range(1, 5)])
        if p is not None: E(4, u, t, w, 'measure', construct='procrastination', instrument='last week: 4 items, 1-5 (reverse items recoded by the authors)', value=p, range=[1, 5])
        tu = num(r['time_use'])
        if tu is not None and w > 1: E(4, u, t - 7, w, 'behavior', behavior='study.time', value=round(tu * 60, 1), unit_of_measure='minutes', source='self', window='week')
        g = [num(r[f'goal{k}']) for k in (1, 2, 3)]
        if any(x is not None for x in g) and w > 1:
            E(4, u, t - 7, w - 1, 'intention', behavior='study.goal_achievement_self', target=4, unit_of_measure='rating 1-5', horizon='week', set_by='self', cue=None,
              goals=sum(x is not None for x in g), target_note='4 = agree that the goals were achieved (our threshold)')
            E(4, u, t - 7, w, 'behavior', behavior='study.goal_achievement_self', value=mean(g), unit_of_measure='rating 1-5', source='self', window='week',
              per_goal=g)
    return rows
