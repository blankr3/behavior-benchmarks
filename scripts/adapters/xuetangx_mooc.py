"""XuetangX MOOC dropout prediction data (Feng, Tang, Liu, AAAI 2019): 225,642 enrollments in 247 courses, click logs + dropout label."""
import collections, csv, os, tarfile, urllib.request
from datetime import date
from schema import ev

DS, DOMAIN = 'xuetangx_mooc', 'study'
URL = 'https://lfs.aminer.cn/misc/moocdata/data/prediction_data.tar.gz'
GROUP = {'video': ('stop_video', 'pause_video', 'play_video', 'load_video', 'seek_video'),
         'courseware': ('click_courseware', 'close_courseware'),
         'problem': ('problem_get', 'problem_check', 'problem_check_correct', 'problem_check_incorrect', 'problem_save', 'reset_problem'),
         'forum': ('click_forum', 'close_forum', 'create_comment', 'create_thread', 'delete_comment', 'delete_thread'),
         'info': ('click_info', 'click_about', 'click_progress')}
OF = {a: g for g, acts in GROUP.items() for a in acts}

META = {'name': DS, 'title': 'XuetangX MOOC dropout prediction (MOOCCube user-activity data)', 'domain': DOMAIN,
        'url': 'http://moocdata.cn/data/user-activity',
        'citation': 'Feng W, Tang J, Liu TX. Understanding Dropouts in MOOCs. Proceedings of the AAAI Conference on Artificial Intelligence 33, 517-524 (2019).',
        'license': 'none stated (research use via MOOCdata)', 'redistribute': False, 'access': 'open download (MOOCdata.cn)', 'people': 77083,
        'design': 'observational (online-course click logs)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': False, 'turn': False},
        'notes': ('XuetangX (Tsinghua) courses 2015-2016, the dropout-prediction release of Feng et al. 2019 (prediction_log: train + '
                  'test). unit = enrollment (enroll_id: one user in one course; split and username on the outcome row). The log of '
                  'each course covers about 35 days. t = calendar days since the enrollment\'s first logged event; course_day = days '
                  'since the course\'s first log day in the release. One behavior row per enrollment per active day: '
                  'study.mooc_events, value = logged actions that day (22 native actions), by_type = counts in 5 groups (video: '
                  'play/pause/stop/load/seek; courseware: click/close; problem: get/check/correct/incorrect/save/reset; forum: '
                  'click/close/create/delete comment or thread; info: click_info/about/progress), sessions = distinct session_id. '
                  'Days without a row had no logged actions. Outcome dropout = the released truth (1 = dropped out), dated the day '
                  'after the course\'s last log day: per the paper, whether the learner stays inactive in the period after the '
                  'observed log; the release itself does not restate the rule. Object ids are left out. Same platform as '
                  'kddcup15_mooc but a different period and courses (users are not linked across the two).')}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': {}}   # study.mooc_events comes from kddcup15_mooc

def fetch(raw):
    p = os.path.join(raw, 'prediction_data.tar.gz')
    if not os.path.exists(p):
        urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)
    if not all(os.path.exists(os.path.join(raw, 'prediction_log', f)) for f in ('train_log.csv', 'test_log.csv', 'train_truth.csv', 'test_truth.csv')):
        with tarfile.open(p) as t: t.extractall(raw, filter='data')   # ~6 GB of csv: read line by line in build()

def build(raw):
    days = collections.defaultdict(lambda: collections.defaultdict(lambda: [collections.Counter(), set()]))   # enrollment -> date -> [groups, sessions]
    info, span = {}, {}
    for split in ('train', 'test'):
        with open(os.path.join(raw, 'prediction_log', f'{split}_log.csv'), encoding='utf-8', newline='') as f:
            next(f)
            for line in f:
                p = line.rstrip('\n').split(',')
                if len(p) != 7: continue
                e, user, course, sess, act, _, ts = p; d = ts[:10]
                D = days[e][d]; D[0][OF.get(act, 'other')] += 1; D[1].add(sess[:12])
                if e not in info: info[e] = (user, course, split)
                lo, hi = span.get(course, (d, d)); span[course] = (min(lo, d), max(hi, d))
    truth = {}
    for split in ('train', 'test'):
        with open(os.path.join(raw, 'prediction_log', f'{split}_truth.csv'), newline='') as f:
            for r in csv.DictReader(f): truth[r['enroll_id']] = (int(r['truth']), split)
    rows = []
    for e in sorted(set(days) | set(truth), key=int):
        D = days.get(e, {}); user, course, split = info.get(e, (None, None, truth.get(e, (0, None))[1]))
        first = date.fromisoformat(min(D)) if D else None
        for d, (by, sess) in sorted(D.items()):
            dd = date.fromisoformat(d)
            rows.append(ev(DS, DOMAIN, e, (dd - first).days, 0, 'behavior', behavior='study.mooc_events', value=sum(by.values()),
                           unit_of_measure='events', source='log', window='day', course_day=(dd - date.fromisoformat(span[course][0])).days,
                           by_type=dict(by.most_common()), sessions=len(sess)))
        if e in truth:
            t = (date.fromisoformat(span[course][1]) - first).days + 1 if first else None
            rows.append(ev(DS, DOMAIN, e, t, 1, 'outcome', name='dropout', value=truth[e][0], course=course, user=user, split=truth[e][1]))
    return rows
