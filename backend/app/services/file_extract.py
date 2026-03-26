from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader


def extract_text(path: Path, mime: str, original_name: str, max_chars: int = 8000) -> str | None:
    ext = path.suffix.lower()
    text = ""
    try:
        if ext == ".pdf" or "pdf" in mime:
            reader = PdfReader(str(path))
            parts = []
            for page in reader.pages[:30]:
                t = page.extract_text() or ""
                if t:
                    parts.append(t)
            text = "\n".join(parts)
        elif ext == ".docx":
            doc = Document(str(path))
            text = "\n".join(p.text for p in doc.paragraphs if p.text)
        elif ext in {".txt", ".md", ".markdown", ".csv"}:
            raw = path.read_text(encoding="utf-8", errors="replace")
            text = raw
        else:
            return None
    except Exception:
        return None
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_chars:
        text = text[:max_chars] + "…[已截断]"
    return text or None
