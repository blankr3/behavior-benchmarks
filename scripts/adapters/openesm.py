"""openESM: 64 harmonized experience-sampling (ESM/EMA) datasets in one format (Siepe et al.), one Zenodo record per study.
Here: every prompt as a report (answered, latency), affect per prompt and per day, and the behavior items of a few studies."""
import collections, csv, hashlib, io, json, os, re, urllib.request, zipfile
from datetime import datetime, timezone
from schema import ev

DS, DOMAIN = 'openesm', 'experience sampling (mixed)'
INDEX = 'https://zenodo.org/api/records/24711879'   # openesm-metadata 2.0.1: datasets.json lists every study and its Zenodo DOI

META = {'name': DS, 'title': 'openESM: 63 harmonized experience-sampling studies (prompts, answers, affect, some behaviors)',
        'domain': DOMAIN, 'url': 'https://openesmdata.org',
        'citation': ('Siepe BS, Kloft M, Fried EI, Heck DW et al. openESM: an open database of harmonized experience sampling '
                     'datasets (openesmdata.org, 2025-2026); metadata: Zenodo 10.5281/zenodo.24711879. Cite the original study of each '
                     'dataset (reference in the openESM metadata; study id on every row).'),
        'license': 'per study: CC-BY-4.0, CC0, MIT, GPL-3.0, CC-BY-NC-4.0, CC-BY-NC-SA-4.0 (see licenses)', 'redistribute': False,
        'access': 'open download (Zenodo, one record per study)', 'people': None,
        'design': 'observational experience sampling (63 studies; a few with experimental arms, not converted)',
        'has': {'intention': False, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'licenses': {}, 'studies': {}, 'notes': ''}   # licenses, studies, people and the per-study parts of notes are filled by build()
TAXONOMY = {
    'behaviors': {'procrastination.rating': 'self-rated degree of procrastinating / postponing a task since the last prompt (native scale on the row)',
                  'procrastination.occurred': 'self-report that the person procrastinated in the last hours, 1/0',
                  'study.studied_self': 'self-report of having studied or done school work since the last prompt, 1/0',
                  'study.child_schoolwork_hours': 'a parent\'s report of the hours their child spent on school work that day (home schooling)',
                  'alcohol.drinks': 'alcoholic drinks since the last prompt (self-report)',
                  'smoking.cigarettes': 'cigarettes smoked since the last prompt (self-report)',
                  'digital.phone_minutes': 'minutes of smartphone use in a window around a prompt (phone log)',
                  'digital.social_media_minutes': 'minutes of social media app use in a window around a prompt (phone log)',
                  'gaming.played_24h': 'self-report of having played video games in the last 24 hours, 1/0'},
    'constructs': {},
    'crosswalk': {}}

UA = {'User-Agent': 'behavior-benchmarks'}
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300)

def fetch(raw):
    meta = os.path.join(raw, 'datasets.json')
    if not os.path.exists(meta):
        rec = json.load(get(INDEX))
        z = zipfile.ZipFile(io.BytesIO(get(rec['files'][0]['links']['self']).read()))
        name = next(n for n in z.namelist() if n.endswith('/datasets.json') and n.count('/') == 1)
        open(meta + '.part', 'wb').write(z.read(name)); os.replace(meta + '.part', meta)
    D = json.load(open(meta))['datasets']
    recp = os.path.join(raw, 'records.json'); R = json.load(open(recp)) if os.path.exists(recp) else {}
    for x in D:
        sid, doi = x['dataset_id'], x['zenodo_doi']
        if not isinstance(doi, str) or 'zenodo.' not in doi: continue      # 0074 has no Zenodo record
        if sid not in R:
            d = json.load(get('https://zenodo.org/api/records/' + doi.split('zenodo.')[-1]))   # the concept DOI resolves to the latest version
            R[sid] = {'record': d['id'], 'version': d['metadata'].get('version'), 'zenodo_license': (d['metadata'].get('license') or {}).get('id'),
                      'files': [{'key': f['key'], 'size': f['size'], 'checksum': f['checksum'], 'url': f['links']['self']} for f in d['files']]}
            json.dump(R, open(recp, 'w'), indent=1)
        for f in R[sid]['files']:
            if not f['key'].endswith('_ts.tsv'): continue
            p = os.path.join(raw, f['key'])
            if os.path.exists(p) and os.path.getsize(p) == f['size']: continue
            b = get(f['url']).read(); algo, want = f['checksum'].split(':')
            if hashlib.new(algo, b).hexdigest() != want: raise SystemExit(f'{DS}: {f["key"]} checksum differs')
            open(p + '.part', 'wb').write(b); os.replace(p + '.part', p)

# ---- reading -------------------------------------------------------------------------------------------------------
NA = ('NA', '', None, 'NaN', 'nan')
def val(s): return None if s in NA else s
def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def when(s):
    """A timestamp as written in the files (ISO with Z, 'YYYY-mm-dd HH:MM:SS CET', unix seconds) -> naive datetime (as recorded)."""
    s = val(s)
    if s is None: return None
    s = s.strip()
    if re.fullmatch(r'\d{9,11}(\.\d+)?', s): return datetime.fromtimestamp(float(s), timezone.utc).replace(tzinfo=None)
    s = re.sub(r'\s+[A-Z]{3,4}$', '', s).replace('T', ' ').rstrip('Z').split('.')[0].split('+')[0]
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d'):
        try: return datetime.strptime(s, fmt)
        except ValueError: pass
    return None

def hms(s):
    """'00:01:23.000000' -> hours."""
    s = val(s)
    if s is None: return None
    try: h, m, sec = s.split(':'); return int(h) + int(m) / 60 + float(sec) / 3600
    except ValueError: return None

# When the prompt went out (or, failing that, when the survey started): the row's clock time.
ISSUED = {'0001': 'issued', '0008': 'scheduled_time', '0013': 'created', '0014': 'beep_start', '0018': 'timestamp_issued', '0019': 'notification_time',
          '0021': 'date', '0022': 'run_timestamp', '0033': 'start', '0034': 'creation_date', '0035': 'creation_time', '0036': 'creation_time',
          '0037': 'start_time', '0042': 'begin_time_ema', '0043': 'begin_time_ema', '0044': 'begin_time_ema', '0051': 'time_prompt',
          '0052': 'start_time', '0056': 'created_esm', '0057': 'created_esm', '0059': 'time', '0061': 'time', '0062': 'start_time',
          '0063': 'datetime', '0066': 'start_date', '0070': 'trigger_time', '0072': 'start_time', '0073': 'scheduled', '0075': 'date',
          '0076': 'start_time', '0004': 'date', '0005': 'date', '0017': 'date', '0039': 'date', '0040': 'date', '0071': 'date'}
# Latency = response - issue, where both are in the data: (column, what the response time is).
RESPONSE = {'0001': ('response', 'response'), '0008': ('start_date', 'survey start'), '0013': ('ended', 'survey end'),
            '0018': ('timestamp_answer', 'answer'), '0034': ('completion_date', 'completion'), '0035': ('completion_time', 'completion'),
            '0036': ('completion_time', 'completion'), '0070': ('form_start_time', 'form start'), '0073': ('started', 'survey start')}
LATENCY_NOTE = {**{k: v[1] for k, v in RESPONSE.items()}, '0019': 'response lapse column', '0053': 'response_lag column (minutes)'}
# Studies whose rows say outright whether a prompt was answered (otherwise: any questionnaire item has a value).
ANSWERED = {'0001': lambda r: val(r['response']) is not None, '0008': lambda r: r['finished'] == '1', '0013': lambda r: val(r['ended']) is not None,
            '0024': lambda r: r['compliance'] == '1', '0025': lambda r: r['compliance'] == '1', '0051': lambda r: r['survey_taken'] == '1',
            '0052': lambda r: val(r['completion_time']) is not None, '0053': lambda r: r['responded_fixed'] == '1',
            '0059': lambda r: r['miss_status'] == '2', '0061': lambda r: r['has_data'] == 'TRUE', '0063': lambda r: r['missing_beep'] == '0',
            '0070': lambda r: r['form'] != 'Missing'}
# Rows are days of phone sensing / app logs, not prompts: a row with no answers is not a missed prompt.
ROWS_NOT_PROMPTS = {'0004', '0005', '0017', '0040'}
NOT_ITEM = re.compile(r'^(id|pt_num|dyad|day|beep|counter.*|date|time|weekday|day_of_week|week|hour|minute|weekend|study_period|question_nr|'
                      r'order|treatment|form|study|wave|dataset|group|os|survey_type|mobility_survey|progress|source|temp|rain|trigger|missing.*|'
                      r'compliance|flag|burden_high|miss_status|status|has_data|reminder|notification_no|sitting_id|interruptions|n_valid|'
                      r'original_wave|survey_taken|responded_fixed|response_lag|prompt_id|number_days_total|fraction_of_days_with_notification|'
                      r'discrete_time|time_elapsed|time_since_.*|first_prompt|first_beep|hour_block|start_date|end_date|ema_time|'
                      r'rt_.*|avg_ema_rt|.*duration.*|min_complete|distribution_channel|q_recaptcha_score|recorded_date|response_id|'
                      r'session_.*|completion_time|response_time|finished|participant_timezone|export_timezone)$')
SHORT = {'positive_affect': 'pa', 'negative_affect': 'na'}; LONG = {v: k for k, v in SHORT.items()}
REVERSED = re.compile(r'(rarely|less_|without|little|^not_|^no_)')
SKIP_AFFECT = {'0002': 'items person-centered', '0046': 'person-centered composites', '0072': 'parents rate their child'}

def ranges(feat, rows, items):
    """Item -> (lo, hi) from the number of answer categories and the values seen; items with values outside are dropped."""
    out = {}
    for c in items:
        k = feat.get(c, {}).get('answer_categories', '')
        if not str(k).isdigit(): continue
        k = int(k); vs = [v for v in (num(r[c]) for r in rows) if v is not None]
        if not vs or k < 2: continue
        lo, hi = (0, 100) if k >= 100 else ((1, k) if min(vs) >= 1 else (0, k - 1))
        if min(vs) >= lo and max(vs) <= hi: out[c] = (lo, hi)
    return out

def behaviors(sid, r):
    """(behavior, value, unit, source, window, extra) rows for the studies whose behavior items are converted."""
    out, g = [], lambda c: num(r.get(c))
    if sid == '0001' and g('procrastinated') is not None:
        out.append(('procrastination.rating', g('procrastinated'), 'rating 1-5 (1 not at all .. 5 extremely)', 'self', 'since the last prompt', {'range': [1, 5]}))
    if sid == '0033' and g('procrastination') is not None:
        out.append(('procrastination.rating', g('procrastination'), 'rating 0-100', 'self', 'since the last prompt', {'range': [0, 100]}))
    if sid == '0060':
        if g('procrastinating') is not None: out.append(('procrastination.occurred', g('procrastinating'), 'occurred (0/1)', 'self', 'the last hours (hour block)', {}))
        if g('studying') is not None: out.append(('study.studied_self', g('studying'), 'occurred (0/1)', 'self', 'the last hours (hour block)', {}))
    if sid == '0062':
        if g('studied') in (1, 2):
            x = {'supposed_to_study_but_did_not': True} if g('supposed_to_study') == 2 else ({'supposed_to_study_but_did_not': False} if g('supposed_to_study') == 1 else {})
            out.append(('study.studied_self', 1.0 if g('studied') == 1 else 0.0, 'studied (0/1)', 'self', 'since the last prompt', x))
        band = {1: 0.25, 2: 0.75, 3: 1.5, 4: 2.5, 5: 3.5}.get(g('time_spent_studying'))
        if band is not None: out.append(('study.time', band, 'hours (midpoint of the answer band; 5 = more than 3 h)', 'self', 'since the last prompt', {'band': int(g('time_spent_studying'))}))
        if g('hours_studying') is not None:
            out.append(('study.time', g('hours_studying') + (g('minutes_studying') or 0) / 60, 'hours', 'self', 'day', {'daily_diary': True}))
    if sid == '0072' and g('school_work_hours') is not None:
        out.append(('study.child_schoolwork_hours', g('school_work_hours') + (g('school_work_minutes') or 0) / 60, 'hours', 'parent report', 'day', {}))
    if sid == '0035' and g('drink_number') is not None:
        out.append(('alcohol.drinks', g('drink_number'), 'drinks', 'self', 'since the last prompt', {}))
    if sid == '0037' and g('cigs') is not None:
        out.append(('smoking.cigarettes', g('cigs'), 'cigarettes', 'self', 'since the last prompt', {}))
    if sid == '0026':
        for c, b, w in (('all_smartphone_pre', 'digital.phone_minutes', '60 min before the prompt'), ('all_smartphone_post', 'digital.phone_minutes', '60 min after the prompt'),
                        ('social_media_pre', 'digital.social_media_minutes', '60 min before the prompt'), ('social_media_post', 'digital.social_media_minutes', '60 min after the prompt')):
            if g(c) is not None: out.append((b, round(g(c), 3), 'minutes', 'sensor', w, {}))
    if sid == '0051':
        for c, b in (('phone_use', 'digital.phone_minutes'), ('social_media_use', 'digital.social_media_minutes')):
            if g(c) is not None: out.append((b, round(g(c) / 60, 3), 'minutes', 'sensor', '30 min before the prompt was opened', {}))
    if sid == '0075' and val(r.get('played24hr')) in ('Yes', 'No'):
        out.append(('gaming.played_24h', 1.0 if r['played24hr'] == 'Yes' else 0.0, 'played (0/1)', 'self', 'last 24 hours', {}))
    return out

def build(raw):
    D = {x['dataset_id']: x for x in json.load(open(os.path.join(raw, 'datasets.json')))['datasets']}
    REC = json.load(open(os.path.join(raw, 'records.json')))
    rows, studies, licenses, people = [], {}, {}, 0
    for f in sorted(os.listdir(raw)):
        if not f.endswith('_ts.tsv'): continue
        sid = f[:4]; m = D[sid]; feat = {x['name']: x for x in m['features']}
        data = list(csv.DictReader(open(os.path.join(raw, f), newline='', encoding='utf-8'), delimiter='\t'))
        cols = list(data[0].keys())
        idc = 'id' if 'id' in cols else cols[0]
        passive = {c for c in cols if feat.get(c, {}).get('assessment_type') == 'Passive'}
        timecols = {c for c in cols if feat.get(c, {}).get('variable_type') in ('PosixCt', 'Date', 'time')}
        items = [c for c in cols if c not in passive and c not in timecols and not NOT_ITEM.match(c)]
        generic = lambda r: any(val(r[c]) is not None for c in items)
        answered = ANSWERED.get(sid, generic)
        # affect items: the metadata's construct says positive or negative affect (not both), not reverse-worded
        aff = {}
        if sid not in SKIP_AFFECT:
            for c in items:
                con = feat.get(c, {}).get('construct', '').lower(); p, n = 'positive affect' in con, 'negative affect' in con
                if p != n and not REVERSED.search(c): aff[c] = 'positive_affect' if p else 'negative_affect'
            rg = ranges(feat, data, aff); aff = {c: k for c, k in aff.items() if c in rg}
        # per row: person, day index, time of day, issue time
        recs = []
        for i, r in enumerate(data):
            u = r[idc]; d = num(r.get('day')); iss = when(r.get(ISSUED.get(sid, ''))) if sid in ISSUED else None
            tod = None
            if sid == '0060' and val(r.get('date')): iss = when(f"{r['date']} {int(num(r['hour']) or 0):02d}:{int(num(r['minute']) or 0):02d}:00")
            if sid in ('0049', '0050') and num(r.get('ema_time')) is not None: tod = num(r['ema_time']) / 24
            if sid == '0055' and hms(r.get('time')) is not None: tod = hms(r['time']) / 24
            if sid == '0053' and num(r.get('counter')) is not None: d = (num(r['counter']) - 1) // 6; tod = (num(r['hour']) or 0) / 24
            if sid == '0054' and num(r.get('discrete_time')) is not None: d = (num(r['discrete_time']) - 1) // 7
            if sid == '0010' and d is not None and r.get('study_period') == '1': d += 10   # second measurement period; the gap between periods is not in the file
            if iss is not None and tod is None and ISSUED.get(sid) not in ('date',) and not (sid in ('0004', '0005', '0017', '0039', '0040', '0071')):
                tod = (iss.hour * 3600 + iss.minute * 60 + iss.second) / 86400
            recs.append([u, d, iss, tod, r, i])
        first_day, first_date = {}, {}
        for u, d, iss, tod, r, i in recs:
            if d is not None: first_day[u] = min(first_day.get(u, d), d)
            if iss is not None: first_date[u] = min(first_date.get(u, iss.date()), iss.date())
        per_day_n = int(m['n_beeps_per_day']) if str(m['n_beeps_per_day']).isdigit() else None
        stat = collections.Counter(); asked = collections.Counter(); days_seen = collections.defaultdict(set); seen_order = collections.Counter()
        daily = collections.defaultdict(lambda: collections.defaultdict(list))
        ans_flags = [answered(r) for _, _, _, _, r, _ in recs]
        unans = 1 - sum(ans_flags) / len(ans_flags)
        asks_known = sid not in ROWS_NOT_PROMPTS and ((m['implicit_missingness'] != 'yes' and unans >= 0.01) or unans >= 0.05)
        for (u, d, iss, tod, r, i), ok in zip(recs, ans_flags):
            unit = f'{sid}_{u}'
            if d is not None and u in first_day: day = int(d - first_day[u])
            elif iss is not None: day = (iss.date() - first_date[u]).days
            else: day = None
            t = round(day + (tod or 0), 4) if day is not None else None
            k = seen_order[u]; seen_order[u] += 1
            extra = {} if day is not None else {'day_inferred': k // per_day_n} if per_day_n else {}
            if ok or asks_known:
                lat = None
                if ok and sid in RESPONSE and iss is not None:
                    resp = when(r.get(RESPONSE[sid][0]))
                    if resp is not None: lat = (resp - iss).total_seconds() / 3600
                elif ok and sid == '0019': lat = hms(r.get('session_instance_response_lapse'))
                elif ok and sid == '0053' and num(r.get('response_lag')) is not None: lat = num(r['response_lag']) / 60
                if lat is not None and lat < 0: lat = None; stat['negative latency'] += 1
                value = None
                if ok and aff:
                    acc = collections.defaultdict(list)
                    for c, con in aff.items():
                        v = num(r[c])
                        if v is not None: lo, hi = rg[c]; acc[con].append((v - lo) / (hi - lo))
                    value = {SHORT[con]: round(sum(v) / len(v), 3) for con, v in acc.items()} or None
                    if value and day is not None:
                        for con, v in value.items(): daily[(unit, day // 7)][con].append(v)
                if day is not None: days_seen[u].add(day)
                opt = {**({'latency': round(lat, 3)} if lat is not None else {}), **({'value': value} if value else {})}
                rows.append(ev(DS, DOMAIN, unit, t, k, 'report', asked_by='app', answered=bool(ok), **opt, within='prompt window', asked_index=asked[u],
                               exposure_day=len([x for x in days_seen[u] if x <= day]) - 1 if day is not None else None, **extra))
                asked[u] += 1; stat['answered' if ok else 'missed'] += 1
            if ok:
                for b, v, uom, src, win, x in behaviors(sid, r):
                    rows.append(ev(DS, DOMAIN, unit, t, k, 'behavior', behavior=b, value=v, unit_of_measure=uom, source=src, window=win, **x, **extra))
                    stat['behavior'] += 1
        for (unit, wk), cons in daily.items():
            for con, vs in cons.items():
                rows.append(ev(DS, DOMAIN, unit, wk * 7, 10 ** 5, 'measure', construct=LONG[con], instrument=f'openESM {sid} {LONG[con]} items, 0-1, week mean (items: META studies)',
                               value=round(sum(vs) / len(vs), 4), range=[0, 1], when='week', prompts=len(vs)))
                stat['measure'] += 1
        lic = (REC[sid].get('zenodo_license') or m['license'])
        licenses[sid] = lic; people += len({x[0] for x in recs})
        studies[sid] = {'author': m['first_author'], 'year': m['year'], 'license': lic, 'zenodo_record': REC[sid]['record'], 'paper': m.get('paper_doi'),
                        'people': len({x[0] for x in recs}), 'rows_in_file': len(data), 'asks_known': asks_known, 'unanswered_share_in_file': round(unans, 3),
                        'implicit_missingness': m['implicit_missingness'], 'beeps_per_day': m['n_beeps_per_day'], 'sampling': m['sampling_scheme'],
                        'latency': LATENCY_NOTE.get(sid), 'affect_items': aff, **{k: v for k, v in stat.items()}}
    META['licenses'] = licenses; META['studies'] = studies; META['people'] = people
    META['notes'] = (
        f'{len(studies)} of the 64 openESM studies (0074 Schmitz has no Zenodo record in the index, so it is not fetched). unit = "<study id>_<person id>"; '
        'the study id is the unit prefix (kept off the rows to stay under the size budget); per-study license, people, sampling scheme and what was converted are in META studies, the '
        'licenses in META licenses. Licenses mix CC-BY, CC0, MIT, GPL and non-commercial (CC BY-NC, BY-NC-SA), so redistribute is False; '
        'license = the Zenodo record\'s (the bundled metadata still says CC BY-NC for 0003, corrected to MIT in metadata 2.0.1). '
        'Reports: one per row of each study\'s ts file. answered = the study\'s own completion flag where it has one (0001 response time, 0008 '
        'finished, 0013 ended, 0024/0025 compliance, 0051 survey_taken, 0052 completion time, 0053 responded_fixed, 0059 miss_status 2, 0061 '
        'has_data, 0063 missing_beep, 0070 form not Missing), otherwise any questionnaire item has a value. asks_known (per study, in META): '
        'whether the file keeps missed prompts. Many studies (openESM implicit_missingness yes, or no unanswered rows at all) keep only answered '
        'prompts; for those only answered reports are written, so their report rate is not a compliance rate: filter by META studies[*].asks_known '
        'before computing compliance. Rows of 0004, 0005, 0017, 0040 are sensing/diary days, not prompts (asks_known False). '
        't = days since the person\'s first day in the study (from the day column, else the date of the issue time) + time of day of the issue '
        'time as recorded (mostly UTC "Z" stamps, so time of day can be off by the local offset); studies with neither day nor time (0011, 0026, '
        '0041, 0046) have t None (0010: the second study period is put at day 11+, its real gap is not in the file) and day_inferred = row order // beeps per day where the schedule is fixed. exposure_day = days with a report so '
        'far (pauses left out). latency (hours) = response - issue only where both are in the file (META studies[*].latency says which response '
        'time: answer, survey start or completion); elsewhere None. report value = {pa, na}: mean of the study\'s positive / negative affect items '
        '(openESM construct tags; reverse-worded items like "rarely_excited", items of 0002/0046 (person-centered) and 0072 (parents rating '
        'their child) left out), each item rescaled 0-1 by its answer range. measure rows: the same per person-week (t = week start, days 0-6, 7-13 ...; construct positive_affect / '
        'negative_affect, range 0-1; not PANAS, the items differ by study: listed in instrument). Behaviors converted (per answered prompt): '
        '0001 procrastinated (1-5) and 0033 procrastination (0-100) -> procrastination.rating; 0060 procrastinating / studying (0/1, last hours); '
        '0062 studied since the last prompt (0/1; supposed_to_study_but_did_not when the person had not studied and said they were supposed to: '
        'an intention-behavior gap item), time studied (answer band midpoint, hours) and the daily diary hours; 0072 a parent\'s report of the '
        'child\'s school-work hours (home schooling); 0035 drinks since the last prompt; 0037 cigarettes since the last prompt; 0026 phone and '
        'social media minutes in the hour before and after each prompt (logged); 0051 phone and social media minutes in the 30 min before the '
        'prompt (logged); 0075 played video games in the last 24 h (the gaming telemetry is not in the openESM file). 0040 (College Experience '
        'Study) in openESM holds EMA only, no phone sensing. Self-predictions (0035 drinks_today_estimate, 0037 cig_predict) and all other items '
        'are not converted. Experimental arms (0024/0025 sampling frequency and questionnaire length) are not converted.')
    return rows
