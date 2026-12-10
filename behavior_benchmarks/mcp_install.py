"""One-command MCP installer for Antigravity, Claude Desktop, Cursor, and Windsurf (stdlib only).

Safely merges `behavior-benchmarks` into each client's `mcpServers` JSON without touching
existing servers or requiring manual JSON editing.
"""
import json, os, platform, sys

SERVER_NAME = 'behavior-benchmarks'
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def server_entry(repo_root=None):
    root = os.path.abspath(repo_root or REPO_ROOT)
    return {
        'command': 'python3',
        'args': ['-m', 'behavior_benchmarks.mcp_server'],
        'env': {'PYTHONPATH': root},
    }


def client_config_paths(home=None):
    """Return {client_id: (config_path, detect_dir)} for supported MCP clients."""
    h = os.path.abspath(home or os.path.expanduser('~'))
    sysname = platform.system()
    if sysname == 'Darwin':
        claude_dir = os.path.join(h, 'Library', 'Application Support', 'Claude')
    elif sysname == 'Windows':
        appdata = os.environ.get('APPDATA') or os.path.join(h, 'AppData', 'Roaming')
        claude_dir = os.path.join(appdata, 'Claude')
    else:
        claude_dir = os.path.join(h, '.config', 'Claude')

    return {
        'antigravity': (os.path.join(h, '.gemini', 'config', 'mcp_config.json'), os.path.join(h, '.gemini')),
        'claude-code': (os.path.join(h, '.claude.json'), os.path.join(h, '.claude')),
        'claude-desktop': (os.path.join(claude_dir, 'claude_desktop_config.json'), claude_dir),
        'cursor': (os.path.join(h, '.cursor', 'mcp.json'), os.path.join(h, '.cursor')),
        'windsurf': (os.path.join(h, '.codeium', 'windsurf', 'mcp_config.json'), os.path.join(h, '.codeium', 'windsurf')),
    }


def _read_json(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as f:
        text = f.read().strip()
    if not text:
        return {}
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError(f'Expected JSON object in {path}')
    return data


def _write_json_atomic(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')
    os.replace(tmp, path)


def resolve_clients(client='auto', home=None):
    paths = client_config_paths(home=home)
    if client == 'all':
        return list(paths.keys())
    if client == 'auto':
        return [cid for cid, (cfg, detect) in paths.items() if os.path.exists(cfg) or os.path.isdir(detect)]
    if client not in paths:
        raise ValueError(f'Unknown client {client!r}. Choose from: auto, all, {", ".join(paths)}')
    return [client]


def status(home=None):
    paths = client_config_paths(home=home)
    out = []
    for cid, (cfg, detect) in paths.items():
        detected = os.path.exists(cfg) or os.path.isdir(detect)
        installed = False
        if os.path.exists(cfg):
            try:
                data = _read_json(cfg)
                installed = SERVER_NAME in (data.get('mcpServers') or {})
            except Exception:
                installed = False
        out.append({'client': cid, 'path': cfg, 'detected': detected, 'installed': installed})
    return out


def install(client='auto', repo_root=None, dry_run=False, home=None):
    paths = client_config_paths(home=home)
    targets = resolve_clients(client=client, home=home)
    entry = server_entry(repo_root=repo_root)
    results = []
    for cid in targets:
        cfg, _ = paths[cid]
        data = _read_json(cfg)
        servers = data.setdefault('mcpServers', {})
        if not isinstance(servers, dict):
            raise ValueError(f'mcpServers in {cfg} is not a JSON object')
        prev = servers.get(SERVER_NAME)
        action = 'unchanged' if prev == entry else ('updated' if prev is not None else 'installed')
        servers[SERVER_NAME] = entry
        if not dry_run and action != 'unchanged':
            _write_json_atomic(cfg, data)
        results.append({'client': cid, 'path': cfg, 'action': action, 'dry_run': dry_run})
    return results


def uninstall(client='auto', dry_run=False, home=None):
    paths = client_config_paths(home=home)
    targets = resolve_clients(client=client, home=home)
    results = []
    for cid in targets:
        cfg, _ = paths[cid]
        if not os.path.exists(cfg):
            results.append({'client': cid, 'path': cfg, 'action': 'not_found', 'dry_run': dry_run})
            continue
        data = _read_json(cfg)
        servers = data.get('mcpServers')
        if isinstance(servers, dict) and SERVER_NAME in servers:
            del servers[SERVER_NAME]
            if not dry_run:
                _write_json_atomic(cfg, data)
            results.append({'client': cid, 'path': cfg, 'action': 'removed', 'dry_run': dry_run})
        else:
            results.append({'client': cid, 'path': cfg, 'action': 'not_installed', 'dry_run': dry_run})
    return results
