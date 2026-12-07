"""UIC health-coaching SMS (Gupta et al. 2020): 26 coach-patient SMS conversations over 8 weeks about weekly walking goals."""
import csv, glob, os, re, urllib.request, zipfile
from datetime import datetime
from schema import ev

DS, DOMAIN = 'uic', 'health coaching'
ZIP_URL = 'https://codeload.github.com/uic-nlp-lab/virtualcoachdata/zip/a054c1f01ac9bb6c466df0a32907fb0d9a5429a1'
CW = {
    'set_question': 'question', 'propositional_question': 'question', 'inform': 'advice_or_information',
    'directives': 'advice_or_information', 'feedback': 'affirmation', 'salutation': 'other',
    'thanking': 'other', 'answer': 'advice_or_information', 'commissives': 'other',
}

META = {
    'name': DS, 'title': 'UIC health-coaching SMS', 'domain': DOMAIN,
    'url': 'https://github.com/uic-nlp-lab/virtualcoachdata',
    'citation': ('Gupta I, Di Eugenio B, Ziebart B, Baiju A, Liu B, Gerber B, Sharp L, Nabulsi N, Smart M. '
                 'Human-human health coaching via text messages: corpus, annotation, and analysis. SIGDIAL 2020.'),
    'license': 'CC-BY-NC-4.0', 'redistribute': False, 'access': 'open download', 'people': 26,
    'design': 'observational corpus (a human coach and a patient text for 8 weeks about a weekly walking goal)',
    'has': {'intention': False, 'behavior': False, 'report': True, 'prompt': False, 'measure': False, 'turn': True},
    'cannot_code': ['reflection'],
    'notes': ('Helper acts are a model\'s labels, not hand-coded, and the scheme has no reflection label. '
              'A report row is a coach text; answered = the patient replied within 24 hours.'),
}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': CW}


def _parse_time(t):
    if not t:
        return None
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y/%m/%d %H:%M'):
        try:
            return datetime.strptime(t.strip(), fmt)
        except ValueError:
            pass
    return None


def fetch(raw):
    if glob.glob(os.path.join(raw, 'virtualcoachdata-*', 'raw_with_predicted_labels')):
        return
    zp = os.path.join(raw, 'uic.zip')
    urllib.request.urlretrieve(ZIP_URL, zp + '.part')
    os.replace(zp + '.part', zp)
    with zipfile.ZipFile(zp) as zf:
        zf.extractall(raw)
    os.remove(zp)


def build(raw):
    matches = glob.glob(os.path.join(raw, 'virtualcoachdata-*', 'raw_with_predicted_labels'))
    if not matches:
        raise FileNotFoundError(f'Missing unpacked virtualcoachdata-* in {raw}')
    base = matches[0]
    rows = []
    paths = sorted(glob.glob(os.path.join(base, 'patient*.csv')),
                   key=lambda p: int(re.findall(r'\d+', os.path.basename(p))[0]))
    for path in paths:
        pid = int(re.findall(r'\d+', os.path.basename(path))[0])
        with open(path, errors='replace', newline='') as fh:
            ts = list(csv.DictReader(fh))
        t0 = _parse_time(ts[0].get('time')) if ts else None
        for i, r in enumerate(ts):
            role = 'helper' if r['speaker'] == 'Coach' else 'client'
            when = _parse_time(r.get('time'))
            tt = round((when - t0).total_seconds() / 86400, 4) if when and t0 else None
            nat = r.get('act') or None
            act = CW.get(nat) if role == 'helper' else None
            rows.append(ev(DS, DOMAIN, pid, tt, i, 'turn', role=role, act=act,
                           act_source='model' if act else None, native=nat, text=r['utterance'], coders=None))
            if role == 'helper' and when:
                nx = ts[i + 1] if i + 1 < len(ts) else None
                nx_when = _parse_time(nx.get('time')) if nx is not None and nx['speaker'] != 'Coach' else None
                lat = (nx_when - when).total_seconds() / 3600 if nx_when else None
                rows.append(ev(DS, DOMAIN, pid, tt, i, 'report', asked_by='person',
                               answered=lat is not None and lat < 24,
                               latency=round(lat, 2) if lat is not None else None,
                               value=None, within='24 hours', asked_index=None))
    return rows
