"""CoVidAffect (Bailon, Perakakis et al. 2020): citizen-science mood monitoring in Spain after the COVID-19 outbreak. An app sent
notifications several times a day to rate valence and arousal; people could also rate on the web."""
import collections, csv, hashlib, json, os, urllib.request, zipfile
from datetime import datetime
from schema import ev

DS, DOMAIN = 'covidaffect', 'mental health'
REC = 'https://zenodo.org/api/records/4024141'
URL = 'https://zenodo.org/api/records/4024141/files/perakakis/CoVidAffect-date_11.10.2020.zip/content'
META = {'name': DS, 'title': 'CoVidAffect: app-prompted valence and arousal ratings in Spain after the COVID-19 outbreak (Mar-Jun 2020)',
        'domain': DOMAIN, 'url': 'https://doi.org/10.5281/zenodo.4024141',
        'citation': ('Bailon C, Goicoechea C, Baños O, Damas M, Pomares H, Correa A, Sanabria D, Perakakis P. CoVidAffect, real-time '
                     'monitoring of mood variations following the COVID-19 outbreak in Spain. Scientific Data 7, 365 (2020). Data: Zenodo '
                     'doi:10.5281/zenodo.4024141 (version date_11.10.2020).'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download (Zenodo)', 'people': 999,
        'design': 'observational citizen-science EMA (app notifications several times a day, plus self-initiated web ratings)',
        'has': {'intention': False, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': ('Adults in Spain who signed up at covidaffect.info, 28 Mar - 21 Jun 2020 (the release named 11.10.2020 holds data to '
                  '21 Jun, not 7 months). 999 participants, 17,452 ratings (15,887 from the app, 1,565 on the web). Each rating gives '
                  'measures mood (valence, -50..+50) and arousal (0-100); the slider start positions are on the row. App ratings answer a '
                  'notification: timestamp = when the notification was launched, answer_timestamp = when the rating was given, so '
                  'latency = the difference in hours (median 7 minutes; 1 negative value set to None). Unanswered notifications are '
                  'NOT in the file, so answer rates cannot be read directly. Report rows are therefore inferred: for app users, 5 asks '
                  'a day (the main notification hours were 10, 13, 16, 19, 22; a 7:00 one also appears) on every day from the person\'s '
                  'first to last app rating, answered for as many app ratings as were given that day (capped at 5: 631 of 15,887 app ratings fall beyond the cap and keep only their measure rows); answered asks carry '
                  'the observed latency. People who stopped answering are indistinguishable from people who uninstalled the app. Web '
                  'ratings are self-initiated: measures only. t = days since midnight of the person\'s first rating day, Spanish local '
                  'clock. Context questionnaire (context.csv, 395 answers from 99 people, occasional): physical exercise hours band '
                  '(0-2, 2-4, 4-6, 6-8, 8+ hours, period not stated; the participants file says before the crisis) -> behavior '
                  'physical_activity.exercise_hours_self at the band midpoint (8+ -> 9) with the band in native; perceived health (1-5) -> '
                  'measure perceived_health; sleep and social contact compared with before, work change: not converted. Baseline (from '
                  'participants.csv, on the first measure row): sex, age, pre-crisis valence, household size, income band. Postcodes are '
                  'left out. Sanity: inferred app answer rate 56.5% (no published compliance figure to compare).')}
TAXONOMY = {'behaviors': {'physical_activity.exercise_hours_self': 'hours of physical exercise, self-reported (band midpoint; period as the instrument says)'},
            'constructs': {'arousal': 'momentary felt arousal / activation (calm to excited), EMA',
                           'perceived_health': 'self-rated general health'},
            'crosswalk': {}}

def fetch(raw):
    z = os.path.join(raw, 'CoVidAffect-date_11.10.2020.zip')
    if not os.path.exists(z):
        meta = json.load(urllib.request.urlopen(urllib.request.Request(REC, headers={'User-Agent': 'behavior-benchmarks'})))
        want = meta['files'][0]['checksum']
        with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks'})) as r, open(z + '.part', 'wb') as o:
            o.write(r.read())
        if want.startswith('md5:') and hashlib.md5(open(z + '.part', 'rb').read()).hexdigest() != want[4:]: raise SystemExit(f'{DS}: checksum differs')
        os.replace(z + '.part', z)

def num(s):
    try:
        v = float(s); return None if v != v else v
    except (TypeError, ValueError): return None

def local(s):
    return datetime.fromisoformat(s).replace(tzinfo=None) if s else None   # the stamps carry Spain's own offset

def build(raw):
    with zipfile.ZipFile(os.path.join(raw, 'CoVidAffect-date_11.10.2020.zip')) as z:
        get = lambda n: list(csv.DictReader(z.read(next(x for x in z.namelist() if x.endswith('datasets/' + n))).decode('utf-8').splitlines(), delimiter=';'))
        mood, ctx, ppl = get('mood.csv'), get('context.csv'), get('participants.csv')
    who = {p['id']: p for p in ppl}
    by = collections.defaultdict(list)
    for r in mood: by[r['participant']].append(r)
    cby = collections.defaultdict(list)
    for r in ctx: cby[r['participant']].append(r)
    rows = []
    for u in sorted(by, key=int):
        xs = sorted(by[u], key=lambda r: r['answer_timestamp'] or r['timestamp'])
        t0 = local(xs[0]['answer_timestamp'] or xs[0]['timestamp']).replace(hour=0, minute=0, second=0)
        for c in cby.get(u, []):
            d = datetime.strptime(c['date'], '%Y/%m/%d'); t0 = min(t0, d)
        day = lambda dt: (dt - t0).total_seconds() / 86400
        app = collections.defaultdict(list)
        p = who.get(u, {})
        base = {'sex': p.get('sex'), 'age': num(p.get('age')), 'valence_before_crisis': num(p.get('valence')), 'household': p.get('family_members'),
                'income': p.get('income')} if p else {}
        for i, r in enumerate(xs):
            sent, ans = local(r['timestamp']), local(r['answer_timestamp'])
            t = round(day(ans or sent), 4); kind = r['input_method']
            extra = base if i == 0 else {}
            v = num(r['valence'])
            if v is not None:
                rows.append(ev(DS, DOMAIN, u, t, i, 'measure', construct='mood', instrument=f'valence slider -50..+50 ({kind})', value=v, range=[-50, 50],
                               slider_start=num(r['valence_scale_ini']), input=kind, **extra))
            a = num(r['arousal'])
            if a is not None:
                rows.append(ev(DS, DOMAIN, u, t, i, 'measure', construct='arousal', instrument=f'arousal slider 0-100 ({kind})', value=a, range=[0, 100],
                               slider_start=num(r['arousal_scale_ini']), input=kind))
            if kind == 'App' and sent:
                lat = (ans - sent).total_seconds() / 3600 if ans else None
                app[int(day(sent))].append(round(lat, 3) if lat is not None and lat >= 0 else None)
        if app:
            n = 0
            for d in range(min(app), max(app) + 1):
                got = app.get(d, [])
                for k, h in enumerate((10, 13, 16, 19, 22)):
                    rows.append(ev(DS, DOMAIN, u, d + h / 24, 100000 + 5 * d + k, 'report', asked_by='app', answered=k < len(got),
                                   latency=got[k] if k < len(got) else None, value=None, within='app notification (ask inferred: 5 a day)',
                                   asked_index=n, inferred=True)); n += 1
        for j, c in enumerate(sorted(cby.get(u, []), key=lambda c: c['date'])):
            t = day(datetime.strptime(c['date'], '%Y/%m/%d'))
            band = c['physical_activity']
            if band:
                lo, _, hi = band.partition('-'); mid = (float(lo) + float(hi)) / 2 if hi else 9.0
                rows.append(ev(DS, DOMAIN, u, t, 200000 + j, 'behavior', behavior='physical_activity.exercise_hours_self', value=mid, unit_of_measure='hours (band midpoint)',
                               source='self', window='context questionnaire (period not stated)', native=band))
            h = num(c['perceived_health'])
            if h is not None:
                rows.append(ev(DS, DOMAIN, u, t, 200000 + j, 'measure', construct='perceived_health', instrument='context questionnaire: perceived health, 1-5', value=h, range=[1, 5]))
    return rows
