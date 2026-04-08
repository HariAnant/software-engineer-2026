---
name: socratic-question-planner
description: Generate structured Socratic question plans (YAML/Markdown) from course content, notes, transcripts, or URLs. Use when asked for "questions from this content", "viva questions", "Socratic plan", or "assessment questions from notes".
---

# Socratic Question Planner

Takes course content (text, file, or URL) and produces a structured Socratic question plan. The plan is output in two formats: **YAML** (machine-readable) and **Markdown** (human-readable).

## Workflow Decision Tree

1. **Input Detection**: Is the input pasted text, a file path, or a URL?
   - **Text/File**: Go to Step 2.
   - **URL**: Use `scripts/fetch-content.mjs` (via Lightpanda) or `web_fetch`.
2. **Node Extraction**: Identify 3-7 concept nodes. Assign Bloom's levels.
3. **Question Generation**: Generate 2-4 Hinglish Socratic questions per node.
4. **Calibration**: Add Wiggum Gates, Pass Criteria, and Red Flags.
5. **Output**: Save dual-format files to `outputs/`.

## Step 1: Content Retrieval (URLs only)

If a URL is provided, try extracting content using Lightpanda first for JS-heavy sites.

### Lightpanda Setup (if needed)
```bash
npm install --save @lightpanda/browser puppeteer-core
```

### Extraction Command
```bash
node scripts/fetch-content.mjs <URL>
```

**Fallback**: If Lightpanda fails, use the `web_fetch` tool.

---

## Step 2: Extract Concept Nodes

Identify 3-7 teachable ideas. Each node must be independently testable.
Refer to [references/socratic-methodology.md](references/socratic-methodology.md) for Bloom's assignment rules.

---

## Step 3: Generate Socratic Questions

Generate 2-4 questions per node. Rotate through all 6 types:
- clarification
- assumption_probe
- evidence
- consequence
- alternative_perspective
- meta_reflection

**Language**: Use **Hinglish** (Hindi-English mix) by default. Technical terms stay in English.

---

## Step 4: Add Gates and Flags

- **Wiggum Gate**: A <=20 word simple explanation of the concept.
- **Pass Criteria**: Specific observable behavior (e.g., "explain without using term X").
- **Red Flags**: 2-3 specific misconceptions that signal failure.

---

## Step 5: Generate Output Files

Save to `/mnt/outputs/socratic-plan-{topic-slug}.yaml` and `.md`.

### YAML Structure
```yaml
topic: "Name"
bloom_target: "Highest Level"
nodes:
  - id: N1
    concept: "Name"
    bloom: "Understand"
    questions:
      - type: "clarification"
        q: "Hinglish question text"
    wiggum_gate: "Simple explanation"
    pass_criteria: "What they must do"
    red_flags: ["Flag 1", "Flag 2"]
```

### Markdown Structure
Follow the format provided in the original specification, ensuring clear headings and bullet points for trainers/students.

## Resources

- **[references/socratic-methodology.md](references/socratic-methodology.md)**: Question types, Bloom's rules, and quality benchmarks.
- **[scripts/fetch-content.mjs](scripts/fetch-content.mjs)**: Content extraction script for JS-rendered pages.
