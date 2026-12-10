"""From Intention to Automaticity: Daily Evidence of Habit Formation in Students' Everyday Lives (OSF zty5s).
175 university students tracked daily across ~70 days of self-chosen habit formation, recording daily
intention, behavior enactment, SRBAI habit automaticity, location/time cue consistency, motivation,
enjoyment, time of day performed, and standardized barrier reasons when missed.
"""
import csv, io, os, urllib.request, zipfile
from schema import ev

DS, DOMAIN = 'habit_automaticity_daily', 'habit formation'
URL = 'https://osf.io/download/erq4v/'
ZIP_NAME = 'OSF_review_package.zip'

META = {
    'name': DS,
    'title': 'From Intention to Automaticity: Daily Habit Formation, Cue Consistency & Barriers',
    'domain': DOMAIN,
    'url': 'https://osf.io/zty5s/',
    'citation': ('From Intention to Automaticity: Daily Evidence of Habit Formation in Students\' Everyday Lives '
                 '(OSF Research Package, Second-Revision Release, osf.io/zty5s).'),
    'license': 'none stated on OSF',
    'redistribute': False,
    'access': 'open download (OSF)',
    'people': 175,
    'design': ('multi-semester daily habit-formation diary (~70 survey days per student) tracking self-selected everyday '
               'habits with daily intention, behavior, SRBAI automaticity, location & time cue consistency, motivation, enjoyment, and barriers'),
    'has': {
        'intention': True, 'opportunity': False, 'prompt': False, 'report': True,
        'behavior': True, 'measure': True, 'turn': False, 'person': True,
    },
    'asks_logged': False,
    'notes': ('175 participants across multiple semesters chose a personal everyday habit (e.g., stretching/yoga, studying, exercise, '
              'sleep, hydration) and logged daily intention (0/1), behavior enactment (0/1), daily SRBAI automaticity (1-7), '
              'location_consistency (1-3), time_consistency (1-3), motivation (1-7), enjoyment (1-7), time_of_day_standard, '
              'and barrier_reason_standard when missed. Only completed survey days are present in the public release (`asks_logged: False`), '
              'so `report` rows are excluded from compliance denominators. Self-set daily intentions (`intention == 1`) emit Schema v2 '
              '`intention` rows (`set_by: "self"`, `op: ">="`, `target: 1`) paired with daily `behavior` rows.'),
}

TAXONOMY = {
    'behaviors': {
        'habit.target_behavior': 'whether the participant enacted their self-chosen daily habit (0/1, self-report diary)',
    },
    'constructs': {
        'location_consistency': 'daily consistency of physical location cue for the habit (1-3)',
        'time_consistency': 'daily consistency of time-of-day cue for the habit (1-3)',
        'motivation': 'daily motivation rating for the habit (1-7)',
        'enjoyment': 'daily enjoyment rating of the habit (1-7)',
    },
    'crosswalk': {},
}


def _num(v):
    if v in (None, '', 'NA', 'NaN', 'None'):
        return None
    try:
        return round(float(v), 4)
    except ValueError:
        return None


def fetch(raw):
    p = os.path.join(raw, ZIP_NAME)
    if not os.path.exists(p):
        req = urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks/2.2'})
        with urllib.request.urlopen(req, timeout=60) as r:
            with open(p + '.part', 'wb') as f:
                f.write(r.read())
        os.replace(p + '.part', p)


def build(raw):
    zpath = os.path.join(raw, ZIP_NAME)
    with zipfile.ZipFile(zpath) as zf:
        p_member = [n for n in zf.namelist() if n.endswith('habit_participant_analysis_public.csv')][0]
        d_member = [n for n in zf.namelist() if n.endswith('habit_daily_analysis_public.csv')][0]
        prows = list(csv.DictReader(io.StringIO(zf.read(p_member).decode('utf-8-sig'))))
        drows = list(csv.DictReader(io.StringIO(zf.read(d_member).decode('utf-8-sig'))))

    rows = []
    part_info = {}
    for pr in prows:
        uid = pr['participant_id'].strip()
        if not uid:
            continue
        traits = {
            'semester': pr.get('semester') or None,
            'habit_category': pr.get('habit_category_primary') or None,
            'habit_category_secondary': pr.get('habit_category_secondary') or None,
            'intended_days_per_week': _num(pr.get('intended_days_per_week')),
            'baseline_importance': _num(pr.get('baseline_importance')),
            'baseline_confidence': _num(pr.get('baseline_confidence')),
            'baseline_automaticity': _num(pr.get('baseline_automaticity_score')),
            'daily_available_survey_days': _num(pr.get('daily_available_survey_days')),
        }
        part_info[uid] = traits
        rows.append(ev(DS, DOMAIN, uid, 0.0, 0, 'person', traits=traits))

    for dr in drows:
        uid = dr['participant_id'].strip()
        day = _num(dr.get('study_day'))
        if not uid or day is None:
            continue
        t = float(int(day) - 1)  # 0-indexed study day
        seq = 1
        cat = (part_info.get(uid) or {}).get('habit_category')
        wknd = str(dr.get('is_weekend', '')).lower() == 'true'
        extra_ctx = {'weekday': dr.get('weekday') or None, 'is_weekend': wknd}
        if cat:
            extra_ctx['habit_category'] = cat

        rows.append(ev(DS, DOMAIN, uid, t, seq, 'report', asked_by='study', answered=True, within='day', **extra_ctx))
        seq += 1

        intent = _num(dr.get('intention'))
        if intent == 1.0:
            rows.append(ev(
                DS, DOMAIN, uid, t, seq, 'intention',
                behavior='habit.target_behavior', target=1, op='>=',
                unit_of_measure='habit enacted (0/1)', horizon='day', set_by='self',
                **extra_ctx,
            ))
            seq += 1

        beh = _num(dr.get('behavior'))
        if beh in (0.0, 1.0):
            b_extra = dict(extra_ctx)
            tod = (dr.get('time_of_day_standard') or '').strip()
            bar = (dr.get('barrier_reason_standard') or '').strip()
            if tod:
                b_extra['time_of_day'] = tod
            if bar:
                b_extra['barrier'] = bar
            if intent is not None:
                b_extra['planned_day'] = (intent == 1.0)
            rows.append(ev(
                DS, DOMAIN, uid, t, seq, 'behavior',
                behavior='habit.target_behavior', value=int(beh),
                unit_of_measure='habit enacted (0/1)', source='self_report', window='day',
                **b_extra,
            ))
            seq += 1

        for col, cname, instr, rng in (
            ('automaticity_score', 'habit_automaticity', 'SRBAI daily automaticity', [1, 7]),
            ('location_consistency', 'location_consistency', 'daily location cue consistency', [1, 3]),
            ('time_consistency', 'time_consistency', 'daily time cue consistency', [1, 3]),
            ('motivation', 'motivation', 'daily habit motivation', [1, 7]),
            ('enjoyment', 'enjoyment', 'daily habit enjoyment', [1, 7]),
        ):
            val = _num(dr.get(col))
            if val is not None:
                rows.append(ev(
                    DS, DOMAIN, uid, t, seq, 'measure',
                    construct=cname, instrument=instr, value=val, range=rng,
                    **extra_ctx,
                ))
                seq += 1

    return rows
