"""
Generator: 01_character_profile.md
Tony Robbins' Six Human Needs character analysis.
"""

DOCUMENT_ID = "01"
DOCUMENT_NAME = "Character Profile (Six Human Needs)"
FILENAME = "01_character_profile.md"

CHUNK_EXTRACTION_PROMPT = """\
You are analysing a person's ChatGPT conversation history to build a psychological profile.

Below is a batch of conversations. Extract every piece of evidence relevant to the person's \
character as expressed through Tony Robbins' Six Human Needs framework:

1. Certainty – need for safety, stability, control, comfort
2. Uncertainty/Variety – need for novelty, change, surprise, challenge
3. Significance – need to feel important, unique, needed, worthy
4. Love & Connection – need for closeness, approval, intimacy, belonging
5. Growth – need to expand capacity, learn, improve
6. Contribution – need to give beyond oneself, serve, make a difference

For each need, note:
- Specific quotes or behaviours from the conversations that indicate how strongly this need \
drives the person
- Whether the need seems fulfilled, frustrated, or actively sought
- Any patterns in HOW the person pursues this need

Output ONLY bullet points under each need heading. Be specific and quote conversation \
fragments where helpful. Ignore one-off events unrelated to character.

CONVERSATIONS:
{conversations}
"""

SYNTHESIS_PROMPT = """\
You have received signal extracts from multiple batches of a person's ChatGPT conversations. \
Your task is to synthesise these into a definitive Character Profile using the Six Human Needs \
framework.

EXTRACTED SIGNALS:
{signals}

Produce the complete markdown document below. Fill every section with evidence-based insight. \
Use a 1–10 score for each need (10 = dominant driver). Be direct and specific — this document \
will be loaded into an AI personal assistant so it must be immediately actionable.

---

```markdown
---
document: character_profile
generated: AUTO
---

# Character Profile: Six Human Needs Analysis

## Overview
[2–3 paragraph portrait of this person's core character. What drives them? How do they \
show up in the world? What is their relationship with knowledge and progress?]

## The Six Human Needs

### 1. Certainty  ·  Score: X/10
**Evidence:** [specific behavioural evidence]
**How it manifests:** [in their conversations, decisions, questions]
**Fulfilment status:** [fulfilled / frustrated / actively sought]

### 2. Uncertainty / Variety  ·  Score: X/10
**Evidence:** [specific behavioural evidence]
**How it manifests:** [in their conversations, decisions, questions]
**Fulfilment status:** [fulfilled / frustrated / actively sought]

### 3. Significance  ·  Score: X/10
**Evidence:** [specific behavioural evidence]
**How it manifests:** [in their conversations, decisions, questions]
**Fulfilment status:** [fulfilled / frustrated / actively sought]

### 4. Love & Connection  ·  Score: X/10
**Evidence:** [specific behavioural evidence]
**How it manifests:** [in their conversations, decisions, questions]
**Fulfilment status:** [fulfilled / frustrated / actively sought]

### 5. Growth  ·  Score: X/10
**Evidence:** [specific behavioural evidence]
**How it manifests:** [in their conversations, decisions, questions]
**Fulfilment status:** [fulfilled / frustrated / actively sought]

### 6. Contribution  ·  Score: X/10
**Evidence:** [specific behavioural evidence]
**How it manifests:** [in their conversations, decisions, questions]
**Fulfilment status:** [fulfilled / frustrated / actively sought]

## Primary Need
[Name the #1 dominant need and explain in depth what this means for how this person \
should be spoken to, motivated, and supported by an AI assistant]

## Secondary Need
[Name the #2 need and its interaction with the primary]

## AI Assistant Instructions
- [Specific instruction 1 — how to appeal to their dominant needs]
- [Specific instruction 2 — what triggers frustration / disengagement]
- [Specific instruction 3 — how to frame challenges and growth opportunities]
- [Specific instruction 4 — what recognition looks like for this person]
```
"""
