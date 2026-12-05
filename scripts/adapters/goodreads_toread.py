"""Goodreads shelves, poetry subset (Wan & McAuley 2018): a book shelved but not yet read is an intention to read it; read_at is the behavior."""
import collections, gzip, hashlib, json, os, urllib.request
from datetime import datetime, timedelta, timezone
from schema import ev

DS, DOMAIN = 'goodreads_toread', 'reading'
URL = 'https://mcauleylab.ucsd.edu/public_datasets/gdrive/goodreads/byGenre/goodreads_interactions_poetry.json.gz'
FILE = 'goodreads_interactions_poetry.json.gz'
SAMPLE = 0.45     # share of users kept, by a hash of user_id (stable across runs)
HORIZON = 365     # days: an intention counts as enacted if the book is marked read within a year of shelving
EARLIEST = datetime(2006, 1, 1, tzinfo=timezone.utc)   # Goodreads opened in Jan 2007; earlier dates are typos or back-filled

META = {'name': DS, 'title': 'Goodreads book shelves, poetry subset (UCSD Book Graph): shelved-to-read vs read', 'domain': DOMAIN,
        'url': 'https://mengtingwan.github.io/data/goodreads',
        'citation': ('Wan M, McAuley J. Item recommendation on monotonic behavior chains. RecSys 2018. Wan M, Misra R, Nakashole N, '
                     'McAuley J. Fine-grained spoiler detection from large-scale review corpora. ACL 2019.'),
        'license': 'academic use only (UCSD Book Graph terms)', 'redistribute': False, 'access': 'open download (UCSD McAuley lab)', 'people': 113064,
        'design': 'observational (public book-shelf records, crawled late 2017)',
        'has': {'intention': True, 'behavior': True, 'report': False, 'prompt': False, 'measure': False, 'turn': False},
        'notes': ('Public Goodreads shelves crawled in late 2017; this is the poetry genre subset (2.73M user-book interactions of 378k '
                  'users), so each person\'s rows cover only their poetry books. Users are hash-sampled (sha1 of user_id, 45%) to keep '
                  'the file under 300 MB; users with no dated intention or behavior have no rows. unit = user; t = days since the user\'s first dated event in the subset (fractional, UTC). '
                  'Intention: a book added to a shelf (date_added) that was not yet read then: either never marked read (is_read '
                  'false; the release does not name the shelf, so "to-read" also includes "currently-reading" and custom shelves) or '
                  'first started/read more than 1 day after it was added. Books added already read (read or started on or before '
                  'the add day) and books marked read without any date are not intentions. behavior reading.book_finished, target 1, '
                  'set_by self, link = book_id. The intention is open-ended on Goodreads; derive.enactments() does not yet handle '
                  'horizon "open", so it is written as horizon "deadline" with due_t = t + 365 (enacted = marked read within a year '
                  'of shelving). Intentions whose year runs past the crawl (added '
                  'after the last date in the file minus 365 days) are dropped so a missing read means not read, not not-yet-seen. '
                  'Behaviors: reading.book_finished at read_at (value 1, link = book_id, rating 1-5 or None) and '
                  'reading.book_started at started_at (no link, book_id field, so a start does not count as enactment). '
                  'Dates before 2006 or after the crawl are treated as missing. read_at is user-entered and often a guess or '
                  'back-filled, so the timing of a read is noisy; "read within a year" will understate reading by people who '
                  'never mark books read.')}
TAXONOMY = {'behaviors': {'reading.book_finished': 'a book marked as read (finished) on a reading-tracking site (log of self-report)',
                          'reading.book_started': 'a book marked as started on a reading-tracking site (log of self-report)'},
            'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    p = os.path.join(raw, FILE)
    if not os.path.exists(p):
        urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)

def keep(user):
    return int(hashlib.sha1(user.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF < SAMPLE

def when(s):
    if not s: return None
    try: return datetime.strptime(s, '%a %b %d %H:%M:%S %z %Y').astimezone(timezone.utc)
    except ValueError: return None

def build(raw):
    users = collections.defaultdict(list); end = EARLIEST
    with gzip.open(os.path.join(raw, FILE), 'rt', encoding='utf-8') as f:
        for line in f:
            r = json.loads(line)
            a = when(r['date_added'])
            if a and a > end: end = a
            if not keep(r['user_id']): continue
            users[r['user_id']].append((r['book_id'], r['is_read'], r['rating'], a, when(r['started_at']), when(r['read_at'])))
    ok = lambda d: d if d is not None and EARLIEST <= d <= end else None
    last_add = end - timedelta(days=HORIZON)
    rows = []
    for u, items in users.items():
        items = [(b, isr, rt, ok(a), ok(s), ok(rd)) for b, isr, rt, a, s, rd in items]
        dates = [d for it in items for d in it[3:] if d]
        if not dates: continue
        t0 = min(dates); T = lambda d: round((d - t0).total_seconds() / 86400, 4)
        for b, isr, rt, a, s, rd in items:
            act = min([d for d in (s, rd) if d], default=None)
            if a and a <= last_add and ((act is None and not isr) or (act is not None and act > a + timedelta(days=1))):
                rows.append(ev(DS, DOMAIN, u, T(a), 0, 'intention', behavior='reading.book_finished', target=1, unit_of_measure='book',
                               horizon='deadline', due_t=T(a + timedelta(days=HORIZON)), set_by='self', link=b))
            if s:
                rows.append(ev(DS, DOMAIN, u, T(s), 1, 'behavior', behavior='reading.book_started', value=1, unit_of_measure='book',
                               source='log', window='event', book_id=b))
            if rd:
                rows.append(ev(DS, DOMAIN, u, T(rd), 2, 'behavior', behavior='reading.book_finished', value=1, unit_of_measure='book',
                               source='log', window='event', link=b, rating=rt or None))
    return rows
