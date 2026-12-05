"""KDD Cup 2015 MOOC dropout prediction (XuetangX courses, 2013-2014): 200,904 enrollments, 30 days of click logs, dropout label."""
import collections, csv, io, os, urllib.request, zipfile
from datetime import date, timedelta
from schema import ev

DS, DOMAIN = 'kddcup15_mooc', 'study'
URL = 'https://lfs.aminer.cn/misc/moocdata/data/kddcup15.zip'
PARTS = (('train', 'log_train.csv', 'enrollment_train.csv', 'truth_train.csv'), ('test', 'log_test.csv', 'enrollment_test.csv', 'truth_test.csv'))

META = {'name': DS, 'title': 'KDD Cup 2015: MOOC dropout prediction (XuetangX)', 'domain': DOMAIN,
        'url': 'http://moocdata.cn/challenges/kdd-cup-2015',
        'citation': ('KDD Cup 2015 (XuetangX, organised with Tsinghua University). Data via MOOCdata.cn: Feng W, Tang J, Liu TX. '
                     'Understanding Dropouts in MOOCs. AAAI 2019.'),
        'license': 'none stated (research use via MOOCdata)', 'redistribute': False, 'access': 'open download (MOOCdata.cn)', 'people': 112448,
        'design': 'observational (online-course click logs)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': False, 'turn': False},
        'notes': ('39 XuetangX courses; each course\'s log covers its first 30 days (date.csv from-to). unit = enrollment (one user in one '
                  'course; 200,904 enrollments of 112,448 users, train + test; split on every row). t = calendar days since the '
                  'enrollment\'s first logged event (0 = first active day); course_day = days since the course\'s first log day. '
                  'One behavior row per enrollment per active day: study.mooc_events, value = logged events that day, by_type = '
                  'counts per event type (access, problem, page_close, navigate, video, discussion, wiki), browser_events = events '
                  'from the browser rather than the server. Days without a row had no logged events (the log is complete within the '
                  '30-day window, so they are zeros; nothing is logged outside it). Outcome dropout (1/0, the competition label: '
                  'no activity in the course in the 10 days after the 30-day window) at t = window end + 10 days; 79% of train '
                  'enrollments are dropouts. Test labels are the released truth_test.csv. Object/module ids and course structure '
                  '(object.csv) are left out.')}
TAXONOMY = {'behaviors': {'study.mooc_events': 'logged events on a MOOC platform in the day (clicks, video, problems, forum; log)'},
            'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    p = os.path.join(raw, 'kddcup15.zip')
    if not os.path.exists(p):
        urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)
    z = zipfile.ZipFile(p)
    for inner in ('kddcup15/train.zip', 'kddcup15/test.zip', 'kddcup15/date.csv'):
        if not os.path.exists(os.path.join(raw, inner)): z.extract(inner, raw)

def build(raw):
    span = {r['course_id']: (date.fromisoformat(r['from']), date.fromisoformat(r['to']))
            for r in csv.DictReader(open(os.path.join(raw, 'kddcup15', 'date.csv'), newline=''))}
    rows = []
    for split, logf, enrf, truf in PARTS:
        z = zipfile.ZipFile(os.path.join(raw, 'kddcup15', split + '.zip'))
        table = lambda f: csv.DictReader(io.TextIOWrapper(z.open(f'{split}/{f}'), encoding='utf-8', newline=''))
        enr = {r['enrollment_id']: (r['username'], r['course_id']) for r in table(enrf)}
        truth = {}
        for r in csv.reader(io.TextIOWrapper(z.open(f'{split}/{truf}'), encoding='utf-8', newline='')):
            if r and r[0].isdigit(): truth[r[0]] = int(r[1])
        days = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))   # enrollment -> date -> type -> n
        browser = collections.Counter()
        f = io.TextIOWrapper(z.open(f'{split}/{logf}'), encoding='utf-8', newline=''); next(f)
        for line in f:
            e, ts, src, kind, _ = line.split(',', 4); d = ts[:10]
            days[e][d][kind] += 1
            if src == 'browser': browser[(e, d)] += 1
        for e, (user, course) in enr.items():
            c0, c1 = span[course]; D = days.get(e, {})
            first = date.fromisoformat(min(D)) if D else c0
            for d, by in sorted(D.items()):
                dd = date.fromisoformat(d)
                rows.append(ev(DS, DOMAIN, e, (dd - first).days, 0, 'behavior', behavior='study.mooc_events', value=sum(by.values()),
                               unit_of_measure='events', source='log', window='day', course_day=(dd - c0).days,
                               by_type=dict(by.most_common()), browser_events=browser[(e, d)], split=split))
            if e in truth:
                rows.append(ev(DS, DOMAIN, e, (c1 + timedelta(days=10) - first).days, 1, 'outcome', name='dropout', value=truth[e],
                               course=course, user=user, split=split))
    return rows
