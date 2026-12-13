"""behavior-benchmarks v3.0: Harmonized longitudinal behavioral data + AI-native product engineering kit."""
from .schema import SCHEMA_VERSION, KINDS, CORE, REQUIRED, ev, check
from .derive import enactments, asks, split_of, by_unit, intention_class
from .load import names, catalog, card, events, sample_events, load_df, summary, commercial_ok, export_parquet, evidence_pack
from .analytics import search_interventions, get_coaching_insights, query_results, analyze_dataset, list_result_artifacts
from .research import get_design_evidence, compare_mechanisms, search_literature, search_open_datasets, record_evidence
from .simulator import simulate_cohort, compare_policies, TOPOLOGIES, POLICIES
from .eval_coach import get_scenarios, evaluate_transcript, SCENARIOS
from .scaffold import scaffold_adapter

__version__ = '3.0.0'
__all__ = [
    '__version__', 'SCHEMA_VERSION', 'KINDS', 'CORE', 'REQUIRED', 'ev', 'check',
    'enactments', 'asks', 'split_of', 'by_unit', 'intention_class',
    'names', 'catalog', 'card', 'events', 'sample_events', 'load_df', 'summary',
    'commercial_ok', 'export_parquet', 'evidence_pack', 'scaffold_adapter',
    'search_interventions', 'get_coaching_insights', 'query_results', 'analyze_dataset', 'list_result_artifacts',
    'get_design_evidence', 'compare_mechanisms', 'search_literature', 'search_open_datasets', 'record_evidence',
    'simulate_cohort', 'compare_policies', 'TOPOLOGIES', 'POLICIES',
    'get_scenarios', 'evaluate_transcript', 'SCENARIOS',
]
