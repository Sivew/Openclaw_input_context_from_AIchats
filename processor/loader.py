"""
Parse, merge, and deduplicate ChatGPT conversations.json exports.

The ChatGPT export format is a JSON array where each element is a conversation
with a mapping dict (node tree) of messages.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, IO, List, Tuple


@dataclass
class Message:
    role: str       # "user" or "assistant"
    content: str
    created: float = 0.0


@dataclass
class Conversation:
    id: str
    title: str
    created: float
    messages: List[Message] = field(default_factory=list)

    def to_text(self) -> str:
        lines = [f"=== {self.title} ==="]
        for msg in self.messages:
            label = "User" if msg.role == "user" else "Assistant"
            # Truncate very long individual messages to avoid noise
            content = msg.content[:4000] if len(msg.content) > 4000 else msg.content
            lines.append(f"[{label}]: {content}")
        return "\n".join(lines)

    def char_count(self) -> int:
        return sum(len(m.content) for m in self.messages)


def _traverse_to_root(mapping: Dict[str, Any], current_node: str) -> List[str]:
    """Walk from current_node back to root, return path root→leaf."""
    path: List[str] = []
    node_id: str | None = current_node
    visited: set = set()

    while node_id and node_id not in visited:
        visited.add(node_id)
        path.append(node_id)
        node = mapping.get(node_id, {})
        node_id = node.get("parent")

    path.reverse()
    return path


def _extract_messages(mapping: Dict[str, Any], current_node: str) -> List[Message]:
    """Extract user/assistant messages in conversation order."""
    path = _traverse_to_root(mapping, current_node)
    messages: List[Message] = []

    for node_id in path:
        node = mapping.get(node_id, {})
        raw_msg = node.get("message")
        if not raw_msg:
            continue

        role = raw_msg.get("author", {}).get("role", "")
        if role not in ("user", "assistant"):
            continue

        content_obj = raw_msg.get("content", {})
        content_type = content_obj.get("content_type", "text")

        if content_type == "text":
            parts = content_obj.get("parts", [])
            text = " ".join(str(p) for p in parts if isinstance(p, str)).strip()
        elif content_type == "multimodal_text":
            # Extract text parts, skip image/file references
            parts = content_obj.get("parts", [])
            text_parts = [str(p) for p in parts if isinstance(p, str)]
            text = " ".join(text_parts).strip()
        else:
            continue  # Skip code execution output, tool calls, etc.

        if not text:
            continue

        created = raw_msg.get("create_time") or 0.0
        messages.append(Message(role=role, content=text, created=created))

    return messages


def load_conversations(
    files: List[IO],
) -> Tuple[List[Conversation], Dict[str, int]]:
    """
    Load, merge, and deduplicate conversations from one or more file-like objects.

    Returns:
        (conversations sorted by creation time, stats dict)
    """
    seen: Dict[str, Conversation] = {}
    stats: Dict[str, int] = {
        "files": len(files),
        "raw_conversations": 0,
        "duplicates_skipped": 0,
        "empty_skipped": 0,
        "loaded": 0,
    }

    for f in files:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            continue

        if isinstance(data, dict):
            # Some exports wrap the array in {"conversations": [...]}
            data = data.get("conversations", [data])

        if not isinstance(data, list):
            continue

        stats["raw_conversations"] += len(data)

        for conv_data in data:
            if not isinstance(conv_data, dict):
                continue

            conv_id = (
                conv_data.get("id")
                or conv_data.get("conversation_id")
                or ""
            )
            if not conv_id:
                continue

            if conv_id in seen:
                stats["duplicates_skipped"] += 1
                continue

            mapping = conv_data.get("mapping") or {}
            current_node = conv_data.get("current_node") or ""

            messages = _extract_messages(mapping, current_node)
            if not messages:
                stats["empty_skipped"] += 1
                continue

            conv = Conversation(
                id=conv_id,
                title=conv_data.get("title") or "Untitled",
                created=conv_data.get("create_time") or 0.0,
                messages=messages,
            )
            seen[conv_id] = conv

    conversations = sorted(seen.values(), key=lambda c: c.created)
    stats["loaded"] = len(conversations)

    return conversations, stats
