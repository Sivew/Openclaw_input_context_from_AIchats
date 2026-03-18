"""
Local privacy filter — runs entirely in Python before any data is sent to Claude.

Philosophy:
- "Ephemeral" conversations are one-off queries about restaurants, doctors, travel,
  purchases, or acute personal crises. These reveal nothing stable about character.
- "Character-defining" conversations reveal skills, beliefs, goals, recurring topics,
  or communication patterns — even if they mention sensitive words in passing.
- A topic is presumed character-defining if it appears in ≥ RECURRING_THRESHOLD
  separate conversations (title-normalized).
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List, Tuple

from .loader import Conversation

# ---------------------------------------------------------------------------
# Pattern library
# ---------------------------------------------------------------------------

EPHEMERAL_PATTERNS: List[Tuple[str, str]] = [
    # Restaurants / food ordering
    (
        "restaurant/food",
        r"\b(restaurant|takeaway|takeout|menu|reservation|yelp|tripadvisor|"
        r"doordash|uber\s*eats|grubhub|deliveroo|just\s*eat|food\s*delivery|"
        r"table\s*for|make\s*a\s*booking|open\s*table)\b",
    ),
    # Medical one-offs
    (
        "medical_appointment",
        r"\b(appointment|prescription|refill|gp\s*appointment|doctor['']?s?\s*appointment|"
        r"clinic|pharmacy|dosage|side\s*effects|drug\s*interaction|icd.?10|nhs\s*111|"
        r"urgent\s*care|walk.?in\s*clinic)\b",
    ),
    # Travel bookings
    (
        "travel_booking",
        r"\b(flight\s*to|book\s*(a\s*)?(flight|hotel|room|car)|airbnb|"
        r"booking\.com|expedia|hotels?\.com|check.?in\s*time|check.?out\s*time|"
        r"departure\s*gate|baggage\s*allowance|seat\s*upgrade|visa\s*application)\b",
    ),
    # One-off purchases
    (
        "purchase",
        r"\b(buy\s+(a|an|the)\s+\w+|order\s+(a|an|the)\s+\w+|amazon\s+order|"
        r"product\s+review|best\s+\w+\s+to\s+buy|should\s+i\s+buy|"
        r"price\s+comparison|coupon\s+code|promo\s+code)\b",
    ),
    # Acute personal crisis (single mention)
    (
        "personal_crisis",
        r"\b(funeral|obituary|passed\s+away|death\s+of|hospital\s+admission|"
        r"emergency\s+room|icu|intensive\s+care|surgery\s+tomorrow|"
        r"divorce\s+proceedings|restraining\s+order|eviction\s+notice)\b",
    ),
]

COMPILED: List[Tuple[str, re.Pattern]] = [
    (name, re.compile(pattern, re.IGNORECASE))
    for name, pattern in EPHEMERAL_PATTERNS
]

# A topic appearing in this many conversations is treated as recurring / character-defining
RECURRING_THRESHOLD = 2

# Minimum conversation length (in characters) to be worth including at all
MIN_CHARS = 80


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------


def _conv_text(conv: Conversation) -> str:
    return " ".join(m.content for m in conv.messages)


def _matches_ephemeral(text: str) -> Tuple[bool, str]:
    """Return (is_ephemeral, matched_category)."""
    for category, pattern in COMPILED:
        if pattern.search(text):
            return True, category
    return False, ""


def _title_key(title: str) -> str:
    """Normalize title for frequency counting."""
    # Strip leading question words, numbers, punctuation
    key = title.lower().strip()
    key = re.sub(r"^(how|what|why|when|where|who|can|is|are|help me)\s+", "", key)
    key = re.sub(r"[^a-z0-9 ]", "", key)
    return key[:60]  # cap length


def filter_conversations(
    conversations: List[Conversation],
) -> Tuple[List[Conversation], List[Conversation], Dict]:
    """
    Split conversations into character-defining and ephemeral sets.

    Returns:
        (character_convs, ephemeral_convs, stats)
    """
    # Count title frequencies to detect recurring topics
    title_freq: Counter = Counter(_title_key(c.title) for c in conversations)

    character_convs: List[Conversation] = []
    ephemeral_convs: List[Conversation] = []
    category_counts: Counter = Counter()

    for conv in conversations:
        # Skip very short / empty conversations
        if conv.char_count() < MIN_CHARS:
            ephemeral_convs.append(conv)
            category_counts["too_short"] += 1
            continue

        text = _conv_text(conv)
        is_ephemeral, category = _matches_ephemeral(text)

        # Recurring topics override the ephemeral flag
        title_recurring = title_freq[_title_key(conv.title)] >= RECURRING_THRESHOLD

        if is_ephemeral and not title_recurring:
            ephemeral_convs.append(conv)
            category_counts[category] += 1
        else:
            character_convs.append(conv)

    stats = {
        "total_input": len(conversations),
        "character_defining": len(character_convs),
        "ephemeral_removed": len(ephemeral_convs),
        "ephemeral_by_category": dict(category_counts),
    }

    return character_convs, ephemeral_convs, stats
