"""Welivita & Pu (COLING 2022): ~2,000 peer-support and therapist Q&A dialogues (Reddit, CounselChat) whose listener sentences were
coded with MITI-derived labels by trained counsellors recruited on UpWork, with judges resolving disagreements."""
import collections, csv, os, urllib.request
from schema import ev

DS, DOMAIN = 'mi_welivita', 'counselling'
URL = 'https://raw.githubusercontent.com/anuradha1992/Motivational-Interviewing-Dataset/main/MI%20Dataset.csv'
CROSSWALK = {'Closed Question': 'question', 'Open Question': 'question',
             'Simple Reflection': 'reflection', 'Complex Reflection': 'reflection',
             'Give Information': 'advice_or_information', 'Advise with Permission': 'advice_or_information',
             'Advise without Permission': 'advice_or_information', 'Direct': 'advice_or_information', 'Warn': 'advice_or_information',
             'Affirm': 'affirmation', 'Support': 'affirmation',
             'Emphasize Autonomy': 'other', 'Confront': 'other', 'Self-Disclose': 'other', 'Other': 'other'}

META = {'name': DS, 'title': 'MI dataset from peer support forums (Welivita & Pu 2022): listener sentences coded with MITI-based labels',
        'domain': DOMAIN, 'url': 'https://github.com/anuradha1992/Motivational-Interviewing-Dataset',
        'citation': 'Welivita A, Pu P. Curating a Large-Scale Motivational Interviewing Dataset Using Peer Support Forums. COLING 2022, 3315-3330.',
        'license': 'CC-BY-NC-SA-3.0', 'redistribute': False, 'access': 'open download (GitHub)', 'people': None,
        'design': 'observational corpus (online forum dialogues), sentence-level annotation',
        'has': {'intention': False, 'behavior': False, 'report': False, 'prompt': False, 'measure': False, 'turn': True},
        'cannot_code': [],
        'notes': ('2,000 dialogues: 1,000 from CounselChat (a client question and a licensed therapist\'s answer; the same source as the '
                  'counsel_chat dataset here, so the two overlap) and 1,000 from Reddit mental-health subreddits (peer listeners, 2-6 turns). '
                  'unit = dialogue; people unknown; t = None; seq = sentence index in the dialogue, turn = the dialogue turn the sentence belongs '
                  'to, forum = counsel_chat or reddit (with the subreddit). Listener (helper) turns are split into sentences, each coded with '
                  'one of 15 MITI-derived labels; seeker (client) turns are whole and uncoded. Coders: trained counsellors recruited on UpWork '
                  '(act_source experts), two per sentence (ann1, ann2 kept), disagreements sent to one judge and then a second; native = the '
                  'final agreed label. Fleiss kappa 0.34 after the first stage, 0.53 after the judges (paper). 450 sentences never reached '
                  'agreement: act None, native None. Crosswalk: open/closed question; simple/complex reflection; give information, advise '
                  'with/without permission, direct, warn -> advice_or_information; affirm, support -> affirmation; emphasize autonomy, '
                  'confront, self-disclose, other -> other. Peer listeners on Reddit are not trained helpers, so act shares differ by forum.')}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': CROSSWALK}

def fetch(raw):
    p = os.path.join(raw, 'mi_dataset.csv')
    if not os.path.exists(p): urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)

def build(raw):
    csv.field_size_limit(10 ** 9)
    with open(os.path.join(raw, 'mi_dataset.csv'), newline='', encoding='utf-8') as h: R = list(csv.DictReader(h))
    rows, seq = [], collections.Counter()
    for r in R:
        src, _, rest = r['dialog_id'].replace('\xa0', ' ').partition('|'); src, rest = src.strip(), rest.strip()
        num, _, sub = rest.partition(' - ')
        u = 'cc' + num.strip() if src == 'counsel_chat' else 'red' + num.strip() + '_' + sub.strip().lower()  # Reddit ids repeat across subreddits
        i = seq[u]; seq[u] += 1
        helper = r['author'] == 'listener'
        nat = r['final agreed label'] if helper and r['final agreed label'] not in ('-', 'N/A', '') else None
        act = CROSSWALK.get(nat) if nat else None
        rows.append(ev(DS, DOMAIN, u, None, i, 'turn', role='helper' if helper else 'client', act=act, act_source='experts' if act else None,
                       native=nat, text=r['text'], turn=int(r['turn']), forum='counsel_chat' if src == 'counsel_chat' else 'reddit',
                       subreddit=sub.strip() or None, ann1=r['ann1'] if helper else None, ann2=r['ann2'] if helper else None))
    return rows
