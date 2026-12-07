"""Copenhagen Networks Study interaction data (Sapiezynski et al. 2019): ~700 students (750 ids with data), 4 weeks of phone calls, SMS and Bluetooth proximity."""
import collections, csv, os, urllib.request
from schema import ev

DS, DOMAIN = 'copenhagen_networks', 'social contact'
FILES = {'bt_symmetric.csv': 14000795, 'calls.csv': 14579972, 'sms.csv': 14579975, 'genders.csv': 13389440,
         'bt_symmetric.README': 14039048, 'calls.README': 14127311, 'sms.README': 14127308}
CLOSE = -75   # RSSI at or above this counts as close contact (roughly within 1-2 m; a common cut point in this study's papers)

META = {'name': DS, 'title': 'The Copenhagen Networks Study interaction data (calls, SMS, Bluetooth proximity)', 'domain': DOMAIN,
        'url': 'https://doi.org/10.6084/m9.figshare.7267433',
        'citation': ('Sapiezynski P, Stopczynski A, Lassen DD, Lehmann S. Interaction data from the Copenhagen Networks Study. '
                     'Scientific Data 6, 315 (2019). doi:10.1038/s41597-019-0325-x'),
        'license': 'none stated on figshare', 'redistribute': False, 'access': 'open download (figshare)', 'people': 750,
        'design': 'observational (smartphone sensing of a university student cohort)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': False, 'turn': False, 'person': True, 'edge': True},
        'notes': ('First-year students at the Technical University of Denmark given study phones; this public release covers 4 weeks '
                  '(28 days). Timestamps are seconds from the start of the release window; day = timestamp // 86400 (the release does '
                  'not say whether second 0 is midnight; study_day is on every row). unit = participant id; t = study_day minus the '
                  'participant\'s first study day with any data. Rows are written for every participant-day with at least one '
                  'Bluetooth scan record (the phone was on and logging), so zeros there are real zeros: social.proximity_contacts = '
                  'distinct other participants seen in Bluetooth range that day (bt_symmetric lists each pair once per 5-minute bin; '
                  'both people are credited), with close_contacts (distinct participants at RSSI >= -75 dBm), contact_bins (5-minute '
                  'bins with any participant nearby), scan_bins (bins with any record, a measure of logging coverage) and '
                  'outside_device_bins (bins with non-participant devices only, user B = -2). social.calls and social.sms rows are '
                  'written for the same days, only for people who appear at least once in calls.csv / sms.csv (others may have had '
                  'logging off for that channel): value = calls placed + received (missed calls, duration -1, count in value; '
                  'fields outgoing, incoming, missed, minutes of answered calls) and SMS sent + received (outgoing, incoming), '
                  'distinct_contacts = distinct other participants. Calls and texts with people outside the study are not in the '
                  'release (both ends are participant ids). Days with calls/SMS but no Bluetooth record are added too (scan_bins 0). '
                  'Schema v2 adds person rows (gender) and explicit dyadic edge rows for calls, SMS, and sustained close Bluetooth proximity (>= 6 close 5-min bins = 30+ min over the 28-day window). Facebook friendships are left out.')}
TAXONOMY = {'behaviors': {'social.calls': 'phone calls placed or received in the day (phone log)',
                          'social.sms': 'text messages sent or received in the day (phone log)',
                          'social.proximity_contacts': 'distinct other study participants physically nearby during the day (Bluetooth sensing)'},
            'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    for name, fid in FILES.items():
        p = os.path.join(raw, name)
        if not os.path.exists(p):
            urllib.request.urlretrieve(f'https://ndownloader.figshare.com/files/{fid}', p + '.part'); os.replace(p + '.part', p)

def lines(raw, name):
    with open(os.path.join(raw, name), newline='') as f:
        for r in csv.reader(f):
            if r and not r[0].lstrip().startswith(('#', 'timestamp', 'user')): yield r

def build(raw):
    female = {r[0]: int(r[1]) for r in lines(raw, 'genders.csv') if r[1] in ('0', '1')}
    bt = collections.defaultdict(lambda: {'peers': set(), 'close': set(), 'contact': set(), 'scan': set(), 'outside': set()})
    close_pairs = collections.Counter()
    for ts, a, b, rssi in lines(raw, 'bt_symmetric.csv'):
        ts, rssi = int(ts), int(rssi); d, bin_ = ts // 86400, ts // 300
        A = bt[(a, d)]; A['scan'].add(bin_)
        if b == '-2': A['outside'].add(bin_)
        if b.startswith('-'): continue
        B = bt[(b, d)]; B['scan'].add(bin_)
        for me, other, X in ((a, b, A), (b, a, B)):
            X['peers'].add(other); X['contact'].add(bin_)
            if rssi >= CLOSE: X['close'].add(other)
        if rssi >= CLOSE:
            pa, pb = (a, b) if int(a) < int(b) else (b, a)
            close_pairs[(pa, pb)] += 1
    calls = collections.defaultdict(lambda: {'out': 0, 'in': 0, 'missed': 0, 'sec': 0, 'who': set()})
    call_pairs = collections.Counter()
    for ts, a, b, dur in lines(raw, 'calls.csv'):
        d, dur = int(ts) // 86400, int(dur)
        pa, pb = (a, b) if int(a) < int(b) else (b, a)
        call_pairs[(pa, pb)] += 1
        for me, other, side in ((a, b, 'out'), (b, a, 'in')):
            C = calls[(me, d)]; C[side] += 1; C['who'].add(other)
            if dur < 0: C['missed'] += 1
            else: C['sec'] += dur
    sms = collections.defaultdict(lambda: {'out': 0, 'in': 0, 'who': set()})
    sms_pairs = collections.Counter()
    for ts, a, b in lines(raw, 'sms.csv'):
        d = int(ts) // 86400
        pa, pb = (a, b) if int(a) < int(b) else (b, a)
        sms_pairs[(pa, pb)] += 1
        for me, other, side in ((a, b, 'out'), (b, a, 'in')):
            S = sms[(me, d)]; S[side] += 1; S['who'].add(other)
    in_calls, in_sms = {u for u, _ in calls}, {u for u, _ in sms}
    days = set(bt) | set(calls) | set(sms)
    first = {}
    for u, d in days: first[u] = min(first.get(u, d), d)
    rows = []
    for u in sorted(first, key=int):
        if u in female:
            rows.append(ev(DS, DOMAIN, u, 0, 0, 'person', traits={'female': female[u]}))
    for u, d in sorted(days, key=lambda k: (int(k[0]), k[1])):
        t = d - first[u]; x = dict(source='log', window='day', study_day=d, female=female.get(u))
        B = bt.get((u, d))
        rows.append(ev(DS, DOMAIN, u, t, 0, 'behavior', behavior='social.proximity_contacts', value=len(B['peers']) if B else 0,
                       unit_of_measure='people', close_contacts=len(B['close']) if B else 0, contact_bins=len(B['contact']) if B else 0,
                       scan_bins=len(B['scan']) if B else 0, outside_device_bins=len(B['outside'] - B['contact']) if B else 0,
                       **{**x, 'source': 'sensor'}))
        if u in in_calls:
            C = calls.get((u, d), {'out': 0, 'in': 0, 'missed': 0, 'sec': 0, 'who': ()})
            rows.append(ev(DS, DOMAIN, u, t, 1, 'behavior', behavior='social.calls', value=C['out'] + C['in'], unit_of_measure='calls',
                           outgoing=C['out'], incoming=C['in'], missed=C['missed'], minutes=round(C['sec'] / 60, 1),
                           distinct_contacts=len(C['who']), **x))
        if u in in_sms:
            S = sms.get((u, d), {'out': 0, 'in': 0, 'who': ()})
            rows.append(ev(DS, DOMAIN, u, t, 2, 'behavior', behavior='social.sms', value=S['out'] + S['in'], unit_of_measure='messages',
                           outgoing=S['out'], incoming=S['in'], distinct_contacts=len(S['who']), **x))
    # Schema v2 dyadic edge rows (undirected pair summaries across the 28-day cohort window)
    seq_e = 10
    for rel, counter, min_w in (('call', call_pairs, 1), ('sms', sms_pairs, 1), ('close_proximity', close_pairs, 6)):
        for (a, b), w in sorted(counter.items(), key=lambda kv: (int(kv[0][0]), int(kv[0][1]))):
            if w >= min_w and a in first and b in first:
                rows.append(ev(DS, DOMAIN, a, 0, seq_e, 'edge', target_unit=f'{DS}:{b}', relation=rel, weight=int(w), directed=False))
                seq_e += 1
    return rows
