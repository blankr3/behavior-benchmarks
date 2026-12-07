"""Minimal example: plug any study (e.g. a 3-column check-in CSV) into the 8-kind schema and fingerprint it.
Run:  python3 -I examples/plug_in_study.py
"""
import os, random, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(R, 'scripts'))
import fingerprint, schema

def simulate_checkin_study(n_people=40, n_days=42, seed=7):
    """Generates a tiny synthetic check-in dataset (strong person differences, weak day-to-day coupling)."""
    rng = random.Random(seed)
    rows = []
    for p in range(n_people):
        lean = rng.uniform(0.25, 0.85)  # each person's steady baseline propensity
        prev = int(rng.random() < lean)
        for day in range(n_days):
            prob = min(0.95, max(0.05, lean + (0.06 if prev else -0.06)))
            ans = rng.random() < prob
            prev = int(ans)
            rows.append(schema.ev('demo_checkins', 'physical activity', f'p{p}', day, day, 'report',
                                  asked_by='app', answered=ans, within='same day'))
    return rows

if __name__ == '__main__':
    events = simulate_checkin_study()
    res = fingerprint.analyze(events, name='demo_checkins')
    print(fingerprint.format_report(res))
