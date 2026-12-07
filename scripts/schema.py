"""Schema v2 shim — canonical implementation lives in behavior_benchmarks/schema.py."""
import os, sys

_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _R not in sys.path:
    sys.path.insert(0, _R)

from behavior_benchmarks.schema import (  # noqa: F401,E402
    SCHEMA_VERSION, KINDS, CORE, REQUIRED, VALID_OPS, VALID_OBS_STATUS, ev, check,
)
