# Gemini Integration Reference

Complete patterns for feeding LiteParse output into Google Gemini models.

---

## SDK Installation

### Python
```bash
pip install google-generativeai liteparse
```

### TypeScript / JavaScript
```bash
npm i @google/generative-ai @llamaindex/liteparse
```

---

## Pattern 1 — Simple Text Ingestion (Python)

Best for: reports, articles, papers, contracts.

```python
import google.generativeai as genai
from liteparse import LiteParse

genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel("gemini-2.0-flash")

parser = LiteParse()
result = parser.parse("document.pdf")

prompt = f"""You are a document analyst. Here is the full document text:

---
{result.text}
---

Answer the following question based only on the document above:
{user_query}"""

response = model.generate_content(prompt)
print(response.text)
```

---

## Pattern 2 — Multimodal Ingestion (Python)

Best for: financial tables, charts, slide decks, mixed-layout PDFs.

```python
import google.generativeai as genai
import PIL.Image
import subprocess
import os
from liteparse import LiteParse

genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel("gemini-2.0-flash")

def parse_with_screenshots(file_path: str, pages: str = "1-5") -> tuple[str, list]:
    """Returns (text, list_of_PIL_images)."""
    parser = LiteParse(ocrEnabled=True)
    result = parser.parse(file_path)

    out_dir = "./liteparse_screenshots"
    os.makedirs(out_dir, exist_ok=True)
    subprocess.run([
        "lit", "screenshot", file_path,
        "-o", out_dir, "--pages", pages
    ], check=True)

    images = [
        PIL.Image.open(os.path.join(out_dir, f))
        for f in sorted(os.listdir(out_dir))
        if f.lower().endswith(".png")
    ]
    return result.text, images


text, images = parse_with_screenshots("annual_report.pdf", pages="1-10")

parts = [
    f"Document text (layout-aware):\n\n{text}\n\nQuestion: {user_query}",
    *images   # PIL.Image objects — Gemini Vision accepts these directly
]

response = model.generate_content(parts)
print(response.text)
```

---

## Pattern 3 — Page-Chunked Streaming (Python)

Best for: large documents (50+ pages), when context window is tight.

```python
from liteparse import LiteParse
import google.generativeai as genai

genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel("gemini-2.0-flash")

parser = LiteParse()
result = parser.parse("large_document.pdf")

facts = []
for i, page_text in enumerate(result.pages, start=1):
    if not page_text.strip():
        continue
    resp = model.generate_content(
        f"[Page {i}]\n{page_text}\n\nExtract all key facts, numbers, and names as a bullet list."
    )
    facts.append(f"## Page {i}\n{resp.text}")

# Final synthesis pass
synthesis = model.generate_content(
    f"Below are extracted facts from a large document:\n\n{''.join(facts)}\n\nAnswer: {user_query}"
)
print(synthesis.text)
```

---

## Pattern 4 — TypeScript / JavaScript

```typescript
import { GoogleGenerativeAI } from "@google/generative-ai";
import { LiteParse } from "@llamaindex/liteparse";
import * as fs from "fs";

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY!);
const model = genAI.getGenerativeModel({ model: "gemini-2.0-flash" });

const parser = new LiteParse({ ocrEnabled: true });
const result = await parser.parse("document.pdf");

const response = await model.generateContent([
  {
    text: `Document content:\n\n${result.text}\n\nQuestion: ${userQuery}`,
  },
]);

console.log(response.response.text());
```

### Multimodal (TypeScript)
```typescript
import { GoogleGenerativeAI, Part } from "@google/generative-ai";
import { LiteParse } from "@llamaindex/liteparse";
import * as fs from "fs";
import { execSync } from "child_process";
import * as path from "path";

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY!);
const model = genAI.getGenerativeModel({ model: "gemini-2.0-flash" });

// Parse text
const parser = new LiteParse({ ocrEnabled: true });
const result = await parser.parse("report.pdf");

// Generate screenshots
execSync("lit screenshot report.pdf -o ./screenshots --pages 1-5");

// Build multimodal parts
const imageParts: Part[] = fs
  .readdirSync("./screenshots")
  .filter((f) => f.endsWith(".png"))
  .sort()
  .map((f) => ({
    inlineData: {
      mimeType: "image/png",
      data: fs.readFileSync(path.join("./screenshots", f)).toString("base64"),
    },
  }));

const response = await model.generateContent([
  { text: `Document text:\n\n${result.text}\n\nQuestion: ${userQuery}` },
  ...imageParts,
]);

console.log(response.response.text());
```

---

## Gemini Model Selection

| Model | Use Case | Notes |
|---|---|---|
| `gemini-2.0-flash` | Default — speed + quality | Best for most document QA |
| `gemini-2.0-pro` | Complex reasoning over long docs | Higher latency |
| `gemini-1.5-flash` | Older, cheaper fallback | 1M token context |
| `gemini-1.5-pro` | Very long document chains | 1M token context |

Gemini 2.0 Flash supports up to ~128K tokens. For documents exceeding this, use page-chunked streaming (Pattern 3).

---

## System Prompt Template for Document Agents

```python
DOCUMENT_AGENT_SYSTEM = """
You are a document intelligence agent. You receive document content parsed 
by LiteParse, which preserves spatial layout as a text grid. Column-aligned 
text represents tabular data. Indentation reflects document structure.

Rules:
- Trust the spatial grid as ground truth for tables
- If a value seems misaligned, consider column offsets
- When asked about charts or diagrams, request screenshot fallback
- Cite page numbers when referencing specific facts
- Never hallucinate values — only state what is explicitly in the document
"""

response = model.generate_content(
    contents=[{"role": "user", "parts": [document_prompt]}],
    system_instruction=DOCUMENT_AGENT_SYSTEM
)
```
