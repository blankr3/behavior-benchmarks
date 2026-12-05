"""MIBot v6.3A (Mahmood et al., ACL Findings 2025): 106 smokers each had one text conversation with a fully generative (GPT-4o)
motivational-interviewing chatbot; readiness rulers before, right after and a week later; quit attempts the week before and after."""
import csv, os, urllib.request
from schema import ev

DS, DOMAIN = 'mibot', 'smoking cessation'
BASE = 'https://raw.githubusercontent.com/cimhasgithub/MIBOT_ACL2025/main/'
FILES = ('conversations.csv', 'data.csv')
CROSSWALK = {'R': 'reflection', 'Q': 'question', 'MIIN': 'advice_or_information', 'MICO': 'other', 'Other': 'other'}

META = {'name': DS, 'title': 'MIBot: a fully generative motivational-interviewing chatbot for smokers (v6.3A), transcripts and readiness to quit',
        'domain': DOMAIN, 'url': 'https://github.com/cimhasgithub/MIBOT_ACL2025',
        'citation': ('Mahmood Z, Ali S, Zhu J, et al., Rose J. A Fully Generative Motivational Interviewing Counsellor Chatbot for Moving Smokers '
                     'Towards the Decision to Quit. Findings of ACL 2025, 25008-25043. doi:10.18653/v1/2025.findings-acl.1283'),
        'license': 'CC-BY-SA-4.0', 'redistribute': True, 'access': 'open download (GitHub)', 'people': 106,
        'design': 'single-arm pre/post study: one chatbot conversation, surveys before, right after and one week later',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': True, 'turn': True, 'outcome': True},
        'cannot_code': ['affirmation'],
        'notes': ('Prolific smokers (not necessarily wanting to quit). unit = participant (one conversation each). t = 0 is the conversation; turn '
                  'times are unknown, so every turn has t = 0 and seq = the utterance index in the conversation. Turns are utterances (the paper\'s '
                  'thought units), not whole messages; volley = the message they belong to. The helper is the bot, so helper text is LLM-written; '
                  'client text is real. Acts are AutoMISC labels (GPT-4o reading MISC 2.5 tiers; act_source model), native = R, Q, MICO, MIIN, '
                  'Other for the bot and C (change talk), S (sustain talk), N (neutral) for the client (client act None, native kept). '
                  'Crosswalk: MICO (MI-consistent: affirm, support, emphasize autonomy, seek collaboration, advise with permission) cannot be '
                  'split, so it maps to other, and affirmation cannot be coded; MIIN (mostly advice without permission, some direct/confront) '
                  'maps to advice_or_information; giving information sits inside Other, so advice_or_information here means advice without '
                  'permission only. Measures (0-10 readiness rulers): change_importance, self_efficacy (confidence to succeed at stopping), '
                  'readiness_to_change; rows at t = 0 (before; seq 0), t = 0 (right after; seq 10**6, before = pre) and t = 7 (week later, '
                  'before = pre). perceived_empathy = CARE sum (10 items, 1-5 each, 10-50) right after; nicotine_dependence = Heaviness of '
                  'Smoking Index (0-6) at intake, with cigarettes_per_day. Behavior smoking.quit_attempt: one row per person, t = 0, window '
                  '"week" = the week after the conversation (asked at day 7), value = number of quit attempts (24h+ not smoking), before = '
                  'the count for the week before the conversation; any_attempt / any_before = the yes/no answers. Outcomes liked_bot and '
                  'found_helpful were coded by the authors from the free-text feedback. Free-text feedback answers and per-person AutoMISC '
                  'summary counts are left out (the counts are recomputable from the turns).')}
TAXONOMY = {'behaviors': {'smoking.quit_attempt': 'quit attempts (consciously not smoking for 24 hours or more) in the window, self-report count'},
            'constructs': {'readiness_to_change': 'readiness ruler: how ready the person is to start changing now (0-10)',
                           'change_importance': 'importance ruler: how important the change is to the person now (0-10)',
                           'perceived_empathy': 'how empathic the person found the helper (CARE measure, 10 items, 10-50)',
                           'nicotine_dependence': 'Heaviness of Smoking Index (cigarettes per day + time to first cigarette, 0-6)'},
            'crosswalk': CROSSWALK}

def fetch(raw):
    for f in FILES:
        p = os.path.join(raw, f)
        if not os.path.exists(p): urllib.request.urlretrieve(BASE + f, p + '.part'); os.replace(p + '.part', p)

def read(raw, f):
    csv.field_size_limit(10 ** 9)
    with open(os.path.join(raw, f), newline='', encoding='utf-8') as h: return list(csv.DictReader(h))

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def build(raw):
    rows, seq = [], {}
    for r in read(raw, 'conversations.csv'):
        u = r['ParticipantID'][:16]; i = seq.get(u, 0); seq[u] = i + 1
        helper = r['Speaker'] == 'counsellor'; nat = r['AutoMISCLabel'] or None
        act = CROSSWALK.get(nat) if helper else None
        rows.append(ev(DS, DOMAIN, u, 0, i, 'turn', role='helper' if helper else 'client', act=act, act_source='model' if act else None,
                       native=nat, text=r['Utterance'], volley=int(r['Volley#'])))
    for d in read(raw, 'data.csv'):
        u = d['ParticipantID'][:16]
        rows.append(ev(DS, DOMAIN, u, 0, 0, 'measure', construct='nicotine_dependence', instrument='Heaviness of Smoking Index', value=num(d['HeavinessOfSmokingIndex']),
                       range=[0, 6], when='intake', cigarettes_per_day=num(d['DailyNum'])))
        for key, c in (('Importance', 'change_importance'), ('Confidence', 'self_efficacy'), ('Readiness', 'readiness_to_change')):
            ins = f'readiness ruler: {key.lower()} to stop smoking (0-10)'; pre = num(d['PreRuler' + key])
            rows.append(ev(DS, DOMAIN, u, 0, 0, 'measure', construct=c, instrument=ins, value=pre, range=[0, 10], when='before'))
            rows.append(ev(DS, DOMAIN, u, 0, 10 ** 6, 'measure', construct=c, instrument=ins, value=num(d['PostRuler' + key]), range=[0, 10], when='after', before=pre))
            rows.append(ev(DS, DOMAIN, u, 7, 0, 'measure', construct=c, instrument=ins, value=num(d['WeekLaterRuler' + key]), range=[0, 10], when='week later', before=pre))
        care = [num(d[f'CAREQ{k}']) for k in range(1, 11)]
        if all(v is not None for v in care):
            rows.append(ev(DS, DOMAIN, u, 0, 10 ** 6, 'measure', construct='perceived_empathy', instrument='CARE measure (sum of 10 items, 1-5)', value=sum(care),
                           range=[10, 50], when='after'))
        rows.append(ev(DS, DOMAIN, u, 0, 10 ** 6 + 1, 'behavior', behavior='smoking.quit_attempt', value=num(d['WeekLaterNumQuitAttempts']),
                       before=num(d['PreConvoNumQuitAttempts']), unit_of_measure='quit attempts', source='self', window='week',
                       any_attempt=d['WeekLaterQuitAttempt'] == 'True', any_before=d['PreConvoQuitAttempt'] == 'True'))
        for k, name in (('LikedBot', 'liked_bot'), ('FoundBotHelpful', 'found_helpful')):
            if d[k] in ('YES', 'NO'): rows.append(ev(DS, DOMAIN, u, None, 10 ** 6, 'outcome', name=name, value=1 if d[k] == 'YES' else 0))
    return rows
