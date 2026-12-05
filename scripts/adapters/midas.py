"""MIDAS Spanish MI (Gunal et al., NAACL 2025): 74 Spanish counselling sessions from public videos, counsellor questions
and reflections marked as text spans by annotators."""
import json, os, urllib.request
from schema import ev

DS, DOMAIN = 'midas', 'counselling'
URL = 'https://raw.githubusercontent.com/MichiganNLP/MIDAS/main/Spanish_MI.json'
CROSSWALK = {'question': 'question', 'reflection': 'reflection', 'none': 'other'}

META = {'name': DS, 'title': 'MIDAS: Spanish motivational-interviewing sessions with question and reflection annotations',
        'domain': DOMAIN, 'url': 'https://github.com/MichiganNLP/MIDAS',
        'citation': ('Gunal A, Yi B, Piette J, Mihalcea R, Perez-Rosas V. Examining Spanish Counseling with MIDAS: a Motivational '
                     'Interviewing Dataset in Spanish. NAACL 2025 (arXiv:2502.08458).'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (GitHub)', 'people': None,
        'design': 'observational corpus (transcribed counselling videos), span-level annotation',
        'has': {'intention': False, 'behavior': False, 'report': False, 'prompt': False, 'measure': False, 'turn': True},
        'cannot_code': ['advice_or_information', 'affirmation'],
        'notes': ('74 sessions transcribed from Spanish-language educational counselling videos on YouTube (unit = video id; some videos are no '
                  'longer public). t = None; seq = turn_number. Only two MITI codes were annotated, as character spans inside a turn: question and '
                  'reflection ("expert annotations" per the paper; act_source experts). Turns are whole speaker turns, so a counsellor turn gets '
                  'act = the code covering most characters of its spans (native = the codes present joined with +, e.g. question+reflection '
                  'for 145 turns; spans kept in spans), and counsellor turns with no span get native none -> other. Because only Q and R were '
                  'coded, advice_or_information and affirmation cannot be coded: they sit in other. text = the English Google-Translate '
                  'translation shipped with the data (spans index the Spanish text_es, not the translation). 44 turns with speaker "unclear" '
                  'are left out; 2 patient turns with a question span keep act None (client).')}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': CROSSWALK}

def fetch(raw):
    p = os.path.join(raw, 'Spanish_MI.json')
    if not os.path.exists(p): urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)

def build(raw):
    rows = []
    for vid, turns in json.load(open(os.path.join(raw, 'Spanish_MI.json'), encoding='utf-8')).items():
        u = vid.replace('.html', '')
        for t in turns:
            if t['speaker'] not in ('counselor', 'patient'): continue
            helper = t['speaker'] == 'counselor'
            spans = [g for g in t['tag_positions'] if g['tag'] in ('question', 'reflection')]
            cover = {}
            for g in spans: cover[g['tag']] = cover.get(g['tag'], 0) + g['end_pos'] - g['start_pos']
            nat = '+'.join(sorted(cover)) or 'none'
            act = (CROSSWALK[max(cover, key=lambda k: (cover[k], k))] if cover else 'other') if helper else None
            rows.append(ev(DS, DOMAIN, u, None, t['turn_number'], 'turn', role='helper' if helper else 'client', act=act,
                           act_source='experts' if act else None, native=nat if helper else (nat if cover else None),
                           text=t['translated_turn'], text_es=t['turn'], spans=[[g['tag'], g['start_pos'], g['end_pos']] for g in spans] or None))
    return rows
