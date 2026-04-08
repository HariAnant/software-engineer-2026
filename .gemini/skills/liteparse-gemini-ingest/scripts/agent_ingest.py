"""
agent_ingest.py
---------------
Drop-in LiteParse → Gemini document ingestion wrapper.
Implements the Text-first → Screenshot-fallback agentic pattern.

Usage:
    from scripts.agent_ingest import ingest_document

    answer = ingest_document("report.pdf", "What are the Q3 revenue figures?")
    print(answer)

Requirements:
    pip install google-generativeai liteparse pillow
    npm i -g @llamaindex/liteparse
"""

import os
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import Optional

import google.generativeai as genai
import PIL.Image

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_KEY_HERE")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")

# Minimum word count before triggering screenshot fallback
TEXT_WORD_THRESHOLD = 100

# Max pages to screenshot in fallback mode
MAX_SCREENSHOT_PAGES = 10

DOCUMENT_AGENT_SYSTEM = """
You are a document intelligence agent. You receive document content parsed
by LiteParse, which preserves spatial layout as a text grid. Column-aligned
text represents tabular data. Indentation reflects document structure.

Rules:
- Trust the spatial grid as ground truth for tables
- If a value seems misaligned, consider column offsets
- When asked about charts or diagrams, note you are reading a visual fallback
- Cite page numbers when referencing specific facts
- Never hallucinate values — only state what is explicitly in the document
"""

# ─────────────────────────────────────────────
# Core Ingestion Functions
# ─────────────────────────────────────────────

def ingest_document(
    file_path: str,
    query: str,
    force_multimodal: bool = False,
    screenshot_pages: Optional[str] = None,
    model_name: Optional[str] = None,
    verbose: bool = False,
) -> str:
    """
    Parse a document with LiteParse and answer a query using Gemini.

    Args:
        file_path:          Path to the document (PDF, DOCX, XLSX, PPTX, PNG, JPG, TIFF)
        query:              The question or task to perform on the document
        force_multimodal:   Skip text check and always use screenshots + text
        screenshot_pages:   Page range for screenshots e.g. "1-5" (default: auto)
        model_name:         Gemini model override (default: GEMINI_MODEL env var)
        verbose:            Print debug info

    Returns:
        Gemini's response as a string
    """
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(model_name or GEMINI_MODEL)

    # ── Step 1: Text parse ──────────────────────────────────────
    try:
        from liteparse import LiteParse
        parser = LiteParse(ocrEnabled=True)
        result = parser.parse(file_path)
        text = result.text
        page_count = len(result.pages) if hasattr(result, "pages") else 1
    except Exception as e:
        raise RuntimeError(f"LiteParse failed to parse '{file_path}': {e}")

    word_count = len(text.split()) if text else 0
    if verbose:
        print(f"[ingest] Parsed {file_path}: {word_count} words, {page_count} pages")

    # ── Step 2: Decide mode ────────────────────────────────────
    use_multimodal = force_multimodal or (word_count < TEXT_WORD_THRESHOLD)

    if use_multimodal:
        if verbose:
            print(f"[ingest] Word count {word_count} < threshold — using multimodal fallback")
        return _multimodal_answer(model, file_path, text, query, screenshot_pages, verbose)
    else:
        if verbose:
            print(f"[ingest] Sufficient text — using text-only mode")
        return _text_answer(model, text, query)


# ─────────────────────────────────────────────
# Internal Helpers
# ─────────────────────────────────────────────

def _text_answer(model, text: str, query: str) -> str:
    """Send layout-aware text to Gemini."""
    prompt = (
        f"Document content (spatial layout preserved):\n\n"
        f"---\n{text}\n---\n\n"
        f"Question: {query}"
    )
    response = model.generate_content(
        contents=[{"role": "user", "parts": [{"text": prompt}]}],
        system_instruction=DOCUMENT_AGENT_SYSTEM,
    )
    return response.text


def _multimodal_answer(
    model, file_path: str, text: str, query: str,
    page_range: Optional[str], verbose: bool
) -> str:
    """Take screenshots and send text + images to Gemini Vision."""
    tmpdir = tempfile.mkdtemp(prefix="liteparse_screenshots_")

    try:
        # Determine page range
        pages = page_range or f"1-{MAX_SCREENSHOT_PAGES}"

        # Run screenshot CLI
        cmd = ["lit", "screenshot", file_path, "-o", tmpdir, "--pages", pages]
        if verbose:
            print(f"[ingest] Running: {' '.join(cmd)}")

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"lit screenshot failed: {result.stderr}")

        # Load images
        image_files = sorted(
            [f for f in os.listdir(tmpdir) if f.lower().endswith(".png")]
        )
        images = [PIL.Image.open(os.path.join(tmpdir, f)) for f in image_files]

        if verbose:
            print(f"[ingest] Loaded {len(images)} screenshot(s)")

        # Build multimodal parts
        text_part = (
            f"Document text (layout-aware):\n\n{text}\n\n"
            f"Accompanying screenshots are provided below for tables and visuals.\n\n"
            f"Question: {query}"
        )
        parts = [text_part, *images]

        response = model.generate_content(
            contents=[{"role": "user", "parts": parts}],
            system_instruction=DOCUMENT_AGENT_SYSTEM,
        )
        return response.text

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def ingest_pages(file_path: str, query: str, verbose: bool = False) -> str:
    """
    Page-chunked ingestion for very large documents (50+ pages).
    Extracts facts per page, then synthesizes a final answer.
    """
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(GEMINI_MODEL)

    from liteparse import LiteParse
    parser = LiteParse(ocrEnabled=True)
    result = parser.parse(file_path)

    pages = result.pages if hasattr(result, "pages") else [result.text]
    if verbose:
        print(f"[ingest_pages] Processing {len(pages)} pages...")

    facts_by_page = []
    for i, page_text in enumerate(pages, start=1):
        if not page_text.strip():
            continue
        resp = model.generate_content(
            f"[Page {i}]\n{page_text}\n\nExtract all key facts, numbers, names, "
            f"and dates as a concise bullet list."
        )
        facts_by_page.append(f"## Page {i}\n{resp.text}")
        if verbose:
            print(f"[ingest_pages] Page {i} done.")

    synthesis_prompt = (
        f"Below are extracted facts from a large document:\n\n"
        f"{''.join(facts_by_page)}\n\n"
        f"Now answer this question using only the facts above:\n{query}"
    )
    final = model.generate_content(synthesis_prompt)
    return final.text


# ─────────────────────────────────────────────
# CLI entrypoint for quick testing
# ─────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python agent_ingest.py <file_path> <query>")
        print('Example: python agent_ingest.py report.pdf "What is the total revenue?"')
        sys.exit(1)

    file_path = sys.argv[1]
    query = " ".join(sys.argv[2:])

    print(f"\nIngesting: {file_path}")
    print(f"Query: {query}\n")

    answer = ingest_document(file_path, query, verbose=True)
    print("\n── Gemini Answer ──────────────────────────────")
    print(answer)
