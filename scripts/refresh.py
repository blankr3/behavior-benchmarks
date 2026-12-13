"""One-command refresh & drift check for audited findings and visuals (stdlib core; Playwright optional for --png).

Usage:
  python3 -I scripts/refresh.py            # rebuild evidence_pack.json, FINDINGS.md, HTML & social SVG
  python3 -I scripts/refresh.py --png      # also re-render 2x PNGs via Playwright
  python3 -I scripts/refresh.py --check    # exit 1 if any generated output drifted from source JSONs
"""
import argparse, hashlib, os, subprocess, sys

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')

TRACKED_OUTPUTS = [
    'results/evidence_pack.json',
    'FINDINGS.md',
    'visuals/findings/index.html',
    'visuals/social_coupling.svg',
]


def _snap():
    out = {}
    for rel in TRACKED_OUTPUTS:
        p = os.path.join(R, rel)
        if os.path.exists(p):
            with open(p, 'rb') as f:
                out[rel] = hashlib.sha256(f.read()).hexdigest()
        else:
            out[rel] = None
    return out


def _run(cmd):
    subprocess.run(cmd, cwd=R, check=True)


def render_board_png():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page(viewport={'width': 1280, 'height': 920}, device_scale_factor=2)
        g.goto('file://' + os.path.abspath(os.path.join(R, 'visuals', 'findings', 'index.html')))
        g.wait_for_timeout(400)
        dest = os.path.abspath(os.path.join(R, 'visuals', 'findings', 'board.png'))
        g.screenshot(path=dest)
        b.close()
    print('visuals/findings/board.png')


def main(argv=None):
    ap = argparse.ArgumentParser(description='Refresh machine-audited findings and visuals from source JSONs.')
    ap.add_argument('--png', action='store_true', help='Also re-render 2x PNGs (requires Playwright)')
    ap.add_argument('--check', action='store_true', help='Verify outputs are up to date (fails if anything changes)')
    ap.add_argument('--recompute-nethealth', action='store_true', help='Recompute nethealth network_coupling.json from raw events.jsonl')
    args = ap.parse_args(argv)

    before = _snap() if args.check else None
    py = sys.executable

    _run([py, '-I', 'scripts/benchmark/digest.py'])
    _run([py, '-I', 'scripts/benchmark/findings.py'])

    nc_cmd = [py, '-I', 'scripts/exploratory/network_coupling.py']
    if not args.recompute_nethealth:
        nc_cmd.append('--from-json')
    if args.png:
        nc_cmd.append('--png')
    _run(nc_cmd)

    if args.png:
        render_board_png()

    if args.check:
        after = _snap()
        drifted = [k for k in TRACKED_OUTPUTS if before[k] != after[k]]
        if drifted:
            print('DRIFT DETECTED — run `bb refresh --png` and commit updated files:')
            for d in drifted:
                print(' -', d)
            return 1
        print(f'UP TO DATE: all {len(TRACKED_OUTPUTS)} generated findings & visual files match source JSONs.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
