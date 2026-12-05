"""CounselChat (Bertagnolli 2020): questions people posted on counselchat.com and the answers licensed therapists wrote,
with each answer's upvotes and views (scraped April 2022)."""
import csv, os, urllib.request
from schema import ev

DS, DOMAIN = 'counsel_chat', 'counselling'
URL = 'https://huggingface.co/datasets/nbertagnolli/counsel-chat/resolve/main/20220401_counsel_chat.csv'

META = {'name': DS, 'title': 'CounselChat: therapist answers to posted questions, with upvotes',
        'domain': DOMAIN, 'url': 'https://huggingface.co/datasets/nbertagnolli/counsel-chat',
        'citation': ('Bertagnolli N. Counsel Chat: Bootstrapping High-Quality Therapy Data. Towards Data Science (2020); '
                     'github.com/nbertagnolli/counsel-chat.'),
        'license': 'MIT (scraper\'s; text owned by site users)', 'redistribute': False, 'access': 'open download (Hugging Face, no login)', 'people': None,
        'design': 'observational corpus (scraped Q&A forum)',
        'has': {'intention': False, 'behavior': False, 'report': False, 'prompt': False, 'measure': False, 'turn': True, 'outcome': True},
        'cannot_code': ['question', 'reflection', 'advice_or_information', 'affirmation', 'other'],
        'notes': ('2,775 answers to 940 questions by 437 therapists (scrape of counselchat.com dated 2022-04-01). unit = question (so every '
                  'answer to one question lands in the same split); t = None. seq 0 = the client turn (question title + text); seq 1..k = '
                  'each therapist answer as a helper turn, in file order, with topic, therapist (profile URL slug), upvotes and views on the '
                  'row. No act labels: act, act_source and native are None (the scheme codes nothing; mi_welivita has MITI labels for '
                  'sentences of 1,000 of these answers, matchable by text). Outcome rows: name upvotes, value = upvotes of answer seq (answer), '
                  'with views; most answers have 0 upvotes (1,939 of 2,775) and views accumulate with age, so upvotes are a weak, '
                  'exposure-dependent quality signal. The MIT license is the scraper\'s; the text was written by counselchat.com users and '
                  'therapists, so redistribute is False here: the build fetches it.')}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    p = os.path.join(raw, 'counsel_chat.csv')
    if not os.path.exists(p): urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)

def n(x):
    try: return int(float(x))
    except (TypeError, ValueError): return None

def build(raw):
    csv.field_size_limit(10 ** 9)
    with open(os.path.join(raw, 'counsel_chat.csv'), newline='', encoding='utf-8') as h: R = list(csv.DictReader(h))
    rows, k = [], {}
    for r in R:
        q = r['questionID']
        if q not in k:
            k[q] = 0
            text = (r['questionTitle'] or '').strip() + ('\n' + r['questionText'].strip() if r['questionText'] else '')
            rows.append(ev(DS, DOMAIN, q, None, 0, 'turn', role='client', act=None, act_source=None, native=None, text=text, topic=r['topic']))
        k[q] += 1; i = k[q]
        slug = (r['therapistURL'] or '').rstrip('/').rsplit('/', 1)[-1] or None
        rows.append(ev(DS, DOMAIN, q, None, i, 'turn', role='helper', act=None, act_source=None, native=None, text=r['answerText'],
                       topic=r['topic'], therapist=slug, upvotes=n(r['upvotes']), views=n(r['views'])))
        rows.append(ev(DS, DOMAIN, q, None, i, 'outcome', name='upvotes', value=n(r['upvotes']), answer=i, views=n(r['views'])))
    return rows
