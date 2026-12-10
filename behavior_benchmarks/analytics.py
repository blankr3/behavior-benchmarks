"""Zero-dependency structured search and ad-hoc analytics over harmonized Schema v2 datasets and repo results.

Powers both Python callers and the MCP server so any agent can search all 84 randomized moves,
inspect the 11 coaching dialogue corpora, query any results/exploratory JSON artifact, and run
safe schema inspection, filtering, grouped aggregation, and person-level correlation on raw events.
"""
import collections, json, math, os, random
from . import derive, load, schema

R = load.R


def _read_json(rel_path):
    p = os.path.join(R, rel_path)
    if not os.path.exists(p):
        raise FileNotFoundError(f'Missing artifact: {rel_path}')
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def _match_query(text, query):
    q = (query or '').strip().lower()
    if not q:
        return True
    blob = text.lower()
    tokens = [t for t in q.split() if t]
    return q in blob or all(t in blob for t in tokens)


def search_interventions(query=None, dataset=None, design=None, significant_only=False, commercial_only=False, limit=30):
    """Search all 84 randomized intervention arms in results/t6.json."""
    rows = _read_json('results/t6.json')
    cat = load.catalog()
    ds_filter = (dataset or '').strip().lower()
    des_filter = (design or '').strip().lower()
    out = []
    for r in rows:
        ds = r.get('dataset', '')
        c = cat.get(ds, {})
        c_ok = c.get('commercial_ok', 'unknown')
        if commercial_only and c_ok is not True:
            continue
        if ds_filter and ds_filter not in ds.lower():
            continue
        if des_filter and des_filter not in str(r.get('design', '')).lower():
            continue
        ci = r.get('effect_ci95') or r.get('ci95')
        sig = bool(isinstance(ci, list) and len(ci) == 2 and ci[0] is not None and ci[1] is not None and (ci[0] > 0 or ci[1] < 0))
        if significant_only and not sig:
            continue
        blob = ' '.join(str(r.get(k, '')) for k in ('dataset', 'arm', 'group', 'control', 'outcome', 'design', 'caveat', 'paper'))
        if not _match_query(blob, query):
            continue
        out.append({**r, 'ci_excludes_zero': sig, 'license': c.get('license'), 'commercial_ok': c_ok})
    lim = max(1, min(int(limit or 30), 100))
    return {'total_matches': len(out), 'shown': min(len(out), lim), 'interventions': out[:lim]}


def get_coaching_insights(dataset=None, role=None, act=None, text_query=None, limit=15):
    """Return cross-study coaching dialogue act shares, listening/advice correlations, and optional turn samples."""
    cross = _read_json('results/cross.json')
    cat = load.catalog()
    dialogue_datasets = []
    built = set(load.names())
    for ds, c in sorted(cat.items()):
        if 'turn' in (c.get('kinds') or {}):
            dialogue_datasets.append({
                'name': ds, 'domain': c.get('domain'), 'units': c.get('units'),
                'rows': c.get('rows'), 'license': c.get('license'),
                'commercial_ok': c.get('commercial_ok'), 'built': ds in built,
            })

    acts = cross.get('acts', {})
    listening = cross.get('listening', {})
    if dataset:
        ds_low = dataset.lower()
        acts = {k: v for k, v in acts.items() if ds_low in k.lower()}
        listening = {k: v for k, v in listening.items() if ds_low in k.lower()}

    res = {
        'dialogue_datasets': dialogue_datasets,
        'helper_act_shares': acts,
        'listening_vs_advice_outcomes': listening,
    }

    if dataset and dataset in built:
        lim = max(1, min(int(limit or 15), 50))
        matches = []
        act_counts = collections.Counter()
        transitions = collections.Counter()
        prev_by_u = {}
        for r in load.events(dataset, kind='turn'):
            u = r['unit']
            a = r.get('act') or r.get('native') or 'unlabeled'
            key_act = f"{r.get('role')}:{a}"
            act_counts[key_act] += 1
            if u in prev_by_u:
                transitions[f'{prev_by_u[u]} -> {key_act}'] += 1
            prev_by_u[u] = key_act
            if role and r.get('role') != role:
                continue
            if act and act.lower() not in str(a).lower():
                continue
            if text_query and not _match_query(str(r.get('text', '')), text_query):
                continue
            if len(matches) < lim:
                matches.append({
                    'unit': u, 'seq': r.get('seq'), 'role': r.get('role'),
                    'act': r.get('act'), 'native': r.get('native'),
                    'text': str(r.get('text', ''))[:300],
                })
        res['dataset_turn_analysis'] = {
            'dataset': dataset,
            'top_role_acts': act_counts.most_common(15),
            'top_turn_transitions': transitions.most_common(12),
            'sample_turns': matches,
        }
    return res


def list_result_artifacts():
    """List all JSON artifacts in results/ and exploratory/."""
    out = {}
    for folder in ('results', 'exploratory'):
        d = os.path.join(R, folder)
        if os.path.isdir(d):
            out[folder] = sorted(f[:-5] for f in os.listdir(d) if f.endswith('.json'))
    return out


def query_results(artifact, dataset=None, query=None, limit=40):
    """Query any JSON artifact in results/ or exploratory/ with optional dataset/keyword filtering."""
    art = artifact.strip()
    if art.endswith('.json'):
        art = art[:-5]
    rel = None
    for folder in ('results', 'exploratory'):
        cand = f'{folder}/{art}.json' if '/' not in art else f'{art}.json'
        if os.path.exists(os.path.join(R, cand)):
            rel = cand
            break
    if not rel:
        raise FileNotFoundError(f'Unknown artifact {artifact!r}. Available: {list_result_artifacts()}')

    data = _read_json(rel)
    ds_low = (dataset or '').strip().lower()
    lim = max(1, min(int(limit or 40), 100))

    if isinstance(data, list):
        filtered = []
        for item in data:
            if ds_low and ds_low not in str(item.get('dataset', '') if isinstance(item, dict) else item).lower():
                continue
            if query and not _match_query(json.dumps(item, ensure_ascii=False), query):
                continue
            filtered.append(item)
        return {'artifact': rel, 'total': len(filtered), 'shown': min(len(filtered), lim), 'items': filtered[:lim]}

    if isinstance(data, dict):
        out = {}
        for k, v in data.items():
            if ds_low and ds_low not in k.lower():
                if isinstance(v, dict):
                    sub = {sk: sv for sk, sv in v.items() if ds_low in sk.lower() or (isinstance(sv, dict) and ds_low in str(sv.get('dataset', '')).lower())}
                    if sub:
                        out[k] = sub
                elif isinstance(v, list):
                    sub = [x for x in v if ds_low in json.dumps(x, ensure_ascii=False).lower()]
                    if sub:
                        out[k] = sub[:lim]
                continue
            if query:
                if _match_query(k, query):
                    out[k] = v[:lim] if isinstance(v, list) else v
                elif isinstance(v, list):
                    sub = [x for x in v if _match_query(json.dumps(x, ensure_ascii=False), query)]
                    if sub:
                        out[k] = sub[:lim]
                elif isinstance(v, dict):
                    sub = {sk: sv for sk, sv in v.items() if _match_query(sk + ' ' + json.dumps(sv, ensure_ascii=False), query)}
                    if sub:
                        out[k] = sub
                continue
            out[k] = v[:lim] if isinstance(v, list) else v
        return {'artifact': rel, 'keys': list(out.keys()), 'data': out}

    return {'artifact': rel, 'data': data}


def _extract_field(row, field, person_traits=None):
    if field == 'week':
        t = row.get('t')
        return int(t // 7) if isinstance(t, (int, float)) else None
    if field == 'day':
        t = row.get('t')
        return int(math.floor(t)) if isinstance(t, (int, float)) else None
    if field == 'hour_bin':
        t = row.get('t')
        if not isinstance(t, (int, float)):
            return None
        frac = t - math.floor(t)
        if frac == 0:
            return None
        h = int(round(frac * 24)) % 24
        if h < 6: return '00-05_night'
        if h < 12: return '06-11_morning'
        if h < 18: return '12-17_afternoon'
        return '18-23_evening'
    if field.startswith('trait:') and person_traits is not None:
        return (person_traits.get(row['unit']) or {}).get(field[6:])
    return row.get(field)


def _num_stats(vals):
    nums = [float(v) for v in vals if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)]
    if not nums:
        bools = [1.0 if v else 0.0 for v in vals if isinstance(v, bool)]
        if bools:
            return {'n': len(bools), 'rate': round(sum(bools) / len(bools), 4)}
        return {'n': 0}
    nums.sort()
    n = len(nums)
    mean = sum(nums) / n
    var = sum((x - mean) ** 2 for x in nums) / max(1, n - 1) if n > 1 else 0.0
    med = nums[n // 2] if n % 2 else 0.5 * (nums[n // 2 - 1] + nums[n // 2])
    return {
        'n': n, 'mean': round(mean, 4), 'std': round(math.sqrt(var), 4),
        'median': round(med, 4), 'min': round(nums[0], 4), 'max': round(nums[-1], 4),
    }


def _ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def _pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    dx = [x - mx for x in xs]
    dy = [y - my for y in ys]
    den = math.sqrt(sum(a * a for a in dx) * sum(b * b for b in dy))
    return (sum(a * b for a, b in zip(dx, dy)) / den) if den > 0 else None


def _spearman_ci(xs, ys, n_boot=300, seed=42):
    r = _pearson(_ranks(xs), _ranks(ys))
    if r is None:
        return None, None
    rng = random.Random(seed)
    n = len(xs)
    boots = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        br = _pearson(_ranks([xs[i] for i in idx]), _ranks([ys[i] for i in idx]))
        if br is not None:
            boots.append(br)
    boots.sort()
    ci = [round(boots[int(0.025 * len(boots))], 4), round(boots[int(0.975 * len(boots))], 4)] if len(boots) >= 20 else None
    return round(r, 4), ci


def _load_person_traits(dataset):
    traits = {}
    for r in load.events(dataset, kind='person'):
        t = dict(r.get('traits') or {})
        for k, v in r.items():
            if k not in schema.CORE and k != 'traits':
                t[k] = v
        traits[r['unit']] = t
    return traits


def analyze_dataset(dataset, mode='schema', source='events', kind=None, behavior=None, construct=None,
                    field_filters=None, text_query=None, min_t=None, max_t=None,
                    group_by=None, value_field=None, metric_x=None, metric_y=None, limit=25):
    """Run safe, zero-dependency ad-hoc analysis on any built Schema v2 dataset.

    Modes:
      - schema: inspect kinds, behaviors, constructs, extra keys, person traits, time span, sample values
      - filter: filter rows (events/enactments/asks) and return count + sample rows
      - aggregate: group rows by any field (including week, day, hour_bin, trait:<k>) and summarize stats
      - correlate: person-level Spearman & Pearson correlation between two metrics (e.g. 'behavior:steps', 'measure:stress', 'enactment_rate', 'answer_rate', 'trait:age')
    """
    if mode == 'schema':
        kinds = collections.Counter()
        behaviors = collections.Counter()
        constructs = collections.Counter()
        acts = collections.Counter()
        relations = collections.Counter()
        extra_keys = collections.defaultdict(set)
        trait_keys = set()
        units = set()
        t_min, t_max, has_frac = None, None, False
        for r in load.events(dataset):
            k = r['kind']
            kinds[k] += 1
            units.add(r['unit'])
            t = r.get('t')
            if isinstance(t, (int, float)):
                t_min = t if t_min is None else min(t_min, t)
                t_max = t if t_max is None else max(t_max, t)
                if t != math.floor(t):
                    has_frac = True
            for fk in r:
                if fk not in schema.CORE:
                    extra_keys[k].add(fk)
            if r.get('behavior'): behaviors[r['behavior']] += 1
            if r.get('construct'): constructs[r['construct']] += 1
            if r.get('act'): acts[r['act']] += 1
            if r.get('relation'): relations[r['relation']] += 1
            if k == 'person' and isinstance(r.get('traits'), dict):
                trait_keys.update(r['traits'].keys())
        return {
            'dataset': dataset, 'units': len(units), 'total_rows': sum(kinds.values()),
            't_range_days': [round(t_min, 3), round(t_max, 3)] if t_min is not None else None,
            'has_subday_timestamps': has_frac,
            'kinds': dict(kinds),
            'behaviors': dict(behaviors.most_common(30)),
            'constructs': dict(constructs.most_common(30)),
            'dialogue_acts': dict(acts.most_common(20)),
            'edge_relations': dict(relations.most_common(20)),
            'person_traits': sorted(trait_keys),
            'fields_by_kind': {k: sorted(v) for k, v in extra_keys.items()},
        }

    # Build source stream: raw events, derived enactments, or derived asks
    if source == 'enactments':
        rows = load.enactments(dataset)
    elif source == 'asks':
        rows = load.asks(dataset)
    else:
        rows = load.events(dataset, kind=kind)

    person_traits = _load_person_traits(dataset) if (
        (group_by and str(group_by).startswith('trait:'))
        or (metric_x and str(metric_x).startswith('trait:'))
        or (metric_y and str(metric_y).startswith('trait:'))
        or any(str(k).startswith('trait:') for k in (field_filters or {}))
    ) else None

    def _iter_filtered():
        for r in rows:
            if behavior and r.get('behavior') != behavior:
                continue
            if construct and r.get('construct') != construct:
                continue
            t = r.get('t')
            if min_t is not None and (not isinstance(t, (int, float)) or t < min_t):
                continue
            if max_t is not None and (not isinstance(t, (int, float)) or t > max_t):
                continue
            if field_filters:
                ok = True
                for fk, fv in field_filters.items():
                    val = _extract_field(r, fk, person_traits)
                    if isinstance(fv, dict):
                        if 'min' in fv and (not isinstance(val, (int, float)) or val < fv['min']): ok = False
                        if 'max' in fv and (not isinstance(val, (int, float)) or val > fv['max']): ok = False
                        if 'in' in fv and val not in fv['in']: ok = False
                    elif val != fv:
                        ok = False
                    if not ok:
                        break
                if not ok:
                    continue
            if text_query and not _match_query(json.dumps(r, ensure_ascii=False), text_query):
                continue
            yield r

    if mode == 'filter':
        lim = max(1, min(int(limit or 25), 50))
        total = 0
        units = set()
        sample = []
        for r in _iter_filtered():
            total += 1
            units.add(r['unit'])
            if len(sample) < lim:
                sample.append(r)
        return {'dataset': dataset, 'source': source, 'matched_rows': total, 'matched_units': len(units), 'sample': sample}

    if mode == 'aggregate':
        vfield = value_field or ('enacted' if source == 'enactments' else ('answered' if source == 'asks' else 'value'))
        groups = collections.defaultdict(list)
        g_units = collections.defaultdict(set)
        for r in _iter_filtered():
            gk = _extract_field(r, group_by, person_traits) if group_by else 'ALL'
            gk_str = 'null' if gk is None else str(gk)
            g_units[gk_str].add(r['unit'])
            val = _extract_field(r, vfield, person_traits)
            if val is not None:
                groups[gk_str].append(val)
        lim = max(1, min(int(limit or 30), 100))
        out = []
        for gk_str in sorted(g_units, key=lambda k: (-len(g_units[k]), k))[:lim]:
            out.append({
                'group': gk_str,
                'n_units': len(g_units[gk_str]),
                'stats': _num_stats(groups[gk_str]),
            })
        return {'dataset': dataset, 'source': source, 'group_by': group_by or 'ALL', 'value_field': vfield, 'groups': out}

    if mode == 'correlate':
        if not metric_x or not metric_y:
            raise ValueError('correlate mode requires metric_x and metric_y (e.g. "measure:stress", "behavior:steps", "enactment_rate", "answer_rate", "trait:ace_score")')
        def _person_metric(spec):
            if spec == 'enactment_rate':
                by_u = collections.defaultdict(list)
                for e in load.enactments(dataset):
                    by_u[e['unit']].append(1.0 if e['enacted'] else 0.0)
                return {u: sum(vs) / len(vs) for u, vs in by_u.items() if vs}
            if spec == 'answer_rate':
                by_u = collections.defaultdict(list)
                for a in load.asks(dataset):
                    by_u[a['unit']].append(1.0 if a['answered'] else 0.0)
                return {u: sum(vs) / len(vs) for u, vs in by_u.items() if vs}
            if spec.startswith('trait:'):
                tk = spec[6:]
                tr = person_traits or _load_person_traits(dataset)
                out = {}
                for u, d in tr.items():
                    v = d.get(tk)
                    if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v):
                        out[u] = float(v)
                return out
            if ':' in spec:
                prefix, target = spec.split(':', 1)
                by_u = collections.defaultdict(list)
                for r in load.events(dataset, kind=prefix):
                    key_match = (r.get('behavior') == target) if prefix == 'behavior' else (
                        (r.get('construct') == target) if prefix == 'measure' else (r.get('outcome') == target)
                    )
                    if key_match:
                        v = r.get('value')
                        if isinstance(v, bool):
                            by_u[r['unit']].append(1.0 if v else 0.0)
                        elif isinstance(v, (int, float)) and math.isfinite(v):
                            by_u[r['unit']].append(float(v))
                return {u: sum(vs) / len(vs) for u, vs in by_u.items() if vs}
            raise ValueError(f'Unsupported metric spec {spec!r}. Use behavior:<name>, measure:<name>, trait:<name>, enactment_rate, or answer_rate.')

        mx = _person_metric(metric_x)
        my = _person_metric(metric_y)
        common = sorted(set(mx) & set(my))
        if len(common) < 5:
            return {'dataset': dataset, 'metric_x': metric_x, 'metric_y': metric_y, 'n_units': len(common), 'error': 'Fewer than 5 overlapping units'}
        xs = [mx[u] for u in common]
        ys = [my[u] for u in common]
        rho, ci = _spearman_ci(xs, ys)
        r_p = _pearson(xs, ys)
        return {
            'dataset': dataset, 'metric_x': metric_x, 'metric_y': metric_y, 'n_units': len(common),
            'spearman_rho': rho, 'spearman_ci95': ci,
            'pearson_r': round(r_p, 4) if r_p is not None else None,
            'x_stats': _num_stats(xs), 'y_stats': _num_stats(ys),
        }

    raise ValueError(f'Unknown mode {mode!r}. Choose from: schema, filter, aggregate, correlate')
