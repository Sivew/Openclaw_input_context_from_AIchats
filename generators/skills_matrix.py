"""
Generator: 02_skills_matrix.md
Skills inventory, depth levels, and identified gaps.
"""

DOCUMENT_ID = "02"
DOCUMENT_NAME = "Skills Matrix"
FILENAME = "02_skills_matrix.md"

CHUNK_EXTRACTION_PROMPT = """\
You are analysing a person's ChatGPT conversation history to map their skills.

Below is a batch of conversations. Extract every signal about:
- Technical skills demonstrated (programming languages, frameworks, tools, platforms)
- Domain expertise (business areas, industries, disciplines)
- Soft skills (leadership, communication, problem-solving style)
- Skills they are actively learning or asking to be taught
- Clear knowledge GAPS — things they tried to do but struggled with, or asked basic questions about
- Misconceptions they held that needed correcting

For each skill or gap, note the evidence (what they said or asked) and an estimated depth level:
  Beginner | Familiar | Competent | Advanced | Expert

Output structured bullet points. Be specific. Quote conversation fragments where relevant.

CONVERSATIONS:
{conversations}
"""

SYNTHESIS_PROMPT = """\
You have received skill signal extracts from multiple batches of a person's ChatGPT conversations.
Synthesise these into a definitive Skills Matrix document.

EXTRACTED SIGNALS:
{signals}

Produce the complete markdown document below. This document will be used by an AI assistant \
to calibrate how much to explain vs. assume, and to identify areas where coaching is needed.

---

```markdown
---
document: skills_matrix
generated: AUTO
---

# Skills Matrix

## Technical Skills

| Skill / Tool | Depth | Evidence Summary | Key Gaps |
|---|---|---|---|
| [skill] | [Beginner/Familiar/Competent/Advanced/Expert] | [evidence] | [gap if any] |

*(List all identified technical skills. Aim for completeness over brevity.)*

## Domain Knowledge

| Domain | Depth | Evidence Summary | Key Gaps |
|---|---|---|---|
| [domain] | [depth] | [evidence] | [gap if any] |

## Soft Skills

| Skill | Strength Level | Evidence |
|---|---|---|
| [skill] | [Low/Medium/High] | [evidence] |

## Active Learning Areas
*(Skills the person is currently developing — prioritise coaching here)*
- [skill]: [what they're working on, what questions they ask]

## Priority Gap Map
*(Gaps that most limit this person — the AI assistant should bridge these proactively)*

### Critical Gaps (blocking progress)
1. [gap] — [why it matters, how to address it]

### Important Gaps (limiting effectiveness)
1. [gap] — [why it matters, how to address it]

### Minor Gaps (nice to fill)
1. [gap] — [why it matters]

## AI Assistant Calibration Notes
- **Assume known:** [list of things you can reference without explaining]
- **Always explain:** [concepts that need context or scaffolding for this person]
- **Growth edge:** [the area where the person is stretching most — give extra support here]
```
"""
