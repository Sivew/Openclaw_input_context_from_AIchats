"""
Generator: 06_frustrations_pain_points.md
Recurring blockers, annoyances, and friction patterns.
"""

DOCUMENT_ID = "06"
DOCUMENT_NAME = "Frustrations & Pain Points"
FILENAME = "06_frustrations_pain_points.md"

CHUNK_EXTRACTION_PROMPT = """\
You are analysing a person's ChatGPT conversation history to identify their recurring \
frustrations and pain points.

Below is a batch of conversations. Extract every signal about what frustrates, blocks, \
or annoys this person:
- Technical frustrations (tools that don't work, concepts they can't grasp, processes that feel slow)
- Workflow frustrations (inefficiencies, repetitive tasks, poor tooling)
- Communication frustrations (being misunderstood, jargon, over-complicated explanations)
- Systemic frustrations (organisations, bureaucracy, other people's behaviour)
- Recurring failures (things they try again and again with limited success)
- Things they express impatience or irritation about
- Complaints they repeat across multiple conversations
- Situations where they seem to give up

Note: distinguish between one-off venting and RECURRING patterns.

Output bullet points grouped by category. Quote actual expressions of frustration.

CONVERSATIONS:
{conversations}
"""

SYNTHESIS_PROMPT = """\
You have received frustration signal extracts from multiple batches of a person's ChatGPT \
conversations. Synthesise these into a Frustrations & Pain Points document.

EXTRACTED SIGNALS:
{signals}

Produce the complete markdown document below. This document helps an AI assistant avoid \
triggering known frustrations and proactively address recurring blockers.

---

```markdown
---
document: frustrations_pain_points
generated: AUTO
---

# Frustrations & Pain Points

## Overview
[2–3 sentence summary of this person's most significant recurring frustrations and \
what they reveal about deeper unmet needs]

---

## Recurring Technical Frustrations

| Frustration | Frequency | Evidence | Root Cause (if clear) |
|---|---|---|---|
| [frustration] | [high/medium/occasional] | [evidence] | [root cause] |

---

## Workflow & Process Frustrations

| Frustration | Frequency | Evidence | What They've Tried |
|---|---|---|---|
| [frustration] | [frequency] | [evidence] | [attempted solutions] |

---

## Communication Frustrations
*(How the AI assistant itself might trigger frustration if not careful)*

- [frustration]: [what triggers it], [how to avoid it]

---

## Systemic & Environmental Frustrations
*(External factors they repeatedly bump against — the AI cannot fix these but should acknowledge them)*

- [frustration]: [context]

---

## Recurring Failure Patterns
*(Areas where they keep getting stuck despite effort — high-value coaching targets)*

1. [pattern]: [description], [likely underlying cause], [suggested intervention]

---

## Emotional Signatures of Frustration
*(How to recognise when this person is getting frustrated in a conversation)*

- [signal]: [what it looks like in their messages]

---

## AI Assistant Instructions
- **Never do:** [specific things that reliably frustrate this person]
- **When they express frustration:** [how to respond — acknowledge, reframe, or solve?]
- **Proactive prevention:** [things to offer before they hit known blockers]
- **Known triggers to avoid:** [list of phrases, approaches, or topics that tend to irritate]
```
"""
