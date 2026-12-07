"""Illinois Workplace Wellness Study (Jones, Molitor & Reif, QJE 2019): 4,834 university employees randomized to a 2-year workplace wellness program.
Public-use administrative dataset (firm_admin.csv): campus gym visits, sick leave days, productivity index, promotions, raises, and turnover.
License: CC0-1.0 (Zenodo 10.5281/zenodo.4064860).
"""
import csv, io, os, urllib.parse, urllib.request, zipfile
from schema import ev

DS, DOMAIN = 'illinois_wellness', 'workplace'
ZIP_NAME = 'illinois-wellness-data-1.0.zip'
ZIP_URL = 'https://zenodo.org/api/records/4064860/files/' + urllib.parse.quote('reifjulian/illinois-wellness-data-1.0.zip') + '/content'

META = {
    'name': DS, 'title': 'Illinois Workplace Wellness Study: 2-year randomized workplace wellness RCT (firm administrative outcomes)',
    'domain': DOMAIN, 'url': 'https://doi.org/10.5281/zenodo.4064860',
    'citation': ('Jones D, Molitor D, Reif J. What do Workplace Wellness Programs do? Evidence from the Illinois Workplace Wellness Study. '
                 'Quarterly Journal of Economics 134(4):1747-1791 (2019). Data: Zenodo 10.5281/zenodo.4064860.'),
    'license': 'CC0-1.0', 'redistribute': True, 'access': 'open download (Zenodo)', 'people': 4834,
    'design': 'randomized controlled trial (4,834 university employees: 3,300 wellness program vs 1,534 control, 2-year follow-up)',
    'has': {'intention': False, 'opportunity': False, 'prompt': True, 'report': False, 'behavior': True, 'measure': True, 'turn': False, 'outcome': True, 'person': True},
    'notes': ('First workplace randomized controlled trial in the benchmark. Uses `firm_admin.csv` from the public-use QJE replication archive '
              '(the five CSVs in the public release are independently row-shuffled for de-identification and cannot be linked across files). '
              'Each unit is one employee (row index 1..4834). t = -365 is the pre-intervention baseline year (Aug 2015–Jul 2016), '
              't = 0 is Year 1 (Aug 2016–Jul 2017; prompt delivered at randomization with p_prompt = 3300/4834 = 0.6827), '
              'and t = 365 is the cumulative 2.5-year post-randomization window (Aug 2016–Jan 2019; annualized rates in source). '
              'Includes Schema v2 `person` rows (gender, age band, race, baseline salary), objective campus gym visits, sick leave days, '
              'administrative productivity index (yr0/yr1/yr2), and employment outcomes (promotion, salary raise, termination).'),
}
TAXONOMY = {
    'behaviors': {
        'physical_activity.gym_visits': 'campus gym visits (annualized administrative record)',
        'work.sick_leave_days': 'employee sick leave days taken (administrative record)',
    },
    'constructs': {
        'work_productivity': 'standardized administrative workplace productivity index (Jones, Molitor & Reif 2019)',
    },
    'crosswalk': {},
}


def _num(x):
    if x is None or x in ('', 'NA', 'NaN'):
        return None
    try:
        return float(x)
    except ValueError:
        return None


def fetch(raw):
    p = os.path.join(raw, ZIP_NAME)
    if not os.path.exists(p):
        urllib.request.urlretrieve(ZIP_URL, p + '.part')
        os.replace(p + '.part', p)


def build(raw):
    zp = os.path.join(raw, ZIP_NAME)
    with zipfile.ZipFile(zp) as zf:
        csv_name = next(n for n in zf.namelist() if n.endswith('data/csv/firm_admin.csv'))
        with zf.open(csv_name) as fh:
            data = list(csv.DictReader(io.TextIOWrapper(fh, 'utf-8')))

    p_treat = round(sum(r['treat'] == '1' for r in data) / len(data), 4)
    rows = []
    for idx, r in enumerate(data, 1):
        treat = r['treat'] == '1'
        traits = {
            'male': _num(r.get('male')),
            'age50': _num(r.get('age50')),
            'age37_49': _num(r.get('age37_49')),
            'white': _num(r.get('white')),
            'salary_0616': _num(r.get('salary_0616')),
        }
        rows.append(ev(DS, DOMAIN, idx, -365, 0, 'person', traits=traits, arm='wellness_program' if treat else 'control'))
        rows.append(ev(DS, DOMAIN, idx, 0, 0, 'prompt', prompted=treat, p_prompt=p_treat,
                       arm='wellness_program' if treat else 'control',
                       hra_completed_yr1=_num(r.get('hra_c_yr1'))))

        # Objective longitudinal behaviors: campus gym visits and sick leave days
        gym0, gym1, gym2 = _num(r.get('gym_0815_0716')), _num(r.get('gym_0816_0717')), _num(r.get('gym_0816_0119'))
        if gym0 is not None:
            rows.append(ev(DS, DOMAIN, idx, -365, 1, 'behavior', behavior='physical_activity.gym_visits',
                           value=round(gym0, 3), unit_of_measure='visits/year', source='log', window='year_pre'))
        if gym1 is not None:
            rows.append(ev(DS, DOMAIN, idx, 0, 1, 'behavior', behavior='physical_activity.gym_visits',
                           value=round(gym1, 3), before=round(gym0, 3) if gym0 is not None else None,
                           unit_of_measure='visits/year', source='log', window='year_1'))
        if gym2 is not None:
            rows.append(ev(DS, DOMAIN, idx, 365, 1, 'behavior', behavior='physical_activity.gym_visits',
                           value=round(gym2, 3), before=round(gym0, 3) if gym0 is not None else None,
                           unit_of_measure='visits/year', source='log', window='years_1_2'))

        sk0, sk1, sk2 = _num(r.get('sickleave_0815_0716')), _num(r.get('sickleave_0816_0717')), _num(r.get('sickleave_0816_0119'))
        if sk0 is not None:
            rows.append(ev(DS, DOMAIN, idx, -365, 2, 'behavior', behavior='work.sick_leave_days',
                           value=round(sk0, 3), unit_of_measure='days/year', source='log', window='year_pre'))
        if sk1 is not None:
            rows.append(ev(DS, DOMAIN, idx, 0, 2, 'behavior', behavior='work.sick_leave_days',
                           value=round(sk1, 3), before=round(sk0, 3) if sk0 is not None else None,
                           unit_of_measure='days/year', source='log', window='year_1'))
        if sk2 is not None:
            rows.append(ev(DS, DOMAIN, idx, 365, 2, 'behavior', behavior='work.sick_leave_days',
                           value=round(sk2, 3), before=round(sk0, 3) if sk0 is not None else None,
                           unit_of_measure='days/year', source='log', window='years_1_2'))

        # Standardized workplace productivity index across baseline, yr1, yr2
        for t_m, col, when in ((-365, 'prod_index_yr0', 'baseline'), (0, 'prod_index_yr1', 'year_1'), (365, 'prod_index_yr2', 'year_2')):
            v = _num(r.get(col))
            if v is not None:
                rows.append(ev(DS, DOMAIN, idx, t_m, 3, 'measure', construct='work_productivity',
                               instrument='administrative productivity z-index', value=round(v, 4), when=when))

        # Employment outcomes
        for seq_o, (col, name, t_o) in enumerate((
            ('promotion_0616_0717', 'promotion_yr1', 365),
            ('salaryRaise_0616_0717', 'salary_raise_yr1', 365),
            ('terminated_0717', 'terminated_yr1', 365),
            ('terminated_0119', 'terminated_yr2', 915),
        ), 10):
            v = _num(r.get(col))
            if v is not None:
                rows.append(ev(DS, DOMAIN, idx, t_o, seq_o, 'outcome', name=name, value=v))
    return rows
