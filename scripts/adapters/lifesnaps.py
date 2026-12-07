"""LifeSnaps (Yfantidou et al. 2022): 71 people, ~4 months of Fitbit steps, self-set daily step goals, EMA surveys, and scored scales."""
import collections, csv, os, urllib.request, zipfile
from datetime import date
from schema import ev

DS, DOMAIN = 'lifesnaps', 'physical activity'
ZIP_URL = 'https://zenodo.org/api/records/7229547/files/rais_anonymized.zip/content'

META = {
    'name': DS, 'title': 'LifeSnaps: Fitbit, daily surveys, self-set step goals', 'domain': DOMAIN,
    'url': 'https://doi.org/10.5281/zenodo.7229547',
    'citation': ('Yfantidou S, Karagianni C, Efstathiou S, Vakali A, Palotti J, Giakatos DP, Marchioro T, Kazlouski A, Ferrari E, Girdzijauskas S. '
                 'LifeSnaps, a 4-month multi-modal dataset capturing unobtrusive snapshots of our lives in the wild. Sci Data 9:663 (2022).'),
    'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download', 'people': 71,
    'design': 'observational (wearable plus daily surveys, about 4 months)',
    'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
    'notes': ('Daily surveys ran in two rounds with a pause of about three months: a day counts as an ask only when the survey was running. '
              'The step goal is the one the person chose that day (a range; the lower end is the target).'),
}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': {}}

MOOD = ['ALERT', 'HAPPY', 'NEUTRAL', 'RESTED/RELAXED', 'SAD', 'TENSE/ANXIOUS', 'TIRED']
PLACE = ['ENTERTAINMENT', 'GYM', 'HOME', 'HOME_OFFICE', 'OTHER', 'OUTDOORS', 'TRANSIT', 'WORK/SCHOOL']
_f = lambda v: None if v in ('', 'NA') else float(v)


def _rai(r):
    try:
        return (-3 * float(r['breq_amotivation']) - 2 * float(r['breq_external_regulation'])
                - float(r['breq_introjected_regulation']) + 2 * float(r['breq_identified_regulation'])
                + 3 * float(r['breq_intrinsic_regulation']))
    except (ValueError, KeyError):
        return None


def fetch(raw):
    unz = os.path.join(raw, 'unz')
    if os.path.isdir(unz):
        return
    zp = os.path.join(raw, 'rais_anonymized.zip')
    if not os.path.exists(zp):
        urllib.request.urlretrieve(ZIP_URL, zp + '.part')
        os.replace(zp + '.part', zp)
    with zipfile.ZipFile(zp) as zf:
        zf.extractall(unz)


def build(raw):
    src = os.path.join(raw, 'unz', 'rais_anonymized', 'csv_rais_anonymized', 'daily_fitbit_sema_df_unprocessed.csv')
    with open(src, newline='') as fh:
        R = list(csv.DictReader(fh))
    ids = {i: n + 1 for n, i in enumerate(sorted({r['id'] for r in R}))}
    first_raw = {}
    for r in R:
        first_raw[r['id']] = min(first_raw.get(r['id'], r['date']), r['date'])

    days = []
    for r in sorted(R, key=lambda r: (ids[r['id']], r['date'])):
        mood = [m.lower() for m in MOOD if r[m] == '1.0']
        place = [m.lower() for m in PLACE if r[m] == '1.0']
        surveyed = any(r[m] != '' for m in MOOD + PLACE)
        goal = None if r['step_goal'] in ('', 'NO_GOAL') else [_f(r['min_goal']), _f(r['max_goal'])]
        steps = _f(r['steps'])
        days.append({
            'person': ids[r['id']], 'day': r['date'],
            'day_index': (date.fromisoformat(r['date']) - date.fromisoformat(first_raw[r['id']])).days,
            'any_report': surveyed or r['step_goal'] != '', 'mood': mood if surveyed else None,
            'place': place if surveyed else None, 'step_goal': goal, 'steps': steps,
        })

    on = collections.defaultdict(list)
    for p in days:
        on[p['day']].append(p['any_report'])
    running = {d for d, v in on.items() if sum(v) / len(v) >= 0.10}

    first, rows, n = {}, [], collections.Counter()
    for p in days:
        first[p['person']] = min(first.get(p['person'], p['day']), p['day'])

    for p in sorted(days, key=lambda p: (p['person'], p['day'])):
        t = p['day_index']
        if p['day'] in running:
            rows.append(ev(DS, DOMAIN, p['person'], t, 0, 'report', asked_by='app', answered=bool(p['any_report']), latency=None,
                           value={'mood': p['mood'], 'place': p['place']} if p['mood'] is not None else None,
                           within='the same day', asked_index=n[p['person']], exposure_day=n[p['person']]))
            n[p['person']] += 1
        if p['step_goal'] is not None:
            rows.append(ev(DS, DOMAIN, p['person'], t, 1, 'intention', behavior='physical_activity.steps',
                           target=p['step_goal'][0], target_range=p['step_goal'], unit_of_measure='steps',
                           horizon='day', cue=None, set_by='self'))
        if p['steps'] is not None:
            rows.append(ev(DS, DOMAIN, p['person'], t, 2, 'behavior', behavior='physical_activity.steps',
                           value=p['steps'], unit_of_measure='steps', source='sensor', window='day'))

    sd = os.path.join(raw, 'unz', 'rais_anonymized', 'scored_surveys')
    nxt = max(ids.values()) + 1
    SPEC = {
        'breq': [('motivation_autonomy', 'BREQ-2 relative autonomy', _rai)],
        'ttm': [('stage_of_change', 'TTM stage (1-5)', lambda r: {'Precontemplation': 1, 'Contemplation': 2, 'Preparation': 3, 'Action': 4, 'Maintenance': 5}.get(r['stage']))],
        'panas': [('positive_affect', 'PANAS', lambda r: _f(r['positive_affect_score'])), ('negative_affect', 'PANAS', lambda r: _f(r['negative_affect_score']))],
        'stai': [('anxiety', 'STAI', lambda r: _f(r['stai_stress']))],
        'personality': [('conscientiousness', 'IPIP Big Five', lambda r: _f(r['conscientiousness']))],
    }
    for name, spec in SPEC.items():
        with open(os.path.join(sd, name + '.csv'), newline='') as fh:
            for r in csv.DictReader(fh):
                if r['user_id'] not in ids:
                    ids[r['user_id']] = nxt
                    nxt += 1
                pid = ids[r['user_id']]
                if pid not in first:
                    continue
                for construct, instrument, get in spec:
                    v = get(r)
                    if v is not None:
                        t = (date.fromisoformat(r['submitdate']) - date.fromisoformat(first[pid])).days
                        rows.append(ev(DS, DOMAIN, pid, t, 3, 'measure', construct=construct, instrument=instrument, value=v))
    return rows
