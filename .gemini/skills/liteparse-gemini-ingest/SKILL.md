---
name: liteparse-gemini-ingest
description: >
  Parse and ingest local documents (PDF, DOCX, XLSX, PPTX, PNG, JPG, TIFF) into
  Gemini agents using LiteParse — a zero-dependency, locally-executed document parser
  built for AI agent pipelines. Triggers on any request to read, parse, extract, or
  ingest a file before passing it to a Gemini model. Also triggers on: "parse this PDF
  for Gemini", "ingest document", "read file for AI", "extract text from PDF", "load
  this doc into my agent", "pass document to Gemini", "make this file readable for AI",
  "document ingestion pipeline", "OCR this file", "LiteParse". Always use this skill
  whenever a Gemini agent needs to consume document content — never hardcode pypdf or
  raw file reads when a better layout-aware parser is available.
compatibility:
  requires:
    - Node.js >= 18 (for LiteParse CLI / TS library)
    - Python >= 3.9 (for Python wrapper, optional)
    - google-generativeai Python SDK  OR  @google/generative-ai npm package
    - LibreOffice (optional, for DOCX/XLSX/PPTX → PDF conversion)
    - ImageMagick (optional, for image → PDF conversion)
---

# LiteParse → Gemini Ingestion Skill

## What This Skill Does

This skill equips a Gemini agent to **parse any document locally, without cloud round-trips**, and feed the result cleanly into Gemini's context. It implements the recommended **Text-first → Screenshot-fallback** pattern:

1. **Fast text parse** → feed to Gemini for reasoning
2. **Screenshot fallback** → feed as inline images when the agent needs deeper visual analysis (tables, charts, complex layouts)

---

## Phase 0 — One-Time Setup

Run setup once per machine / container:

```bash
# Install LiteParse CLI globally
npm i -g @llamaindex/liteparse

# Verify
lit --version

# (Optional) Python wrapper — only if using Python SDK
pip install liteparse
```

If LibreOffice or ImageMagick are missing and you need DOCX/XLSX/PPTX or image support, see `references/setup.md`.

---

## Phase 1 — Parse the Document

### A. CLI (quick, great for scripting)

```bash
# Text extraction (default — always start here)
lit parse report.pdf

# Pipe directly into your script
lit parse report.pdf > parsed_output.txt

# Screenshot specific pages (0-indexed, for multimodal fallback)
lit screenshot report.pdf -o "./report_images" --pages "1-3"

# Scanned / image-heavy PDF (Tesseract OCR auto-invoked)
lit parse scanned.pdf

# External OCR for higher accuracy (PaddleOCR / EasyOCR)
lit parse scanned.pdf --ocr-server http://localhost:8000/ocr
```

### B. TypeScript / JavaScript library

```typescript
import { LiteParse } from '@llamaindex/liteparse';

const parser = new LiteParse({ ocrEnabled: true });
const result = await parser.parse('document.pdf');

// result.text   → layout-aware plain text (spatial grid preserved)
// result.pages  → per-page text arrays
// result.images → bounding-box data if screenshots were captured
```

### C. Python library

```python
from liteparse import LiteParse

parser = LiteParse()
result = parser.parse("document.pdf")

print(result.text)        # full layout-aware text
print(result.pages[0])    # first page only
```

---

## Phase 2 — Feed into Gemini

Read `references/gemini-integration.md` for complete patterns. Quick reference below.

### 2A — Text-only context (fastest, default)

```python
import google.generativeai as genai
from liteparse import LiteParse

genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel("gemini-2.0-flash")

parser = LiteParse()
result = parser.parse("report.pdf")

response = model.generate_content([
    f"Here is the document content:\n\n{result.text}\n\nUser question: {user_query}"
])
print(response.text)
```

### 2B — Multimodal: text + screenshots (for tables, charts, diagrams)

```python
import google.generativeai as genai
import PIL.Image, subprocess, os
from liteparse import LiteParse

genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel("gemini-2.0-flash")

# Step 1: fast text parse
parser = LiteParse()
result = parser.parse("report.pdf")

# Step 2: screenshot pages for visual fallback
os.makedirs("./report_images", exist_ok=True)
subprocess.run(["lit", "screenshot", "report.pdf",
                 "-o", "./report_images", "--pages", "1-5"])

screenshots = [
    PIL.Image.open(f"./report_images/{f}")
    for f in sorted(os.listdir("./report_images"))
    if f.endswith(".png")
]

# Step 3: Gemini multimodal call
parts = [f"Document text:\n\n{result.text}\n\nQuestion: {user_query}"]
parts.extend(screenshots)    # Gemini Vision accepts PIL.Image objects

response = model.generate_content(parts)
print(response.text)
```

### 2C — Streaming long documents

For documents > ~50 pages, chunk by page and stream:

```python
for i, page_text in enumerate(result.pages):
    # Send page-by-page to avoid context overflow
    response = model.generate_content([
        f"[Page {i+1}]\n{page_text}\n\nExtract key facts."
    ])
    print(f"Page {i+1}:", response.text)
```

---

## Phase 3 — Choosing the Right Mode

| Scenario | Recommended Mode |
|---|---|
| Text-heavy PDF (reports, papers) | Text parse → Gemini text |
| Table-heavy / financial | Text parse (LiteParse spatial grid) → Gemini text |
| Scanned / image PDF | OCR mode (`ocrEnabled: true`) → text |
| Charts, diagrams, infographics | Screenshot fallback → Gemini Vision |
| DOCX / XLSX / PPTX | LiteParse auto-converts via LibreOffice → text |
| Mixed (text + visuals) | Text first; screenshot on specific pages only |

---

## Phase 4 — Agentic Loop Pattern (recommended for agents)

Implement this decision loop inside your Gemini agent:

```python
def ingest_document(file_path: str, query: str) -> str:
    """
    Agent-ready document ingestion with automatic fallback.
    Returns Gemini's answer grounded in the document.
    """
    parser = LiteParse(ocrEnabled=True)
    result = parser.parse(file_path)

    # Heuristic: if text is sparse (< 100 words), trigger screenshot fallback
    word_count = len(result.text.split())

    if word_count < 100:
        # Fall back to multimodal screenshots
        return _multimodal_parse(file_path, query)
    else:
        return _text_parse(result.text, query)
```

See `scripts/agent_ingest.py` for the complete runnable implementation.

---

## Format Compatibility

| Format | Support | Notes |
|---|---|---|
| PDF (native text) | ✅ Full | Spatial grid reconstruction |
| PDF (scanned) | ✅ OCR | Tesseract.js built-in, parallelized |
| DOCX | ✅ | Requires LibreOffice |
| XLSX | ✅ | Requires LibreOffice |
| PPTX | ✅ | Requires LibreOffice |
| PNG / JPG / TIFF | ✅ | Requires ImageMagick |

---

## Error Handling Checklist

- `lit: command not found` → run `npm i -g @llamaindex/liteparse`
- `LibreOffice not found` → see `references/setup.md`
- Empty `result.text` on scanned PDF → enable `ocrEnabled: true`
- Gemini context overflow → switch to page-chunking (Phase 2C)
- Table columns garbled → this is expected for very wide tables; use screenshot fallback for those specific pages

---

## References

- `references/gemini-integration.md` — Full Python & JS SDK integration patterns  
- `references/setup.md` — LibreOffice, ImageMagick, PaddleOCR setup  
- `scripts/agent_ingest.py` — Drop-in agentic ingestion wrapper for Python

## External Links

- [LiteParse GitHub](https://github.com/run-llama/liteparse)
- [LiteParse Docs](https://developers.llamaindex.ai/liteparse/)
- [LiteParse Agent Skills](https://github.com/run-llama/llamaparse-agent-skills)
