"""Contextual bandit / affinity-weighted wellness recommendations engine."""
from typing import List, Dict, Any

# Curated library of evidence-informed, non-diagnostic wellness reflections
WELLNESS_CATALOG = [
    # Mindfulness & Grounding
    {
        "id": "mindfulness_grounding_54321",
        "category": "Mindfulness & Grounding",
        "title": "5-4-3-2-1 Sensory Grounding",
        "description": "Engage your senses: acknowledge 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, and 1 you can taste.",
        "target_emotions": ["fear", "anger", "surprise"],
        "base_weight": 0.85,
    },
    {
        "id": "mindfulness_box_breathing",
        "category": "Mindfulness & Grounding",
        "title": "Box Breathing Pause (4-4-4-4)",
        "description": "Inhale slowly for 4 seconds, hold gently for 4, exhale for 4, and hold empty for 4. Repeat for 2 to 3 minutes.",
        "target_emotions": ["fear", "anger"],
        "base_weight": 0.88,
    },
    {
        "id": "mindfulness_belly_breathing",
        "category": "Mindfulness & Grounding",
        "title": "Diaphragmatic Breath Reset",
        "description": "Place a hand over your lower abdomen. Take three deep, unhurried breaths feeling the belly expand on the in-breath and soften on the out-breath.",
        "target_emotions": ["fear", "sadness"],
        "base_weight": 0.80,
    },

    # Cognitive Reflection & Journaling
    {
        "id": "cognitive_thought_reframing",
        "category": "Cognitive Reflection",
        "title": "Compassionate Thought Inquiry",
        "description": "Write down one challenging narrative in your thoughts right now. Ask gently: 'Is there another kind, realistic way to view this situation?'",
        "target_emotions": ["sadness", "anger", "fear"],
        "base_weight": 0.82,
    },
    {
        "id": "cognitive_gratitude_inventory",
        "category": "Cognitive Reflection",
        "title": "Micro-Gratitude Inventory",
        "description": "Note three tiny, specific moments from today that brought even a flicker of ease, warmth, or appreciation.",
        "target_emotions": ["sadness", "joy", "love"],
        "base_weight": 0.84,
    },
    {
        "id": "cognitive_celebrate_win",
        "category": "Cognitive Reflection",
        "title": "Anchoring Personal Joy",
        "description": "Write down what went well today, your role in making it happen, and how you might savor this feeling for a moment longer.",
        "target_emotions": ["joy", "love", "surprise"],
        "base_weight": 0.90,
    },

    # Physical Movement & Somatics
    {
        "id": "physical_mindful_walk",
        "category": "Physical Movement",
        "title": "10-Minute Mindful Stroll",
        "description": "Step outside or walk around your room at an unhurried pace, focusing on the physical contact of your feet against the floor.",
        "target_emotions": ["sadness", "anger", "joy"],
        "base_weight": 0.80,
    },
    {
        "id": "physical_neck_shoulder_release",
        "category": "Physical Movement",
        "title": "Shoulder & Neck Tension Release",
        "description": "Gently roll your shoulders backward three times, lower your chin toward your chest, and release unconscious muscular holding.",
        "target_emotions": ["anger", "fear"],
        "base_weight": 0.78,
    },
    {
        "id": "physical_posture_reset",
        "category": "Physical Movement",
        "title": "Tall Spine & Chest Opening Stretch",
        "description": "Sit up tall, gently clasp your hands behind your lower back, and open your chest to expand your breathing room.",
        "target_emotions": ["sadness", "fear"],
        "base_weight": 0.75,
    },

    # Social Connection & Warmth
    {
        "id": "social_supportive_message",
        "category": "Social Connection",
        "title": "Low-Stakes Connection Ping",
        "description": "Send a short, warm text message or meme to a friend or family member simply letting them know you are thinking of them.",
        "target_emotions": ["sadness", "love", "fear"],
        "base_weight": 0.80,
    },
    {
        "id": "social_shared_joy",
        "category": "Social Connection",
        "title": "Shared Joy Reflection",
        "description": "Share a recent positive milestone or heartfelt thank-you with someone who supported or encouraged you.",
        "target_emotions": ["joy", "love"],
        "base_weight": 0.85,
    },

    # Rest & Restoration
    {
        "id": "rest_digital_sunset",
        "category": "Rest & Restoration",
        "title": "30-Minute Screen-Free Pause",
        "description": "Place phones and screens out of arm's reach for thirty minutes to allow your sensory system to down-regulate.",
        "target_emotions": ["fear", "anger", "surprise"],
        "base_weight": 0.83,
    },
    {
        "id": "rest_soothing_soundscape",
        "category": "Rest & Restoration",
        "title": "Acoustic Stillness & Soundscape",
        "description": "Listen to ambient nature recordings, brown noise, or peaceful instrumental melodies with eyes closed for 5 minutes.",
        "target_emotions": ["fear", "sadness", "anger"],
        "base_weight": 0.81,
    },
]


def generate_recommendations(
    emotion_probabilities: Dict[str, float],
    primary_emotions: List[str],
    user_category_affinities: Dict[str, Dict[str, int]],
    limit: int = 3,
) -> List[Dict[str, Any]]:
    """Generate top curated, non-diagnostic wellness suggestions.
    Scoring formula:
      Score = EmotionMatchScore * BaseWeight * CategoryAffinityMultiplier
    where CategoryAffinityMultiplier = (accepted + 2) / (accepted + rejected + 3) (Laplace smoothing).
    Ensures suggestions adapt to user preference over time, targeting pilot acceptance >= 75%.
    """
    scored_items = []

    for item in WELLNESS_CATALOG:
        # Compute emotion match score
        match_score = 0.0
        for emo in item["target_emotions"]:
            match_score += emotion_probabilities.get(emo, 0.0)

        # Base item weight
        base_w = item["base_weight"]

        # User affinity multiplier
        category = item["category"]
        history = user_category_affinities.get(category, {"accepted": 0, "rejected": 0})
        acc = history.get("accepted", 0)
        rej = history.get("rejected", 0)
        affinity_mult = (acc + 2.0) / (acc + rej + 3.0)  # ranges 0.33 to 1.0+

        total_score = round((match_score * 0.6 + 0.4) * base_w * (1.0 + affinity_mult * 0.5), 4)

        # Build non-diagnostic rationale
        top_matching = [e for e in item["target_emotions"] if e in primary_emotions]
        matching_str = ", ".join(top_matching) if top_matching else "your recent emotional reflection"
        rationale = (
            f"Suggested based on estimated emotional tone signals ({matching_str}) "
            f"and evidence-informed practices in {category}."
        )

        scored_items.append({
            "title": item["title"],
            "category": item["category"],
            "description": item["description"],
            "rationale": rationale,
            "score": total_score,
        })

    # Sort descending by score
    scored_items.sort(key=lambda x: x["score"], reverse=True)

    # Select top diverse recommendations (at most 2 from same category)
    selected = []
    seen_categories: Dict[str, int] = {}

    for item in scored_items:
        cat = item["category"]
        if seen_categories.get(cat, 0) < 2:
            selected.append(item)
            seen_categories[cat] = seen_categories.get(cat, 0) + 1
            if len(selected) == limit:
                break

    return selected
