"""Open University Learning Analytics Dataset: online-course clicks, assessment deadlines and submissions, final results."""
import collections, csv, io, os, urllib.request, zipfile
from schema import ev

META = {'name': 'oulad', 'title': 'Open University Learning Analytics Dataset (OULAD)', 'domain': 'study',
        'url': 'https://archive.ics.uci.edu/dataset/349', 'citation': 'Kuzilek J, Hlosta M, Zdrahal Z. Open University Learning Analytics dataset. '
        'Scientific Data 4, 170171 (2017). doi:10.1038/sdata.2017.171',
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download', 'people': 28785,
        'design': 'observational (learning platform logs)',
        'has': {'intention': True, 'behavior': True, 'report': False, 'prompt': False, 'measure': False, 'turn': False},
        'notes': ('Exam deadlines are left out (exam sittings are mostly missing from studentAssessment). Intentions are dated at their deadline and linked to their own submission (link = id_assessment); a deadline with no submission counts as not done. '
                  '7 Open University modules, 22 presentations (2013-2014). unit = one student in one module presentation (32,593 units, 28,785 students; a '
                  'student can appear in several). Course day 0 = presentation start; t = course day minus the start of the course week of the unit\'s '
                  'first event (so t = 0 is a week start and weekly rows fall on t multiples of 7). VLE clicks are summed per course week '
                  '(the daily file would be ~370 MB): value = clicks, active_days = days with any click, t = the week\'s first day. '
                  'Each assessment deadline is an intention set by the course for every registered student: behavior study.submission, '
                  'target 1, horizon "deadline", t = course day 0, due_t = the deadline (exams with no date: the presentation\'s last day, '
                  'due_estimated true); withdrawn_before_due when the student unregistered before it. Submissions are behavior rows on the '
                  'day submitted (score, late; banked: true = carried over from an earlier presentation; its t is None because its day is not a submission day in this presentation). '
                  'Exams have no submission rows for most students in the file. Outcome course_passed = Pass or Distinction (native = final_result).')}
TAXONOMY = {'behaviors': {'study.vle_clicks': 'clicks on the online course platform (log)',
                          'study.submission': 'an assessment handed in (log)'}, 'constructs': {}, 'crosswalk': {}}

URL = 'https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip'
ZIP = 'oulad.zip'

def fetch(raw):
    p = os.path.join(raw, ZIP)
    if not os.path.exists(p):
        urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)

def num(x):
    try: return int(float(x))
    except ValueError: return None  # '?' = missing

def build(raw):
    z = zipfile.ZipFile(os.path.join(raw, ZIP))
    table = lambda f: csv.DictReader(io.TextIOWrapper(z.open(f), encoding='utf-8', newline=''))
    length = {(r['code_module'], r['code_presentation']): int(r['module_presentation_length']) for r in table('courses.csv')}
    assess = {}
    for r in table('assessments.csv'):
        c = (r['code_module'], r['code_presentation']); d = num(r['date'])
        assess[r['id_assessment']] = dict(course=c, type=r['assessment_type'], weight=num(r['weight']), due=d if d is not None else length[c], est=d is None)
    reg = {(r['code_module'], r['code_presentation'], r['id_student']): num(r['date_unregistration']) for r in table('studentRegistration.csv')}
    info = {(r['code_module'], r['code_presentation'], r['id_student']): r['final_result'] for r in table('studentInfo.csv')}
    clicks = collections.defaultdict(lambda: collections.defaultdict(dict))   # unit -> week -> day -> clicks
    for r in table('studentVle.csv'):
        k, d = (r['code_module'], r['code_presentation'], r['id_student']), int(r['date'])
        days = clicks[k][d // 7]; days[d] = days.get(d, 0) + int(r['sum_click'])
    subs = collections.defaultdict(list)
    for r in table('studentAssessment.csv'):
        a = assess[r['id_assessment']]; subs[(*a['course'], r['id_student'])].append(r)
    rows = []
    for k in info:
        c, uname = k[:2], '_'.join(k)
        own = [(i, a) for i, a in assess.items() if a['course'] == c]
        sd = [num(s['date_submitted']) for s in subs.get(k, []) if s['is_banked'] != '1']  # banked: dated in an earlier presentation
        first = min([0] + [w * 7 for w in clicks.get(k, {})] + [d for d in sd if d is not None])
        t0 = (first // 7) * 7
        for w, days in sorted(clicks.get(k, {}).items()):
            rows.append(ev('oulad', 'study', uname, w * 7 - t0, 1, 'behavior', behavior='study.vle_clicks', value=sum(days.values()),
                           unit_of_measure='clicks', source='log', window='week', active_days=len(days)))
        unreg = reg.get(k)
        for i, a in sorted(own, key=lambda x: (x[1]['due'], x[0])):
            if a['type'] == 'Exam': continue  # exam sittings are mostly unrecorded in studentAssessment (13% present): not a measure of doing
            x = {'due_estimated': True} if a['est'] else {}
            if unreg is not None: x['withdrawn_before_due'] = unreg < a['due']
            rows.append(ev('oulad', 'study', uname, a['due'] - t0, 0, 'intention', behavior='study.submission', target=1, unit_of_measure='submission',
                           horizon='deadline', due_t=a['due'] - t0, set_by='course', id_assessment=i, link=i, assessment_type=a['type'], weight=a['weight'], **x))
        for s in subs.get(k, []):
            a, d = assess[s['id_assessment']], num(s['date_submitted'])
            banked = s['is_banked'] == '1'
            rows.append(ev('oulad', 'study', uname, d - t0 if d is not None and not banked else None, 2, 'behavior', behavior='study.submission', value=1,
                           unit_of_measure='submission', source='log', window='day', id_assessment=s['id_assessment'], link=s['id_assessment'], score=num(s['score']),
                           late=d is not None and d > a['due'], **({'banked': True} if banked else {})))
        end = length[c] - t0
        rows.append(ev('oulad', 'study', uname, end, 3, 'outcome', name='course_passed', value=1 if info[k] in ('Pass', 'Distinction') else 0, native=info[k]))
    return rows
