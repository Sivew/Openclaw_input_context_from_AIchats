"""
Generator: 04_knowledge_base.md
Domains of expertise, depth levels, and working mental models.
"""

DOCUMENT_ID = "04"
DOCUMENT_NAME = "Knowledge Base"
FILENAME = "04_knowledge_base.md"

CHUNK_EXTRACTION_PROMPT = """\
You are analysing a person's ChatGPT conversation history to map their knowledge base.

Below is a batch of conversations. Extract signals about what this person KNOWS well:
- Domains where they demonstrate clear understanding (not just asking, but explaining, reasoning,
  critiquing, or extending ideas)
- Mental models they apply (first-principles thinking, analogical reasoning, systems thinking, etc.)
- Books, frameworks, methodologies, or thinkers they reference or are clearly influenced by
- Concepts they return to repeatedly as foundations for other questions
- Beliefs or assumptions they hold firmly about how the world works
- Areas where they have APPLIED knowledge (not just theoretical — they have done it)

Also note:
- Areas where their knowledge has visible holes or outdated information
- Topics where they have strong opinions that may be incomplete

Output structured bullet points. Quote conversation fragments as evidence where possible.

CONVERSATIONS:
{conversations}
"""

SYNTHESIS_PROMPT = """\
You have received knowledge signal extracts from multiple batches of a person's ChatGPT \
conversations. Synthesise these into a Knowledge Base document.

EXTRACTED SIGNALS:
{signals}

Produce the complete markdown document below. This document helps an AI assistant calibrate \
what it can reference without explanation, what frameworks resonate with this person, and \
where to pitch the level of discourse.

---

```markdown
---
document: knowledge_base
generated: AUTO
---

# Knowledge Base

## Core Domains of Expertise
*(Areas where this person demonstrates applied, not just theoretical, knowledge)*

### [Domain 1]
- **Depth:** [surface / working / deep / expert]
- **Evidence:** [what they said/did that demonstrates this]
- **Key concepts mastered:** [list]
- **Gaps within domain:** [what is missing]

### [Domain 2]
*(repeat for each major domain)*

---

## Mental Models & Thinking Frameworks
*(The lenses through which this person consistently frames problems)*

| Framework / Model | Evidence of Use | Strength |
|---|---|---|
| [model] | [evidence] | [weak / moderate / strong] |

---

## Intellectual Influences
*(Books, thinkers, methodologies they reference or are clearly shaped by)*

- [Name / Title]: [how it shows up in their thinking]

---

## Recurring Foundational Concepts
*(Ideas this person uses as building blocks across many different topics)*

1. [concept] — [how they apply it]

---

## Applied Experience
*(Things they have DONE, not just read about)*

- [area]: [evidence of real-world application]

---

## Knowledge Boundary Map
*(Where their understanding trails off — important for the AI assistant)*

| Topic | What They Know | What They Miss | Priority to Fill |
|---|---|---|---|
| [topic] | [known part] | [gap] | [High/Medium/Low] |

---

## AI Assistant Calibration
- **Discourse level:** [How sophisticated can explanations be by default?]
- **Safe to reference without explanation:** [list of frameworks/concepts]
- **Always need scaffolding:** [list of concepts that confuse them]
- **Resonant frameworks to use:** [which models to reach for when explaining new things]
```
"""
