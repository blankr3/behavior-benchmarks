"""The event schema in code (DESIGN.md has the meaning). Adapters build rows with ev() and the build checks them with check()."""
KINDS = ('intention', 'opportunity', 'prompt', 'report', 'behavior', 'measure', 'turn', 'outcome')
CORE = {'dataset', 'domain', 'unit', 't', 'seq', 'kind'}
REQUIRED = {'intention': {'behavior', 'target', 'unit_of_measure', 'horizon', 'set_by'},   # optional: strength, strength_range, cue, target_range
            'opportunity': {'available', 'planned'},
            'prompt': {'prompted', 'p_prompt'},                                             # optional: content, arm
            'report': {'asked_by', 'answered', 'within'},                                   # optional: latency (hours), value, asked_index (running count), exposure_day (days of being asked), inferred (ask reconstructed from the protocol, not logged)
            'behavior': {'behavior', 'value', 'unit_of_measure', 'source', 'window'},       # optional: before
            'measure': {'construct', 'instrument', 'value'},                                # optional: range, before, when
            'turn': {'role', 'act', 'act_source', 'native', 'text'},
            'outcome': {'name', 'value'}}

def ev(ds, domain, unit, t, seq, kind, **k):
    """t = days since the unit's first event (fractional when time of day is known; None if unknown)."""
    return {'dataset': ds, 'domain': domain, 'unit': f'{ds}:{unit}', 't': t, 'seq': seq, 'kind': kind, **k}

def check(r, behaviors, constructs, acts):
    """Returns a problem string or None."""
    if not CORE <= set(r): return f'missing core {CORE - set(r)}'
    if r['kind'] not in REQUIRED: return f'unknown kind {r["kind"]}'
    miss = REQUIRED[r['kind']] - set(r)
    if miss: return f'{r["kind"]} missing {miss}'
    if not r['unit'].startswith(r['dataset'] + ':'): return 'unit must start with dataset:'
    if r['kind'] in ('intention', 'behavior') and r['behavior'] not in behaviors: return f'behavior {r["behavior"]} not in taxonomy'
    if r['kind'] == 'measure' and r['construct'] not in constructs: return f'construct {r["construct"]} not in taxonomy'
    if r['kind'] == 'report' and not isinstance(r['answered'], bool): return 'answered must be bool'
    if r['kind'] == 'turn' and r['act'] is not None and r['act'] not in acts: return f'act {r["act"]} not shared'
    return None
