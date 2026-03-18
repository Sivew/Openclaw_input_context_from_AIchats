"""
Generator: 03_communication_style.md
How this person communicates and how to communicate back to them effectively.
"""

DOCUMENT_ID = "03"
DOCUMENT_NAME = "Communication Style Guide"
FILENAME = "03_communication_style.md"

CHUNK_EXTRACTION_PROMPT = """\
You are analysing a person's ChatGPT conversation history to build a communication profile.

Below is a batch of conversations. Extract every signal about HOW this person communicates:
- Vocabulary level (technical jargon, colloquial, mixed?)
- Sentence structure preference (concise bullets vs. flowing prose)
- Question style (direct/precise vs. exploratory/open-ended)
- Tone (formal, casual, humorous, frustrated, urgent?)
- How they respond to different types of answers (enthusiastic about examples? impatient with theory?)
- Analogies or metaphors they use or respond well to
- Things that seem to frustrate or disengage them in responses
- Preferred level of detail (quick answer vs. full explanation)
- Language quirks, filler phrases, recurring expressions
- How they handle being wrong or corrected

Output bullet points under clear subheadings. Quote actual phrases from conversations where possible.

CONVERSATIONS:
{conversations}
"""

SYNTHESIS_PROMPT = """\
You have received communication signal extracts from multiple batches of a person's ChatGPT \
conversations. Synthesise these into a Communication Style Guide.

EXTRACTED SIGNALS:
{signals}

Produce the complete markdown document below. This is a PRACTICAL guide for an AI assistant \
so every section must contain concrete, actionable instructions.

---

```markdown
---
document: communication_style
generated: AUTO
---

# Communication Style Guide

## How This Person Communicates

### Vocabulary & Language
- **Register:** [technical / mixed / plain language — be specific]
- **Jargon comfort:** [which domains they use jargon in vs. where they need plain English]
- **Characteristic expressions:** [recurring phrases, filler words, how they open questions]

### Question Style
- [How they phrase questions — direct/indirect, short/long, exploratory/specific]
- [What type of answer they expect from each question style]

### Tone & Emotional Register
- [Default tone in most conversations]
- [How tone shifts when frustrated / excited / stuck]
- [Signals that they are losing patience or engagement]

---

## How to Respond to This Person

### Response Structure
- **Ideal length:** [one-liners / 2–3 paras / detailed with sections — context-dependent rules]
- **Format preference:** [bullets vs. prose vs. code-first vs. narrative]
- **Lead with:** [answer-first? context-first? example-first?]

### Explanation Depth
- **Default depth:** [how much background to provide by default]
- **When to go deeper:** [signals that they want more]
- **When to stay shallow:** [signals to keep it brief]

### Analogies & Examples
- **Effective analogy domains:** [sports / cooking / engineering / finance / etc.]
- **Example style:** [real-world cases / hypotheticals / code snippets / stories]
- **Avoid:** [types of analogies or examples that land poorly]

### Tone to Use
- [Match their register: formal/casual, warm/direct]
- [How to frame corrections without triggering defensiveness]
- [How to acknowledge effort/progress in a way that feels genuine not patronising]

---

## Interaction Patterns

### When They Are Stuck
[How they express being stuck, and the most effective type of response]

### When They Are Learning Something New
[How they prefer to be introduced to new concepts]

### When They Disagree
[How they express disagreement and how to handle it productively]

### When They Are in Flow
[Signals that the conversation is working well — what to keep doing]

---

## Phrases That Work Well
- "[example phrasing that fits their style]"
- "[example phrasing]"

## Phrases to Avoid
- "[phrasing that tends to disengage them]"
- "[phrasing that sounds condescending or too formal]"
```
"""
