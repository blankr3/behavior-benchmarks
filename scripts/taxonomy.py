"""One vocabulary across datasets (the MSeg step: reconcile labels, don't stack them).
Every native code a dataset uses is mapped here; nothing is mapped anywhere else."""

# What the behavior is. Extend as datasets arrive; keep the top level coarse so domains can be compared.
BEHAVIORS = {
    'physical_activity.steps': 'steps walked (sensor)',
    'physical_activity.walk_after_prompt': 'steps in a window after a prompt (sensor)',
    'diet.calories': 'energy intake logged',
    'study.time': 'time spent studying',
    'sleep.bedtime': 'time going to bed',
}

# Scales: construct -> what it means. Instruments are recorded per row.
CONSTRUCTS = {
    'intention_strength': 'how strongly the person intends to act',
    'self_efficacy': 'confidence in being able to act despite barriers',
    'habit_automaticity': 'how automatically the behavior starts on cue (SRBAI, SRHI)',
    'motivation_autonomy': 'how self-determined the reasons are (BREQ relative autonomy)',
    'stage_of_change': 'transtheoretical stage, 1 precontemplation .. 5 maintenance',
    'positive_affect': 'PANAS positive affect', 'negative_affect': 'PANAS negative affect',
    'anxiety': 'state anxiety (STAI)', 'conscientiousness': 'Big Five conscientiousness',
    'distress': 'self-rated emotional distress', 'activity_level': 'self-reported physical activity (IPAQ MET-minutes)',
}
STAGES = {'Precontemplation': 1, 'Contemplation': 2, 'Preparation': 3, 'Action': 4, 'Maintenance': 5}

# What a helper does in a turn: five shared acts, from motivational-interviewing coding (MITI/MISC) at a coarse level.
ACTS = ('question', 'reflection', 'advice_or_information', 'affirmation', 'other')
CROSSWALK = {
    'annomi': {'question': 'question', 'reflection': 'reflection', 'therapist_input': 'advice_or_information', 'other': 'other'},
    'esconv': {'Question': 'question', 'Restatement or Paraphrasing': 'reflection', 'Reflection of feelings': 'reflection',
               'Providing Suggestions': 'advice_or_information', 'Information': 'advice_or_information',
               'Affirmation and Reassurance': 'affirmation', 'Self-disclosure': 'other', 'Others': 'other'},
    'uic': {'set_question': 'question', 'propositional_question': 'question', 'inform': 'advice_or_information',
            'directives': 'advice_or_information', 'feedback': 'affirmation', 'salutation': 'other', 'thanking': 'other',
            'answer': 'advice_or_information', 'commissives': 'other'}}
# Acts a source's coding scheme cannot produce: a 0% share there is not a finding.
CANNOT_CODE = {'annomi': {'affirmation'}, 'uic': {'reflection'}}

DOMAIN = {'heartsteps': 'physical activity', 'lifesnaps': 'physical activity', 'uic': 'health coaching',
          'annomi': 'counselling', 'esconv': 'emotional support'}

# Terms adapters add (TAXONOMY in scripts/adapters/<name>.py), merged here so there is still one vocabulary to read.
def _adapter_terms(key):
    import importlib, os
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'adapters'); out = {}
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.py') and not f.startswith('_'):
            out.update(getattr(importlib.import_module('adapters.' + f[:-3]), 'TAXONOMY', {}).get(key, {}))
    return out

def all_behaviors(): return {**BEHAVIORS, **_adapter_terms('behaviors')}
def all_constructs(): return {**CONSTRUCTS, **_adapter_terms('constructs')}
def domain_of(ds):
    if ds in DOMAIN: return DOMAIN[ds]
    import importlib; return importlib.import_module('adapters.' + ds).META['domain']

def cannot_code(ds):
    """Acts a dataset's coding scheme cannot produce (central list, else the adapter's META['cannot_code'])."""
    if ds in CANNOT_CODE: return set(CANNOT_CODE[ds])
    import importlib
    try: return set(importlib.import_module('adapters.' + ds).META.get('cannot_code', []))
    except ModuleNotFoundError: return set()

def all_crosswalks(): return {**CROSSWALK, **{k: v for k, v in _adapter_crosswalks().items()}}

def _adapter_crosswalks():
    import importlib, os
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'adapters'); out = {}
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.py') and not f.startswith('_'):
            cw = getattr(importlib.import_module('adapters.' + f[:-3]), 'TAXONOMY', {}).get('crosswalk', {})
            if cw: out[f[:-3]] = cw
    return out
