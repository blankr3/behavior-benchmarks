"""Constrained LLM interpreter + deterministic numeric/provenance verifier over results/evidence_pack.json (stdlib only).

Design principle:
  1. Numbers and confidence tiers come EXCLUSIVELY from `scripts/digest.py` (`results/evidence_pack.json`).
  2. An LLM is used ONLY to synthesize plain-English meaning, boundaries ("what this does NOT say"),
     and product/research implications from that locked evidence pack.
  3. A deterministic post-generation verifier (`verify_interpretations`) rejects any output that:
       - cites an unknown finding ID,
       - alters or upgrades the deterministic confidence tier, or
       - introduces a number not grounded in the cited finding's evidence_pack numbers.

Usage:
  python3 -I scripts/interpret.py --dry-run                       # inspect exact prompt & schema
  python3 -I scripts/interpret.py --provider anthropic            # calls Claude API (needs ANTHROPIC_API_KEY)
  python3 -I scripts/interpret.py --provider openai               # calls OpenAI API (needs OPENAI_API_KEY)
  python3 -I scripts/interpret.py --provider gemini               # calls Gemini API (needs GEMINI_API_KEY)
  python3 -I scripts/interpret.py --verify results/interpretations.json
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import argparse, json, os, re, sys, urllib.request

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..', '..')
PACK_PATH = os.path.join(R, 'results', 'evidence_pack.json')
OUT_PATH = os.path.join(R, 'results', 'interpretations.json')

SYSTEM_PROMPT = """You are a rigorous behavioral-science & statistics editor.
You are given `evidence_pack.json`, a machine-audited digest of longitudinal behavioral datasets.
Return ONLY valid JSON matching this schema:
{
  "executive_summary": ["3 to 5 concise bullets grounded ONLY in the pack"],
  "interpretations": [
    {
      "id": "<exact finding id from evidence_pack>",
      "confidence": "<MUST copy exact confidence string from evidence_pack>",
      "plain_english": "1-2 sentences explaining what this means in plain language",
      "does_not_say": "1 sentence on the main misinterpretation to avoid",
      "implication": "1 sentence on what a researcher or product builder should do differently"
    }
  ]
}
STRICT RULES:
- Never invent, extrapolate, or alter any number. Only cite numbers present in the finding's `number`, `detail`, `caveat`, or `studies` fields.
- Never upgrade or soften a finding's `confidence` tier (`high`, `moderate`, `exploratory`, `inconclusive`).
- Do NOT introduce outside literature claims not present in `evidence_pack.json`.
"""

_NUM_RE = re.compile(r'(?<![A-Za-z0-9_])[+-]?\d+(?:\.\d+)?%?')


def _allowed_numbers(finding, include_studies=True):
    """Collect every numeric token (and rounded/percent equivalents) grounded in one finding."""
    data = {
        'claim': finding.get('claim'), 'number': finding.get('number'), 'detail': finding.get('detail'),
        'caveat': finding.get('caveat'), 'confidence_reason': finding.get('confidence_reason'),
        'k_datasets': finding.get('k_datasets'), 'n_domains': finding.get('n_domains'),
    }
    if include_studies:
        data['studies'] = finding.get('studies', [])
    blob = json.dumps(data, ensure_ascii=False)
    allowed = set()
    for tok in _NUM_RE.findall(blob):
        s = tok.lstrip('+').rstrip('%')
        try:
            v = abs(float(s))
        except ValueError:
            continue
        allowed.add(round(v, 4))
        allowed.add(round(v, 3))
        allowed.add(round(v, 2))
        allowed.add(round(v, 1))
        allowed.add(round(v))
        if v <= 1.0:
            allowed.add(round(v * 100, 1))
            allowed.add(round(v * 100))
    return allowed


def verify_interpretations(pack, interp):
    """Verify every interpretation item against the locked evidence_pack. Returns list of violation strings."""
    by_id = {f['id']: f for f in pack['findings']}
    all_allowed = set()
    for f in pack['findings']:
        all_allowed |= _allowed_numbers(f, include_studies=False)
    # Also allow corpus counts (datasets, domains, units, events, commercial_ok) & small structural integers (0, 1, 2)
    for v in pack.get('corpus', {}).values():
        if isinstance(v, (int, float)):
            all_allowed.add(float(v))
    all_allowed |= {0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 95.0}

    errors = []
    if not isinstance(interp, dict) or not isinstance(interp.get('interpretations'), list):
        return ['Top-level JSON must be an object containing an `interpretations` list.']

    seen = set()
    for item in interp['interpretations']:
        fid = item.get('id')
        if fid not in by_id:
            errors.append(f'Unknown finding id: {fid!r}')
            continue
        seen.add(fid)
        ref = by_id[fid]
        if item.get('confidence') != ref['confidence']:
            errors.append(f'{fid}: confidence mismatch (got {item.get("confidence")!r}, expected {ref["confidence"]!r})')
        allowed = _allowed_numbers(ref) | {0.0, 1.0, 2.0, 95.0}
        for field in ('plain_english', 'does_not_say', 'implication'):
            txt = item.get(field) or ''
            if not txt.strip():
                errors.append(f'{fid}: missing `{field}`')
            for tok in _NUM_RE.findall(txt):
                val = abs(float(tok.lstrip('+').rstrip('%')))
                if not any(abs(val - a) <= max(0.01, 0.002 * a) for a in allowed):
                    errors.append(f'{fid}.{field}: ungrounded number {tok!r}')

    for bullet in interp.get('executive_summary', []):
        for tok in _NUM_RE.findall(bullet):
            val = abs(float(tok.lstrip('+').rstrip('%')))
            if not any(abs(val - a) <= max(0.01, 0.002 * a) for a in all_allowed):
                errors.append(f'executive_summary: ungrounded number {tok!r}')

    missing = set(by_id) - seen
    if missing:
        errors.append(f'Missing interpretations for findings: {sorted(missing)}')
    return errors


def _call_llm(provider, model, user_payload):
    if provider == 'anthropic':
        key = os.environ.get('ANTHROPIC_API_KEY')
        if not key:
            raise SystemExit('Missing ANTHROPIC_API_KEY')
        req = urllib.request.Request(
            'https://api.anthropic.com/v1/messages',
            data=json.dumps({
                'model': model or 'claude-sonnet-4-20250514',
                'max_tokens': 4096,
                'system': SYSTEM_PROMPT,
                'messages': [{'role': 'user', 'content': user_payload}],
            }).encode('utf-8'),
            headers={'x-api-key': key, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'},
        )
        with urllib.request.urlopen(req, timeout=90) as resp:
            body = json.loads(resp.read())
        return body['content'][0]['text']

    if provider == 'openai':
        key = os.environ.get('OPENAI_API_KEY')
        if not key:
            raise SystemExit('Missing OPENAI_API_KEY')
        req = urllib.request.Request(
            'https://api.openai.com/v1/chat/completions',
            data=json.dumps({
                'model': model or 'gpt-4o-mini',
                'response_format': {'type': 'json_object'},
                'messages': [
                    {'role': 'system', 'content': SYSTEM_PROMPT},
                    {'role': 'user', 'content': user_payload},
                ],
            }).encode('utf-8'),
            headers={'Authorization': f'Bearer {key}', 'content-type': 'application/json'},
        )
        with urllib.request.urlopen(req, timeout=90) as resp:
            body = json.loads(resp.read())
        return body['choices'][0]['message']['content']

    if provider == 'gemini':
        key = os.environ.get('GEMINI_API_KEY')
        if not key:
            raise SystemExit('Missing GEMINI_API_KEY')
        m = model or 'gemini-2.5-flash'
        req = urllib.request.Request(
            f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}',
            data=json.dumps({
                'systemInstruction': {'parts': [{'text': SYSTEM_PROMPT}]},
                'contents': [{'parts': [{'text': user_payload}]}],
                'generationConfig': {'responseMimeType': 'application/json'},
            }).encode('utf-8'),
            headers={'content-type': 'application/json'},
        )
        with urllib.request.urlopen(req, timeout=90) as resp:
            body = json.loads(resp.read())
        return body['candidates'][0]['content']['parts'][0]['text']

    raise SystemExit(f'Unsupported provider: {provider}')


def _extract_json(text):
    text = text.strip()
    if text.startswith('```'):
        text = re.sub(r'^```(?:json)?\s*|\s*```$', '', text, flags=re.S)
    return json.loads(text)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Constrained LLM interpreter + numeric verifier over evidence_pack.json')
    ap.add_argument('--pack', default=PACK_PATH)
    ap.add_argument('--provider', choices=('anthropic', 'openai', 'gemini'))
    ap.add_argument('--model', default=None)
    ap.add_argument('--out', default=OUT_PATH)
    ap.add_argument('--dry-run', action='store_true', help='Print prompt summary without calling an LLM API')
    ap.add_argument('--verify', default=None, help='Verify an existing interpretations JSON against evidence_pack.json')
    args = ap.parse_args(argv)

    with open(args.pack, encoding='utf-8') as f:
        pack = json.load(f)

    if args.verify:
        with open(args.verify, encoding='utf-8') as f:
            interp = json.load(f)
        errs = verify_interpretations(pack, interp)
        if errs:
            print('VERIFICATION FAILED:')
            for e in errs:
                print(' -', e)
            raise SystemExit(1)
        print(f'VERIFIED: {len(interp["interpretations"])} interpretations match evidence_pack sha256={pack["content_sha256"]}')
        return 0

    compact = {
        'corpus': pack['corpus'], 'rubric': pack['rubric'],
        'findings': [{k: f[k] for k in ('id', 'compartment', 'theme', 'confidence', 'claim', 'number', 'detail', 'caveat')} for f in pack['findings']],
    }
    payload = json.dumps(compact, indent=2, ensure_ascii=False)
    if args.dry_run or not args.provider:
        print(f'Evidence pack: {len(pack["findings"])} findings, sha256={pack["content_sha256"]}, prompt chars={len(SYSTEM_PROMPT) + len(payload):,}')
        print('Pass --provider anthropic|openai|gemini to run constrained interpretation, or --verify <file>.')
        return 0

    raw = _call_llm(args.provider, args.model, payload)
    parsed = _extract_json(raw)
    errs = verify_interpretations(pack, parsed)
    if errs:
        print('LLM OUTPUT REJECTED BY NUMERIC/CONFIDENCE VERIFIER:')
        for e in errs:
            print(' -', e)
        raise SystemExit(1)
    parsed['evidence_pack_sha256'] = pack['content_sha256']
    parsed['provider'] = args.provider
    parsed['model'] = args.model or 'default'
    with open(args.out, 'w', encoding='utf-8') as o:
        json.dump(parsed, o, indent=2, ensure_ascii=False)
    print(f'Wrote verified interpretations -> {args.out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
