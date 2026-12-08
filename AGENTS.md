# Project: RuWritingStyles Agent Engineering

**Session start:**
1. Read [`docs/roadmap-2026-q3.md`](docs/roadmap-2026-q3.md) and [`CHANGELOG.md`](CHANGELOG.md) to orient on current state.
2. See [`CLAUDE.md`](CLAUDE.md) for core pointers and irreducible domain hazards, and [`.github/workflows/ci.yml`](.github/workflows/ci.yml) for the CI gate.

**Domain rules:**
- **Harness Over Model**: Council/Verifier logic takes priority over prompt tweaks.
- **Philological Fidelity**: Never simplify epistemic markers (*"по-видимому"*, *"вероятно"*) without explicit cluster permission.
- **Agentic Autonomy**: Verify hypotheses and citations via tools (Zotero, OpenAlex, FTS5); hallucinated bibliography is a critical failure.
- **PDF Extraction**: Never use `pdftotext` (returns zero Cyrillic; enforced by `tests/test_no_pdftotext.py`). Use `PDF_EXTRACTOR_CHAIN` (`config.py`) + `sanity()` (`extract.py`).

_Dr. Mārcis Gasūns_
