"""StudentLife (Dartmouth, spring 2013): 49 students over a 10-week term: EMA answers, phone sensing, class deadlines, grades,
pre/post mental health surveys."""
import collections, csv, json, os, tarfile, urllib.request
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from schema import ev

DS, DOMAIN = 'studentlife', 'study'
URL = 'https://web.archive.org/web/20220207123117id_/https://studentlife.cs.dartmouth.edu/dataset/dataset.tar.bz2'
SIZE = 5324639377
TZ = ZoneInfo('America/New_York')
# What build() reads; fetch() extracts only these from the 5.3 GB archive (audio, gps, wifi, bluetooth, app usage stay packed).
KEEP = ('dataset/EMA/', 'dataset/education/', 'dataset/survey/', 'dataset/sensing/activity/', 'dataset/sensing/conversation/',
        'dataset/sensing/dark/', 'dataset/sensing/phonelock/', 'dataset/sensing/phonecharge/')

META = {'asks_logged': False,  # prompts never opened are not logged: answer rate is an upper bound
        'name': DS, 'title': 'StudentLife: 10 weeks of EMA, phone sensing, deadlines and grades of 49 Dartmouth students',
        'domain': DOMAIN, 'url': 'https://studentlife.cs.dartmouth.edu/dataset.html',
        'citation': ('Wang R, Chen F, Chen Z, Li T, Harari G, Tignor S, Zhou X, Ben-Zeev D, Campbell AT. StudentLife: Assessing Mental Health, '
                     'Academic Performance and Behavioral Trends of College Students using Smartphones. UbiComp 2014, 3-14. '
                     'doi:10.1145/2632048.2632054. Data: the original site is offline; fetched from the Internet Archive copy (2022-02-07).'),
        'license': 'none stated (free for research use on the original site)', 'redistribute': False, 'access': 'open download (Internet Archive copy)',
        'people': 49, 'design': 'observational cohort (one 10-week term)',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False, 'outcome': True},
        'notes': ''}
TAXONOMY = {
    'behaviors': {'digital.phone_long_lock_minutes': 'minutes in the day the phone stayed locked in stretches of 1 hour or more (phone sensing; a measure of not using the phone)',
                  'social.conversation_minutes': 'minutes of conversation around the phone in the day, as detected by an on-phone audio classifier (inferred)',
                  'physical_activity.moving_share_inferred': 'share of the day\'s on-phone activity inferences that were walking or running (0-1, inferred)',
                  'sleep.phone_dark_night_minutes': 'longest stretch of the phone lying in the dark that starts in the evening or night (20:00-04:00), minutes (a sensing proxy for time in bed)',
                  'physical_activity.vigorous_exercise_self': 'self-report of vigorous exercise that day (run, swim, cycle, sport; not walking), 1/0'},
    'constructs': {'loneliness': 'loneliness (UCLA Loneliness Scale)', 'flourishing': 'psychological flourishing (Diener Flourishing Scale, 8 items 1-7, sum 8-56)'},
    'crosswalk': {}}

class _Tee:
    """Reads the HTTP stream and keeps a copy on disk (dataset.tar.bz2.part), so a later run can re-read it without downloading."""
    def __init__(self, r, path): self.r, self.o = r, open(path, 'wb')
    def read(self, n=-1):
        b = self.r.read(n); self.o.write(b); return b
    def close(self): self.o.close()

def _extract(src, raw):
    """Stream the tar.bz2 from src (a file object) and extract the files under KEEP into raw. Every needed folder sits under dataset/,
    which comes first in the archive; the rest (rawaccfeat/: raw accelerometer databases, ~4.9 GB) is not needed. Returns True only when
    the stream got past the whole dataset/ tree: then every needed file was read to its end (a cut-off bz2 or tar member raises instead)."""
    base, seen, past = os.path.realpath(raw), set(), False
    try:
        with tarfile.open(fileobj=src, mode='r|bz2') as t:
            for m in t:
                if not m.name.startswith('dataset'):
                    past = bool(seen); break
                if not m.isfile() or not m.name.startswith(KEEP): continue
                dst = os.path.realpath(os.path.join(raw, m.name))
                if not dst.startswith(base + os.sep): continue
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with t.extractfile(m) as s, open(dst + '.part', 'wb') as o:
                    while True:
                        b = s.read(1 << 22)
                        if not b: break
                        o.write(b)
                os.replace(dst + '.part', dst); seen.add(next(k for k in KEEP if m.name.startswith(k)))
            else:
                past = bool(seen)                      # the archive ended normally
    except (EOFError, tarfile.ReadError, OSError):
        return False
    return past and seen == set(KEEP)

def fetch(raw):
    done = os.path.join(raw, 'extracted.ok')
    if os.path.exists(done): return
    # A local copy (complete, or cut off after the dataset/ tree) is enough; otherwise stream from the Internet Archive. The Wayback copy
    # does not serve byte ranges far into the file, so a dropped connection means starting over: up to 3 tries.
    for p in (os.path.join(raw, 'dataset.tar.bz2'), os.path.join(raw, 'dataset.tar.bz2.part')):
        if os.path.exists(p):
            with open(p, 'rb') as f:
                if _extract(f, raw): open(done, 'w').write('ok\n'); return
    for _ in range(3):
        req = urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks'})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                if int(r.headers.get('Content-Length') or SIZE) != SIZE: raise SystemExit(f'{DS}: the archive is not the expected {SIZE} bytes')
                tee = _Tee(r, os.path.join(raw, 'dataset.tar.bz2.part'))
                ok = _extract(tee, raw); tee.close()
        except OSError: ok = False
        if ok: open(done, 'w').write('ok\n'); return
    raise SystemExit(f'{DS}: could not read the whole dataset/ tree of the archive (connection dropped 3 times)')

def loc(ts): return datetime.fromtimestamp(int(float(ts)), timezone.utc).astimezone(TZ).replace(tzinfo=None)

def intervals(path):
    """start,end unix-second rows (sensing files with a header) -> [(start, end)] as local datetimes."""
    out = []
    if not os.path.exists(path): return out
    with open(path, newline='') as f:
        r = csv.reader(f); next(r, None)
        for row in r:
            try: a, b = int(float(row[0])), int(float(row[1]))
            except (ValueError, IndexError): continue
            if b > a: out.append((loc(a), loc(b)))
    return out

def per_day(iv):
    """Minutes of each interval falling on each local day."""
    m = collections.Counter()
    for a, b in iv:
        while a < b:
            nxt = datetime.combine(a.date() + timedelta(days=1), datetime.min.time())
            e = min(b, nxt); m[a.date()] += (e - a).total_seconds() / 60; a = e
    return m

# ---- surveys (pre/post) ----
PSS = {'never': 0, 'almost never': 1, 'sometime': 2, 'sometimes': 2, 'fairly often': 3, 'very often': 4}
PHQ = {'not at all': 0, 'several days': 1, 'more than half the days': 2, 'nearly every day': 3}
UCLA = {'never': 1, 'rarely': 2, 'sometimes': 3, 'often': 4}
BFI = {'disagree strongly': 1, 'disagree a little': 2, 'neither agree nor disagree': 3, 'agree a little': 4, 'agree strongly': 5}
PANAS_PA = ('interested', 'strong', 'enthusiastic', 'proud', 'alert', 'inspired', 'determined', 'attentive', 'active')
PANAS_NA = ('distressed', 'upset', 'guilty', 'scared', 'hostile', 'irritable', 'nervous', 'jittery', 'afraid')

def surveys(raw):
    """-> {(uid, 'pre'|'post'): [(construct, instrument, value, range)]}; a scale with any item missing is left out."""
    S = collections.defaultdict(list)
    rd = lambda f: list(csv.reader(open(os.path.join(raw, 'dataset/survey', f), newline='', encoding='utf-8', errors='replace')))
    def scored(f, cmap, rev, top, con, ins, rg, n=None, mean=False, pick=None):
        rows = rd(f)
        for r in rows[1:]:
            uid, typ, items = r[0], r[1].strip(), r[2:2 + (n or len(rows[0]) - 2)]
            if pick: items = [items[i] for i in pick]; rv = {pick.index(i) for i in rev}
            else: rv = rev
            vals = [cmap.get(x.strip().lower()) for x in items]
            if any(v is None for v in vals) or not vals: continue
            vals = [top - v if i in rv else v for i, v in enumerate(vals)]
            S[(uid, typ)].append((con, ins, round(sum(vals) / len(vals), 3) if mean else sum(vals), rg))
    scored('PerceivedStressScale.csv', PSS, {3, 4, 6, 7}, 4, 'perceived_stress', 'Perceived Stress Scale, 10 items, sum (last month)', [0, 40], n=10)
    scored('PHQ-9.csv', PHQ, set(), 3, 'depressive_symptoms', 'PHQ-9, 9 items, sum (last 2 weeks)', [0, 27], n=9)
    scored('LonelinessScale.csv', UCLA, {0, 4, 5, 8, 9, 14, 15, 18, 19}, 5, 'loneliness', 'UCLA Loneliness Scale (20 items, 1-4), sum', [20, 80], n=20)
    scored('BigFive.csv', BFI, {7, 17, 22, 42}, 6, 'conscientiousness', 'BFI-44 conscientiousness, 9 items, mean 1-5', [1, 5], n=44, mean=True,
           pick=[2, 7, 12, 17, 22, 27, 32, 37, 42])
    rows = rd('FlourishingScale.csv')
    for r in rows[1:]:
        try: v = [int(x) for x in r[2:10]]
        except ValueError: continue
        S[(r[0], r[1].strip())].append(('flourishing', 'Flourishing Scale, 8 items 1-7, sum', sum(v), [8, 56]))
    rows = rd('panas.csv'); head = [h.strip().lower() for h in rows[0]]
    for r in rows[1:]:
        for items, con in ((PANAS_PA, 'positive_affect'), (PANAS_NA, 'negative_affect')):
            try: v = [int(r[head.index(i)]) for i in items]
            except ValueError: continue
            S[(r[0], r[1].strip())].append((con, f'PANAS {con.split("_")[0]} affect, 9 of 10 items in the file, mean 1-5', round(sum(v) / 9, 3), [1, 5]))
    return S

STRESS = {1: 3, 2: 4, 3: 5, 4: 2, 5: 1}   # EMA "Right now, I am..." options -> stress 1 (feeling great) .. 5 (stressed out)
SKIP_EMA = {'QR_Code'}                       # class check-in QR scans, not answers to a prompt

def build(raw):
    E = os.path.join(raw, 'dataset')
    resp = collections.defaultdict(list)                        # uid -> [(time, type, entry)]
    for typ in sorted(os.listdir(os.path.join(E, 'EMA/response'))):
        if typ in SKIP_EMA: continue
        for f in sorted(os.listdir(os.path.join(E, 'EMA/response', typ))):
            uid = f.rsplit('_', 1)[1].split('.')[0]
            for e in json.load(open(os.path.join(E, 'EMA/response', typ, f))) or []:
                if e.get('resp_time'): resp[uid].append((loc(e['resp_time']), typ, e))
    S = os.path.join(E, 'sensing')
    sens = {}
    for uid in sorted({f.rsplit('_', 1)[1][:-4] for f in os.listdir(os.path.join(S, 'phonelock')) if f.endswith('.csv')} | set(resp)):
        sens[uid] = {k: intervals(os.path.join(S, k, f'{k}_{uid}.csv')) for k in ('phonelock', 'dark', 'conversation')}
    act = {}
    for f in os.listdir(os.path.join(S, 'activity')):
        if not f.endswith('.csv'): continue
        uid = f.rsplit('_', 1)[1][:-4]; c = collections.defaultdict(lambda: [0, 0])
        with open(os.path.join(S, 'activity', f), newline='') as fh:
            r = csv.reader(fh); next(r, None)
            for row in r:
                try: ts, a = int(row[0]), int(row[1])
                except (ValueError, IndexError): continue
                if a == 3: continue                                    # unknown
                d = loc(ts).date(); c[d][0] += 1; c[d][1] += a in (1, 2)
        act[uid] = c
    deadlines = list(csv.reader(open(os.path.join(E, 'education/deadlines.csv'), newline='')))
    dl_dates = [date.fromisoformat(x) for x in deadlines[0][1:] if x]
    grades = {r[0]: r for r in list(csv.reader(open(os.path.join(E, 'education/grades.csv'), newline='')))[1:]}
    SV = surveys(raw)
    uids = sorted(set(resp) | set(sens) | set(act))
    rows, stat = [], collections.Counter()
    for uid in uids:
        days = [t.date() for t, _, _ in resp.get(uid, [])] + [a.date() for k in sens.get(uid, {}).values() for a, _ in k] + list(act.get(uid, {}))
        if not days: continue
        d0, dN = min(days), max(days)
        T = lambda dt: round((dt - datetime.combine(d0, datetime.min.time())).total_seconds() / 86400, 4)
        D = lambda d: (d - d0).days
        X = lambda t, seq, kind, **k: rows.append(ev(DS, DOMAIN, uid, t, seq, kind, **k))
        # EMA: one report per response entry; 'null' entries are prompts dismissed without an answer
        n, seen = 0, set()
        for when, typ, e in sorted(resp.get(uid, []), key=lambda x: x[0]):
            qs = {k: v for k, v in e.items() if k not in ('resp_time', 'location', 'null')}
            ok = bool(qs); seen.add(when.date())
            X(T(when), n, 'report', asked_by='app', answered=ok, latency=None, within='until dismissed', asked_index=n, exposure_day=len(seen) - 1,
              ema=typ, value=qs or None)
            n += 1; stat['answered' if ok else 'dismissed'] += 1
            g = lambda k: int(qs[k]) if str(qs.get(k, '')).isdigit() else None
            if typ == 'Stress' and g('level') in STRESS:
                X(T(when), n, 'measure', construct='perceived_stress', instrument='EMA "Right now, I am..." recoded 1 feeling great .. 5 stressed out', value=STRESS[g('level')], range=[1, 5])
            if typ == 'Sleep':
                if g('hour'): X(T(when), n, 'behavior', behavior='sleep.hours', value=2.5 + 0.5 * g('hour') if g('hour') > 1 else 2.5, unit_of_measure='hours (answer option; 1 = under 3)', source='self', window='last night')
                if g('rate') in (1, 2, 3, 4): X(T(when), n, 'measure', construct='sleep_quality', instrument='EMA sleep rating recoded 1 very bad .. 4 very good', value=5 - g('rate'), range=[1, 4])
            if typ == 'Exercise' and g('have') in (1, 2):
                x = {'wanted_but_schedule': g('schedule') == 1} if g('have') == 2 and g('schedule') in (1, 2) else {}
                X(T(when), n, 'behavior', behavior='physical_activity.vigorous_exercise_self', value=1 if g('have') == 1 else 0, unit_of_measure='day with vigorous exercise (1/0)',
                  source='self', window='day', **x)
            if typ == 'Class' and g('hours'):
                X(T(when), n, 'behavior', behavior='study.time', value=float(g('hours') - 1), unit_of_measure='hours (12 = more than 10)', source='self',
                  window='since the last class', course=qs.get('course_id') or None, due_today=g('due') == 1 if g('due') in (1, 2) else None)
        # course deadlines: one intention per day with deadlines (no completion data exists, so these are never matched to a behavior)
        row = next((r for r in deadlines[1:] if r[0] == uid), None)
        if row:
            for dd, c in zip(dl_dates, row[1:]):
                if c.strip().isdigit() and int(c) > 0:
                    X(D(dd), 0, 'intention', behavior='study.submission', target=int(c), unit_of_measure='deadlines', horizon='deadline', due_t=D(dd), set_by='course')
                    stat['deadline days'] += 1
        # phone sensing per day (only days between the person's first and last sensing day)
        s = sens.get(uid, {})
        lockm = per_day(s.get('phonelock', []))
        if lockm:
            dd, last = min(lockm) + timedelta(days=1), max(lockm)    # first and last day are partial
            while dd < last:
                X(D(dd), 1, 'behavior', behavior='digital.phone_long_lock_minutes', value=round(min(lockm.get(dd, 0), 1440), 1), unit_of_measure='minutes', source='sensor', window='day',
                  long_locks=sum(1 for a, b in s['phonelock'] if a.date() <= dd <= b.date()))
                dd += timedelta(days=1)
        conv = per_day(s.get('conversation', [])); cdays = sorted({a.date() for a, _ in s.get('conversation', [])})
        if cdays:
            dd = cdays[0] + timedelta(days=1)
            while dd < cdays[-1]:
                X(D(dd), 1, 'behavior', behavior='social.conversation_minutes', value=round(conv.get(dd, 0), 1), unit_of_measure='minutes', source='model-read', window='day')
                dd += timedelta(days=1)
        night = collections.Counter()
        for a, b in s.get('dark', []):
            if a.hour >= 20 or a.hour < 4:
                key = a.date() + timedelta(days=1) if a.hour >= 20 else a.date()   # the night ending on this morning
                night[key] = max(night[key], (b - a).total_seconds() / 60)
        for dd, v in sorted(night.items()):
            X(D(dd), 1, 'behavior', behavior='sleep.phone_dark_night_minutes', value=round(min(v, 1440), 1), unit_of_measure='minutes', source='sensor', window='night ending that day')
        for dd, (tot, mv) in sorted(act.get(uid, {}).items()):
            if tot >= 100:
                X(D(dd), 1, 'behavior', behavior='physical_activity.moving_share_inferred', value=round(mv / tot, 4), unit_of_measure='share of activity inferences (0-1)',
                  source='model-read', window='day', inferences=tot)
        # surveys and grades
        for (u, typ), ms in SV.items():
            if u != uid: continue
            for con, ins, v, rg in ms:
                X(0 if typ == 'pre' else D(dN), 2, 'measure', construct=con, instrument=ins, value=v, range=rg, when='pre (term start)' if typ == 'pre' else 'post (term end)')
        g = grades.get(uid)
        if g:
            for i, (name, rg) in enumerate((('gpa_cumulative', [0, 4]), ('gpa_term', [0, 4]), ('cs65_grade', [0, 4]))):
                try: X(D(dN), 3, 'outcome', name=name, value=float(g[1 + i]), range=rg)
                except (ValueError, IndexError): pass
    META['notes'] = (
        'Students of the CS65 smartphone programming class, Dartmouth, spring term 2013 (sensing 2013-03-27 to 2013-06-01); the files hold 49 '
        'students (the paper reports 48), 30 with grades. unit = student (u00..u59); t = days since the student\'s first data day, local clock (America/New_York) with time '
        'of day for EMA. Fetched from the Internet Archive copy of the original site (5.3 GB tar.bz2, streamed; '
        'the dataset/ tree holds everything used here and comes first, so the stream stops after it (the first ~385 MB; the other ~4.9 GB are raw accelerometer '
        'databases) and a run counts only when the stream got past the whole dataset/ tree with every needed folder read to the end; '
        'only EMA, education, survey and five sensing folders are extracted). '
        'Reports: one per EMA response entry (all EMA types except QR_Code class check-ins); answered = the entry has an answer, answered False '
        '= an entry with only "null" (the prompt was opened or dismissed with no answer). Prompts never opened are not logged, so the report '
        'rate is an upper bound on compliance; latency is unknown (only the response time is logged). The EMA type is on each row (ema) with '
        'the raw answers in value (PAM picture index, mood, social contacts etc. are left there, not converted). '
        'Measures: EMA Stress recoded to 1 (feeling great) .. 5 (stressed out) as perceived_stress; EMA sleep rating as sleep_quality; '
        'pre/post surveys scored here: PSS-10, PHQ-9, UCLA Loneliness (20 items), BFI conscientiousness, Flourishing, PANAS PA/NA (the file '
        'has 9 of the 10 items of each: mean of 9). PSQI and VR-12 are not scored. '
        'Behaviors (self): sleep.hours (EMA answer option, 0.5 h steps; 1 = under 3 h -> 2.5), study.time (EMA Class: hours on coursework '
        'outside class since the last class; course and due_today on the row), physical_activity.vigorous_exercise_self (wanted_but_schedule '
        '= no exercise and "wanted to but couldn\'t because of my schedule": an intention-behavior gap item). '
        'Behaviors (phone sensing, per day, first and last partial days dropped): the app records phone-lock and phone-in-dark periods only '
        'when they last 1 hour or more (shortest 60.0 min in the files), so unlock counts and screen time cannot be derived; '
        'digital.phone_long_lock_minutes = minutes inside such lock periods that day (0 on days with none; long_locks = periods touching the day); '
        'social.conversation_minutes (the on-phone conversation '
        'classifier, days between the first and last detected conversation, 0 on days without one); sleep.phone_dark_night_minutes (longest '
        'dark period starting 20:00-04:00: a proxy for time in bed, not sleep); physical_activity.moving_share_inferred (share of walking + '
        'running among the activity classifier outputs, unknown left out; days with >= 100 inferences). The paper\'s own sleep and '
        'activity-duration estimates are not in the dataset. '
        'Intentions: each day with course deadlines (education/deadlines.csv: number of deadlines per student and day) is an intention '
        'set_by course, behavior study.submission, target = number of deadlines, horizon deadline, t = due_t = that day. The dataset has no '
        'submission or completion records, so no enactment can be derived; they are context for the behavior around deadlines. '
        'Outcomes: gpa_cumulative, gpa_term (spring 2013) and cs65_grade from grades.csv (30 students). Piazza activity, class schedule, '
        'calendar, call/SMS logs, app usage, GPS, WiFi, Bluetooth and audio are not converted.')
    return rows
