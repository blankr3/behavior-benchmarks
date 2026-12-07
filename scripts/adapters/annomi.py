"""AnnoMI (Wu et al. 2022/2023): 133 expert-annotated motivational interviewing demonstration dialogues."""
import collections, csv, os, urllib.request
from schema import ev

DS, DOMAIN = 'annomi', 'counselling'
BASE = 'https://raw.githubusercontent.com/uccollab/AnnoMI/main'
FILES = ('README.md', 'AnnoMI-full.csv')
CW = {'question': 'question', 'reflection': 'reflection', 'therapist_input': 'advice_or_information', 'other': 'other'}

META = {
    'name': DS, 'title': 'AnnoMI: expert-coded motivational interviewing', 'domain': DOMAIN,
    'url': 'https://github.com/uccollab/AnnoMI',
    'citation': ('Wu Z, Balloccu S, Kumar V, Helaoui R, Reiter E, Reforgiato Recupero D, Riboni D. '
                 'Anno-MI: a dataset of expert-annotated counselling dialogues. ICASSP 2022; Future Internet 15:110 (2023).'),
    'license': 'public domain per the paper; no license file', 'redistribute': False, 'access': 'open download', 'people': 133,
    'design': 'observational corpus (staged demonstrations of high- and low-quality MI, transcribed from video)',
    'has': {'intention': False, 'behavior': False, 'report': False, 'prompt': False, 'measure': False, 'turn': True, 'outcome': True},
    'cannot_code': ['affirmation'],
    'notes': ('Demonstrations chosen to contrast good and poor practice, not real sessions. '
              'No affirmation code: affirmations sit in "other". Seven conversations were coded by 10 experts each.'),
}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': CW}


def fetch(raw):
    for f in FILES:
        p = os.path.join(raw, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(f'{BASE}/{f}', p + '.part')
            os.replace(p + '.part', p)


def build(raw):
    turns = {}
    with open(os.path.join(raw, 'AnnoMI-full.csv'), newline='') as fh:
        for r in csv.DictReader(fh):
            k = (int(r['transcript_id']), int(r['utterance_id']))
            t = turns.setdefault(k, {
                'conversation': k[0], 'turn': k[1],
                'speaker': 'helper' if r['interlocutor'] == 'therapist' else 'client',
                'text': r['utterance_text'], 'quality': r['mi_quality'], 'codes': {},
            })
            t['codes'][r['annotator_id']] = r['main_therapist_behaviour'] if r['interlocutor'] == 'therapist' else r['client_talk_type']

    by = collections.defaultdict(list)
    for k in sorted(turns):
        by[k[0]].append(turns[k])

    rows = []
    for c, ts in by.items():
        ts.sort(key=lambda t: t['turn'])
        for i, t in enumerate(ts):
            native = [v for v in t['codes'].values() if v]
            nat = collections.Counter(native).most_common(1)[0][0] if native else None
            act = CW.get(nat) if t['speaker'] == 'helper' else None
            rows.append(ev(DS, DOMAIN, c, None, i, 'turn', role=t['speaker'], act=act,
                           act_source='experts' if act else None, native=nat, text=t['text'], coders=len(t['codes'])))
        rows.append(ev(DS, DOMAIN, c, None, 10 ** 6, 'outcome', name='mi_quality_high', value=1 if ts[0]['quality'] == 'high' else 0))
    return rows
