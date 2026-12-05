"""PersuasionForGood (Wang et al. 2019): 1,017 online chats in which one crowd worker tried to persuade another to donate part of
their task pay to Save the Children; actual donations after the chat, and for 300 chats the intended donation stated in the
chat and sentence-level persuasion-strategy labels."""
import collections, csv, os, subprocess, urllib.request
from schema import ev

DS, DOMAIN = 'persuasion_for_good', 'charitable giving'
BASE = 'https://gitlab.com/ucdavisnlp/persuasionforgood/-/raw/master/data/'
FILES = {'full_dialog.csv': 'FullData/full_dialog.csv', 'full_info.csv': 'FullData/full_info.csv',
         '300_dialog.xlsx': 'AnnotatedData/300_dialog.xlsx', '300_info.xlsx': 'AnnotatedData/300_info.xlsx'}
META = {'name': DS, 'title': 'PersuasionForGood: persuasion dialogues with intended and actual charitable donations',
        'domain': DOMAIN, 'url': 'https://gitlab.com/ucdavisnlp/persuasionforgood',
        'citation': ('Wang X, Shi W, Kim R, Oh Y, Yang S, Zhang J, Yu Z. Persuasion for Good: Towards a Personalized Persuasive Dialogue '
                     'System for Social Good. ACL 2019. arXiv:1906.06725'),
        'license': 'Apache-2.0', 'redistribute': True, 'access': 'open download (GitLab)', 'people': 1285,
        'design': 'observational (crowdsourced persuasion chats; no randomized arm)',
        'has': {'intention': True, 'behavior': True, 'report': False, 'prompt': False, 'measure': True, 'turn': True},
        'notes': ('Amazon Mechanical Turk workers, 2018. unit = one conversation (1,017; workers appear in several: 1,285 people, '
                  'user ids on rows as person); each chat has a persuader (role helper) and a persuadee (role client), who could each '
                  'donate any part of their $2 task payment to Save the Children after the chat. No timestamps: t = 0 for every row, '
                  'turn order in seq (turn * 100, persuadee + 50, + sentence). Turns: in the 717 unannotated chats one row per '
                  'utterance (full_dialog); in the 300 annotated chats one row per sentence (300_dialog, the labeled unit). There, persuader sentences carry the expert label (er_label_1; native) crosswalked to the shared acts: '
                  'inquiries and donation asks -> question; credibility, logical and donation-information appeals and answers to '
                  'inquiries -> advice_or_information; praise-user, comment-partner -> affirmation; emotion-appeal, personal-story, '
                  'self-modeling, foot-in-the-door, greeting, thank, closing, off-task, acknowledgement, other -> other (the scheme has '
                  'no reflection code; acknowledgement is not a reflection). native_2 = second label. Persuadee sentences keep their '
                  'label in native with act None. Sentiment (neg/neu/pos) is on annotated rows. Unannotated chats have act None. '
                  'Intention: the donation amount the persuadee stated in the chat (B5, annotated by people, 300 chats; 217 persuadees '
                  'stated one), behavior giving.donation_usd, target = that amount, horizon deadline (due_t = 0: the donation right '
                  'after the chat), set_by self, strength None. Persuaders\' stated amounts (40) are intentions on giving.donation_usd_persuader. '
                  'Target 0 rows are kept (an intention not to give); derived enactment uses targets > 0 only. link is not set: one '
                  'behavior per person per chat, and a link would make enactment ignore the amount. Behavior: actual donation (B6, '
                  'dollars, from the payment) for both roles, all 1,017 chats. Some amounts exceed the $2 payment (stated up to 10,000, '
                  'actual up to 700): kept as recorded, flag over_pay true. Measures: Big Five (1-5; emotional_stability = 6 - '
                  'neuroticism) for both people, on rows with role and person; the other trait scales (moral foundations, Schwartz '
                  'values, decision style) and demographics are not converted.')}
TAXONOMY = {'behaviors': {'giving.donation_usd': 'money donated to a charity, US dollars (persuadee in a persuasion chat)',
                          'giving.donation_usd_persuader': 'money the persuader in a persuasion chat donated, US dollars'},
            'constructs': {},
            'crosswalk': {'credibility-appeal': 'advice_or_information', 'donation-information': 'advice_or_information',
                          'logical-appeal': 'advice_or_information', 'positive-to-inquiry': 'advice_or_information',
                          'neutral-to-inquiry': 'advice_or_information', 'negative-to-inquiry': 'advice_or_information',
                          'proposition-of-donation': 'question', 'task-related-inquiry': 'question', 'source-related-inquiry': 'question',
                          'personal-related-inquiry': 'question', 'ask-donation-amount': 'question', 'ask-donate-more': 'question',
                          'ask-not-donate-reason': 'question', 'praise-user': 'affirmation', 'comment-partner': 'affirmation',
                          'emotion-appeal': 'other', 'personal-story': 'other', 'self-modeling': 'other', 'foot-in-the-door': 'other',
                          'greeting': 'other', 'thank': 'other', 'closing': 'other', 'off-task': 'other', 'acknowledgement': 'other',
                          'confirm-donation': 'other', 'you-are-welcome': 'other', 'other': 'other'}}
CONVERT = 'import sys, pandas as pd; pd.read_excel(sys.argv[1]).to_csv(sys.argv[2], index=False)'

def fetch(raw):
    for out, src in FILES.items():
        p = os.path.join(raw, out)
        if not os.path.exists(p):
            req = urllib.request.Request(BASE + src, headers={'User-Agent': 'behavior-benchmarks'})
            with urllib.request.urlopen(req) as r, open(p + '.part', 'wb') as o: o.write(r.read())
            os.replace(p + '.part', p)
        if out.endswith('.xlsx') and not os.path.exists(p[:-5] + '.csv'):
            here = os.path.dirname(os.path.abspath(__file__))
            subprocess.run(['uv', 'run', '-q', '--with', 'pandas', '--with', 'openpyxl', 'python', '-I', '-c', CONVERT, p, p[:-5] + '.csv.part'], check=True, cwd=here)
            os.replace(p[:-5] + '.csv.part', p[:-5] + '.csv')

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def read(raw, f): return list(csv.DictReader(open(os.path.join(raw, f), newline='', encoding='utf-8')))

def build(raw):
    cw = TAXONOMY['crosswalk']
    info = read(raw, 'full_info.csv'); dialog = read(raw, 'full_dialog.csv')
    ann = collections.defaultdict(list)
    for r in read(raw, '300_dialog.csv'): ann[(r['B2'], str(int(float(r['B4']))), int(float(r['Turn'])))].append(r)
    stated = {(r['B2'], str(int(float(r['B4'])))): num(r['B5']) for r in read(raw, '300_info.csv')}
    annotated = {k[0] for k in ann}
    rows = []
    for r in dialog:  # unannotated chats: one row per utterance, as in full_dialog
        if r['B2'] in annotated: continue
        turn = int(r['Turn'])
        rows.append(ev(DS, DOMAIN, r['B2'], 0, turn * 100 + (0 if r['B4'] == '0' else 50), 'turn', role='helper' if r['B4'] == '0' else 'client', act=None,
                       act_source=None, native=None, text=r['Unit'], turn=turn, annotated=False))
    for (c, role, turn), units in ann.items():  # annotated chats: one row per sentence, with its label
        helper = role == '0'
        for i, a in enumerate(units):
            nat = (a.get('er_label_1') if helper else a.get('ee_label_1')) or None
            act = cw.get(nat) if helper and nat else None
            rows.append(ev(DS, DOMAIN, c, 0, turn * 100 + (0 if helper else 50) + i, 'turn', role='helper' if helper else 'client', act=act,
                           act_source='experts' if act else None, native=nat, text=a['Unit'], turn=turn, annotated=True,
                           native_2=(a.get('er_label_2') if helper else a.get('ee_label_2')) or None,
                           sentiment={k: num(a[k]) for k in ('neg', 'neu', 'pos')}))
    for p in info:
        c, role = p['B2'], p['B4']; helper = role == '0'
        beh = 'giving.donation_usd_persuader' if helper else 'giving.donation_usd'
        R = 'helper' if helper else 'client'
        s = stated.get((c, role))
        if s is not None:
            rows.append(ev(DS, DOMAIN, c, 0, 10 ** 5, 'intention', behavior=beh, target=s, unit_of_measure='USD', horizon='deadline', due_t=0, set_by='self',
                           cue=None, strength=None, role=R, person=p['B3'], over_pay=s > 2))
        d = num(p['B6'])
        if d is not None:
            rows.append(ev(DS, DOMAIN, c, 0, 10 ** 5 + 1, 'behavior', behavior=beh, value=d, unit_of_measure='USD', source='log', window='right after the chat',
                           role=R, person=p['B3'], over_pay=d > 2, turns=num(p['B7'])))
        for con, col, f in (('extraversion', 'extrovert.x', None), ('agreeableness', 'agreeable.x', None), ('conscientiousness', 'conscientious.x', None),
                            ('emotional_stability', 'neurotic.x', lambda v: 6 - v), ('openness', 'open.x', None)):
            v = num(p[col])
            if v is not None:
                rows.append(ev(DS, DOMAIN, c, 0, -1, 'measure', construct=con, instrument='Big Five Inventory (1-5)' + (', 6 - neuroticism' if f else ''),
                               value=round(f(v) if f else v, 3), range=[1, 5], role=R, person=p['B3']))
    return rows
