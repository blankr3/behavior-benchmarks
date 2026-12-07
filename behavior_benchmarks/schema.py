"""Schema v2: 11-kind longitudinal behavioral event schema (stdlib only).

Core 8 v1 kinds (backward-compatible across all 49 studies):
  intention, opportunity, prompt, report, behavior, measure, turn, outcome

Schema v2 additions:
  person       — static baseline traits / demographics / cohort assignment (separated from repeated measures)
  edge         — first-class peer/dyadic/group network ties (target_unit or group_id, relation, optional weight)
  observation  — explicit censoring, wear-time, and study-pause intervals (status, optional start_t / end_t)
"""
import math

SCHEMA_VERSION = '2.0'
KINDS = (
    'intention', 'opportunity', 'prompt', 'report', 'behavior',
    'measure', 'turn', 'outcome', 'person', 'edge', 'observation',
)
CORE = {'dataset', 'domain', 'unit', 't', 'seq', 'kind'}
REQUIRED = {
    'intention': {'behavior', 'target', 'unit_of_measure', 'horizon', 'set_by'},   # optional: op ('>='|'<='|'=='), strength, strength_range, cue, target_range, due_t, link
    'opportunity': {'available', 'planned'},
    'prompt': {'prompted', 'p_prompt'},                                             # optional: content, arm
    'report': {'asked_by', 'answered', 'within'},                                   # optional: latency (hours), value, asked_index, exposure_day, inferred
    'behavior': {'behavior', 'value', 'unit_of_measure', 'source', 'window'},       # optional: before, link
    'measure': {'construct', 'instrument', 'value'},                                # optional: range, before, when
    'turn': {'role', 'act', 'act_source', 'native', 'text'},
    'outcome': {'name', 'value'},
    'person': {'traits'},                                                           # optional: cohort, arm, demographics
    'edge': {'relation'},                                                           # must also have target_unit or group_id; optional: weight, directed
    'observation': {'status'},                                                      # status in ('active', 'censored', 'paused', 'wear'); optional: start_t, end_t, channel, wear_fraction
}
VALID_OPS = ('>=', '<=', '==')
VALID_OBS_STATUS = ('active', 'censored', 'paused', 'wear')


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def ev(ds, domain, unit, t, seq, kind, **k):
    """Build one schema event dict. t = days since the unit's first event (float when time-of-day is known; None if unknown)."""
    return {'dataset': ds, 'domain': domain, 'unit': f'{ds}:{unit}', 't': t, 'seq': seq, 'kind': kind, **k}


def check(r, behaviors, constructs, acts, strict_taxonomy=True):
    """Validate one event dict against Schema v2. Returns a problem string or None."""
    if not isinstance(r, dict):
        return 'row must be a dict'
    if not CORE <= set(r):
        return f'missing core {sorted(CORE - set(r))}'
    kd = r['kind']
    if kd not in REQUIRED:
        return f'unknown kind {kd}'
    miss = REQUIRED[kd] - set(r)
    if miss:
        return f'{kd} missing {sorted(miss)}'
    if not isinstance(r['unit'], str) or not r['unit'].startswith(str(r['dataset']) + ':'):
        return 'unit must start with dataset:'
    if r['t'] is not None and not _is_num(r['t']):
        return f't must be finite number or None (got {r["t"]!r})'
    if not isinstance(r['seq'], int) or isinstance(r['seq'], bool):
        return f'seq must be int (got {r["seq"]!r})'

    if kd in ('intention', 'behavior') and strict_taxonomy and r['behavior'] not in behaviors:
        return f'behavior {r["behavior"]} not in taxonomy'
    if kd == 'intention':
        op = r.get('op')
        if op is not None and op not in VALID_OPS:
            return f'intention.op must be one of {VALID_OPS} (got {op!r})'
    elif kd == 'opportunity':
        if r['available'] is not None and not isinstance(r['available'], bool):
            return 'opportunity.available must be bool or None'
        if r['planned'] is not None and not isinstance(r['planned'], bool):
            return 'opportunity.planned must be bool or None'
    elif kd == 'prompt':
        if r['prompted'] is not None and not isinstance(r['prompted'], bool):
            return 'prompt.prompted must be bool or None'
        pp = r['p_prompt']
        if pp is not None and (not _is_num(pp) or not (0.0 <= pp <= 1.0)):
            return f'prompt.p_prompt must be in [0, 1] or None (got {pp!r})'
    elif kd == 'report':
        if not isinstance(r['answered'], bool):
            return 'answered must be bool'
    elif kd == 'measure':
        if strict_taxonomy and r['construct'] not in constructs:
            return f'construct {r["construct"]} not in taxonomy'
    elif kd == 'turn':
        if r['act'] is not None and r['act'] not in acts:
            return f'act {r["act"]} not shared'
    elif kd == 'person':
        if not isinstance(r['traits'], dict):
            return 'person.traits must be dict'
    elif kd == 'edge':
        if not r.get('target_unit') and not r.get('group_id'):
            return 'edge must include target_unit or group_id'
        w = r.get('weight')
        if w is not None and not _is_num(w):
            return f'edge.weight must be finite number or None (got {w!r})'
    elif kd == 'observation':
        if r['status'] not in VALID_OBS_STATUS:
            return f'observation.status must be one of {VALID_OBS_STATUS} (got {r["status"]!r})'
        for tk in ('start_t', 'end_t'):
            if r.get(tk) is not None and not _is_num(r[tk]):
                return f'observation.{tk} must be finite number or None'
    return None
