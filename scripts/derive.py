"""Derived views shim — canonical implementation lives in behavior_benchmarks/derive.py."""
import os, sys

_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _R not in sys.path:
    sys.path.insert(0, _R)

from behavior_benchmarks.derive import (  # noqa: F401,E402
    R, D, Lazy, events, split_of, by_unit, intention_class, enactments, asks, write_splits, _asks_unknown,
)

if __name__ == '__main__':
    write_splits()
