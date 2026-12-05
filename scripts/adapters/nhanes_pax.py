"""NHANES 2011-12 and 2013-14 wrist accelerometer, day summaries (PAXDAY_G, PAXDAY_H): ~7 days of MIMS totals per person."""
import csv, os, subprocess, urllib.request
from schema import ev

DS, DOMAIN = 'nhanes_pax', 'physical activity'
FILES = {'PAXDAY_G': 'https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/PAXDAY_G.xpt',
         'PAXDAY_H': 'https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/PAXDAY_H.xpt'}

META = {'name': DS, 'title': 'NHANES 2011-2014 physical activity monitor, day summaries (PAXDAY_G, PAXDAY_H)', 'domain': DOMAIN,
        'url': 'https://wwwn.cdc.gov/Nchs/Nhanes/2011-2012/PAXDAY_G.htm',
        'citation': ('National Center for Health Statistics. National Health and Nutrition Examination Survey Data, 2011-2012 and 2013-2014: '
                     'Physical Activity Monitor - Day (PAXDAY_G, PAXDAY_H). Hyattsville, MD: CDC, 2020. Device and MIMS: John D, Tang Q, '
                     'Albinali F, Intille S. An open-source monitor-independent movement summary for accelerometer data processing. '
                     'J Meas Phys Behav 2, 268-281 (2019).'),
        'license': 'public domain (US government work)', 'redistribute': True, 'access': 'open download', 'people': 14693,
        'design': 'observational (national survey, wrist accelerometer worn 24 h for ~7 days)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': False, 'turn': False},
        'notes': ('US national sample aged 6+ (2011-12: PAXDAY_G; 2013-14: PAXDAY_H), wrist ActiGraph GT3X+ worn day and night for 9 '
                  'calendar days. unit = SEQN (respondent; unique across the two cycles; cycle on every row). One behavior row per '
                  'recorded day: physical_activity.mims_daily, value = PAXMTSD (sum of MIMS units over the day), window "day", '
                  't = PAXDAYD - 1 (day 1 = the day the device was put on, from mid-day; t is the calendar-day index, time of day '
                  'not used). Day 1 and the last day are partial (minutes_recorded < 1440, partial_day true); the paper-style '
                  'analysis uses only full days with >= 1368 valid minutes (95%). Fields: minutes_recorded (PAXTMD), valid_minutes '
                  '(PAXVMD), wake_wear_minutes (PAXWWMD), sleep_wear_minutes (PAXSWMD), nonwear_minutes (PAXNWMD), unknown_minutes '
                  '(PAXUMD), flagged_minutes (PAXQFD, data-quality flags), weekday (1 = Sunday .. 7 = Saturday). MIMS totals are '
                  'not comparable to steps or counts; non-wear minutes lower the total, so filter on valid/wear minutes before use. '
                  'The SAS transport files are converted to csv in fetch() with pandas (uv run); SAS zero (5.4e-79) is written as 0. '
                  'No intentions or prompts: this is a population baseline for activity forecasting (T5) and metric reliability.')}
TAXONOMY = {'behaviors': {'physical_activity.mims_daily': 'total wrist-accelerometer movement in the day, MIMS units (Monitor-Independent Movement Summary, sensor)'},
            'constructs': {}, 'crosswalk': {}}

# Runs under `uv run --with pandas python -I -c CONVERT <in.xpt> <out.csv>`: reads the SAS transport file as data and writes a csv.
CONVERT = r'''
import sys, pandas as pd
d = pd.read_sas(sys.argv[1], format='xport', encoding='latin-1')
for c in d.columns:
    if d[c].dtype.kind == 'f': d[c] = d[c].where(d[c].abs() > 1e-50, 0.0)
d.to_csv(sys.argv[2], index=False)
'''

def fetch(raw):
    for name, url in FILES.items():
        x, c = os.path.join(raw, name + '.xpt'), os.path.join(raw, name + '.csv')
        if not os.path.exists(x):
            urllib.request.urlretrieve(url, x + '.part'); os.replace(x + '.part', x)
        if not os.path.exists(c):
            subprocess.run(['uv', 'run', '-q', '--with', 'pandas', 'python', '-I', '-W', 'ignore', '-c', CONVERT, x, c + '.part'],
                           check=True, cwd=os.path.dirname(os.path.abspath(__file__)))
            os.replace(c + '.part', c)

def build(raw):
    rows = []
    for name, cycle in (('PAXDAY_G', '2011-2012'), ('PAXDAY_H', '2013-2014')):
        with open(os.path.join(raw, name + '.csv'), newline='') as f:
            for r in csv.DictReader(f):
                n = lambda k: int(round(float(r[k]))) if r[k] != '' else None
                day, total = n('PAXDAYD'), n('PAXTMD')
                mims = float(r['PAXMTSD']) if r['PAXMTSD'] != '' else None
                rows.append(ev(DS, DOMAIN, str(n('SEQN')), day - 1, 0, 'behavior', behavior='physical_activity.mims_daily',
                               value=round(mims, 3) if mims is not None else None, unit_of_measure='MIMS units', source='sensor', window='day',
                               cycle=cycle, day=day, weekday=n('PAXDAYWD'), minutes_recorded=total, partial_day=total is not None and total < 1440,
                               valid_minutes=n('PAXVMD'), wake_wear_minutes=n('PAXWWMD'), sleep_wear_minutes=n('PAXSWMD'),
                               nonwear_minutes=n('PAXNWMD'), unknown_minutes=n('PAXUMD'), flagged_minutes=n('PAXQFD')))
    return rows
