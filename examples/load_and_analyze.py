"""Minimal zero-dependency example: browse, load, compute enactments, and inspect audited findings.

Run:
  python3 -I examples/load_and_analyze.py
"""
import os, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if R not in sys.path:
    sys.path.insert(0, R)

import behavior_benchmarks as bb


def main():
    # 1. Discover datasets cleared for commercial use
    comm = bb.names(commercial_only=True)
    print(f'Built & commercial-cleared datasets ({len(comm)}): {", ".join(comm[:8])} ...')

    # 2. Inspect Schema v2 events on the Illinois Workplace Wellness RCT (CC0-1.0)
    card = bb.card('illinois_wellness')
    print(f'\nDataset: {card["name"]} ({card["domain"]}, {card["license"]}, commercial_ok={card["commercial_ok"]})')
    print('Summary:', bb.summary('illinois_wellness'))
    print('Sample person event:', bb.sample_events('illinois_wellness', kind='person', limit=1)[0])

    # 3. Compute directional abstinence enactments (op='<=', target=0) on Mayhugh Alcohol EMA
    rows = list(bb.events('mayhugh_alcohol_ema', ('intention', 'behavior')))
    en = bb.enactments(rows)
    rate = sum(x['enacted'] for x in en) / len(en)
    print(f'\nMayhugh abstinence enactments (target <= 0): {sum(x["enacted"] for x in en)}/{len(en)} ({rate:.1%})')

    # 4. Read high-confidence findings from the machine-audited evidence pack
    pack = bb.evidence_pack()
    print(f'\nHigh-confidence findings (pack sha256={pack["content_sha256"]}):')
    for f in pack['findings']:
        if f['confidence'] == 'high':
            print(f'  - {f["id"]}: {f["number"]} — {f["claim"]}')


if __name__ == '__main__':
    main()
