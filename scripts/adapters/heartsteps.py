"""HeartSteps V1 (Klasnja et al. 2019): 37 people, 42-day micro-randomized walking prompts (5 decision points/day)."""
import csv, os, urllib.request
from schema import ev

DS, DOMAIN = 'heartsteps', 'physical activity'
BASE = 'https://raw.githubusercontent.com/klasnja/HeartStepsV1/main'
FILES = {'README.md': 'README.md', 'users.csv': 'data_files/users.csv', 'suggestions.csv': 'data_files/suggestions.csv'}

META = {
    'name': DS, 'title': 'HeartSteps V1: micro-randomized walking prompts', 'domain': DOMAIN,
    'url': 'https://github.com/klasnja/HeartStepsV1',
    'citation': ('Klasnja P, Smith S, Seewald NJ, Lee A, Hall K, Luers B, Hekler EB, Murphy SA. '
                 'Efficacy of contextually tailored suggestions for physical activity: a micro-randomized optimization trial of HeartSteps. '
                 'Ann Behav Med 53:573 (2019).'),
    'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download', 'people': 37,
    'design': 'micro-randomized trial (5 decision points a day, 42 days, prompt with probability 0.6 when available)',
    'has': {'intention': False, 'opportunity': True, 'prompt': True, 'report': True, 'behavior': True, 'measure': True, 'turn': False},
    'notes': ('Walking, not a behavior the person chose to work on. The behavior row is steps in the 30 minutes after the decision point, '
              'with the 30 minutes before in `before`. A report row exists only when a prompt was sent (thumbs up or down before the next prompt).'),
}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': {}}

_b = lambda v: None if v in ('', 'NA') else v in ('TRUE', 'True')
_f = lambda v: None if v in ('', 'NA') else float(v)


def fetch(raw):
    for dst, rel in FILES.items():
        p = os.path.join(raw, dst)
        if not os.path.exists(p):
            urllib.request.urlretrieve(f'{BASE}/{rel}', p + '.part')
            os.replace(p + '.part', p)


def build(raw):
    rows = []
    with open(os.path.join(raw, 'suggestions.csv'), newline='') as fh:
        for r in csv.DictReader(fh):
            person = int(r['user.index'])
            point = int(r['decision.index'])
            day = point // 5
            t = day + (point % 5) / 5
            av = _b(r['avail'])
            sent = _b(r['send'])
            opt = 'active' if _b(r['send.active']) else 'sedentary' if _b(r['send.sedentary']) else None
            ans = r['response'] in ('good', 'bad') if sent else None
            out = _f(r['jbsteps30'])
            pre = _f(r['jbsteps30pre'])

            rows.append(ev(DS, DOMAIN, person, t, point, 'opportunity', available=av, planned=False))
            if av and sent is not None:
                rows.append(ev(DS, DOMAIN, person, t, point, 'prompt', prompted=bool(sent), p_prompt=0.6, content=opt))
            if av and sent:
                rows.append(ev(DS, DOMAIN, person, t, point, 'report', asked_by='app', answered=bool(ans), latency=None,
                               value=(r['response'] or None) if ans else None, within='until the next prompt'))
            if out is not None:
                rows.append(ev(DS, DOMAIN, person, t, point, 'behavior', behavior='physical_activity.walk_after_prompt',
                               value=out, before=pre, unit_of_measure='steps', source='sensor', window='30 min after the decision point'))

    with open(os.path.join(raw, 'users.csv'), newline='') as fh:
        for u in csv.DictReader(fh):
            person = int(u['user.index'])
            for k, c, ins, t in (
                ('selfeff.intake', 'self_efficacy', 'Self-efficacy for physical activity', 0),
                ('selfeff.exit', 'self_efficacy', 'Self-efficacy for physical activity', 42),
                ('consc', 'conscientiousness', 'Conscientiousness items', 0),
                ('metmins.intake', 'activity_level', 'IPAQ', 0),
                ('metmins.exit', 'activity_level', 'IPAQ', 42),
            ):
                try:
                    v = float(u.get(k))
                except (TypeError, ValueError):
                    continue
                rows.append(ev(DS, DOMAIN, person, t, 0, 'measure', construct=c, instrument=ins, value=v, when='intake' if t == 0 else 'exit'))
    return rows
