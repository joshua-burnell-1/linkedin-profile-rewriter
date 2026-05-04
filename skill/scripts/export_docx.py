# ABOUTME: Minimal markdown-to-docx fallback for the linkedin-profile-rewriter skill.
# ABOUTME: Prefer the `docx` Claude skill if available; this exists so the skill works without it.

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def _require_python_docx():
    try:
        from docx import Document  # type: ignore
        return Document
    except ImportError:
        sys.stderr.write(
            "python-docx is required for export_docx.py.\n"
            "Install with: pip install python-docx\n"
            "Or use the `docx` Claude skill instead, which handles markdown to docx natively.\n"
        )
        sys.exit(1)


HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
BULLET_RE = re.compile(r"^\s*[-*•]\s+(.*)$")
CODE_FENCE_RE = re.compile(r"^```")


def convert(markdown_text: str, out_path: Path) -> None:
    """Convert a subset of markdown to .docx.

    Supports: H1-H6 headings, paragraphs, bullet lists, fenced code blocks (rendered as
    monospace paragraphs). Tables, inline formatting, and links are NOT supported — they
    pass through as literal text. This is a fallback; the `docx` skill is preferred.
    """
    Document = _require_python_docx()
    doc = Document()

    in_code = False
    for raw in markdown_text.splitlines():
        line = raw.rstrip()

        if CODE_FENCE_RE.match(line):
            in_code = not in_code
            continue

        if in_code:
            p = doc.add_paragraph(line)
            p.style = doc.styles["No Spacing"]
            for run in p.runs:
                run.font.name = "Courier New"
            continue

        if not line.strip():
            doc.add_paragraph()
            continue

        h = HEADING_RE.match(line)
        if h:
            level = min(len(h.group(1)), 6)
            doc.add_heading(h.group(2), level=level)
            continue

        b = BULLET_RE.match(line)
        if b:
            doc.add_paragraph(b.group(1), style="List Bullet")
            continue

        doc.add_paragraph(line)

    doc.save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert profile.md to profile.docx (minimal fallback; prefer the `docx` Claude skill)."
    )
    parser.add_argument("--input", type=Path, required=True, help="Path to markdown input.")
    parser.add_argument("--output", type=Path, required=True, help="Path to .docx output.")
    args = parser.parse_args()

    markdown_text = args.input.read_text(encoding="utf-8")
    convert(markdown_text, args.output)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
