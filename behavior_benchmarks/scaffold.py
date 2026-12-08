"""Scaffold a new Schema v2 dataset adapter file in scripts/adapters/<name>.py (stdlib only)."""
import os, re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADAPTERS_DIR = os.path.join(R, 'scripts', 'adapters')

TEMPLATE = '''"""{title} ({name}): Schema v2 adapter scaffold.

Next steps:
  1. Fill in `fetch(raw)` to download your raw archive into `raw/` (pin URL/DOI/commit).
  2. Fill in `build(raw)` emitting `schema.ev(...)` dicts (supported kinds:
     intention, opportunity, prompt, report, behavior, measure, turn, outcome, person, edge, observation).
  3. Build & strictly validate:
       python3 -I scripts/build.py {name}
       bb validate {name} --strict
  4. Refresh catalog, dataset page, and splits:
       python3 -I scripts/profiles.py && python3 -I scripts/derive.py
"""
import csv, os, urllib.request
from schema import ev

DS, DOMAIN = {name!r}, {domain!r}
URL = {url!r}

META = {{
    'name': DS,
    'title': {title!r},
    'domain': DOMAIN,
    'url': URL,
    'citation': {citation!r},
    'license': {license!r},
    'redistribute': {redistribute!r},
    'access': 'open download',
    'people': 0,
    'design': {design!r},
    'has': {{
        'intention': False, 'opportunity': False, 'prompt': False, 'report': False,
        'behavior': True, 'measure': False, 'turn': False, 'outcome': False,
        'person': False, 'edge': False, 'observation': False,
    }},
    'notes': 'TODO: describe units, timestamps (exact fractional t when known), missingness, and caveats.',
}}

TAXONOMY = {{
    'behaviors': {{
        # e.g. 'work.focus_minutes': 'focused work minutes per day (log)'
    }},
    'constructs': {{
        # e.g. 'workload': 'daily perceived workload rating (1-7)'
    }},
    'crosswalk': {{}},
}}


def fetch(raw):
    """Download raw source files into `raw/` if not already present."""
    raise NotImplementedError('Implement fetch(raw) using urllib.request to download into raw/')


def build(raw):
    """Parse raw files in `raw/` and return a list of Schema v2 event dicts via ev(...)."""
    rows = []
    # Example rows:
    # rows.append(ev(DS, DOMAIN, 'u1', 0.0, 0, 'person', traits={{'cohort': 'A'}}))
    # rows.append(ev(DS, DOMAIN, 'u1', 0.25, 1, 'intention', behavior='physical_activity.steps',
    #                target=8000, op='>=', unit_of_measure='steps', horizon='day', set_by='self'))
    # rows.append(ev(DS, DOMAIN, 'u1', 0.90, 2, 'behavior', behavior='physical_activity.steps',
    #                value=8420, unit_of_measure='steps', source='sensor', window='day'))
    raise NotImplementedError('Implement build(raw) returning Schema v2 event rows')
'''


def validate_adapter_name(name):
    if not re.fullmatch(r'[a-z][a-z0-9_]{1,40}', name or ''):
        raise ValueError(f'Adapter name must be lowercase snake_case (2-41 chars): {name!r}')


def scaffold_adapter(name, domain='workplace', title=None, url='https://doi.org/TODO',
                     license='CC-BY-4.0', citation='TODO: full paper citation',
                     design='observational longitudinal study', redistribute=False,
                     out_dir=None, overwrite=False):
    """Generate a ready-to-fill Schema v2 adapter file and return its path."""
    validate_adapter_name(name)
    dest_dir = out_dir or ADAPTERS_DIR
    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, f'{name}.py')
    if os.path.exists(path) and not overwrite:
        raise FileExistsError(f'Adapter already exists: {path}')
    src = TEMPLATE.format(
        name=name, domain=domain, title=title or name.replace('_', ' ').title(),
        url=url, license=license, citation=citation, design=design, redistribute=bool(redistribute),
    )
    with open(path, 'w', encoding='utf-8') as f:
        f.write(src)
    return path
