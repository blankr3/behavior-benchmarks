"""Unified loader shim — canonical implementation lives in behavior_benchmarks/load.py."""
import os, sys

_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _R not in sys.path:
    sys.path.insert(0, _R)

from behavior_benchmarks.load import (  # noqa: F401,E402
    R, D, commercial_ok, catalog, names, card, events, enactments, asks, summary, export_parquet,
)

if __name__ == '__main__':
    for n in sys.argv[1:] or names():
        print(n, summary(n))
