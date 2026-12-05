"""Jody (Albers, Hizli, Scheltinga, Meijer, Brinkman 2023): 39 adults set a running or walking goal with a text virtual coach that
showed two examples of other people's achieved goals, randomized to generic (overall most motivating) or personalized examples;
self-efficacy before and after. One session, no follow-up of the activity itself."""
import csv, io, os, re, urllib.request, zipfile
from datetime import date
from schema import ev

DS, DOMAIN = 'jody_coach', 'physical activity'
FILES = {'jody.zip': 'https://data.4tu.nl/file/0460c5c2-0935-4ba3-9f07-4689eed37cd9/30685a0b-c008-4304-a84a-b4811f79be2b',   # paper data + code
         'hizli.zip': 'https://data.4tu.nl/file/84ce8a84-df49-4dab-9fb6-8353ca46155a/2ae24142-5fa7-4534-b78f-af13cef5224e'}  # thesis data: the chats
STUDY_DAY = date(2022, 3, 18)  # most chat logs are dated 18 March 2022 (study ran in March 2022); used only to place deadlines

META = {'name': DS, 'title': 'Jody: goal-setting dialogue for running or walking with a virtual coach, generic vs personalized vicarious experiences',
        'domain': DOMAIN, 'url': 'https://doi.org/10.4121/0460c5c2-0935-4ba3-9f07-4689eed37cd9',
        'citation': ('Albers N, Hizli B, Scheltinga BL, Meijer E, Brinkman W-P. Setting Physical Activity Goals with a Virtual Coach: Vicarious '
                     'Experiences, Personalization and Acceptance. Journal of Medical Systems 47, 15 (2023). Data: 4TU.ResearchData '
                     'doi:10.4121/0460c5c2-0935-4ba3-9f07-4689eed37cd9 and doi:10.4121/20047328.v1 (Hizli thesis data, the chat logs).'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download (4TU.ResearchData)', 'people': 39,
        'design': 'RCT, 2 arms (generic vs personalized examples), single session, Prolific, March 2022',
        'has': {'intention': True, 'behavior': False, 'report': False, 'prompt': True, 'measure': True, 'turn': False, 'outcome': False},
        'cannot_code': [],
        'notes': ('unit = participant (ids 301-344); one conversation, rows at t = 0 in order (seq). No later measure of running or walking, so '
                  'the goals cannot be scored as enacted. prompt: one row per person for the randomized arm (arm generic or personalized; '
                  'prompted = personalized examples; p_prompt = 0.5, the assigned share), content = what was shown. intention: the final goal '
                  'the person set, behavior physical_activity.running or physical_activity.walking (the type they chose), text = the goal in '
                  'their words (first_goal = their first wording before the coach\'s questions), target and unit_of_measure None (free-text '
                  'goals), horizon deadline, deadline = the date the person gave, due_t = days from 18 March 2022 (the study date is not '
                  'per person; most chat logs carry that date, so due_t is approximate: due_estimated True), set_by self; importance / '
                  'importance_why, mood and takeaway (what they took from the examples) on the row. Measures: self_efficacy = mean of the '
                  'adapted exercise self-efficacy scale (McAuley) for their activity, 0-100, before and after the dialog (after has before); '
                  'stage_of_change (exercise stage, 1-5), conscientiousness (TIPI, 1-7); coach_acceptance = mean of 6 acceptance items '
                  '(-3..3) after. Left out: ratings of each example, need for cognition, exercise identity, demographics, reading times.')}
TAXONOMY = {'behaviors': {'physical_activity.running': 'running for exercise (goal as stated; no unit when the goal is free text)',
                          'physical_activity.walking': 'walking for exercise (goal as stated; no unit when the goal is free text)'},
            'constructs': {'coach_acceptance': 'how much the person accepts the (virtual) coach: mean of acceptance items (Bickmore/Provoost)'},
            'crosswalk': {}}

def fetch(raw):
    for f, url in FILES.items():
        p = os.path.join(raw, f)
        if not os.path.exists(p): urllib.request.urlretrieve(url, p + '.part'); os.replace(p + '.part', p)

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def build(raw):
    j, h = zipfile.ZipFile(os.path.join(raw, 'jody.zip')), zipfile.ZipFile(os.path.join(raw, 'hizli.zip'))
    tab = lambda z, f: list(csv.DictReader(io.TextIOWrapper(z.open(f), encoding='utf-8-sig', newline='')))
    pre = {r['id']: r for r in tab(j, 'Participant_Characteristics_and_Cohens_Kappa/Data/pre_C.csv')}
    se = {r['id']: r for r in tab(j, 'Bayesian_Analyses/Data/df_se.csv')}
    acc = {r['id']: r for r in tab(j, 'Bayesian_Analyses/Data/df_acceptance.csv')}
    chats = {}
    for n in h.namelist():
        m = re.match(r'data/chats/(\d+)\.txt$', n)
        if not m: continue
        f = {}
        for line in h.read(n).decode('utf-8', 'replace').splitlines():
            k, sep, v = line.partition(':') if ':' in line.split(' ')[0] or line.startswith(('start', 'reading')) else line.partition(' ')
            f[k.strip()] = v.strip()
        chats[m.group(1)] = f
    rows = []
    for u, p in pre.items():
        arm = {'general': 'generic'}.get(p['group'], p['group']); s = se.get(u, {})  # the files call the generic arm 'general'
        rows.append(ev(DS, DOMAIN, u, 0, 0, 'prompt', prompted=arm == 'personalized', p_prompt=0.5, arm=arm, p_arms={'generic': 0.5, 'personalized': 0.5},
                       content=f'two examples of people who reached a {p["goal_type"].lower()} goal, {"personalized" if arm == "personalized" else "generic (overall most motivating)"}'))
        ins = f'{p["goal_type"].lower()} self-efficacy (adapted exercise self-efficacy scale, mean 0-100)'
        rows.append(ev(DS, DOMAIN, u, 0, -1, 'measure', construct='self_efficacy', instrument=ins, value=num(s.get('pre', p['pre'])), range=[0, 100], when='before'))
        if s.get('post'):
            rows.append(ev(DS, DOMAIN, u, 0, 10 ** 6, 'measure', construct='self_efficacy', instrument=ins, value=num(s['post']), range=[0, 100], when='after',
                           before=num(s.get('pre'))))
        if num(p['ttm_pa']):
            rows.append(ev(DS, DOMAIN, u, 0, -1, 'measure', construct='stage_of_change', instrument='exercise stage of change short form', value=6 - int(num(p['ttm_pa'])), when='intake'))
        rows.append(ev(DS, DOMAIN, u, 0, -1, 'measure', construct='conscientiousness', instrument='TIPI (1-7)', value=num(p['conscientiousness']), range=[1, 7], when='intake'))
        a = [num(acc.get(u, {}).get(f'acceptance_{k}')) for k in range(1, 7)]
        if all(v is not None for v in a):
            rows.append(ev(DS, DOMAIN, u, 0, 10 ** 6, 'measure', construct='coach_acceptance', instrument='acceptance items (mean of 6, -3..3)',
                           value=round(sum(a) / 6, 3), range=[-3, 3], when='after'))
        c = chats.get(u)
        if c:
            dl = re.match(r'(\d{1,2})-(\d{1,2})-(\d{4})', c.get('deadline', ''))
            due = (date(int(dl.group(3)), int(dl.group(2)), int(dl.group(1))) - STUDY_DAY).days if dl else None
            kind = c.get('goal_type', p['goal_type']).lower()
            rows.append(ev(DS, DOMAIN, u, 0, 1, 'intention', behavior=f'physical_activity.{"running" if kind == "running" else "walking"}', target=None,
                           unit_of_measure=None, horizon='deadline', due_t=due, due_estimated=True, deadline=c.get('deadline'), set_by='self',
                           text=c.get('goal'), first_goal=c.get('first_goal'), importance=c.get('importance'), importance_why=c.get('importance_why'),
                           mood=c.get('mood'), takeaway=c.get('takeaway')))
    return rows
