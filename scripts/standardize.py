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

if __name__ == '__main__':
    for n in sys.argv[1:] or ('heartsteps', 'annomi'): globals()[n]()
