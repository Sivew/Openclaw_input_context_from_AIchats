"""
Generator: 05_goals_aspirations.md
Short, medium, and long-term goals extracted across all conversations.
"""

DOCUMENT_ID = "05"
DOCUMENT_NAME = "Goals & Aspirations"
FILENAME = "05_goals_aspirations.md"

CHUNK_EXTRACTION_PROMPT = """\
You are analysing a person's ChatGPT conversation history to map their goals and aspirations.

Below is a batch of conversations. Extract every signal about what this person wants to achieve:
- Explicit goals stated directly ("I want to...", "my goal is...", "I'm trying to...")
- Implicit goals inferred from the problems they repeatedly try to solve
- Short-term goals (days to weeks): immediate tasks, quick wins
- Medium-term goals (months): projects, skill development, life improvements
- Long-term goals (years): career, lifestyle, legacy, financial, personal
- Goals they have ABANDONED or given up on (patterns of incomplete projects)
- Goals that seem to be in conflict with each other
- Dreams or aspirations they mention but haven't acted on

Note approximate timeframes and whether the goal seems active or dormant.

Output bullet points under short/medium/long-term headings. Quote conversation fragments.

CONVERSATIONS:
{conversations}
"""

SYNTHESIS_PROMPT = """\
You have received goal signal extracts from multiple batches of a person's ChatGPT conversations.
Synthesise these into a Goals & Aspirations document.

EXTRACTED SIGNALS:
{signals}

Produce the complete markdown document below. This document helps an AI assistant understand \
what the person is working towards so it can proactively support their goals and notice when \
a conversation is relevant to those goals.

---

```markdown
---
document: goals_aspirations
generated: AUTO
---

# Goals & Aspirations

## Goal Summary
[2–3 sentence portrait of what this person is fundamentally working towards in life]

---

## Short-Term Goals
*(Days to weeks — immediate focus areas)*

| Goal | Evidence | Status | AI Support Opportunity |
|---|---|---|---|
| [goal] | [evidence] | [active/dormant/completed] | [how the AI can help] |

---

## Medium-Term Goals
*(Months — projects and development arcs)*

| Goal | Evidence | Status | AI Support Opportunity |
|---|---|---|---|
| [goal] | [evidence] | [active/dormant] | [how the AI can help] |

---

## Long-Term Goals & Aspirations
*(Years — life direction, legacy, identity)*

| Goal | Evidence | Confidence | Notes |
|---|---|---|---|
| [goal] | [evidence] | [high/medium/speculative] | [context] |

---

## Goal Tensions & Trade-offs
*(Goals that appear to conflict with each other — the AI should be aware of these)*

- [Goal A] vs. [Goal B]: [description of the tension]

---

## Dormant Aspirations
*(Things they mentioned wanting but have not actively pursued — potential to reactivate)*

- [aspiration]: [evidence], [why it may have stalled]

---

## Pattern: How They Pursue Goals
- [Observation about how they make progress — e.g., "prefers rapid prototyping over planning"]
- [Observation about what derails them]
- [Observation about what re-energises them]

---

## AI Assistant Instructions
- **Proactively connect conversations to:** [list of active goals to look for hooks]
- **Watch for progress on:** [specific projects to track and celebrate]
- **Avoid undermining:** [goals that are sensitive or tied to identity]
```
"""
