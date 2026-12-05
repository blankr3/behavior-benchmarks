"""HLQC: high- and low-quality motivational-interviewing counselling sessions (Perez-Rosas et al. 2019), as split into utterances
and partly hand-coded (MISC 2.5) in the AutoMISC repository (Ali et al. 2025)."""
import csv, os, urllib.request
from schema import ev

DS, DOMAIN = 'hlqc', 'counselling'
BASE = 'https://raw.githubusercontent.com/cimhasgithub/AutoMISC/main/data/'
FILES = {'HLQC_parsed.csv': 'parsed/HLQC_parsed.csv', 'HLQC_balanced_manual.csv': 'manual/HLQC_balanced_manual.csv'}
# MISC 2.5 tier-2 counsellor codes (t2_label_GT); client codes (N, C/S subtypes) get no shared act.
CROSSWALK = {'SR': 'reflection', 'CR': 'reflection', 'OQ': 'question', 'CQ': 'question',
             'GI': 'advice_or_information', 'ADP': 'advice_or_information', 'ADW': 'advice_or_information', 'DI': 'advice_or_information',
             'WA': 'advice_or_information', 'RCP': 'advice_or_information', 'RCW': 'advice_or_information',
             'AF': 'affirmation', 'SU': 'affirmation',
             'EC': 'other', 'CO': 'other', 'RF': 'other', 'FA': 'other', 'FI': 'other', 'ST': 'other'}

META = {'name': DS, 'title': 'HLQC: high- and low-quality MI counselling demonstrations, utterance-level, 10 sessions hand-coded (MISC 2.5)',
        'domain': DOMAIN, 'url': 'https://github.com/cimhasgithub/AutoMISC',
        'citation': ('Perez-Rosas V, Wu X, Resnicow K, Mihalcea R. What Makes a Good Counselor? Learning to Distinguish between High-quality and '
                     'Low-quality Counseling Conversations. ACL 2019. Utterance split and hand codes: Ali S et al., AutoMISC (github.com/cimhasgithub/AutoMISC), 2025.'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (GitHub)', 'people': None,
        'design': 'observational corpus (transcribed demonstration videos, labelled high or low quality)',
        'has': {'intention': False, 'behavior': False, 'report': False, 'prompt': False, 'measure': False, 'turn': True, 'outcome': True},
        'cannot_code': [],
        'notes': ('257 transcribed MI demonstration sessions from YouTube/Vimeo (154 high, 103 low quality; many are role-plays by actors or '
                  'trainees). unit = session (conv_id); people unknown; t = None, seq = utterance index in the session. Utterances come from '
                  'AutoMISC\'s HLQC_parsed.csv (volleys split into thought units by an LLM parser); volley = the message index. Acts exist only '
                  'for the 10 sessions AutoMISC hand-coded as ground truth (HLQC_balanced_manual.csv, ~1,040 counsellor utterances, joined on '
                  'session + utterance index; 1,923 of 1,925 texts match) -- act_source experts = the AutoMISC authors\' manual MISC 2.5 coding; '
                  'who coded and their training are not documented in the repo, so treat it as researcher coding. native = tier-2 code '
                  '(t2_label_GT), tier-1 in native_tier1. All other utterances have act None, as do 40 counsellor utterances that carry a client code (N, R+, ...) in the hand coding (speaker likely mis-attributed in the source). Crosswalk: SR/CR reflection; OQ/CQ question; '
                  'GI, advise with/without permission, direct, warn, raise concern advice_or_information; affirm, support affirmation; '
                  'emphasize control, confront, reframe, facilitate, filler, structure other. Outcome mi_quality_high = 1 for the high-quality '
                  'set (the label HLQC was built for), as in annomi. AnnoMI was built from similar public demonstration videos, so some sessions '
                  'may appear in both; do not treat the two as independent test sets.')}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': CROSSWALK}

def fetch(raw):
    for f, path in FILES.items():
        p = os.path.join(raw, f)
        if not os.path.exists(p): urllib.request.urlretrieve(BASE + path, p + '.part'); os.replace(p + '.part', p)

def read(raw, f):
    csv.field_size_limit(10 ** 9)
    with open(os.path.join(raw, f), newline='', encoding='utf-8-sig') as h: return list(csv.DictReader(h))

def build(raw):
    gold = {(m['conv_id'], m['conv_utt_idx']): m for m in read(raw, 'HLQC_balanced_manual.csv')}
    rows, convs = [], {}
    for r in read(raw, 'HLQC_parsed.csv'):
        c, i = r['conv_id'], int(r['conv_utt_idx']); convs[c] = 1 if c.startswith('high') else 0
        helper = r['speaker'] == 'counsellor'; g = gold.get((c, r['conv_utt_idx']))
        g = g if g and g['utt_text'] == r['utt_text'] else None
        nat = g['t2_label_GT'] if g else None
        act = CROSSWALK.get(nat) if helper and nat else None
        rows.append(ev(DS, DOMAIN, c, None, i, 'turn', role='helper' if helper else 'client', act=act, act_source='experts' if act else None,
                       native=nat, native_tier1=g['t1_label_GT'] if g else None, text=r['utt_text'], volley=int(r['conv_vol_idx'])))
    for c, v in convs.items(): rows.append(ev(DS, DOMAIN, c, None, 10 ** 6, 'outcome', name='mi_quality_high', value=v))
    return rows
