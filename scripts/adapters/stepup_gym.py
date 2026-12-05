"""StepUp gym megastudy (Milkman et al., Nature 2021): 61,293 24 Hour Fitness members, 54 arms, weekly gym visits."""
import collections, csv, io, os, urllib.request, zipfile
from schema import ev

META = {'name': 'stepup_gym', 'title': 'StepUp megastudy: 54 four-week programs to build gym habits',
        'domain': 'physical activity', 'url': 'https://osf.io/9av87/?view_only=8bb9282111c24f81a19c2237e7d7eba3',
        'citation': 'Milkman KL, Gromet D, Ho H, et al. Megastudies improve the impact of applied behavioural science. Nature 600, 478-483 (2021).',
        'license': 'none stated', 'redistribute': False, 'access': 'view-only link (OSF, no login)', 'people': 61293,
        'design': 'RCT (megastudy: 54 arms, randomized within cohort)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': True, 'measure': False, 'turn': False},
        'notes': ('Weekly gym check-ins (visits) of 24 Hour Fitness members who enrolled in StepUp, 2019. Weeks in the file run -52..-1 and 1..14 '
                  '(no week 0); the 4-week program is weeks 1-4. Only weeks -8..12 are kept (8 before, the program, 8 after) to keep the file '
                  'manageable; t = days since the person\'s first kept week (week w starts 7*(w-1) days after the program start, 7*w for w<0), '
                  'so t of the prompt row is the program start. One prompt row per person: arm = exp_condition (the arm actually delivered; '
                  'intended_arm is added where the randomized arm differs, 3,808 people), prompted = False for Placebo Control only. p_prompt '
                  '= share of that arm in the person\'s cohort (randomization was within cohort and arms were unequal: Placebo Control and '
                  '"Planning, Reminders & Micro-Incentives" were larger); it equals Ngc / cohort size in the file. Arms that asked people to plan '
                  'workouts are not turned into intention rows: the data record only the arm, not whether or what a person planned. '
                  'experience_error = a delivery problem logged for that person (ppt_experience_errors.csv). The paper estimates arm effects '
                  'vs Placebo Control with person and cohort-by-week fixed effects, weeks -52..4. unit = the first 13 characters of participant_id '
                  '(unique; shortened to keep the file near 300 MB).')}
TAXONOMY = {'behaviors': {'physical_activity.gym_visits': 'gym visits in the window (gym check-in records)'}, 'constructs': {}, 'crosswalk': {}}

URL = 'https://osf.io/download/9s6mc/?view_only=8bb9282111c24f81a19c2237e7d7eba3'
ZIP = 'Data_April21.zip'
KEEP = range(-8, 13)

def fetch(raw):
    p = os.path.join(raw, ZIP)
    if not os.path.exists(p):
        urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)

def day(w): return 7 * (w - 1) if w > 0 else 7 * w

def build(raw):
    z = zipfile.ZipFile(os.path.join(raw, ZIP))
    open_csv = lambda name: csv.reader(io.TextIOWrapper(z.open('Data/StepUp Data/' + name), encoding='utf-8', newline=''))
    errors = {}
    rd = open_csv('ppt_experience_errors.csv'); h = next(rd); i, e = h.index('participant_id'), h.index('Error')
    for r in rd: errors.setdefault(r[i], set()).add(r[e])
    rd = open_csv('pptdata.csv'); h = next(rd); c = {k: h.index(k) for k in ('participant_id', 'week', 'visits', 'cohort', 'exp_condition', 'intended_exp_condition')}
    person, weeks = {}, collections.defaultdict(list)
    for r in rd:
        u = r[c['participant_id']]
        if u not in person: person[u] = (r[c['cohort']], r[c['exp_condition']], r[c['intended_exp_condition']])
        w = int(r[c['week']])
        if w in KEEP: weeks[u].append((w, int(float(r[c['visits']]))))
    n_cohort = collections.Counter(p[0] for p in person.values())
    n_arm = collections.Counter((p[0], p[1]) for p in person.values())
    short = {u: u[:13] for u in person}  # first two UUID groups (48 bits): unique here, traceable by prefix, ~55 MB smaller
    assert len(set(short.values())) == len(short), 'short participant ids collide'
    rows = []
    for pid, (cohort, arm, intended) in person.items():
        ws, u = sorted(weeks.get(pid, [])), short[pid]
        t0 = day(ws[0][0]) if ws else 0
        extra = {'intended_arm': intended} if intended != arm else {}
        if pid in errors: extra['experience_error'] = sorted(errors[pid])
        rows.append(ev('stepup_gym', 'physical activity', u, day(1) - t0, 0, 'prompt', prompted=arm != 'Placebo Control',
                       p_prompt=round(n_arm[cohort, arm] / n_cohort[cohort], 4), arm=arm, cohort=cohort, **extra))
        for w, v in ws:
            rows.append(ev('stepup_gym', 'physical activity', u, day(w) - t0, 1, 'behavior', behavior='physical_activity.gym_visits', value=v,
                           unit_of_measure='visits', source='log', window='week'))
    return rows
