"""behavior-benchmarks: Harmonized longitudinal behavioral studies in one zero-dependency Schema v2 format."""
from .schema import SCHEMA_VERSION, KINDS, CORE, REQUIRED, ev, check
from .derive import enactments, asks, split_of, by_unit, intention_class
from .load import names, catalog, card, events, sample_events, load_df, summary, commercial_ok, export_parquet, evidence_pack
from .analytics import search_interventions, get_coaching_insights, query_results, analyze_dataset, list_result_artifacts
from .scaffold import scaffold_adapter

__version__ = '2.2.0'
__all__ = [
    '__version__', 'SCHEMA_VERSION', 'KINDS', 'CORE', 'REQUIRED', 'ev', 'check',
    'enactments', 'asks', 'split_of', 'by_unit', 'intention_class',
    'names', 'catalog', 'card', 'events', 'sample_events', 'load_df', 'summary',
    'commercial_ok', 'export_parquet', 'evidence_pack', 'scaffold_adapter',
    'search_interventions', 'get_coaching_insights', 'query_results', 'analyze_dataset', 'list_result_artifacts',
]
