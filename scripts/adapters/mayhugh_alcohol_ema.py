"""Mayhugh et al. (PLOS ONE 2018): 32 moderate-heavy alcohol drinkers tracked by EMA across typical drinking days and an imposed 3-day abstinence period.
Demonstrates Schema v2 abstinence intentions (`op: '<='`, `target: 0`), exact fractional timestamps (`t`), `person` baseline traits, and momentary stress/craving measures.
License: CC0-1.0 (Zenodo 10.5281/zenodo.5012035).
"""
import collections, os, urllib.parse, urllib.request, zipfile, xml.etree.ElementTree as ET
from schema import ev

DS, DOMAIN = 'mayhugh_alcohol_ema', 'alcohol reduction'
BASE = 'https://zenodo.org/api/records/5012035/files/{}/content'
FILES = (
    'ACE_Sex_PlosOne_Mayhugh_etal.xlsx',
    'Level1_RandomUpSleep_1365_PlosOne_Mayhugh_etal.xlsx',
)

META = {
    'name': DS, 'title': 'Mayhugh Alcohol EMA: stress, craving, drinking routine, and imposed abstinence',
    'domain': DOMAIN, 'url': 'https://doi.org/10.5281/zenodo.5012035',
    'citation': ('Mayhugh RE, Rejeski WJ, Petrie MR, Laurienti PJ. Differing patterns of stress and craving across the day in '
                 'moderate-heavy alcohol consumers during their typical drinking routine and an imposed period of alcohol abstinence. '
                 'PLOS ONE 13(4):e0195063 (2018). Data: Zenodo 10.5281/zenodo.5012035.'),
    'license': 'CC0-1.0', 'redistribute': True, 'access': 'open download (Zenodo)', 'people': 32,
    'design': 'within-person crossover EMA (typical drinking days vs imposed 3-day abstinence period; wakeup, random iPhone, and bedtime prompts)',
    'has': {'intention': True, 'opportunity': False, 'prompt': False, 'report': True, 'behavior': True, 'measure': True, 'turn': False, 'person': True},
    'asks_logged': False,
    'notes': ('32 moderate-heavy alcohol consumers completed smartphone EMA ratings of momentary Stress (0-10) and Craving (0-10) '
              'across typical drinking days (d_abstained = 0) and an imposed abstinence condition (d_abstained = 1). '
              'Only answered EMA rows are present in the public release (`asks_logged: False`), so `report` rows are excluded from compliance calculations. '
              'Clock time is given relative to 3:00 PM (`c_3PM_time`, in hours); consecutive study days are reconstructed whenever `c_3PM_time` wraps backwards or `d_wakeup == 1` starts a new day, '
              'giving exact fractional `t = day_idx + (15 + c_3PM_time) / 24`. '
              'Each abstinence-condition day emits a Schema v2 directional abstinence intention (`behavior: alcohol.drinking_day`, `target: 0`, `op: "<="`, `set_by: "protocol"`), '
              'joined against daily `alcohol.drinking_day` (1 if any `d_PostD == 1` drinking report occurred that day, else 0).'),
}
TAXONOMY = {
    'behaviors': {
        'alcohol.drinking_day': 'whether alcohol drinking occurred on that day (0/1, self-report EMA)',
    },
    'constructs': {
        'stress': 'momentary perceived stress rating (EMA)',
        'craving': 'momentary alcohol craving rating (EMA)',
    },
    'crosswalk': {},
}


def _read_xlsx(path):
    with zipfile.ZipFile(path) as xf:
        ss = []
        if 'xl/sharedStrings.xml' in xf.namelist():
            root = ET.fromstring(xf.read('xl/sharedStrings.xml'))
            ns = {'a': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            for si in root.findall('a:si', ns):
                ss.append(''.join(t.text or '' for t in si.findall('.//a:t', ns)))
        root = ET.fromstring(xf.read('xl/worksheets/sheet1.xml'))
        ns = {'a': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        rows = []
        for row in root.findall('.//a:sheetData/a:row', ns):
            vals = []
            for c in row.findall('a:c', ns):
                t = c.attrib.get('t')
                v = c.find('a:v', ns)
                val = v.text if v is not None else ''
                if t == 's' and val.isdigit():
                    val = ss[int(val)]
                vals.append(val)
            rows.append(vals)
        return rows[0], rows[1:]


def fetch(raw):
    for f in FILES:
        p = os.path.join(raw, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(BASE.format(urllib.parse.quote(f)), p + '.part')
            os.replace(p + '.part', p)


def build(raw):
    ah, arows = _read_xlsx(os.path.join(raw, FILES[0]))
    traits_by_u = {}
    for r in arows:
        d = dict(zip(ah, r))
        uid = d['Anom_ID'].strip()
        traits_by_u[uid] = {
            'sex': d.get('Sex') or None,
            'ace_score': round(float(d['ACE Score']), 4) if d.get('ACE Score') else None,
        }

    lh, lrows = _read_xlsx(os.path.join(raw, FILES[1]))
    by_u = collections.defaultdict(list)
    for r in lrows:
        d = dict(zip(lh, r))
        by_u[d['Anom_ID'].strip()].append(d)

    rows = []
    for uid in sorted(by_u, key=lambda x: int(x) if x.isdigit() else x):
        if uid in traits_by_u:
            rows.append(ev(DS, DOMAIN, uid, 0.0, 0, 'person', traits=traits_by_u[uid]))
        day = 0
        prev_hr = None
        day_flags = collections.defaultdict(lambda: {'abstained_cond': False, 'drank': 0})
        for seq_i, r in enumerate(by_u[uid], 1):
            c3 = float(r['c_3PM_time'])
            hr = max(0.0, min(23.99, 15.0 + c3))
            wakeup = r.get('d_wakeup') == '1'
            if prev_hr is not None and (hr < prev_hr - 0.5 or (wakeup and prev_hr > 12.0)):
                day += 1
            prev_hr = hr
            t_exact = round(day + hr / 24.0, 4)
            abstained_cond = r.get('d_abstained') == '1'
            post_d = r.get('d_PostD') == '1'
            if abstained_cond:
                day_flags[day]['abstained_cond'] = True
            if post_d:
                day_flags[day]['drank'] = 1

            prompt_type = 'wakeup' if wakeup else ('bedtime' if r.get('d_gotobed') == '1' else 'random')
            rows.append(ev(DS, DOMAIN, uid, t_exact, seq_i * 10, 'report', asked_by='app', answered=True,
                           within='momentary', prompt_type=prompt_type, condition='abstinence' if abstained_cond else 'typical'))
            if r.get('Stress') not in ('', None):
                rows.append(ev(DS, DOMAIN, uid, t_exact, seq_i * 10 + 1, 'measure', construct='stress',
                               instrument='EMA stress rating', value=float(r['Stress']), range=[0, 10],
                               condition='abstinence' if abstained_cond else 'typical'))
            if r.get('Crave') not in ('', None):
                rows.append(ev(DS, DOMAIN, uid, t_exact, seq_i * 10 + 2, 'measure', construct='craving',
                               instrument='EMA alcohol craving rating', value=float(r['Crave']), range=[0, 10],
                               condition='abstinence' if abstained_cond else 'typical'))

        for d_idx, fl in sorted(day_flags.items()):
            if fl['abstained_cond']:
                rows.append(ev(DS, DOMAIN, uid, float(d_idx), 1, 'intention', behavior='alcohol.drinking_day',
                               target=0, op='<=', unit_of_measure='drinking day (0/1)', horizon='day', set_by='protocol'))
            rows.append(ev(DS, DOMAIN, uid, float(d_idx), 2, 'behavior', behavior='alcohol.drinking_day',
                           value=fl['drank'], unit_of_measure='drinking day (0/1)', source='self_report', window='day',
                           condition='abstinence' if fl['abstained_cond'] else 'typical'))
    return rows
