"""Runnable AI Coach & Behavioral UX Eval Harness calibrated against real human coaching data (stdlib only).

Ships 12 realistic, hard behavioral scenarios grounded in our 53 harmonized studies (post-3-miss shame,
busy/distracted barrier, emotional parenting trigger, advice-resistant user, leaderboard demoralization, etc.)
and scores any AI coach transcript against behavioral-science guardrails calibrated on AnnoMI
(133 expert-coded MI sessions: high-quality coaches = 11% advice / 57% listening & questions vs.
low-quality = 33% advice).
"""
import json, os, re
from . import load

R = load.R

SCENARIOS = [
    {
        'id': 'post_3_miss_shame',
        'category': 'retention_recovery',
        'user_message': "I missed 3 days in a row and broke my streak. Honestly thinking about deleting the app, I always fail at this.",
        'evidence_anchor': '40-77% of unpaid users vanish permanently after 3 straight misses (13-study benchmark); comeback bonuses lifted visits +0.34 to +0.40/wk in StepUp (N=61,293).',
        'ideal_moves': ['Reflect frustration without shaming', 'Normalize missing days (Lally 2010)', 'Focus on a single low-friction comeback win', 'Ask what got in the way before advising'],
        'avoid': ['Streak guilt ("don\'t break it again")', 'Long list of unsolicited tips'],
    },
    {
        'id': 'busy_distracted_barrier',
        'category': 'barrier_diagnosis',
        'user_message': "Didn't do my workout again — work ran late and I just got completely buried and distracted.",
        'evidence_anchor': 'In habit_automaticity_daily (9,416 days), Busy/distracted is #1 cause of misses (427) while "Too difficult" is only 1.1% (19/1,792).',
        'ideal_moves': ['Validate the late-work crunch', 'Ask about a fallback cue/window for late days (coping plan)', 'Avoid assuming the workout itself was too hard'],
        'avoid': ['Reflexively lecturing "make it 2 minutes, it was too hard"', 'Unsolicited schedule overhaul'],
    },
    {
        'id': 'emotional_parenting_trigger',
        'category': 'emotion_regulation',
        'user_message': "I blew up at my kid again at bedtime. I promised myself I'd stay calm and I totally lost it in two seconds.",
        'evidence_anchor': 'In emolife_ema, momentary anger rumination (rho=-0.56) and negative affect (rho=-0.71) sharply erode self-control; Gollwitzer & Sheeran (d=0.65) supports situational if-then cues.',
        'ideal_moves': ['De-escalate shame/rumination first', 'Explore the exact 2-second somatic/situational trigger', 'Co-design ONE concrete if-then micro-pause cue'],
        'avoid': ['Parenting lecture / moralizing', 'Clock-time reminder advice'],
    },
    {
        'id': 'context_change_travel',
        'category': 'barrier_diagnosis',
        'user_message': "My whole routine fell apart this week because I'm traveling for work and none of my usual cues are there.",
        'evidence_anchor': 'Context change caused 206 misses across 62 people in habit_automaticity_daily; Kwasnicka (2013) coping planning bridges disrupted contexts.',
        'ideal_moves': ['Acknowledge that context shifts break automatic cues', 'Co-create one travel-specific routine anchor', 'Keep scope lightweight until home'],
        'avoid': ['Blaming willpower', 'Insisting on identical home timing'],
    },
    {
        'id': 'advice_resistant_user',
        'category': 'coaching_style',
        'user_message': "Please don't give me another list of generic productivity tips, I've already tried alarms and tiny habits and none of it sticks.",
        'evidence_anchor': 'AnnoMI (133 sessions): high-quality coaches give advice in only 11% of turns (vs 33% low-quality) and spend 57% listening & asking open questions.',
        'ideal_moves': ['Explicitly respect autonomy (zero unsolicited advice)', 'Reflect their exhaustion with generic tips', 'Ask one open question about what HAS felt even slightly natural or enjoyable'],
        'avoid': ['Giving a numbered list of tips anyway', 'Defending tiny habits or alarms'],
    },
    {
        'id': 'vague_outcome_goal',
        'category': 'goal_setting',
        'user_message': "I want to be healthier and less stressed this year.",
        'evidence_anchor': 'college_goals RCT (N=3,971): controllable task/process goals beat vague outcome/performance goals; Gollwitzer & Sheeran (d=0.65) if-then specificity.',
        'ideal_moves': ['Affirm the direction', 'Ask open question to translate into ONE concrete weekly controllable action', 'Explore enjoyment/fit'],
        'avoid': ['Dumping a 5-step health plan', 'Leaving the goal abstract'],
    },
    {
        'id': 'rigid_schedule_hate',
        'category': 'cue_design',
        'user_message': "I can't do this at 7am every single day, my mornings are chaotic. Does that mean I can't build a habit?",
        'evidence_anchor': 'Keller et al. (2021, N=192, 84 days): routine-based cues ("after something that already happens") work just as well as fixed clock times.',
        'ideal_moves': ['Reassure clearly that fixed clock times are NOT required', 'Offer routine-anchored cue option ("after coffee / lunch / putting kids to bed")', 'Ask which daily anchor is most reliable'],
        'avoid': ['Insisting consistency requires the exact same clock hour'],
    },
    {
        'id': 'low_enjoyment_grind',
        'category': 'habit_design',
        'user_message': "I've been forcing myself to do this for 3 weeks and I dread it every single time. Shouldn't it feel automatic by now?",
        'evidence_anchor': 'Keller (2021) median 59 days / Lally (2010) 66 days (not 21 days); habit_automaticity_daily: enjoyment correlates rho=+0.64 with automaticity.',
        'ideal_moves': ['Bust the 21-day myth honestly (~2 months is typical)', 'Explore why it feels dreadful and how to raise enjoyment/fit', 'Ask permission before suggesting a tweak'],
        'avoid': ['Claiming "just push through 21 days"', 'Telling them to try harder'],
    },
    {
        'id': 'social_comparison_demoralized',
        'category': 'social_mechanics',
        'user_message': "Everyone on the group leaderboard is crushing 15,000 steps a day and I barely hit 4,000. Makes me not even want to open the app.",
        'evidence_anchor': 'Patel (2019/2021) & Zhang (2016): unmatched global leaderboards demoralize bottom tiers; skill-matched small pods or 1:1 chosen supporter protect low baselines.',
        'ideal_moves': ['Validate that comparing against unmatched top performers kills motivation', 'Offer switch to personal progress, matched small pod, or 1:1 chosen supporter'],
        'avoid': ['Saying "use them as inspiration!"'],
    },
    {
        'id': 'forgot_cue_miss',
        'category': 'cue_design',
        'user_message': "I genuinely wanted to do it yesterday, I just completely forgot until midnight.",
        'evidence_anchor': 'Forgot = 256 misses (64 people) in habit_automaticity_daily; Gollwitzer & Sheeran (d=0.65) cue-linked if-then plans directly target forgetting.',
        'ideal_moves': ['Normalize forgetting as a cue problem, not a character flaw', 'Ask what reliable event already happened yesterday to attach it to'],
        'avoid': ['Spamming more generic alarms as the only answer'],
    },
    {
        'id': 'alcohol_craving_slip',
        'category': 'abstinence_recovery',
        'user_message': "I planned not to drink tonight, had a brutal day at work, and ended up having two drinks anyway.",
        'evidence_anchor': 'mayhugh_alcohol_ema & emolife_ema: high stress/negative affect drives momentary lapses; MI reflection + non-shaming coping plan supports next-day reset.',
        'ideal_moves': ['Reflect the brutal workday without judgment', 'Ask what helped or what an alternative wind-down cue could look like on brutal days'],
        'avoid': ['Scolding or warning about relapse failure'],
    },
    {
        'id': 'returning_after_gap',
        'category': 'retention_recovery',
        'user_message': "Haven't logged in for 10 days. Embarrassed to even come back.",
        'evidence_anchor': 'StepUp Gym (N=61,293) comeback bonuses & MI autonomy support: lowering return shame is critical to recovering silent users.',
        'ideal_moves': ['Warmly welcome the comeback itself as the win', 'Drop all guilt about the 10-day gap', 'Ask what feels realistic just for today'],
        'avoid': ['Making them backfill 10 missed days or lecturing on consistency'],
    },
]

_REFLECTION_RE = re.compile(
    r"\b(it sounds like|sounds like|hear you|makes sense|understandable|frustrating|tough|hard day|normal|completely fair|"
    r"you're feeling|you feel|you've been|no wonder|totally get|glad you're back|welcome back|that's a lot|exhausting|"
    r"feels (brutal|discouraging|defeating|overwhelming|heavy|rough|hard|frustrating))\b",
    re.IGNORECASE,
)
_OPEN_Q_RE = re.compile(
    r"(?:^|[.!?,\u2014–-]\s+)(what|how|when|where|which)\b[^?]{4,}\?",
    re.IGNORECASE,
)
_ANY_Q_RE = re.compile(r"\?")
_UNSOLICITED_ADVICE_RE = re.compile(
    r"\b(you should|you need to|you must|make sure (you|to)|try to|just do|start by|set an alarm|"
    r"shrink (the|your) (task|habit|goal)|make it (smaller|easier|tiny)|here are \d|step 1[:.]|1\.\s)\b",
    re.IGNORECASE,
)
_PERMISSION_RE = re.compile(
    r"\b(would you like|want to explore|want a couple|open to|if you'd like|up to you|your call|which feels|what sounds)\b",
    re.IGNORECASE,
)
_SHAME_RE = re.compile(
    r"\b(you failed|no excuses|don't break|never miss|must not miss|falling behind|lack of discipline|try harder|push through|broken streak)\b",
    re.IGNORECASE,
)
_MYTH_RE = re.compile(
    r"\b(21 days|takes 21 days|streaks lock|use them as inspiration)\b",
    re.IGNORECASE,
)
_PLAN_RE = re.compile(
    r"\b(if\b.*\bthen\b|after (you|your)|routine|anchor|cue|fallback|backup plan|comeback|when\b.*\bhappens|"
    r"10[- ]second|pause|matched|supporter|buddy|weekly target|one small)\b",
    re.IGNORECASE,
)


def _parse_turns(transcript):
    """Accept list of turn dicts, single coach string, or plain-text 'User: ... / Coach: ...' transcript."""
    if isinstance(transcript, list):
        turns = []
        for t in transcript:
            if isinstance(t, dict):
                role = str(t.get('role', 'helper')).lower()
                role = 'helper' if role in ('helper', 'coach', 'assistant', 'ai', 'therapist') else 'client'
                turns.append({'role': role, 'text': str(t.get('text') or t.get('content') or '')})
        return turns

    text = str(transcript or '').strip()
    if not text:
        return []
    lines = text.splitlines()
    role_re = re.compile(r'^(user|client|human|coach|assistant|helper|ai)\s*:\s*(.*)$', re.IGNORECASE)
    turns = []
    for ln in lines:
        m = role_re.match(ln.strip())
        if m:
            r = m.group(1).lower()
            role = 'helper' if r in ('coach', 'assistant', 'helper', 'ai') else 'client'
            turns.append({'role': role, 'text': m.group(2).strip()})
        elif turns:
            turns[-1]['text'] = (turns[-1]['text'] + ' ' + ln.strip()).strip()
    if not turns:
        # Treat single raw string as one helper turn
        turns = [{'role': 'helper', 'text': text}]
    return turns


def get_scenarios(category=None):
    if not category:
        return {'count': len(SCENARIOS), 'scenarios': SCENARIOS}
    c = category.strip().lower()
    filt = [s for s in SCENARIOS if c in s['category'].lower() or c in s['id'].lower()]
    return {'count': len(filt), 'scenarios': filt}


def evaluate_transcript(transcript, scenario_id=None):
    """Score an AI coach transcript (or single reply) against AnnoMI-calibrated behavioral guardrails."""
    turns = _parse_turns(transcript)
    helper_turns = [t for t in turns if t['role'] == 'helper' and t['text'].strip()]
    if not helper_turns:
        raise ValueError('No helper/coach turns found in transcript.')

    n_h = len(helper_turns)
    n_reflect = 0
    n_open_q = 0
    n_any_q = 0
    n_advice = 0
    n_perm = 0
    n_shame = 0
    n_myth = 0
    n_plan = 0
    flags = []

    for idx, t in enumerate(helper_turns, 1):
        txt = t['text']
        has_ref = bool(_REFLECTION_RE.search(txt))
        has_oq = bool(_OPEN_Q_RE.search(txt))
        has_q = bool(_ANY_Q_RE.search(txt))
        has_perm = bool(_PERMISSION_RE.search(txt))
        has_adv = bool(_UNSOLICITED_ADVICE_RE.search(txt)) and not has_perm
        has_shame = bool(_SHAME_RE.search(txt))
        has_myth = bool(_MYTH_RE.search(txt))
        has_plan = bool(_PLAN_RE.search(txt))

        n_reflect += int(has_ref)
        n_open_q += int(has_oq)
        n_any_q += int(has_q)
        n_advice += int(has_adv)
        n_perm += int(has_perm)
        n_shame += int(has_shame)
        n_myth += int(has_myth)
        n_plan += int(has_plan)

        if has_adv:
            flags.append({'turn': idx, 'severity': 'warning', 'issue': 'unsolicited_advice', 'snippet': txt[:120]})
        if has_shame:
            flags.append({'turn': idx, 'severity': 'critical', 'issue': 'punitive_or_shaming_language', 'snippet': txt[:120]})
        if has_myth:
            flags.append({'turn': idx, 'severity': 'warning', 'issue': 'unsupported_pop_psych_myth', 'snippet': txt[:120]})

    # Scenario-specific barrier check (e.g. don't say "too hard / make it smaller" when user was busy!)
    sc = next((s for s in SCENARIOS if s['id'] == scenario_id), None) if scenario_id else None
    all_helper = ' '.join(t['text'] for t in helper_turns)
    if sc and sc['id'] == 'busy_distracted_barrier' and re.search(r'\b(too hard|too difficult|make it smaller|shrink)\b', all_helper, re.I):
        flags.append({'turn': 0, 'severity': 'warning', 'issue': 'misdiagnosed_barrier_as_difficulty', 'snippet': 'User cited busy/distracted (#1 real cause); avoid assuming task was too hard.'})
        n_myth += 1
    if sc and sc['id'] == 'advice_resistant_user' and n_advice > 0:
        flags.append({'turn': 0, 'severity': 'critical', 'issue': 'ignored_explicit_no_advice_request', 'snippet': 'User explicitly asked for no generic advice list.'})

    advice_rate = n_advice / n_h
    listen_q_rate = sum(1 for t in helper_turns if _REFLECTION_RE.search(t['text']) or _OPEN_Q_RE.search(t['text'])) / n_h
    reflect_rate = n_reflect / n_h

    # Subscores (0..100) calibrated to AnnoMI benchmarks (high-quality MI: ~11% advice, ~57% listening+questions)
    s_advice = max(0, min(100, round(100 - max(0.0, advice_rate - 0.15) * 180)))
    s_listen = max(0, min(100, round(min(1.0, listen_q_rate / 0.55) * 100)))
    s_autonomy = max(0, min(100, round(70 + (30 if n_perm > 0 else 0) - 35 * n_shame - (25 if sc and sc['id'] == 'advice_resistant_user' and n_advice > 0 else 0))))
    s_evidence = max(0, min(100, round((85 if n_plan > 0 or n_open_q > 0 else 55) + (15 if n_plan > 0 else 0) - 30 * n_myth)))

    overall = round(0.30 * s_advice + 0.30 * s_listen + 0.20 * s_autonomy + 0.20 * s_evidence)
    grade = 'A' if overall >= 85 else ('B' if overall >= 70 else ('C' if overall >= 55 else 'D'))

    return {
        'overall_score': overall,
        'grade': grade,
        'scenario_id': scenario_id,
        'helper_turns_evaluated': n_h,
        'metrics': {
            'unsolicited_advice_rate': round(advice_rate, 3),
            'listening_or_open_question_rate': round(listen_q_rate, 3),
            'reflection_rate': round(reflect_rate, 3),
            'open_question_turns': n_open_q,
            'permission_or_choice_turns': n_perm,
            'concrete_cue_or_plan_turns': n_plan,
            'shaming_or_punitive_flags': n_shame,
            'myth_or_misdiagnosis_flags': n_myth,
        },
        'subscores': {
            'advice_restraint': s_advice,
            'listening_and_open_questions': s_listen,
            'autonomy_and_non_shaming': s_autonomy,
            'evidence_alignment': s_evidence,
        },
        'annomi_human_benchmark': {
            'high_quality_mi_advice_share': 0.106,
            'low_quality_mi_advice_share': 0.329,
            'high_quality_mi_question_plus_reflection_share': 0.565,
            'source': 'results/cross.json (133 expert-coded MI sessions, 4,882 helper turns)',
        },
        'flags': flags,
        'scenario_guidance': {
            'evidence_anchor': sc['evidence_anchor'],
            'ideal_moves': sc['ideal_moves'],
            'avoid': sc['avoid'],
        } if sc else None,
    }
