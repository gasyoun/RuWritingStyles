# BUGHUNT FINDINGS — RuWritingStyles — 29.11.2026

_Created: 29-11-2026 (03:09 MSK) · Executor: GLM-5.3-Flash (zai-coding-plan/glm-5.3-flash) · Ruling: MG 26-09-2026 (nightly, one repo, auto-fix HIGH) · Baseline: origin/main @ `febacab`_

---

## Scope and method

Read-only static hunt over CODE: `src/` (42 modules), `tools/` (20 scripts), `scripts/` (8), `obsidian-plugin/src/` (12 TS), `web/src/`. Skipped: vendored copies, lockfiles, `node_modules/`, data giants, committed build artifacts. Method: full `py_compile` sweep; pattern sweeps (bare/deep excepts, mutable defaults, `shell=True`, eval/exec/pickle/yaml.load, secret shapes, SQL f-strings, off-by-one slicing, unguarded division, unescaped-HTML writes); targeted reads of the security surfaces (`api.py` S1/S4 guards, `db.py`, `budget.py`, `mcp_client.py`), money-adjacent code (`budget.py`, provider retry/pricing), the biggest logic files (`cli.py`, `providers.py`, `evals.py`, `extract.py`, `translit_lint.py` + TS twin); live probes (full pytest, port-busy dead-wiring probe, HTML-escaping probe, tools/scripts `--help` entrypoint sweep).

**Elapsed: ~17 min wall at this report's writing (hunt ~13 min, HIGH auto-fix landed before this PR so it could link it).**

## What verified green

- `python -m py_compile` over all of `src/`, `tools/`, `scripts/`: clean.
- Secrets scan (key/token shapes: `sk-…`, `ghp_…`, `AKIA…`, long-literal assignments to `api_key|token|secret|password`): clean (only `node_modules` vendor noise).
- `api.py`: S1 path-containment guard (`_within`, shared single primitive) present and used by static route + run-dir + input guard; S4 bearer auth is default-deny with `secrets.compare_digest`, WebSocket `?token=` fallback also digest-compared.
- `db.py` migration `ALTER TABLE`: f-string but name/type pairs are a hardcoded tuple — safe.
- Provider retry: retryable set `{429,500,502,503,504}`, Retry-After + ratelimit-reset header parsing sane; budget accounting raises loudly on paid providers omitting usage (`BudgetAccountingError`).
- `budget.py` division/money math: guarded (`_nonnegative_int`, `total_count > 0` checks).
- Full test suite (repo `.venv`, Python ≥3.10): **445 passed / 1 skipped / 114 subtests** after the HIGH-1 fix — the single failure is MEDIUM-2 below (pre-existing, environment-contract, not touched by the fix).
- HTML escaping in `html_summary.py`/`dashboard.py`: systematically escaped (`escape`/`_e`/`_attr`) — the pattern HIGH-1 violated.

## Findings

### 🔴 HIGH-1 — XSS: LLM output interpolated unescaped into `peer-review-ab.html` — **FIXED IN RUN (PR #295)**

- Where: `src/ruwritingstyles/cli.py`, `_write_peer_review_ab_report` — [`cli.py:1697`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/cli.py#L1697) (archetype), [`cli.py:1702`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/cli.py#L1702) (recommendation, also injected into a `class` attribute), [`cli.py:1706`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/cli.py#L1706) (comment `type` + `text`), [`cli.py:1700`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/cli.py#L1700) (run-dir name).
- Live evidence: the command is registered wiring ([`cli.py:463`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/cli.py#L463) `peer-review-ab` subparser); comments are free-form LLM JSON ([`peer_review.py:61`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/peer_review.py#L61)) reacting to the audited document; probe of the pre-fix code with `{"text": "<img src=x onerror=alert(1)>"}` emitted the raw tag into the HTML.
- Why it matters: harvested PDFs / user texts are untrusted intake; a model echo of document markup becomes executable HTML the moment the report is opened in a browser. The repo's own security reviews (S1–S7) and `html_summary.py` treat this class seriously — this writer missed the pass. Rank HIGH (security), not money/infra.
- Fix: PR [#295](https://github.com/gasyoun/RuWritingStyles/pull/295) (merged, `8e8bf0b`) — `html.escape(..., quote=True)` on all interpolations + regression test `PeerReviewAbReportEscapingTests` in `tests/test_cli_reports.py`. Suite green after fix (445 passed).

### 🟠 MEDIUM-1 — `_warn_if_port_busy` is dead on macOS and can crash `rws web` on Linux

- Where: [`cli.py:1730-1739`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/cli.py#L1730), called from `cmd_web` ([`cli.py:1774`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/cli.py#L1774)).
- Evidence (ran it): with port 8123 actually occupied, `_warn_if_port_busy(8123)` printed **no warning**; the raw pipeline `netstat -ano | findstr :8123` exits **127** on macOS (`findstr: command not found`) and the swallow only catches `CalledProcessError`, so the warning can never fire off-Windows — plus the failed pipeline's stderr (netstat usage dump) leaks to the terminal on every `rws web` start. On Linux, `netstat` itself is frequently absent (`net-tools` no longer default) → `FileNotFoundError` is **not caught** → web launcher crashes.
- Report only (MEDIUM per ruling): suggested fix is a socket-bind probe (portable, no shell, ~6 lines).

### 🟠 MEDIUM-2 — nkrya cache-key parity test red in the real estate layout (green in CI only because the sibling is absent there)

- Where: `tests/test_nkrya_evidence.py::CacheKeyTests::test_keys_match_the_upstream_client_when_available` ([`test_nkrya_evidence.py:43`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/tests/test_nkrya_evidence.py#L43)).
- Evidence (ran it): full suite in the repo `.venv` → `1 failed, 444 passed`. The test loads the sibling `SanskritLexicography/RussianTranslation/src/nkrya_client.py` standalone via `importlib`; that module imports `csl_pyutil` (shared lib, src-layout) which is not on `sys.path` in this repo's venv → `ModuleNotFoundError` → the deliberate fail-closed path fires. CI installs only `-e .[test,harvest,nkrya]` ([ci.yml:46](https://github.com/gasyoun/RuWritingStyles/blob/febacab/.github/workflows/ci.yml#L46)) and never checks the sibling out, so there the test **skips** — the parity contract is green in CI and red in every real full-estate checkout.
- Report only (MEDIUM, test-harness contract): fix shape is adding the sibling's `src/` to `sys.path` for the load, or installing `csl_pyutil` into the venv where the sibling exists.

### 🟡 LOW-1 — dead pointer: CHANGELOG points at a queue that does not exist

- [`CHANGELOG.md:5`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/CHANGELOG.md#L5): "entries land in `changelog_queue/` — appended via `tools/changelog_queue_consume.py`" — neither the directory nor the tool exists in the repo (checked at `febacab`). The guards that actually exist are the CI lints (`scripts/changelog_duplicate_bullets.py`, `scripts/changelog_released_headings.py`). Report only; this bullet was added under `[Unreleased]` directly and passed both lint scripts locally.

### 🟡 LOW-2 — deterministic eval checks swallow all exceptions with no artifact trace

- [`evals.py:270`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/evals.py#L270) and [`evals.py:284`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/src/ruwritingstyles/evals.py#L284) (`_run_deterministic_checks`): a crash in `run_translit_lint` or citation verification silently leaves the eval run without its checks, indistinguishable from "no findings". Arguably by design ("no provider" path) but a `checks_skipped: true` note in the run dir would make the failure visible. Report only.

## Notes / non-findings

- Entry-point sweep (`tools/*.py`, `scripts/*.py` with `--help`): ran ~10 min without a captured crash, then a script that blocks indefinitely on `--help` stopped the loop; killed, recorded as inconclusive-partial, no finding raised from it.
- `python3` (system 3.9) collects 15 test-import errors — env mismatch, not a repo bug (`requires-python = ">=3.10"`, [`pyproject.toml:10`](https://github.com/gasyoun/RuWritingStyles/blob/febacab/pyproject.toml#L10); repo ships `.venv`).
- Median computation in `tools/position_order_paired.py:241` uses the upper-median convention — fine for integer positions, noted, not a bug.

## Disposition

- HIGH code bug: 1 found → **1 auto-fixed and merged** (PR #295, 1 fix attempt, verified green).
- HIGH credential/infra findings (committed secrets, keys, money rows): **none found** → no GTD row minted.
- MEDIUM/LOW: reported above, no code edits, per ruling.

_By GLM-5.3-Flash · nightly bug hunt · MG ruling 26-09-2026_
