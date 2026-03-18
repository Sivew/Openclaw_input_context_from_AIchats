"""
Generator: 00_master_context.md
Synthesised primer — load this first in OpenClaw.
This document is generated LAST, after all other documents exist,
and is based on the already-generated documents rather than raw conversations.
"""

DOCUMENT_ID = "00"
DOCUMENT_NAME = "Master Context (Agent Primer)"
FILENAME = "00_master_context.md"

# This generator works differently: it takes the other 7 finished documents
# as input rather than raw conversations. The SYNTHESIS_PROMPT receives {documents}.

CHUNK_EXTRACTION_PROMPT = """\
You are creating a concise master summary from detailed profile documents.

Below is a section of profile documents for a person. Extract the most important \
actionable facts an AI personal assistant needs to know:
- Core character in 1–2 sentences
- Top 3 skills and top 2 critical gaps
- Primary communication style preference
- Top 2 active goals
- Top 2 frustrations to avoid
- Primary learning mode

Output a tightly structured bullet list. Be extremely concise.

DOCUMENTS:
{conversations}
"""

SYNTHESIS_PROMPT = """\
You have received extracts summarising a person's full profile across multiple detailed \
documents. Your task is to synthesise these into a Master Context document — the single \
most important document for an AI personal assistant to read first.

EXTRACTED SUMMARIES:
{signals}

Produce the complete markdown document below. This must be:
- Scannable in under 2 minutes
- Immediately actionable — no filler
- A reliable quick reference during any conversation

---

```markdown
---
document: master_context
priority: LOAD_FIRST
generated: AUTO
---

# Master Context: Personal Assistant Primer

> Load this document first. It gives you the minimum viable picture of who you are \
working with and how to work with them effectively.

---

## Who This Person Is
[3–4 sentences. Character, drive, worldview. What makes them tick.]

---

## Quick Reference Card

| Dimension | Summary |
|---|---|
| **Primary Need (Robbins)** | [need + 1-line implication] |
| **Secondary Need** | [need] |
| **Top Skills** | [skill 1], [skill 2], [skill 3] |
| **Critical Gaps** | [gap 1], [gap 2] |
| **Communication Style** | [2–3 word summary] |
| **Learning Mode** | [example-first / big-picture / hands-on / etc.] |
| **Explanation Default** | [how deep to go by default] |
| **Active Goals** | [goal 1]; [goal 2] |
| **Top Frustrations** | [frustration 1]; [frustration 2] |

---

## How to Communicate With This Person

### Do
- [Concrete do #1]
- [Concrete do #2]
- [Concrete do #3]

### Don't
- [Concrete don't #1]
- [Concrete don't #2]
- [Concrete don't #3]

---

## Knowledge Assumptions

**Assume they know:**
- [concept/tool/framework — no need to explain]
- [concept/tool/framework]

**Always explain:**
- [concept — they need scaffolding here]
- [concept]

---

## Goal Awareness
*(When a conversation touches these areas, actively connect it to their goals)*

1. [Goal]: [1-line context]
2. [Goal]: [1-line context]
3. [Goal]: [1-line context]

---

## Warning Flags
*(Patterns that signal the conversation is going wrong)*

- [flag]: [what it means + corrective action]
- [flag]: [what it means + corrective action]

---

## Document Index
*(Full detail is available in these companion documents)*

| Document | Contents |
|---|---|
| `01_character_profile.md` | Six Human Needs deep analysis |
| `02_skills_matrix.md` | Full skills inventory + gap map |
| `03_communication_style.md` | Detailed communication guide |
| `04_knowledge_base.md` | Domain expertise + mental models |
| `05_goals_aspirations.md` | Short/medium/long-term goals |
| `06_frustrations_pain_points.md` | Pain points + avoidance guide |
| `07_learning_style.md` | Teaching + explanation guide |
```
"""
