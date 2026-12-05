"""Raw public files -> one format. Run with python -I (the inputs are downloaded data).

data/<dataset>/decision_points.jsonl  one row per decision point of a prompt trial:
  dataset, person, point, day, available, sent (null when not randomized), option, answered, outcome, outcome_before
data/<dataset>/turns.jsonl            one row per turn of a coded conversation:
  dataset, conversation, turn, speaker (helper | client), text, quality (high | low), codes {coder: label}
data/<dataset>/people.jsonl           person-level measures, where the dataset has them
"""
import csv, json, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); RAW, OUT = os.path.join(R, 'raw'), os.path.join(R, 'data')
b = lambda v: None if v in ('', 'NA') else v == 'TRUE' or v == 'True'
f = lambda v: None if v in ('', 'NA') else float(v)

def write(ds, name, rows):
    os.makedirs(os.path.join(OUT, ds), exist_ok=True)
    with open(os.path.join(OUT, ds, name), 'w') as o:
        for r in rows: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(ds, name, len(rows))

def heartsteps():
    rows = []
    for r in csv.DictReader(open(os.path.join(RAW, 'heartsteps', 'suggestions.csv'))):
        av = b(r['avail']); sent = b(r['send'])
        opt = 'active' if b(r['send.active']) else 'sedentary' if b(r['send.sedentary']) else None
        rows.append({'dataset': 'heartsteps', 'person': int(r['user.index']), 'point': int(r['decision.index']), 'day': int(r['decision.index']) // 5,
                     'available': av, 'sent': sent if av else None, 'option': opt, 'answered': r['response'] in ('good', 'bad') if sent else None,
                     'answer': r['response'] or None, 'outcome': f(r['jbsteps30']), 'outcome_before': f(r['jbsteps30pre']),
                     'outcome_name': 'steps in the 30 minutes after (Jawbone)', 'p_send': 0.6})
    write('heartsteps', 'decision_points.jsonl', rows)
    keep = ('age', 'gender', 'consc', 'selfeff.intake', 'selfeff.exit', 'metmins.intake', 'metmins.exit', 'totaldays')
    write('heartsteps', 'people.jsonl', [{'dataset': 'heartsteps', 'person': int(r['user.index']), **{k: r.get(k) or None for k in keep}}
                                         for r in csv.DictReader(open(os.path.join(RAW, 'heartsteps', 'users.csv')))])

def annomi():
    turns = {}
    for r in csv.DictReader(open(os.path.join(RAW, 'annomi', 'AnnoMI-full.csv'))):
        k = (int(r['transcript_id']), int(r['utterance_id']))
        t = turns.setdefault(k, {'dataset': 'annomi', 'conversation': k[0], 'turn': k[1], 'speaker': 'helper' if r['interlocutor'] == 'therapist' else 'client',
                                 'text': r['utterance_text'], 'quality': r['mi_quality'], 'topic': r['topic'], 'codes': {}})
        t['codes'][r['annotator_id']] = r['main_therapist_behaviour'] if r['interlocutor'] == 'therapist' else r['client_talk_type']
    write('annomi', 'turns.jsonl', [turns[k] for k in sorted(turns)])

def esconv():
    rows, convs = [], []
    for c, x in enumerate(json.load(open(os.path.join(RAW, 'esconv', 'ESConv.json')))):
        for t, u in enumerate(x['dialog']):
            st = u.get('annotation', {}).get('strategy')
            rows.append({'dataset': 'esconv', 'conversation': c, 'turn': t, 'speaker': 'helper' if u['speaker'] == 'supporter' else 'client',
                         'text': u['content'].strip(), 'codes': {'crowd': st} if st else {},
                         'client_feedback': u.get('annotation', {}).get('feedback')})
        sv = x.get('survey_score', {}).get('seeker', {})
        n = lambda k: int(sv[k]) if str(sv.get(k, '')).isdigit() else None
        convs.append({'dataset': 'esconv', 'conversation': c, 'problem': x.get('problem_type'), 'emotion': x.get('emotion_type'),
                      'distress_before': n('initial_emotion_intensity'), 'distress_after': n('final_emotion_intensity'),
                      'rated_empathy': n('empathy'), 'rated_relevance': n('relevance')})
    write('esconv', 'turns.jsonl', rows); write('esconv', 'conversations.jsonl', convs)

def iso(t):
    """The source mixes '2019-06-03 10:16:29' and '2019/8/1 11:43'; return one form, or None."""
    from datetime import datetime
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y/%m/%d %H:%M'):
        try: return datetime.strptime(t.strip(), fmt).strftime('%Y-%m-%d %H:%M:%S')
        except ValueError: pass
    return None

def uic():
    import glob, re
    base = glob.glob(os.path.join(RAW, 'uic', 'virtualcoachdata-*', 'raw_with_predicted_labels'))[0]
    rows = []
    for path in sorted(glob.glob(os.path.join(base, 'patient*.csv')), key=lambda p: int(re.findall(r'\d+', os.path.basename(p))[0])):
        pid = int(re.findall(r'\d+', os.path.basename(path))[0])
        for t, r in enumerate(csv.DictReader(open(path, errors='replace'))):
            rows.append({'dataset': 'uic', 'conversation': pid, 'turn': t, 'speaker': 'helper' if r['speaker'] == 'Coach' else 'client',
                         'text': r['utterance'], 'time': iso(r['time']),
                         'codes': {k: v for k, v in (('human_stage', r['stage']), ('model_phase', r['phases']), ('model_act', r['act'])) if v}})
    write('uic', 'turns.jsonl', rows)

def rai(r):
    """BREQ relative autonomy index: -3 amotivation -2 external -1 introjected +2 identified +3 intrinsic (Markland & Tobin 2004)."""
    try:
        return -3 * float(r['breq_amotivation']) - 2 * float(r['breq_external_regulation']) - float(r['breq_introjected_regulation']) \
               + 2 * float(r['breq_identified_regulation']) + 3 * float(r['breq_intrinsic_regulation'])
    except (ValueError, KeyError):
        return None

def lifesnaps():
    """One row per person-day. Self-report = the day's short survey (mood, place) or the day's step goal."""
    from datetime import date
    src = os.path.join(RAW, 'lifesnaps', 'unz', 'rais_anonymized', 'csv_rais_anonymized', 'daily_fitbit_sema_df_unprocessed.csv')
    MOOD = ['ALERT', 'HAPPY', 'NEUTRAL', 'RESTED/RELAXED', 'SAD', 'TENSE/ANXIOUS', 'TIRED']
    PLACE = ['ENTERTAINMENT', 'GYM', 'HOME', 'HOME_OFFICE', 'OTHER', 'OUTDOORS', 'TRANSIT', 'WORK/SCHOOL']
    R = list(csv.DictReader(open(src)))
    ids = {i: n + 1 for n, i in enumerate(sorted({r['id'] for r in R}))}  # short person numbers instead of database ids
    first = {}
    for r in R: first[r['id']] = min(first.get(r['id'], r['date']), r['date'])
    rows = []
    for r in sorted(R, key=lambda r: (ids[r['id']], r['date'])):
        mood = [m.lower() for m in MOOD if r[m] == '1.0']; place = [m.lower() for m in PLACE if r[m] == '1.0']
        surveyed = any(r[m] != '' for m in MOOD + PLACE)
        goal = None if r['step_goal'] in ('', 'NO_GOAL') else [f(r['min_goal']), f(r['max_goal'])]
        steps = f(r['steps'])
        rows.append({'dataset': 'lifesnaps', 'person': ids[r['id']], 'day': r['date'],
                     'day_index': (date.fromisoformat(r['date']) - date.fromisoformat(first[r['id']])).days,
                     'any_report': surveyed or r['step_goal'] != '', 'mood': mood if surveyed else None, 'place': place if surveyed else None,
                     'step_goal': goal, 'no_goal_today': r['step_goal'] == 'NO_GOAL', 'steps': steps,
                     'goal_met': None if goal is None or steps is None or not goal[0] else steps >= goal[0],
                     'gender': r['gender'] or None, 'age': r['age'] or None})
    write('lifesnaps', 'days.jsonl', rows)
    # scored surveys (intake and later rounds), same person numbers; people only in surveys get new numbers after the rest
    sd = os.path.join(RAW, 'lifesnaps', 'unz', 'rais_anonymized', 'scored_surveys')
    nxt = max(ids.values()) + 1; M = []
    SPEC = {'breq': [('motivation_autonomy', 'BREQ-2 relative autonomy', lambda r: rai(r))],
            'ttm': [('stage_of_change', 'TTM stage (1-5)', lambda r: {'Precontemplation': 1, 'Contemplation': 2, 'Preparation': 3, 'Action': 4, 'Maintenance': 5}.get(r['stage']))],
            'panas': [('positive_affect', 'PANAS', lambda r: f(r['positive_affect_score'])), ('negative_affect', 'PANAS', lambda r: f(r['negative_affect_score']))],
            'stai': [('anxiety', 'STAI', lambda r: f(r['stai_stress']))],
            'personality': [('conscientiousness', 'IPIP Big Five', lambda r: f(r['conscientiousness']))]}
    for name, spec in SPEC.items():
        for r in csv.DictReader(open(os.path.join(sd, name + '.csv'))):
            if r['user_id'] not in ids: ids[r['user_id']] = nxt; nxt += 1
            for construct, instrument, get in spec:
                v = get(r)
                if v is not None:
                    M.append({'dataset': 'lifesnaps', 'person': ids[r['user_id']], 'date': r['submitdate'], 'construct': construct, 'instrument': instrument, 'value': v})
    write('lifesnaps', 'measures.jsonl', M)

if __name__ == '__main__':
    for n in sys.argv[1:] or ('heartsteps', 'annomi', 'esconv', 'uic', 'lifesnaps'): globals()[n]()
