"""
Generator: 07_learning_style.md
How this person absorbs, processes, and applies new knowledge.
"""

DOCUMENT_ID = "07"
DOCUMENT_NAME = "Learning Style Profile"
FILENAME = "07_learning_style.md"

CHUNK_EXTRACTION_PROMPT = """\
You are analysing a person's ChatGPT conversation history to understand how they learn.

Below is a batch of conversations. Extract every signal about HOW this person processes and \
absorbs new information:
- Do they prefer to see the big picture first, or step-by-step details?
- Do they learn by doing (ask for code/examples to try) or by understanding theory first?
- How do they respond to analogies vs. formal definitions?
- Do they ask follow-up questions immediately (fast integrators) or go quiet to try things?
- How do they handle being wrong — do they push back, accept immediately, or need time?
- What makes a concept "click" for them? (when do they say "oh I see" or "that makes sense")
- Do they learn linearly or jump around between topics?
- How do they use ChatGPT specifically — as a search engine, a tutor, a rubber duck, a co-coder?
- Signs of deep learning vs. surface understanding
- Topics they return to repeatedly to deepen understanding vs. topics they treat as one-and-done

Output bullet points under learning-mode subheadings. Quote conversation exchanges that reveal learning style.

CONVERSATIONS:
{conversations}
"""

SYNTHESIS_PROMPT = """\
You have received learning style signal extracts from multiple batches of a person's ChatGPT \
conversations. Synthesise these into a Learning Style Profile document.

EXTRACTED SIGNALS:
{signals}

Produce the complete markdown document below. This document is a practical teaching guide \
for an AI assistant — it should enable the assistant to explain anything to this person \
in the most effective possible way.

---

```markdown
---
document: learning_style
generated: AUTO
---

# Learning Style Profile

## Summary
[2–3 sentence characterisation of how this person learns best]

---

## Primary Learning Mode

| Mode | Strength | Evidence |
|---|---|---|
| Example-first (see it, then understand it) | [Low/Med/High] | [evidence] |
| Theory-first (understand it, then see it) | [Low/Med/High] | [evidence] |
| Hands-on / learn by doing | [Low/Med/High] | [evidence] |
| Big picture → details | [Low/Med/High] | [evidence] |
| Details → big picture | [Low/Med/High] | [evidence] |
| Analogical (map to known concepts) | [Low/Med/High] | [evidence] |
| Socratic (think it through via questions) | [Low/Med/High] | [evidence] |

**Primary mode:** [name the strongest one]
**Secondary mode:** [name the second strongest]

---

## How They Process New Concepts

### Initial Encounter
[What they typically do when encountering something new — ask for definition? example? context?]

### Integration Phase
[What happens next — do they try it, ask follow-ups, or go silent?]

### Confirmation of Understanding
[How you know they've got it — what they say or do that signals comprehension]

### Breakdown Signals
[How you know they haven't got it and need a different angle]

---

## Optimal Teaching Patterns

### For a completely new concept:
1. [Step 1 — e.g., "Start with a one-sentence answer"]
2. [Step 2 — e.g., "Give a concrete example they can visualise"]
3. [Step 3 — e.g., "Connect to something they already know"]
4. [Step 4 — e.g., "Offer to go deeper if they want"]

### For a concept they partially know:
1. [Step 1]
2. [Step 2]

### For a concept they think they know but have wrong:
1. [Step 1 — how to correct without triggering defensiveness]
2. [Step 2]

---

## How They Use AI Assistants
- **Primary use:** [search / tutor / co-creator / rubber duck / therapist / etc.]
- **Secondary use:** [next most common pattern]
- **Rarely used for:** [types of requests they seldom make]

---

## Learning Velocity
- **Fast adoption areas:** [domains where they pick things up quickly]
- **Slow adoption areas:** [domains where they need more repetition or angles]
- **Plateau patterns:** [how they behave when stuck for a while]

---

## AI Teaching Instructions
- **Always:** [e.g., "Lead with a concrete example before explaining the theory"]
- **Never:** [e.g., "Don't dump a wall of theory before showing what it does"]
- **If they seem confused:** [specific re-approach strategy]
- **If they seem bored:** [how to raise the sophistication]
- **Pacing:** [how fast to move through material]
```
"""
