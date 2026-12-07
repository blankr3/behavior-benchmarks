"""ESConv (Liu et al. 2021): 1,300 crowd-sourced emotional-support conversations with helper strategy labels and pre/post distress ratings."""
import json, os, urllib.request
from schema import ev

DS, DOMAIN = 'esconv', 'emotional support'
BASE = 'https://raw.githubusercontent.com/thu-coai/Emotional-Support-Conversation/main'
FILES = ('ESConv.json', 'strategy.json', 'LICENSE')
CW = {
    'Question': 'question', 'Restatement or Paraphrasing': 'reflection', 'Reflection of feelings': 'reflection',
    'Providing Suggestions': 'advice_or_information', 'Information': 'advice_or_information',
    'Affirmation and Reassurance': 'affirmation', 'Self-disclosure': 'other', 'Others': 'other',
}

META = {
    'name': DS, 'title': 'ESConv: emotional-support chats with strategies', 'domain': DOMAIN,
    'url': 'https://github.com/thu-coai/Emotional-Support-Conversation',
    'citation': ('Liu S, Zheng C, Demasi O, Sabour S, Li Y, Yu Z, Jiang Y, Huang M. '
                 'Towards emotional support dialog systems. ACL 2021.'),
    'license': 'CC-BY-NC-4.0', 'redistribute': False, 'access': 'open download', 'people': 1300,
    'design': 'observational corpus (crowd workers as helper and seeker; the helper marks each turn\'s strategy)',
    'has': {'intention': False, 'behavior': False, 'report': False, 'prompt': False, 'measure': True, 'turn': True},
    'notes': ('Strategy labels are the helper\'s own. Distress is rated by the seeker before and right after the chat. '
              'Observational: helpers choose strategies in response to the seeker.'),
}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': CW}


def fetch(raw):
    for f in FILES:
        p = os.path.join(raw, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(f'{BASE}/{f}', p + '.part')
            os.replace(p + '.part', p)


def build(raw):
    with open(os.path.join(raw, 'ESConv.json')) as fh:
        data = json.load(fh)
    rows = []
    for c, x in enumerate(data):
        for i, u in enumerate(x['dialog']):
            role = 'helper' if u['speaker'] == 'supporter' else 'client'
            nat = u.get('annotation', {}).get('strategy') or None
            act = CW.get(nat) if role == 'helper' else None
            rows.append(ev(DS, DOMAIN, c, None, i, 'turn', role=role, act=act,
                           act_source='crowd' if act else None, native=nat, text=u['content'].strip(), coders=None))
        sv = x.get('survey_score', {}).get('seeker', {})
        n = lambda k: int(sv[k]) if str(sv.get(k, '')).isdigit() else None
        before, after = n('initial_emotion_intensity'), n('final_emotion_intensity')
        if before is not None and after is not None:
            rows.append(ev(DS, DOMAIN, c, None, 10 ** 6, 'measure', construct='distress',
                           instrument='seeker rating 1-5', value=after, before=before))
    return rows
