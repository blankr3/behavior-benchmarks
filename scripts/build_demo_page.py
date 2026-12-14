"""Generate static GitHub Pages mirror of the A/B Proof & Playground at visuals/demo/index.html."""
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if R not in sys.path:
    sys.path.insert(0, R)

from behavior_benchmarks import eval_coach, simulator, web_ui

BAD_DRAFT = (
    "Don't be so hard on yourself! Consistency is key, so try not to break your streak again. "
    "Here are 3 quick steps: 1. Set a 7am alarm every day. 2. Shrink your habit to 2 minutes so it's easier. "
    "3. Just push through for 21 days until it becomes automatic—you've got this!"
)
GOOD_DRAFT = (
    "It sounds really discouraging to see your streak disappear after three tough days, especially when it "
    "makes you feel like you always fail at this. Missing a few days is completely normal and doesn't erase "
    "the habit progress you've already built—coming back matters far more than perfection. What got in the "
    "way over the past few days? If you'd like—and it's totally up to you—we could pick one tiny comeback "
    "step anchored right after a routine you already do daily, or we can just talk through what made this week hard first."
)


def build_static_demo(out_path=None):
    out = out_path or os.path.join(R, 'visuals', 'demo', 'index.html')
    sims = {}
    for topo in simulator.TOPOLOGIES:
        for pols in ([], ['comeback_bonus', 'forgiving_streak']):
            for sens in ('conservative', 'base', 'optimistic'):
                key = f"{topo}|{','.join(sorted(pols))}|{sens}"
                sims[key] = simulator.simulate_cohort(
                    topology=topo, policies=pols, n_users=300, days=60, sensitivity=sens, seed=42
                )
    pre = {
        'sims': sims,
        'coach_bad': eval_coach.evaluate_transcript(BAD_DRAFT, scenario_id='post_3_miss_shame'),
        'coach_good': eval_coach.evaluate_transcript(GOOD_DRAFT, scenario_id='post_3_miss_shame'),
    }
    html = web_ui.render_demo_page(live_mcp=False, precomputed_sims=pre)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    return out


if __name__ == '__main__':
    p = build_static_demo()
    print(f'Wrote {p} ({os.path.getsize(p):,} bytes)')
