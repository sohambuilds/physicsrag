"""
Persistent per-user learning profile store for Physics Study Buddy.
Profiles are saved as JSON files under ./user_profiles/<user_id>.json

Tracked signals:
    - name, sessions, total_questions
    - topics_studied: topic -> count
    - topic_mastery: topic -> {score, samples, last_faithfulness, last_difficulty, updated_at}
        score = exponentially-weighted moving average of faithfulness (0.0–1.0)
    - difficulty_counts: {basic, intermediate, advanced}
    - weak_topics / strong_topics (derived from mastery score, not binary faithfulness)
    - learning_pattern: calculator / conceptual / mixed
    - streak_days, longest_streak, last_active_date
    - recent_questions: list of {question, topic, difficulty, faithfulness, ts}
"""

import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

PROFILES_DIR = Path(__file__).parent / "user_profiles"
PROFILES_DIR.mkdir(exist_ok=True)

# Tunables for evaluation logic
EWMA_ALPHA = 0.4                  # weight on latest sample (0.4 = fast adapting)
MASTERY_WEAK_THRESHOLD = 0.6      # mastery below this = weak
MASTERY_STRONG_THRESHOLD = 0.85   # mastery above this (with ≥3 samples) = strong
STRUGGLE_WINDOW_MINUTES = 10      # same topic asked twice within this = struggling
STRUGGLE_MIN_HITS = 2

_DEFAULT: dict = {
    "user_id": "",
    "name": "",
    "sessions": 0,
    "total_questions": 0,
    "topics_studied": {},           # topic -> question count
    "topic_mastery": {},            # topic -> mastery record (see module docstring)
    "difficulty_counts": {          # coarse distribution across all questions
        "basic": 0,
        "intermediate": 0,
        "advanced": 0,
    },
    "weak_topics": [],
    "strong_topics": [],
    "learning_pattern": "unknown",  # calculator | conceptual | mixed
    "calc_questions": 0,
    "concept_questions": 0,
    "first_seen": "",
    "last_seen": "",
    "last_active_date": "",         # ISO date of last interaction (for streak)
    "streak_days": 0,
    "longest_streak": 0,
    "recent_questions": [],         # list of dicts: {question, topic, difficulty, faithfulness, ts}
}


# ---------------------------------------------------------------------------
# Load / Save
# ---------------------------------------------------------------------------

def load_profile(user_id: str) -> dict:
    """Load profile from disk; return a fresh default if first time.

    Older profiles without the new fields are auto-upgraded via the _DEFAULT merge.
    """
    path = PROFILES_DIR / f"{user_id.lower()}.json"
    if path.exists():
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        # Merge defaults into loaded data so new fields get sensible values
        merged = {**_DEFAULT, **data}
        # Deep-merge difficulty_counts (in case an old profile has only some keys)
        merged["difficulty_counts"] = {
            **_DEFAULT["difficulty_counts"],
            **merged.get("difficulty_counts", {}),
        }
        return merged
    return {
        **_DEFAULT,
        "user_id": user_id.lower(),
        "first_seen": str(date.today()),
    }


def save_profile(profile: dict) -> None:
    """Persist profile to disk."""
    uid = profile.get("user_id", "").strip()
    if not uid:
        return
    path = PROFILES_DIR / f"{uid.lower()}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)


def bump_session(profile: dict) -> dict:
    """Increment session counter. Call when a new conversation starts."""
    profile = dict(profile)
    profile["sessions"] = profile.get("sessions", 0) + 1
    profile["last_seen"] = str(date.today())
    return profile


# ---------------------------------------------------------------------------
# Difficulty classification — lightweight keyword heuristic
# ---------------------------------------------------------------------------

_ADVANCED_KEYWORDS = (
    # Advanced concepts / operators / advanced-level topics
    "derive", "proof", "lagrang", "hamiltonian", "tensor", "eigen", "dirac",
    "schrödinger", "schrodinger", "maxwell", "gauge", "green's function",
    "relativistic", "perturbation", "fourier transform",
    "moment of inertia tensor", "commutator", "poisson bracket",
)
_INTERMEDIATE_KEYWORDS = (
    "calculate", "compute", "solve", "find the", "prove", "derive the",
    "show that", "estimate", "magnitude", "numerical", "problem",
    "example", "evaluate", "determine",
)


def classify_difficulty(question: str) -> str:
    """Return 'basic', 'intermediate', or 'advanced' for a given question.

    Pure heuristic — no LLM call. Keeps latency low on Groq free tier.
    - Advanced: matches advanced-physics keywords
    - Intermediate: numeric terms / calculation verbs OR long questions (≥25 words)
    - Basic: short conceptual 'what is' / 'define' questions
    """
    q = question.lower().strip()
    if not q:
        return "basic"

    if any(kw in q for kw in _ADVANCED_KEYWORDS):
        return "advanced"

    has_number = bool(re.search(r"\d", q))
    word_count = len(q.split())
    if has_number or any(kw in q for kw in _INTERMEDIATE_KEYWORDS) or word_count >= 25:
        return "intermediate"

    return "basic"


# ---------------------------------------------------------------------------
# Struggle detection
# ---------------------------------------------------------------------------

def is_struggling(profile: dict, topic: str | None) -> bool:
    """Return True if the student has asked about `topic` at least STRUGGLE_MIN_HITS
    times within the last STRUGGLE_WINDOW_MINUTES minutes.

    Used by answer_node to switch to step-by-step explanation mode.
    """
    if not topic:
        return False
    cutoff = datetime.now() - timedelta(minutes=STRUGGLE_WINDOW_MINUTES)
    hits = 0
    for entry in profile.get("recent_questions", []):
        if not isinstance(entry, dict):
            continue
        if entry.get("topic") != topic:
            continue
        ts = entry.get("ts")
        if not ts:
            continue
        try:
            ts_dt = datetime.fromisoformat(ts)
        except ValueError:
            continue
        if ts_dt >= cutoff:
            hits += 1
    return hits >= STRUGGLE_MIN_HITS


# ---------------------------------------------------------------------------
# Streak maintenance
# ---------------------------------------------------------------------------

def _update_streak(profile: dict) -> None:
    """Update streak_days / longest_streak based on today's activity."""
    today = date.today()
    last_str = profile.get("last_active_date", "")
    try:
        last = date.fromisoformat(last_str) if last_str else None
    except ValueError:
        last = None

    if last == today:
        pass  # already counted today
    elif last == today - timedelta(days=1):
        profile["streak_days"] = profile.get("streak_days", 0) + 1
    else:
        profile["streak_days"] = 1

    profile["longest_streak"] = max(
        profile.get("longest_streak", 0),
        profile["streak_days"],
    )
    profile["last_active_date"] = str(today)


# ---------------------------------------------------------------------------
# Mastery update (EWMA)
# ---------------------------------------------------------------------------

def _update_mastery(profile: dict, topic: str, faithfulness: float, difficulty: str) -> None:
    """Update EWMA mastery score for a topic."""
    mastery_map = dict(profile.get("topic_mastery", {}))
    record = dict(mastery_map.get(topic, {}))
    prior = record.get("score")
    if prior is None:
        new_score = faithfulness
    else:
        new_score = EWMA_ALPHA * faithfulness + (1 - EWMA_ALPHA) * prior
    record["score"] = round(new_score, 4)
    record["samples"] = int(record.get("samples", 0)) + 1
    record["last_faithfulness"] = round(float(faithfulness), 4)
    record["last_difficulty"] = difficulty
    record["updated_at"] = datetime.now().isoformat(timespec="seconds")
    mastery_map[topic] = record
    profile["topic_mastery"] = mastery_map


def _recompute_weak_strong(profile: dict) -> None:
    """Derive weak_topics / strong_topics from current mastery scores."""
    weak, strong = [], []
    for topic, record in profile.get("topic_mastery", {}).items():
        score = record.get("score", 0.0)
        samples = record.get("samples", 0)
        if samples >= 2 and score < MASTERY_WEAK_THRESHOLD:
            weak.append(topic)
        elif samples >= 3 and score >= MASTERY_STRONG_THRESHOLD:
            strong.append(topic)
    profile["weak_topics"] = weak
    profile["strong_topics"] = strong


# ---------------------------------------------------------------------------
# Update after each interaction
# ---------------------------------------------------------------------------

def record_interaction(
    profile: dict,
    question: str,
    route: str,
    sources: list,
    faithfulness: float,
    faithfulness_threshold: float = 0.7,
) -> dict:
    """
    Update profile after one interaction.
    - Increments topic counts
    - Classifies difficulty
    - Updates EWMA mastery score for each retrieved topic
    - Recomputes weak / strong lists from mastery scores
    - Updates learning pattern (calculator vs conceptual)
    - Updates streak
    - Appends a timestamped entry to recent_questions
    Returns an updated copy of the profile.
    """
    profile = dict(profile)
    now = datetime.now()
    profile["total_questions"] = profile.get("total_questions", 0) + 1
    profile["last_seen"] = str(now.date())

    # --- Difficulty ---
    difficulty = classify_difficulty(question)
    diff_counts = dict(profile.get("difficulty_counts", {}))
    diff_counts[difficulty] = diff_counts.get(difficulty, 0) + 1
    profile["difficulty_counts"] = diff_counts

    # --- Topic tracking + mastery ---
    topics_studied = dict(profile.get("topics_studied", {}))
    for topic in sources:
        topics_studied[topic] = topics_studied.get(topic, 0) + 1
        _update_mastery(profile, topic, faithfulness, difficulty)
    profile["topics_studied"] = topics_studied
    _recompute_weak_strong(profile)

    # --- Learning pattern ---
    if route == "tool":
        profile["calc_questions"] = profile.get("calc_questions", 0) + 1
    elif route == "retrieve":
        profile["concept_questions"] = profile.get("concept_questions", 0) + 1
    calc = profile.get("calc_questions", 0)
    concept = profile.get("concept_questions", 0)
    if calc + concept > 0:
        ratio = calc / (calc + concept)
        profile["learning_pattern"] = (
            "calculator" if ratio > 0.6 else "conceptual" if ratio < 0.4 else "mixed"
        )

    # --- Streak ---
    _update_streak(profile)

    # --- Recent questions (timestamped, capped at 20) ---
    recent = list(profile.get("recent_questions", []))
    recent.append({
        "question": question,
        "topic": sources[0] if sources else None,
        "difficulty": difficulty,
        "faithfulness": round(float(faithfulness), 3),
        "ts": now.isoformat(timespec="seconds"),
    })
    profile["recent_questions"] = recent[-20:]

    return profile


# ---------------------------------------------------------------------------
# Summarise for LLM injection
# ---------------------------------------------------------------------------

def get_profile_summary(profile: dict) -> str:
    """
    Build a concise paragraph about the student for injection into the
    answer_node system prompt. Helps the LLM personalise responses.
    """
    name = profile.get("name") or profile.get("user_id", "Student")
    total_q = profile.get("total_questions", 0)
    sessions = profile.get("sessions", 0)
    topics = profile.get("topics_studied", {})
    top_topics = sorted(topics.items(), key=lambda x: x[1], reverse=True)[:3]
    weak = profile.get("weak_topics", [])
    strong = profile.get("strong_topics", [])
    pattern = profile.get("learning_pattern", "unknown")
    streak = profile.get("streak_days", 0)
    diff_counts = profile.get("difficulty_counts", {})

    lines = [f"Student: {name}"]
    if sessions > 0:
        lines.append(f"Sessions: {sessions} | Questions asked: {total_q}")
    if streak >= 2:
        lines.append(f"Current study streak: {streak} days")
    if top_topics:
        lines.append("Most studied: " + ", ".join(f"{t} ({c}×)" for t, c in top_topics))
    if strong:
        lines.append("Strong areas: " + ", ".join(strong))
    if weak:
        lines.append("Needs practice: " + ", ".join(weak))
    if pattern != "unknown":
        style_map = {
            "calculator": "prefers calculation-based problems",
            "conceptual": "prefers conceptual explanations",
            "mixed": "comfortable with both concepts and calculations",
        }
        lines.append("Learning style: " + style_map.get(pattern, pattern))
    # Difficulty mix tells the LLM how deep to go
    total_d = sum(diff_counts.values())
    if total_d >= 3:
        dominant = max(diff_counts, key=diff_counts.get)
        lines.append(f"Question depth leans: {dominant}")
    return "\n".join(lines)


def suggest_next_topic(profile: dict, all_topics: list) -> str | None:
    """
    Return the name of a topic the student should study next.

    Priority order:
    1. A weak topic (low mastery) — needs revision
    2. A completely untouched topic
    3. None when all topics have high mastery
    """
    mastery = profile.get("topic_mastery", {})
    studied = set(profile.get("topics_studied", {}).keys())
    weak = profile.get("weak_topics", [])

    if weak:
        # Suggest the weakest by score
        return min(weak, key=lambda t: mastery.get(t, {}).get("score", 1.0))

    unstudied = [t for t in all_topics if t not in studied]
    if unstudied:
        return unstudied[0]

    return None


# ---------------------------------------------------------------------------
# Public read-only helpers (used by the UI)
# ---------------------------------------------------------------------------

def get_topic_mastery(profile: dict, topic: str) -> float:
    """Return mastery score 0.0–1.0 for a topic (0.0 if unstudied)."""
    rec = profile.get("topic_mastery", {}).get(topic)
    if not rec:
        return 0.0
    return float(rec.get("score", 0.0))


def get_overall_mastery(profile: dict) -> float:
    """Average mastery across studied topics. 0.0 if no topic studied yet."""
    records = profile.get("topic_mastery", {}).values()
    scores = [r.get("score", 0.0) for r in records if r.get("samples", 0) > 0]
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


# ---------------------------------------------------------------------------
# Admin helpers
# ---------------------------------------------------------------------------

def list_all_profiles() -> list[dict]:
    """Return every profile found on disk, sorted by last_seen desc."""
    profiles: list[dict] = []
    for path in PROFILES_DIR.glob("*.json"):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            profiles.append({**_DEFAULT, **data})
        except (json.JSONDecodeError, OSError):
            continue
    profiles.sort(key=lambda p: p.get("last_seen", ""), reverse=True)
    return profiles
