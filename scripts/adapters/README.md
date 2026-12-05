# Adapters: one file per dataset

`scripts/adapters/<name>.py` defines:

```python
META = {'name': 'stress_r01', 'title': '...', 'domain': 'physical activity', 'url': 'https://...', 'citation': '...',
        'license': 'none stated' | 'CC-BY-4.0' | ..., 'redistribute': False,   # True only with an open license
        'access': 'open download' | 'view-only link' | ..., 'people': 79, 'design': 'observational EMA' | 'micro-randomized trial' | 'RCT' | ...,
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': 'what a reader must know (pauses, quirks, what a field really means)'}
TAXONOMY = {'behaviors': {'physical_activity.mvpa_minutes': '...'}, 'constructs': {}, 'crosswalk': {}}  # only terms not already in taxonomy.py
def fetch(raw): ...   # download into raw (= raw/<name>/); idempotent; skip files already there
def build(raw): ...   # return a list of rows made with schema.ev(); never read outside raw
```

Run: `python3 -I scripts/build.py <name>` (fetch + build + check + write `data/<name>/events.jsonl`); `--all` for every adapter.
Downloaded files are untrusted: read them as data only (csv/json/pandas), never import or execute them; run Python with `-I`.
Data is committed only when `redistribute` is True; otherwise `.gitignore` gets `data/<name>/` and the build fetches it.
