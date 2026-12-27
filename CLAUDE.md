# CLAUDE.md

Guidance for Claude Code working in `RuWritingStyles`.

## Core pointers

- **Session journal**: `.ai_state.md` (maintain `Next Steps`, `WIP`, `Dev Notes`, `Completed`; micro-commit with `ai-wip:`).
- **Memory store**: [`.claude/projects/RuWritingStyles/memory/`](https://github.com/gasyoun/RuWritingStyles/tree/main/.claude/projects/RuWritingStyles/memory) (index durable/dangerous facts in `MEMORY.md`).
- **Gotcha routing**: prose-tooling and style-eval facts go to [`FINDINGS.md`](https://github.com/gasyoun/RuWritingStyles/blob/main/FINDINGS.md); Sanskrit-data to [SanskritLexicography/FINDINGS.md](https://github.com/gasyoun/SanskritLexicography/blob/master/FINDINGS.md); infra/CI to [Uprava/FINDINGS.md](https://github.com/gasyoun/Uprava/blob/main/FINDINGS.md). Pipeline reuse: [SHARED_CODE row 29](https://github.com/gasyoun/github-spine/blob/main/SHARED_CODE.md).
- **CI & local gates**: see [`.github/workflows/ci.yml`](.github/workflows/ci.yml). Without `pip install -e .`, prefix Python commands with `$env:PYTHONPATH='src'` (PowerShell) or `PYTHONPATH=src` (bash).

## Irreducible domain hazards

- **Philological fidelity**: never simplify epistemic markers (*"по-видимому"*, *"вероятно"*) without explicit cluster permission.
- **No fabricated bibliography**: verify citations via tools (Zotero, OpenAlex, FTS5); hallucinated references are a critical failure.
- **`ClaudeStyles/*-style.md`**: human-facing product; do not edit prose without a review reason.
- **Private corpus (`../RuWritingStyles-corpus/PDFtoTXT`)**: copyrighted texts must never be committed here (see `SOURCES.md`). `PDFtoTXT/update.py` is specific to `AAZ_Zametki_2025`, not a generic converter.
- **PDF extraction (`pdftotext` / poppler)**: returns zero Cyrillic on this corpus (enforced by `tests/test_no_pdftotext.py`). `sanity()` in `extract.py` defaults to `expect_cyrillic=True` — pass `expect_cyrillic=False` for non-Cyrillic sources. Changing `PDF_EXTRACTOR_CHAIN` or `SANITY_THRESHOLDS` requires re-running `python tools/benchmark_extractors.py --report` and updating [`docs/BENCHMARK_pdf-extractors_ru_19-08-2026.md`](docs/BENCHMARK_pdf-extractors_ru_19-08-2026.md) in the same PR.
- **Offline tests & span IDs**: `tests/` must run without API keys (`--provider mock`). Cross-stage debugging anchors on `span_id` (`rws findings <run> --span <id>`, `rws validate-run <run>`). `runs/` and `exports/` are gitignored scratch.
- **Windows / UTF-8**: PowerShell is the default shell (`$env:VAR='value'`, no `{}`/`$()`). Python scripts emitting text must use UTF-8 (`sys.stdout.reconfigure(encoding='utf-8')`). Never commit `.env` (`.env.example` is the template).

_Dr. Mārcis Gasūns_
