"""EmoLife EMA (Cauzo, Constanty, Glaus, ..., Urben; Zenodo 10.5281/zenodo.17341614, CC-BY-4.0).
58 male adolescents tracked across 36 scheduled EMA prompts (4 prompts/day over 9 days, 2,088 scheduled slots;
both answered and unanswered prompts explicitly logged) measuring momentary self-control, anger rumination,
positive/negative affect, and situational/social context alongside baseline emotion-regulation & self-control traits.
"""
import os, urllib.request, zipfile, xml.etree.ElementTree as ET
from schema import ev

DS, DOMAIN = 'emolife_ema', 'emotion regulation'
URL = 'https://zenodo.org/api/records/17341614/files/minimal_dataset_emolife.xlsx/content'
XLSX_NAME = 'minimal_dataset_emolife.xlsx'

META = {
    'name': DS,
    'title': 'EmoLife EMA: Momentary Self-Control, Anger Rumination & Emotion Dynamics',
    'domain': DOMAIN,
    'url': 'https://doi.org/10.5281/zenodo.17341614',
    'citation': ('Cauzo U, Constanty L, Glaus J, Giovannini J, Abi Kheir M, Miano G, Lepage C, Plessen KJ, Urben S. '
                 'Dataset "Examining Specific Emotion Dynamics in Daily Life in Male Adolescents: An Experience Sampling Method Study". '
                 'Zenodo (2025). https://doi.org/10.5281/zenodo.17341614'),
    'license': 'CC-BY-4.0',
    'redistribute': True,
    'access': 'open download (Zenodo)',
    'people': 58,
    'design': ('9-day smartphone EMA (4 prompts/day = 36 scheduled prompts per participant; answered and missed prompts '
               'logged) tracking momentary self-control, anger rumination, positive/negative affect, and situational/social context'),
    'has': {
        'intention': False, 'opportunity': False, 'prompt': False, 'report': True,
        'behavior': False, 'measure': True, 'turn': False, 'person': True,
    },
    'asks_logged': True,
    'notes': ('58 male adolescents (aged 12-17) scheduled for 36 EMA prompts (4/day across 9 days; `t = (time - 1) / 4.0`). '
              'Every scheduled slot is present in the release (2,088 rows, 1,766 answered = 84.6% compliance; `asks_logged: True`). '
              'Emits Schema v2 `person` traits (age, BSCS Brief Self-Control Scale, adaptive/maladaptive emotion regulation, '
              'verbal IQ), `report` compliance rows, and momentary `measure` rows for self_control (0-100), anger_rumination (0-100), '
              'positive_affect (0-100), and negative_affect (0-100) with situational (`contexte`) and social (`social_context`) tags.'),
}

TAXONOMY = {
    'behaviors': {},
    'constructs': {
        'self_control': 'momentary state self-control rating (0-100 EMA visual analog scale)',
        'anger_rumination': 'momentary anger rumination rating (0-100 EMA visual analog scale)',
    },
    'crosswalk': {},
}


def _num(v):
    if v in (None, '', 'NA', 'NaN', 'None'):
        return None
    try:
        x = float(v)
        return round(x, 4) if x > -90 else None
    except ValueError:
        return None


def _read_xlsx(path):
    with zipfile.ZipFile(path) as xf:
        ns = {'a': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        ss = []
        if 'xl/sharedStrings.xml' in xf.namelist():
            for si in ET.fromstring(xf.read('xl/sharedStrings.xml')).findall('a:si', ns):
                ss.append(''.join(t.text or '' for t in si.findall('.//a:t', ns)))
        rows = []
        for row in ET.fromstring(xf.read('xl/worksheets/sheet1.xml')).findall('.//a:sheetData/a:row', ns):
            rmap = {}
            for c in row.findall('a:c', ns):
                ref = ''.join(ch for ch in c.attrib.get('r', '') if ch.isalpha())
                idx = 0
                for ch in ref:
                    idx = idx * 26 + (ord(ch.upper()) - ord('A') + 1)
                v = c.find('a:v', ns)
                val = v.text if v is not None else ''
                if c.attrib.get('t') == 's' and val.isdigit():
                    val = ss[int(val)]
                rmap[idx - 1] = val
            if rmap:
                mx = max(rmap) + 1
                rows.append([rmap.get(i, '') for i in range(mx)])
        return rows[0], rows[1:]


def fetch(raw):
    p = os.path.join(raw, XLSX_NAME)
    if not os.path.exists(p):
        req = urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks/2.2'})
        with urllib.request.urlopen(req, timeout=30) as r:
            with open(p + '.part', 'wb') as f:
                f.write(r.read())
        os.replace(p + '.part', p)


def build(raw):
    hdr, body = _read_xlsx(os.path.join(raw, XLSX_NAME))
    rows = []
    seen_person = set()

    for r in body:
        d = {hdr[i]: (r[i] if i < len(r) else '') for i in range(len(hdr))}
        uid_num = _num(d.get('record ID'))
        slot = _num(d.get('time'))
        if uid_num is None or slot is None:
            continue
        uid = str(int(uid_num))

        if uid not in seen_person:
            seen_person.add(uid)
            traits = {
                'age': _num(d.get('age')),
                'bscs_self_control': _num(d.get('BSCS')),
                'adaptive_emotion_reg': _num(d.get('adap_emo')),
                'nonadaptive_emotion_reg': _num(d.get('nonadapt_emo')),
                'adjustment_problems': _num(d.get('probl_adjust')),
                'verbal_iq': _num(d.get('verbal_IQ')),
            }
            rows.append(ev(DS, DOMAIN, uid, 0.0, 0, 'person', traits=traits))

        t = round((slot - 1.0) / 4.0, 4)
        sc = _num(d.get('self_ctrl'))
        ar = _num(d.get('anger_rumination'))
        mp = _num(d.get('mMean pos'))
        mn = _num(d.get('mMean neg'))
        answered = any(v is not None for v in (sc, ar, mp, mn))

        ctx = {}
        c_sit = _num(d.get('contexte'))
        c_soc = _num(d.get('Context_social_3'))
        if c_sit is not None:
            ctx['context_code'] = int(c_sit)
        if c_soc is not None:
            ctx['social_context_code'] = int(c_soc)

        seq = 1
        rows.append(ev(DS, DOMAIN, uid, t, seq, 'report', asked_by='app', answered=answered, within='momentary', prompt_slot=int(slot), **ctx))
        seq += 1

        if answered:
            for val, cname, instr in (
                (sc, 'self_control', 'EMA momentary self-control (0-100)'),
                (ar, 'anger_rumination', 'EMA momentary anger rumination (0-100)'),
                (mp, 'positive_affect', 'EMA momentary positive affect mean (0-100)'),
                (mn, 'negative_affect', 'EMA momentary negative affect mean (0-100)'),
            ):
                if val is not None:
                    rows.append(ev(DS, DOMAIN, uid, t, seq, 'measure', construct=cname, instrument=instr, value=val, range=[0, 100], **ctx))
                    seq += 1

    return rows
