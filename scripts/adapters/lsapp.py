"""LSApp (Aliannejadi et al. 2021): sequential app-usage log of 292 Android users (uSearch study, 2018)."""
import collections, csv, io, os, tarfile, urllib.request
from datetime import date, datetime
from schema import ev

DS, DOMAIN = 'lsapp', 'digital media use'
URL = 'https://raw.githubusercontent.com/aliannejadi/LSApp/main/lsapp.tsv.gz'
CAP = 3 * 3600  # a gap between two events of one session counts at most 3 hours

# All 87 apps in the file, hand-coded (Google Play category, coarsened).
CATEGORY = {
    'social': ['Facebook', 'Instagram', 'Twitter', 'Reddit', 'Snapchat', 'Pinterest', 'Quora', 'Flickr', 'Badoo', 'Faceu', 'Flipboard Briefing'],
    'messaging': ['Facebook Messenger', 'Messenger Lite', 'Messages', 'Messaging', 'Verizon Messages', 'WhatsApp Messenger', 'Telegram',
                  'Telegram X', 'WeChat', 'Hangouts', 'Kik', 'Discord', 'imo', 'Text One', 'TextNow'],
    'calls_contacts': ['Phone', 'Contacts', 'Android In Call UI'],
    'email': ['Gmail', 'Samsung Email', 'Yahoo Mail', 'Microsoft Outlook', 'AOL'],
    'browser_search': ['Google Chrome', 'Google', 'Samsung Internet Browser', 'Brave Browser', 'Microsoft Bing Search'],
    'video_music': ['YouTube', 'Netflix', 'Hulu', 'Movie Play Box', 'Spotify Music', 'Pandora Music', 'Google Play Music', 'Podcast Addict', 'EntertaiNow'],
    'games': ['Minesweeper Classic (Mines)', 'Army Men Strike', 'Baseball Boy!', 'Words With Friends 2'],
    'rewards_surveys': ['Swagbucks', 'Swagbucks Watch (TV)', 'Slidejoy', 'Lucktastic', 'Ibotta', 'Receipt Hog', 'Reward Stash', 'SurveyCow',
                        'MUIQ Survey App', 'The PCH App', 'S’more'],
    'shopping_finance': ['Amazon Shopping', 'eBay', 'Walmart', 'OfferUp', 'PayPal Mobile Cash', 'Robinhood', 'Samsung Pay'],
    'tools': ['Settings', 'Google Play Store', 'Calculator', 'Calendar', 'Clock', 'Camera', 'Clean Master', 'MAX Cleaner', 'Google Drive',
              'Google Photos', 'Samsung Gallery', 'Samsung Notes', 'Maps', 'MetroZone', 'DigiHUD Pro Speedometer', 'Pixlr', 'Calorie Counter']}
CAT = {a: c for c, apps in CATEGORY.items() for a in apps}

META = {'name': DS, 'title': 'LSApp: Large dataset of Sequential mobile App usage', 'domain': DOMAIN,
        'url': 'https://github.com/aliannejadi/LSApp',
        'citation': ('Aliannejadi M, Zamani H, Crestani F, Croft WB. Context-Aware Target Apps Selection and Recommendation for Enhancing '
                     'Personal Mobile Assistants. ACM Transactions on Information Systems 39(3), 29 (2021).'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (GitHub)', 'people': 292,
        'design': 'observational (Android app-usage log during a mobile-search diary study)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': False, 'turn': False},
        'notes': ('292 Android users recruited online (2018) ran the uSearch app (a search diary) for at least 24 hours, mean ~15 days; '
                  'their app usage was logged for 87 apps only (the dataset is restricted to these apps, so totals are a lower bound on '
                  'phone use). unit = user_id; t = calendar-day index since the user\'s first logged day; one row pair per user per active '
                  'calendar day (timestamps as logged, presumably phone-local; days with no rows are either no use or the app not '
                  'running, which the log cannot tell apart). digital.app_sessions = phone-use sessions started that day (the dataset\'s '
                  'session_id; README: 76,247 sessions, mean 5:26 min); field app_launches = foreground switches to a different app '
                  '(raw Opened events are not launches: an app logs Opened/Closed pairs every few seconds while in use). '
                  'digital.app_minutes = minutes of phone-use sessions started that day (first to last logged event of each session; '
                  'mean 5.3 min per session, the README says 5:26), split in by_category by the app last Opened in the session at each moment; by_category = minutes per hand-coded category (social, messaging, '
                  'calls_contacts, email, browser_search, video_music, games, rewards_surveys, shopping_finance, tools; the coding '
                  'of all 87 apps is in the adapter), launches_by_category likewise on the sessions row. Sessions and their '
                  'minutes are credited to the day the session starts; a gap inside a session counts at most 3 h. Session spans '
                  'leave out time in an app before its first logged event and after its last one, so minutes are a lower bound. No license is stated in the repository.')}
TAXONOMY = {'behaviors': {'digital.app_sessions': 'phone-use sessions started in the day (from unlock/first app to idle, app-usage log)',
                          'digital.app_minutes': 'minutes of phone use (app-usage sessions) in the day (app-usage log)'},
            'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    p = os.path.join(raw, 'lsapp.tsv.gz')
    if not os.path.exists(p):
        urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)

def build(raw):
    t = tarfile.open(os.path.join(raw, 'lsapp.tsv.gz'))   # a gzipped tar holding lsapp.tsv
    r = csv.reader(io.TextIOWrapper(t.extractfile('lsapp.tsv'), encoding='utf-8', newline=''), delimiter='\t'); next(r)
    ev_by_user = collections.defaultdict(list)
    for i, (u, s, ts, app, kind) in enumerate(r):
        ev_by_user[u].append((datetime.strptime(ts, '%Y-%m-%d %H:%M:%S'), i, s, app, kind))
    rows = []
    for u, E in ev_by_user.items():
        E.sort()
        first = E[0][0].date(); seen = set()
        day = collections.defaultdict(lambda: {'sessions': 0, 'launches': collections.Counter(), 'min': collections.Counter()})
        prev, last, start = {}, {}, {}   # per session: foreground app, last event time, day it started
        for ts, _, s, app, kind in E:
            if s not in seen:
                seen.add(s); start[s] = (ts.date() - first).days; day[start[s]]['sessions'] += 1   # a session counts on the day it starts
            D = day[start[s]]
            if s in last:   # the time since the session's previous event belongs to the app then in the foreground
                D['min'][CAT.get(prev.get(s, app), 'other')] += min((ts - last[s]).total_seconds(), CAP)
            last[s] = ts
            if kind == 'Opened':
                if prev.get(s) != app: D['launches'][CAT.get(app, 'other')] += 1
                prev[s] = app
        for d, D in sorted(day.items()):
            x = dict(source='log', window='day', date=date.fromordinal(first.toordinal() + d).isoformat())
            rows.append(ev(DS, DOMAIN, u, d, 0, 'behavior', behavior='digital.app_sessions', value=D['sessions'],
                           unit_of_measure='sessions', app_launches=sum(D['launches'].values()),
                           launches_by_category=dict(D['launches'].most_common()), **x))
            rows.append(ev(DS, DOMAIN, u, d, 1, 'behavior', behavior='digital.app_minutes', value=round(sum(D['min'].values()) / 60, 2),
                           unit_of_measure='minutes', by_category={k: round(v / 60, 2) for k, v in D['min'].most_common()}, **x))
    return rows
