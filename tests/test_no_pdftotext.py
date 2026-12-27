"""Enforce the ban on pdftotext/poppler in production, scripts, and tools."""

from __future__ import annotations

import ast
import tokenize
from io import StringIO
from pathlib import Path

from ruwritingstyles.config import PDF_EXTRACTOR_CHAIN

REPO_ROOT = Path(__file__).resolve().parents[1]
SCAN_DIRS = ("src", "scripts", "tools")
ALLOWED_FILES = {
    REPO_ROOT / "tools" / "benchmark_extractors.py",
}
BANNED_TOKENS = ("pdftotext", "poppler")


def _non_comment_code_has_banned_token(path: Path) -> list[tuple[int, str]]:
    """Return (lineno, token) pairs where a banned token appears outside comments/docstrings."""
    source = path.read_text(encoding="utf-8")
    hits: list[tuple[int, str]] = []

    # Collect docstring line ranges so explanatory docstrings are allowed.
    docstring_lines: set[int] = set()
    try:
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if (
                    node.body
                    and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)
                ):
                    doc_node = node.body[0]
                    for ln in range(doc_node.lineno, (doc_node.end_lineno or doc_node.lineno) + 1):
                        docstring_lines.add(ln)
    except SyntaxError:
        pass

    for tok in tokenize.generate_tokens(StringIO(source).readline):
        if tok.type == tokenize.COMMENT:
            continue
        if tok.start[0] in docstring_lines and tok.type == tokenize.STRING:
            continue
        lowered = tok.string.lower()
        for banned in BANNED_TOKENS:
            if banned in lowered:
                hits.append((tok.start[0], tok.string))
    return hits


def test_pdf_extractor_chain_excludes_pdftotext() -> None:
    for entry in PDF_EXTRACTOR_CHAIN:
        lowered = str(entry).lower()
        assert "pdftotext" not in lowered, f"PDF_EXTRACTOR_CHAIN must not include pdftotext: {entry!r}"
        assert "poppler" not in lowered, f"PDF_EXTRACTOR_CHAIN must not include poppler: {entry!r}"


def test_no_pdftotext_in_code() -> None:
    violations: list[str] = []
    for rel_dir in SCAN_DIRS:
        base = REPO_ROOT / rel_dir
        if not base.exists():
            continue
        for py_file in sorted(base.rglob("*.py")):
            if py_file in ALLOWED_FILES:
                continue
            for lineno, token in _non_comment_code_has_banned_token(py_file):
                rel = py_file.relative_to(REPO_ROOT)
                violations.append(f"{rel}:{lineno}: {token}")
    assert not violations, (
        "pdftotext/poppler must not be used in code (returns zero Cyrillic on this corpus):\n"
        + "\n".join(violations)
    )
