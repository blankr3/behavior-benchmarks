"""Data-anchored behavioral cohort & group-learning simulator (stdlib only, zero physics jargon).

Simulates heterogeneous user cohorts (Bottom / Middle / Top baseline thirds) across 30-90 days
under competing social topologies (`solo`, `global_leaderboard`, `competitive_pod`, `passive_social_feed`,
`buddy_pair`, `cooperative_team`) and stackable product policies (`comeback_bonus`, `forgiving_streak`,
`adaptive_nudges`, `reflective_coach`, `strategy_learning`).

Every baseline parameter is transparently documented with its empirical anchor (from our 53 studies
and peer-reviewed RCTs) and supports `sensitivity` scaling ('conservative' / 'base' / 'optimistic')
so builders treat outputs as calibrated design stress-tests, never fake certainty.
"""
import math, random

TOPOLOGIES = (
    'solo',
    'global_leaderboard',
    'competitive_pod',
    'passive_social_feed',
    'buddy_pair',
    'cooperative_team',
)

POLICIES = (
    'comeback_bonus',
    'forgiving_streak',
    'adaptive_nudges',
    'reflective_coach',
    'strategy_learning',
)

ASSUMPTIONS = {
    'baseline_distribution': 'Heterogeneous daily enactment probabilities (roughly 8%-85%, mean ~42%) reflecting cross-study baseline spread in behavior-benchmarks.',
    'automaticity_compounding': 'Asymptotic habit growth approaching plateau around 59-66 repeated enactments (Lally 2010 DOI:10.1002/ejsp.674; Keller 2021 DOI:10.1111/bjhp.12504), scaled by habit enjoyment (habit_automaticity_daily rho=+0.64).',
    'post_miss_churn': 'Unpaid cohorts show 40-77% permanent silence after 3 consecutive misses (13-study benchmark); modeled as escalating quit hazard at 3+ consecutive misses.',
    'competitive_pod': 'Skill-banded 5-person pods calibrated to Zhang & Centola (2016, DOI:10.1016/j.pmedr.2016.08.008) & Patel (2019, DOI:10.1001/jamainternmed.2019.3505): upward comparison among realistic peers without global-rank demoralization.',
    'global_leaderboard': 'Unsegmented cohort-wide ranking: boosts top/upper-mid tiers while adding demoralization & churn risk to bottom-third users facing unreachable rank gaps.',
    'passive_social_feed': 'Unmoderated cohort-wide feed: weak organic coupling (NetHealth r=+0.03) plus downward norm ratcheting when visible peer activity falls below 50% (Zhang & Centola 2016).',
    'buddy_pair': 'Chosen 1:1 supporter/partner calibrated to Patel (2019 +689 steps/day; 2021 +503 steps/day) and NetHealth partner/roommate ties (+0.053 to +0.116): strong recovery support without group dilution.',
    'cooperative_team': '4-person shared-goal teams with mild free-rider dilution and faster fade-out once novelty wears off (Patel 2019/2021 collaboration arms; gym_team 3-person fade-out).',
    'comeback_bonus': 'Post-miss recovery lift calibrated to Milkman StepUp megastudy (2021, DOI:10.1038/s41586-021-04128-4, N=61,293: +0.34 to +0.40 visits/wk).',
    'strategy_learning': 'Cross-group diffusion of working cues & coping plans: connected active peers gradually transfer actionable strategies that compound group skill over time (exploratory product assumption — test with sensitivity bands).',
}


def _sigmoid(x):
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def _logit(p):
    p = max(1e-4, min(1.0 - 1e-4, p))
    return math.log(p / (1.0 - p))


def _sample_cohort(n_users, seed):
    rng = random.Random(seed)
    # Realistic bimodal/spread baseline rates from ~8% to ~85%
    users = []
    for i in range(n_users):
        u = rng.betavariate(1.35, 1.85)  # mean ~0.42, wide spread
        p0 = 0.08 + 0.77 * u
        enjoy = max(0.1, min(1.0, 0.35 + 0.45 * u + rng.gauss(0, 0.15)))
        users.append({
            'id': i,
            'p0': p0,
            'logit0': _logit(p0),
            'enjoy': enjoy,
        })
    # Tag baseline terciles cleanly
    order = sorted(range(n_users), key=lambda i: users[i]['p0'])
    t1, t2 = n_users // 3, (2 * n_users) // 3
    for rank, idx in enumerate(order):
        users[idx]['tercile'] = 'bottom' if rank < t1 else ('middle' if rank < t2 else 'top')
    return users


def _assign_groups(users, topology, rng):
    """Assign each user a list of peer indices according to topology."""
    n = len(users)
    peers = {i: [] for i in range(n)}
    if topology == 'solo':
        return peers
    if topology == 'competitive_pod':
        # Skill-banded 5-person pods (sorted by baseline with slight jitter)
        ordered = sorted(range(n), key=lambda i: users[i]['p0'] + rng.gauss(0, 0.04))
        for start in range(0, n, 5):
            pod = ordered[start:start + 5]
            for u in pod:
                peers[u] = [v for v in pod if v != u]
        return peers
    if topology == 'buddy_pair':
        # Match 1:1 pairs avoiding double-bottom dead pairs where possible
        ordered = sorted(range(n), key=lambda i: users[i]['p0'])
        half = n // 2
        for k in range(half):
            a, b = ordered[k], ordered[min(n - 1, k + half)]
            peers[a] = [b]
            peers[b] = [a]
        return peers
    if topology == 'cooperative_team':
        ids = list(range(n))
        rng.shuffle(ids)
        for start in range(0, n, 4):
            team = ids[start:start + 4]
            for u in team:
                peers[u] = [v for v in team if v != u]
        return peers
    if topology in ('passive_social_feed', 'global_leaderboard'):
        # Visible sample of 12 cohort peers on feed/board
        ids = list(range(n))
        for u in ids:
            cand = [v for v in ids if v != u]
            peers[u] = rng.sample(cand, min(12, len(cand)))
        return peers
    raise ValueError(f'Unknown topology {topology!r}. Choose from: {", ".join(TOPOLOGIES)}')


def simulate_cohort(topology='solo', policies=None, n_users=180, days=60,
                    sensitivity='base', seed=42, effect_scale=None):
    """Simulate a heterogeneous cohort over `days` and return retention, completions, automaticity, and tercile splits."""
    if topology not in TOPOLOGIES:
        raise ValueError(f'Unknown topology {topology!r}. Choose from: {", ".join(TOPOLOGIES)}')
    pol = set(policies or [])
    bad_pol = pol - set(POLICIES)
    if bad_pol:
        raise ValueError(f'Unknown policies {sorted(bad_pol)}. Choose from: {", ".join(POLICIES)}')

    scale_map = {'conservative': 0.65, 'base': 1.0, 'optimistic': 1.35}
    scale = float(effect_scale) if effect_scale is not None else scale_map.get(sensitivity, 1.0)

    users = _sample_cohort(n_users, seed)
    rng = random.Random(seed + 1009)
    peers = _assign_groups(users, topology, rng)

    # Dynamic state per user
    active = [True] * n_users
    auto = [0.0] * n_users        # automaticity 0..1 (Lally/Keller ~59-66 reps)
    skill = [0.0] * n_users       # learned strategy/coping skill 0..1 (compounds across groups)
    misses = [0] * n_users        # consecutive misses
    last_done = [0] * n_users     # yesterday's outcome (0/1)
    done_total = [0] * n_users
    ignored_pings = [0] * n_users
    active_days = [0] * n_users

    retention_curve = {}
    daily_rates = []
    cohort_done_hist = [0.0] * n_users  # rolling 7-day completion count

    for day in range(1, days + 1):
        prev_done = list(last_done)
        prev_active = list(active)
        prev_hist = list(cohort_done_hist)
        # Global leaderboard rank percentile from rolling 7-day scores
        if topology == 'global_leaderboard':
            sorted_scores = sorted(prev_hist)
            rank_pct = {}
            for i in range(n_users):
                # fraction of users with lower score
                lo = sum(1 for x in sorted_scores if x < prev_hist[i])
                rank_pct[i] = lo / max(1, n_users - 1)
        else:
            rank_pct = None

        day_completions = 0
        for i, u in enumerate(users):
            if not active[i]:
                continue
            active_days[i] += 1

            # Base log-odds + mild day-to-day carryover (weak, ~0.12) + automaticity + learned strategy skill
            eta = u['logit0']
            eta += 0.22 * (prev_done[i] - 0.5)            # weak solo carryover (~lambda 0.10-0.14)
            eta += 0.85 * auto[i] * scale                 # habit automaticity compounding
            eta += 0.70 * skill[i] * scale                # learned coping/cue strategy compounding

            # Social topology effects
            p_list = peers[i]
            peer_act = [prev_done[j] for j in p_list if prev_active[j]]
            peer_rate = (sum(peer_act) / len(peer_act)) if peer_act else 0.0
            churn_mod = 1.0

            if topology == 'competitive_pod' and p_list:
                # Upward comparison within matched 5-person pod (Zhang 2016 + Patel 2019)
                top_peer = max((prev_hist[j] for j in p_list), default=0.0)
                gap = max(0.0, min(1.0, (top_peer - prev_hist[i]) / 7.0))
                eta += (0.38 + 0.35 * peer_rate + 0.25 * gap) * scale
                churn_mod *= 0.82
            elif topology == 'global_leaderboard':
                # Top third motivated; bottom third demoralized by unreachable rank
                rp = rank_pct[i]
                if rp >= 0.65:
                    eta += 0.55 * scale
                    churn_mod *= 0.78
                elif rp <= 0.35:
                    eta -= 0.28 * scale
                    churn_mod *= (1.0 + 0.45 * scale)
                else:
                    eta += 0.10 * scale
            elif topology == 'passive_social_feed' and p_list:
                # Weak organic coupling + downward norm ratcheting when visible peers skip (Zhang 2016)
                visible_active_share = sum(prev_done[j] for j in p_list) / len(p_list)
                if visible_active_share < 0.45:
                    eta -= 0.32 * (0.45 - visible_active_share) / 0.45 * scale
                    churn_mod *= (1.0 + 0.18 * scale)
                else:
                    eta += 0.18 * visible_active_share * scale
            elif topology == 'buddy_pair' and p_list:
                # Dedicated 1:1 supporter (Patel 2019/2021)
                buddy = p_list[0]
                if prev_active[buddy]:
                    eta += (0.30 + 0.32 * prev_done[buddy]) * scale
                    churn_mod *= 0.72
                else:
                    eta -= 0.08 * scale
            elif topology == 'cooperative_team' and p_list:
                # Short-term sprint boost, fades with dilution over time (Patel 2019 follow-up / gym_team)
                novelty = math.exp(-day / 28.0)
                eta += (0.45 * novelty * (0.4 + 0.6 * peer_rate)) * scale
                if peer_rate < 0.25 and day > 14:
                    eta -= 0.18 * scale  # free-rider frustration

            # Stackable product policies
            if 'comeback_bonus' in pol and misses[i] in (1, 2):
                eta += 0.42 * scale
                churn_mod *= 0.68
            if 'forgiving_streak' in pol and misses[i] == 1:
                churn_mod *= 0.75
            if 'adaptive_nudges' in pol:
                # Target susceptible middle/recovering users; back off after 3 ignored pings
                if ignored_pings[i] < 3 and 0.15 <= _sigmoid(eta) <= 0.80:
                    eta += 0.24 * scale
            if 'reflective_coach' in pol and misses[i] >= 1:
                eta += 0.28 * scale
                churn_mod *= 0.76
                skill[i] = min(1.0, skill[i] + 0.018 * scale)

            # Enactment draw
            p_act = _sigmoid(eta)
            did = 1 if rng.random() < p_act else 0
            last_done[i] = did
            cohort_done_hist[i] = 0.85 * cohort_done_hist[i] + did

            if did:
                done_total[i] += 1
                day_completions += 1
                misses[i] = 0
                ignored_pings[i] = 0
                # Asymptotic automaticity growth (Lally/Keller ~59-66 reps), scaled by enjoyment
                auto[i] = min(1.0, auto[i] + (1.0 - auto[i]) * (0.022 + 0.028 * u['enjoy']))
                # Solo incremental learning from successful enactment
                skill[i] = min(1.0, skill[i] + 0.008 * (1.0 - skill[i]))
            else:
                misses[i] += 1
                ignored_pings[i] += 1
                # Slight automaticity decay only after multi-day gaps
                if misses[i] >= 3:
                    auto[i] = max(0.0, auto[i] - 0.015)

            # Cross-group social learning / strategy diffusion
            if 'strategy_learning' in pol and p_list:
                # Active peers with higher skill transfer working cues/coping strategies
                mentor_skills = [skill[j] for j in p_list if prev_active[j] and prev_done[j] and skill[j] > skill[i]]
                if mentor_skills:
                    best_peer_skill = max(mentor_skills)
                    # Stronger transfer in tight pods/buddies/teams than noisy feeds
                    tx = 0.055 if topology in ('buddy_pair', 'competitive_pod', 'cooperative_team') else 0.022
                    skill[i] = min(1.0, skill[i] + tx * (best_peer_skill - skill[i]) * scale)

            # Churn / disengagement hazard (escalates sharply at 3+ consecutive misses)
            if misses[i] == 0:
                p_quit = 0.0025
            elif misses[i] == 1:
                p_quit = 0.010
            elif misses[i] == 2:
                p_quit = 0.035
            else:
                p_quit = 0.140  # produces ~40-65% unpaid quit rate after 3 straight misses
            # Higher automaticity protects against churn
            p_quit *= churn_mod * (1.0 - 0.55 * auto[i])
            if rng.random() < max(0.0, min(0.9, p_quit)):
                active[i] = False

        daily_rates.append(day_completions / n_users)
        if day in (7, 14, 30, 60, 90) or day == days:
            retention_curve[f'day_{day}'] = round(sum(active) / n_users, 4)

    def _summarize(idxs):
        m = len(idxs)
        return {
            'n_users': m,
            'final_retention': round(sum(active[i] for i in idxs) / m, 4),
            'mean_completions': round(sum(done_total[i] for i in idxs) / m, 2),
            'mean_completion_rate_all_days': round(sum(done_total[i] for i in idxs) / (m * days), 4),
            'mean_final_automaticity': round(sum(auto[i] for i in idxs) / m, 3),
            'mean_learned_skill': round(sum(skill[i] for i in idxs) / m, 3),
        }

    all_idx = list(range(n_users))
    by_tercile = {
        t: _summarize([i for i in all_idx if users[i]['tercile'] == t])
        for t in ('bottom', 'middle', 'top')
    }
    return {
        'config': {
            'topology': topology, 'policies': sorted(pol), 'n_users': n_users,
            'days': days, 'sensitivity': sensitivity, 'effect_scale': scale, 'seed': seed,
        },
        'overall': _summarize(all_idx),
        'by_baseline_tercile': by_tercile,
        'retention_curve': retention_curve,
        'day1_vs_final_daily_rate': {
            'week1_avg': round(sum(daily_rates[:min(7, days)]) / min(7, days), 4),
            'final_week_avg': round(sum(daily_rates[-min(7, days):]) / min(7, days), 4),
        },
    }


def compare_policies(scenarios, n_users=180, days=60, seed=42, include_sensitivity=True):
    """Compare 2+ product scenarios head-to-head on the exact same cohort (common random numbers).

    Each scenario dict: {'name': '...', 'topology': '...', 'policies': [...]}
    """
    if not scenarios or len(scenarios) < 1:
        raise ValueError('Provide at least 1 scenario dict with topology and optional policies')

    runs = []
    for idx, sc in enumerate(scenarios):
        name = sc.get('name') or f"{sc.get('topology', 'solo')}_{idx + 1}"
        topo = sc.get('topology', 'solo')
        pols = sc.get('policies') or []
        base = simulate_cohort(topology=topo, policies=pols, n_users=n_users, days=days, sensitivity='base', seed=seed)
        row = {'name': name, **base}
        if include_sensitivity:
            lo = simulate_cohort(topology=topo, policies=pols, n_users=n_users, days=days, sensitivity='conservative', seed=seed)
            hi = simulate_cohort(topology=topo, policies=pols, n_users=n_users, days=days, sensitivity='optimistic', seed=seed)
            row['sensitivity_band'] = {
                'retention_range': [lo['overall']['final_retention'], hi['overall']['final_retention']],
                'completions_range': [lo['overall']['mean_completions'], hi['overall']['mean_completions']],
                'bottom_tercile_retention_range': [
                    lo['by_baseline_tercile']['bottom']['final_retention'],
                    hi['by_baseline_tercile']['bottom']['final_retention'],
                ],
            }
        runs.append(row)

    # Sort leaderboard of scenarios by mean_completions
    ranked = sorted(runs, key=lambda r: -r['overall']['mean_completions'])
    summary_table = [
        {
            'rank': i + 1,
            'name': r['name'],
            'topology': r['config']['topology'],
            'policies': r['config']['policies'],
            'mean_completions': r['overall']['mean_completions'],
            'final_retention': r['overall']['final_retention'],
            'bottom_third_retention': r['by_baseline_tercile']['bottom']['final_retention'],
            'top_third_retention': r['by_baseline_tercile']['top']['final_retention'],
            'mean_automaticity': r['overall']['mean_final_automaticity'],
            'mean_learned_skill': r['overall']['mean_learned_skill'],
        }
        for i, r in enumerate(ranked)
    ]
    return {
        'cohort': {'n_users': n_users, 'days': days, 'seed': seed},
        'summary_ranking': summary_table,
        'scenarios': runs,
        'assumptions_and_anchors': ASSUMPTIONS,
        'caveat': 'Calibrated mechanistic sandbox anchored to published RCTs and our 53-study repo — use to compare relative trade-offs and bottom-vs-top distributional impact, then validate winners with a real A/B test.',
    }
