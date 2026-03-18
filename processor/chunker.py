"""
Split a list of Conversation objects into batches that fit within
Claude's context window, leaving room for the prompt and response.
"""

from __future__ import annotations

from typing import List

from .loader import Conversation

# Conservative token budget per chunk.
# Claude claude-sonnet-4-6 has 200k context; we use 100k for conversations
# leaving ~100k for system prompt, extraction prompt, and response.
MAX_CHARS_PER_CHUNK = 100_000 * 4  # ≈ 400 000 chars ≈ 100k tokens


def chunk_conversations(
    conversations: List[Conversation],
    max_chars: int = MAX_CHARS_PER_CHUNK,
) -> List[List[Conversation]]:
    """
    Group conversations into batches where each batch's total character
    count stays below max_chars.

    Conversations that individually exceed max_chars are truncated in-place.
    """
    _truncate_oversized(conversations, max_chars)

    chunks: List[List[Conversation]] = []
    current: List[Conversation] = []
    current_chars = 0

    for conv in conversations:
        size = conv.char_count()
        if current_chars + size > max_chars and current:
            chunks.append(current)
            current = [conv]
            current_chars = size
        else:
            current.append(conv)
            current_chars += size

    if current:
        chunks.append(current)

    return chunks


def _truncate_oversized(conversations: List[Conversation], max_chars: int) -> None:
    """Truncate messages in any conversation that alone exceeds max_chars."""
    for conv in conversations:
        if conv.char_count() <= max_chars:
            continue
        total = 0
        kept = []
        for msg in conv.messages:
            if total + len(msg.content) > max_chars:
                # Partial inclusion: keep first part of this message
                remaining = max_chars - total
                if remaining > 200:
                    msg.content = msg.content[:remaining] + " [truncated]"
                    kept.append(msg)
                break
            kept.append(msg)
            total += len(msg.content)
        conv.messages = kept
