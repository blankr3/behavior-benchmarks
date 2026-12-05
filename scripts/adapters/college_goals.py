"""Clark, Gill, Prowse, Rush (2020): two field experiments in a college economics course; treated students were asked to set
goals: performance goals (course grade, or exam scores) in one experiment, task goals (practice exams to complete) in the other."""
import csv, os, subprocess, tarfile, urllib.request
from schema import ev

DS, DOMAIN = 'college_goals', 'study'
URL = 'https://dataverse.harvard.edu/api/access/datafile/3451055'
DTA = 'goals_Replication/data/Goals_CGPR.dta'
META = {'name': DS, 'title': 'Using goals to motivate college students: field experiments with performance and task goals',
        'domain': DOMAIN, 'url': 'https://doi.org/10.7910/DVN/IO8NQU',
        'citation': ('Clark D, Gill D, Prowse V, Rush M. Using Goals to Motivate College Students: Theory and Evidence from Field Experiments. '
                     'Review of Economics and Statistics 102(4):648-663 (2020). Replication data: Harvard Dataverse doi:10.7910/DVN/IO8NQU'),
        'license': 'CC0-1.0', 'redistribute': True, 'access': 'open download (Harvard Dataverse)', 'people': 3971,
        'design': 'RCT (individual randomization, about 50/50, per semester): asked to set goals vs not',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': True, 'measure': False, 'turn': False},
        'notes': ('Undergraduates in an introductory economics course at a US public university, four semesters 2013-2015. '
                  'Experiment PBG (sample 1, fall 2013 and spring 2014): treated students set a performance goal: a course letter '
                  'grade (fall; goal_gpa) or a score for each midterm and the final (spring; points out of 30/30/34). Experiment TBG '
                  '(sample 2, fall 2014 and spring 2015): treated students set, before each exam, how many of the 5 online practice '
                  'exams they would complete; m1-m3_complete = practice exams completed for each exam (logged for everyone). Goals '
                  'were asked in the course\'s mid-course surveys. NO DATES are in the data: t is a nominal course calendar (exam 1 at '
                  'day 35, exam 2 at day 70, final at day 105; goals and practice exams fall in the window before each exam). One '
                  'prompt row per student at t = 0: arm "asked to set goals" (prompted true) or "control", p_prompt = the treated share '
                  'of that experiment-semester. Intentions only where a treated student stated a goal (goal > 0; -1 or blank = no goal, '
                  'about 14-20% of treated students per exam): TBG study.practice_exams target = the goal, horizon deadline from the '
                  'previous exam to this one; PBG spring study.exam_points target = goal points per exam; PBG fall study.course_grade_points '
                  'target = goal_gpa (4 = A, 3.67 = A-, ...; the course grade from total credit with the paper\'s cut-offs), horizon '
                  'deadline at the end of the course. set_by self (the study asked). Behavior rows for everyone: practice exams '
                  'completed per exam (TBG only), exam points per exam (0 often means the exam was not taken; midterm_credit, the '
                  'better midterm, is on the row of midterm 2), course grade points. Reports: the three mid-course surveys (where '
                  'present: TBG and PBG spring), answered = survey credit > 0. Outcome course_credit = total points (0-100). Covariates '
                  '(standardized SAT, HS GPA, age; male) are on the prompt row. Paper: TBG raised practice exams completed and '
                  'performance; PBG goals had no detectable effect.')}
TAXONOMY = {'behaviors': {'study.practice_exams': 'online practice exams completed before an exam (log)',
                          'study.exam_points': 'points scored on an exam',
                          'study.course_grade_points': 'course grade in grade points (4 = A ... 0 = F)'},
            'constructs': {}, 'crosswalk': {}}
EXAMS = ((1, 35, 'midterm1', 30), (2, 70, 'midterm2', 30), (3, 105, 'finalexam', 34))

def fetch(raw):
    tar = os.path.join(raw, 'data.tar')
    if not os.path.exists(tar):
        req = urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks'})
        with urllib.request.urlopen(req) as r, open(tar + '.part', 'wb') as o: o.write(r.read())
        os.replace(tar + '.part', tar)
    out = os.path.join(raw, 'goals.csv')
    if not os.path.exists(out):
        dta = os.path.join(raw, 'Goals_CGPR.dta')
        with tarfile.open(tar) as t, open(dta, 'wb') as o: o.write(t.extractfile('./' + DTA).read())
        here = os.path.dirname(os.path.abspath(__file__))
        subprocess.run(['uv', 'run', '-q', '--with', 'pandas', 'python', '-I', '-c',
                        'import sys, pandas as pd; pd.read_stata(sys.argv[1], convert_categoricals=False).to_csv(sys.argv[2], index=False)',
                        dta, out + '.part'], check=True, cwd=here)
        os.replace(out + '.part', out)

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def grade(c):
    for cut, g in ((91, 4), (88, 3.67), (86, 3.33), (81, 3), (78, 2.67), (76, 2.33), (70, 2), (66, 1)):
        if c >= cut: return g
    return 0

def build(raw):
    data = list(csv.DictReader(open(os.path.join(raw, 'goals.csv'), newline='')))
    cohort = lambda r: (r['sample'], r['fall'])
    share = {}
    for r in data: share.setdefault(cohort(r), []).append(r['treatment'] == '1.0')
    share = {k: round(sum(v) / len(v), 4) for k, v in share.items()}
    rows = []
    for r in data:
        u = str(int(float(r['ID']))); tbg = r['sample'] == '2.0'; fall = r['fall'] == '1.0'; tr = r['treatment'] == '1.0'
        exp = ('TBG' if tbg else 'PBG') + (' fall' if fall else ' spring')
        E = lambda t, seq, kind, **k: rows.append(ev(DS, DOMAIN, u, t, seq, kind, experiment=exp, **k))
        E(0, 0, 'prompt', prompted=tr, p_prompt=share[cohort(r)], arm='asked to set goals' if tr else 'control',
          p_arms={'asked to set goals': share[cohort(r)], 'control': round(1 - share[cohort(r)], 4)},
          content=('practice-exam goal before each exam' if tbg else 'course grade goal' if fall else 'score goal for each exam') if tr else None,
          sat=num(r['sat']), hs_gpa=num(r['hs_gpa']), age_std=num(r['age']), male=num(r['male']))
        for k, day, stem, mx in EXAMS:
            prev = day - 35
            sv = num(r[f'mid_survey{k}_credit'])
            if sv is not None:
                E(prev + 1, k, 'report', asked_by='course', answered=sv > 0, latency=None, value=None, within='the survey window before the exam', asked_index=k - 1)
            g = num(r[f'{stem}_goal'])
            if tr and g is not None and g > 0 and not (fall and not tbg):
                if tbg: E(prev + 1, k, 'intention', behavior='study.practice_exams', target=int(g), unit_of_measure='practice exams (of 5)', horizon='deadline',
                          due_t=day, set_by='self', cue=None, exam=stem)
                else: E(prev + 1, k, 'intention', behavior='study.exam_points', target=g, unit_of_measure=f'points (of {mx})', horizon='deadline',
                        due_t=day, set_by='self', cue=None, exam=stem)
            if tbg and num(r[f'm{k}_complete']) is not None:
                E(day - 1, 10 + k, 'behavior', behavior='study.practice_exams', value=int(num(r[f'm{k}_complete'])), unit_of_measure='practice exams (of 5)',
                  source='log', window='before the exam', exam=stem)
            pts = num(r[f'{stem}_credit'])
            if pts is not None:
                x = {'midterm_credit': num(r['midterm_credit'])} if k == 2 else {}
                E(day, 20 + k, 'behavior', behavior='study.exam_points', value=pts, unit_of_measure=f'points (of {mx})', source='log', window='the exam', exam=stem, **x)
        c = num(r['credit'])
        gg = num(r['goal_gpa'])
        if tr and fall and not tbg and gg is not None and gg > 0:
            E(1, 4, 'intention', behavior='study.course_grade_points', target=gg, unit_of_measure='grade points (4 = A)', horizon='deadline', due_t=106,
              set_by='self', cue=None, native_goal=num(r['goal']))
        if c is not None:
            E(106, 30, 'behavior', behavior='study.course_grade_points', value=grade(c), unit_of_measure='grade points (4 = A)', source='log', window='course')
            E(106, 31, 'outcome', name='course_credit', value=c, range=[0, 100])
    return rows
