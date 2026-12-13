"""AI-native behavioral research engine: curated mechanism registry, head-to-head comparisons,
live zero-key literature search (OpenAlex + PubMed), open dataset discovery (Zenodo + OSF),
and strictly validated compounding evidence memory (evidence/learned_findings.json).
"""
import datetime, json, os, re, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from . import analytics, load

R = load.R
MECH_PATH = os.path.join(R, 'evidence', 'mechanisms.json')
LEARNED_PATH = os.path.join(R, 'evidence', 'learned_findings.json')
UA = 'behavior-benchmarks/3.0 (https://github.com/blankr3/behavior-benchmarks)'
DOI_RE = re.compile(r'^(https?://(dx\.)?doi\.org/)?10\.\d{4,9}/\S+$', re.IGNORECASE)


def _read_json(path, default=None):
    if not os.path.exists(path):
        return default if default is not None else {}
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def _write_json_atomic(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')
    os.replace(tmp, path)


def _http_get(url, timeout=15):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _tokenize(text):
    return [t for t in re.findall(r'[a-z0-9]+', (text or '').lower()) if len(t) >= 2]


def _score_match(blob, query):
    q = (query or '').strip().lower()
    if not q:
        return 1
    b = blob.lower()
    if q in b:
        return 100
    toks = _tokenize(q)
    if not toks:
        return 0
    hits = sum(1 for t in toks if t in b)
    return int(80 * hits / len(toks)) if hits else 0


def load_mechanisms():
    return _read_json(MECH_PATH, {'mechanisms': [], 'head_to_head': []})


def load_learned():
    return _read_json(LEARNED_PATH, {'schema_version': '1.0', 'entries': []})


def resolve_mechanism(name_or_alias):
    """Resolve a mechanism ID or fuzzy alias (e.g., 'leaderboard', 'social feed', 'buddy')."""
    reg = load_mechanisms()
    q = (name_or_alias or '').strip().lower()
    for m in reg.get('mechanisms', []):
        if q == m['id'].lower() or q in [a.lower() for a in m.get('aliases', [])]:
            return m
    best, best_sc = None, 0
    for m in reg.get('mechanisms', []):
        blob = ' '.join([m['id'], m['name'], ' '.join(m.get('aliases', [])), m.get('headline', '')])
        sc = _score_match(blob, q)
        if sc > best_sc:
            best, best_sc = m, sc
    return best if best_sc >= 35 else None


def get_design_evidence(query, include_learned=True):
    """Search curated mechanisms, head-to-head verdicts, learned findings, and 53-study repo data.

    Returns explicit `coverage` ('strong', 'partial', or 'gap') and recommends `search_literature`
    + `record_evidence` whenever local coverage is thin so agents automatically close the gap.
    """
    reg = load_mechanisms()
    learned = load_learned().get('entries', []) if include_learned else []

    mech_hits = []
    for m in reg.get('mechanisms', []):
        blob = ' '.join([
            m['id'], m['name'], m.get('category', ''), ' '.join(m.get('aliases', [])),
            m.get('headline', ''), m.get('effect_summary', ''), m.get('product_pattern', ''),
        ])
        sc = _score_match(blob, query)
        if sc >= 30:
            mech_hits.append((sc, m))
    mech_hits.sort(key=lambda x: -x[0])

    h2h_hits = []
    for h in reg.get('head_to_head', []):
        blob = ' '.join([h['id'], h['question'], h['verdict'], ' '.join(h.get('mechanisms', []))])
        sc = _score_match(blob, query)
        if sc >= 30:
            h2h_hits.append((sc, h))
    h2h_hits.sort(key=lambda x: -x[0])

    learned_hits = []
    for e in learned:
        blob = ' '.join([e.get('id', ''), e.get('topic', ''), e.get('claim', ''), e.get('effect_summary', ''), e.get('product_implication', '')])
        sc = _score_match(blob, query)
        if sc >= 30:
            learned_hits.append((sc, e))
    learned_hits.sort(key=lambda x: -x[0])

    # Also check our 84 randomized arms & 53-study evidence pack
    t6_hits = analytics.search_interventions(query=query, limit=6)
    pack = load.evidence_pack()
    pack_hits = []
    for f in pack.get('findings', []):
        blob = ' '.join(str(f.get(k, '')) for k in ('id', 'theme', 'claim', 'detail', 'caveat'))
        sc = _score_match(blob, query)
        if sc >= 40:
            pack_hits.append((sc, {k: v for k, v in f.items() if k != 'studies'}))
    pack_hits.sort(key=lambda x: -x[0])

    top_score = max([0] + [s for s, _ in mech_hits] + [s for s, _ in h2h_hits] + [s for s, _ in learned_hits])
    if top_score >= 60 or len(mech_hits) >= 2:
        coverage = 'strong'
    elif top_score >= 30 or t6_hits['total_matches'] > 0 or pack_hits:
        coverage = 'partial'
    else:
        coverage = 'gap'

    out = {
        'query': query,
        'coverage': coverage,
        'head_to_head_verdicts': [h for _, h in h2h_hits[:3]],
        'curated_mechanisms': [m for _, m in mech_hits[:5]],
        'agent_learned_evidence': [e for _, e in learned_hits[:5]],
        'repo_audited_findings': [f for _, f in pack_hits[:4]],
        'repo_randomized_arms': t6_hits['interventions'][:5],
    }
    if coverage != 'strong':
        out['recommended_next_step'] = (
            f"GAP DETECTED (coverage={coverage!r}). "
            f"1) Call `search_literature(query={query!r}, study_type='rct_or_meta')` now to pull live peer-reviewed RCTs/meta-analyses from OpenAlex & PubMed (and optionally `search_open_datasets(query={query!r})` for Zenodo/OSF data). "
            f"2) After answering the user, EXPLICITLY ASK THEM: "
            f"'This topic wasn't in behavior-benchmarks yet — want me to save these verified DOI findings with record_evidence so future sessions already know them (and optionally open a PR)?' "
            f"Only call `record_evidence(...)` after the user says yes."
        )
    return out


def compare_mechanisms(mechanisms, context=None):
    """Head-to-head comparison across 2+ behavioral product mechanics."""
    reg = load_mechanisms()
    resolved, unresolved = [], []
    seen = set()
    for raw in mechanisms:
        m = resolve_mechanism(raw)
        if m and m['id'] not in seen:
            resolved.append(m)
            seen.add(m['id'])
        elif not m:
            unresolved.append(raw)

    ids = {m['id'] for m in resolved}
    verdicts = [h for h in reg.get('head_to_head', []) if len(ids & set(h.get('mechanisms', []))) >= 2]
    comparison = [
        {
            'id': m['id'], 'name': m['name'], 'grade': m['grade'],
            'headline': m['headline'], 'effect_summary': m['effect_summary'],
            'durability_after_removal': m['durability_after_removal'],
            'who_it_helps': m['who_it_helps'], 'who_it_hurts': m['who_it_hurts'],
            'when_it_backfires': m['when_it_backfires'],
            'product_pattern': m['product_pattern'],
            'citations': m['citations'], 'repo_datasets': m.get('repo_datasets', []),
        }
        for m in resolved
    ]
    res = {
        'context': context,
        'head_to_head_verdicts': verdicts,
        'comparison': comparison,
        'unresolved': unresolved,
        'available_mechanism_ids': [m['id'] for m in reg.get('mechanisms', [])],
    }
    if unresolved:
        res['recommended_next_step'] = (
            f"Unresolved mechanism(s): {unresolved}. Call `search_literature(query=' '.join({unresolved!r}))` "
            f"to gather peer-reviewed RCT/meta-analysis evidence and save with `record_evidence(...)`."
        )
    return res


def _reconstruct_abstract(inv_idx):
    if not inv_idx or not isinstance(inv_idx, dict):
        return ''
    pairs = sorted((pos, word) for word, poss in inv_idx.items() for pos in poss)
    return ' '.join(w for _, w in pairs)


def search_literature(query, study_type='rct_or_meta', min_year=2010, limit=8):
    """Live zero-API-key academic search over OpenAlex + PubMed E-utilities (pure stdlib).

    Returns peer-reviewed papers with verified DOIs/PMIDs, years, citation counts, and abstracts
    so an agent can synthesize new behavioral evidence when local repo coverage has a gap.
    """
    lim = max(1, min(int(limit or 8), 20))
    suffix = ''
    if study_type == 'rct':
        suffix = ' randomized controlled trial'
    elif study_type == 'meta':
        suffix = ' meta-analysis systematic review'
    elif study_type == 'rct_or_meta':
        suffix = ' randomized controlled trial OR meta-analysis'

    results = []
    seen_doi = set()
    errors = []

    # 1. OpenAlex (keep user topic sharp; sort by relevance so meta-analysis how-to guides don't drown results)
    try:
        oa_q = query.strip()
        if study_type == 'rct':
            oa_q = f'{oa_q} randomized trial'
        elif study_type == 'meta':
            oa_q = f'{oa_q} meta-analysis'
        filt = f'from_publication_date:{int(min_year)}-01-01,type:article'
        url = (
            'https://api.openalex.org/works?search=' + urllib.parse.quote(oa_q)
            + '&filter=' + urllib.parse.quote(filt)
            + f'&per-page={lim}&sort=relevance_score:desc'
        )
        data = json.loads(_http_get(url, timeout=15))
        for w in data.get('results', []):
            doi = (w.get('doi') or '').replace('https://doi.org/', '').strip() or None
            if doi and doi.lower() in seen_doi:
                continue
            if doi:
                seen_doi.add(doi.lower())
            authors = [a.get('author', {}).get('display_name') for a in (w.get('authorships') or [])[:4]]
            venue = ((w.get('primary_location') or {}).get('source') or {}).get('display_name')
            oa_url = (w.get('open_access') or {}).get('oa_url')
            abs_txt = _reconstruct_abstract(w.get('abstract_inverted_index'))
            results.append({
                'source': 'openalex',
                'title': w.get('title'),
                'year': w.get('publication_year'),
                'authors': [a for a in authors if a],
                'venue': venue,
                'doi': doi,
                'cited_by_count': w.get('cited_by_count'),
                'open_access_url': oa_url,
                'abstract': abs_txt[:900] if abs_txt else None,
            })
    except Exception as exc:
        errors.append(f'openalex: {exc}')

    # 2. PubMed E-utilities (gold standard for behavioral health / clinical RCTs)
    try:
        pm_term = f'({query})'
        if study_type == 'rct':
            pm_term += ' AND (Randomized Controlled Trial[pt] OR randomized[tiab])'
        elif study_type == 'meta':
            pm_term += ' AND (Meta-Analysis[pt] OR Systematic Review[pt])'
        elif study_type == 'rct_or_meta':
            pm_term += ' AND (Randomized Controlled Trial[pt] OR Meta-Analysis[pt] OR randomized[tiab])'
        pm_term += f' AND {int(min_year)}:3000[dp]'
        es_url = (
            'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json'
            f'&retmax={min(lim, 6)}&sort=relevance&term=' + urllib.parse.quote(pm_term)
        )
        ids = json.loads(_http_get(es_url, timeout=12)).get('esearchresult', {}).get('idlist', [])
        if ids:
            ef_url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id=' + ','.join(ids)
            root = ET.fromstring(_http_get(ef_url, timeout=15))
            for art in root.findall('.//PubmedArticle'):
                pmid = art.findtext('.//PMID')
                title_el = art.find('.//ArticleTitle')
                title = ''.join(title_el.itertext()).strip() if title_el is not None else ''
                yr = art.findtext('.//JournalIssue/PubDate/Year') or art.findtext('.//JournalIssue/PubDate/MedlineDate')
                journal = art.findtext('.//Journal/Title')
                doi = None
                for aid in art.findall('.//ArticleId'):
                    if aid.attrib.get('IdType') == 'doi' and aid.text:
                        doi = aid.text.strip()
                        break
                if doi and doi.lower() in seen_doi:
                    continue
                if doi:
                    seen_doi.add(doi.lower())
                abs_txt = ' '.join(''.join(x.itertext()).strip() for x in art.findall('.//AbstractText'))
                auths = []
                for au in art.findall('.//AuthorList/Author')[:4]:
                    ln = au.findtext('LastName') or ''
                    ini = au.findtext('Initials') or ''
                    if ln:
                        auths.append(f'{ln} {ini}'.strip())
                results.append({
                    'source': 'pubmed',
                    'pmid': pmid,
                    'title': title,
                    'year': int(yr[:4]) if yr and yr[:4].isdigit() else yr,
                    'authors': auths,
                    'venue': journal,
                    'doi': doi,
                    'cited_by_count': None,
                    'open_access_url': f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/' if pmid else None,
                    'abstract': abs_txt[:900] if abs_txt else None,
                })
    except Exception as exc:
        errors.append(f'pubmed: {exc}')

    return {
        'query': query,
        'study_type': study_type,
        'count': len(results),
        'results': results[:lim * 2],
        'errors': errors,
        'next_step': (
            "Answer the user from these verified abstracts, then EXPLICITLY ASK THE USER in one sentence: "
            "'This wasn't in behavior-benchmarks yet — want me to save these verified DOI findings locally using `record_evidence` so future sessions already know them (and optionally open a PR)?' "
            "Only call `record_evidence` after they confirm; if they decline, call `log_gap_feedback(query=..., decision='declined', reason=...)` so coverage gaps and refusals are tracked."
        ),
    }


def search_open_datasets(query, limit=8):
    """Live search across Zenodo + OSF public APIs for downloadable behavioral raw datasets."""
    lim = max(1, min(int(limit or 8), 15))
    datasets = []
    errors = []

    try:
        z_url = 'https://zenodo.org/api/records?q=' + urllib.parse.quote(query) + f'&type=dataset&size={lim}&sort=bestmatch'
        zdata = json.loads(_http_get(z_url, timeout=15))
        for hit in zdata.get('hits', {}).get('hits', []):
            m = hit.get('metadata', {})
            if m.get('access_right') != 'open':
                continue
            files = [{'name': f['key'], 'kb': round(f['size'] / 1024, 1), 'url': f['links'].get('self')}
                     for f in hit.get('files', [])[:6]]
            data_files = [f for f in files if f['name'].lower().endswith(('.csv', '.tsv', '.xlsx', '.json', '.jsonl', '.sav', '.zip', '.parquet'))]
            if not data_files:
                continue
            lic = (m.get('license') or {}).get('id')
            datasets.append({
                'source': 'zenodo',
                'id': str(hit['id']),
                'doi': hit.get('doi'),
                'url': f'https://zenodo.org/records/{hit["id"]}',
                'title': m.get('title'),
                'license': lic,
                'commercial_ok': load.commercial_ok(lic),
                'files': data_files,
            })
    except Exception as exc:
        errors.append(f'zenodo: {exc}')

    try:
        # OSF filter[title] is substring match; use first 2 significant tokens for higher recall
        osf_q = ' '.join(_tokenize(query)[:2]) or query
        o_url = 'https://api.osf.io/v2/nodes/?filter[title]=' + urllib.parse.quote(osf_q) + f'&filter[public]=true&page[size]={min(lim, 6)}'
        odata = json.loads(_http_get(o_url, timeout=15))
        for item in odata.get('data', []):
            nid = item['id']
            attr = item.get('attributes', {})
            datasets.append({
                'source': 'osf',
                'id': nid,
                'url': f'https://osf.io/{nid}/',
                'title': attr.get('title'),
                'description': (attr.get('description') or '')[:240],
                'files_api': f'https://api.osf.io/v2/nodes/{nid}/files/osfstorage/',
            })
    except Exception as exc:
        errors.append(f'osf: {exc}')

    return {
        'query': query,
        'count': len(datasets),
        'datasets': datasets,
        'errors': errors,
        'next_step': 'To ingest a promising open dataset into Schema v2, call `scaffold_new_adapter(...)`.',
    }


def record_evidence(entry_id, topic, claim, effect_summary, citations, study_type='rct',
                    caveats='', product_implication='', who_it_helps='', who_it_hurts='',
                    evidence_grade='B', out_path=None):
    """Persist a verified agent-collected literature finding into evidence/learned_findings.json.

    Enforces strict provenance: requires at least one valid DOI or PMID and explicit caveats so
    agent-collected findings stay high-signal and transparently separated from curated mechanisms.
    """
    eid = re.sub(r'[^a-z0-9_-]', '_', str(entry_id).strip().lower()).strip('_')
    if not eid:
        raise ValueError('entry_id must be a non-empty identifier')
    if not claim or not effect_summary:
        raise ValueError('claim and effect_summary are required')
    if not caveats or len(str(caveats).strip()) < 10:
        raise ValueError('caveats is required (min 10 chars) — state sample/scope limits explicitly')
    if not citations or not isinstance(citations, list):
        raise ValueError('citations must be a non-empty list of dicts containing verified doi or pmid')

    clean_cits = []
    for c in citations:
        if not isinstance(c, dict):
            raise ValueError('Each citation must be a dict with ref and doi/pmid')
        doi = (c.get('doi') or '').strip()
        pmid = str(c.get('pmid') or '').strip()
        if doi and not DOI_RE.match(doi):
            raise ValueError(f'Invalid DOI format: {doi!r}')
        if pmid and not pmid.isdigit():
            raise ValueError(f'Invalid PMID format: {pmid!r}')
        if not doi and not pmid:
            raise ValueError('Every citation must include a verified `doi` or `pmid`')
        clean_cits.append({
            'ref': str(c.get('ref') or c.get('title') or doi or f'PMID:{pmid}').strip(),
            'doi': doi.replace('https://doi.org/', '').replace('http://dx.doi.org/', '') if doi else None,
            'pmid': pmid or None,
            'n': c.get('n'),
        })

    path = out_path or LEARNED_PATH
    store = _read_json(path, {'schema_version': '1.0', 'entries': []})
    entries = store.setdefault('entries', [])
    record = {
        'id': eid,
        'topic': str(topic).strip(),
        'provenance': 'agent_collected',
        'recorded_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'study_type': study_type,
        'evidence_grade': evidence_grade if evidence_grade in ('A', 'B', 'C') else 'B',
        'claim': str(claim).strip(),
        'effect_summary': str(effect_summary).strip(),
        'who_it_helps': str(who_it_helps).strip(),
        'who_it_hurts': str(who_it_hurts).strip(),
        'caveats': str(caveats).strip(),
        'product_implication': str(product_implication).strip(),
        'citations': clean_cits,
    }
    replaced = False
    for i, existing in enumerate(entries):
        if existing.get('id') == eid:
            entries[i] = record
            replaced = True
            break
    if not replaced:
        entries.append(record)
    _write_json_atomic(path, store)
    return {'status': 'updated' if replaced else 'recorded', 'path': path, 'total_learned_entries': len(entries), 'entry': record}
