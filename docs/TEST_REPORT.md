# Actual test report

## 2026-11-30 environment inspection
- Default process sandbox: FAIL, CreateProcessSecurityEnvironment HRESULT 0x8007000F.
- Approved fallback process execution: PASS, workspace read.
- Python, Node, npm, Docker, git, gh and FFmpeg executables found. Runtime/daemon/authentication not yet verified.
- Application tests: not yet run.

## Runtime checks
- `docker version`: client 29.5.3 found; FAIL to connect to desktop-linux engine (missing named pipe). Docker Desktop startup initiated for retest.
- `gh auth status`: PASS, authenticated account Aarjav-333. No repository publication attempted.
- `python --version`: 3.11.9. `node --version`: v25.2.1.
- Python virtual environment created. Python/npm dependency installation in progress; not yet a passing build.

## Core tests, pass 1
- `.venv/Scripts/python -m pytest -q`: **27 passed, 1 skipped**, 1.38s. The skip is PDF rendering on Windows without native Pango libraries; Docker retest is required.
- Covered all 14 supplied transcript fixtures, missing/ambiguous information, original timestamp timezone, unknown employer alias, negative amount, full third-day demo, confirmation, duplicate work/payment/conflicting payload, hourly/piece calculations, FIFO/partial/excess credit, employer isolation, period-bound credit, corrections, hash/current-record tampering, partial sync failures/retries, cross-origin writes and invalid audio.
- One upstream Starlette/AnyIO deprecation warning, no failing assertion.
- Docker server retest: **PASS**, 29.5.3 after starting Docker Desktop.
- Frontend TypeScript compilation passed; build/unit test results pending. Clean `docker compose build --no-cache` started without .env.

## Core tests, pass 2 and Docker
- Frontend `npm run build`: **PASS**, Vite 6.4.1, 1586 modules, production output 240.54 KB JS before the following small fixes.
- `npm test`: **4 passed in 2 files**. Exact paise parsing/formatting/rejection, IndexedDB persistence after failed retry and duplicate-safe successful synchronisation.
- Added payment/work date disambiguation and unknown named enquiry regression; malformed sync payload handling. Local retest: **28 passed, 1 skipped**, 3.20s. Preserved PDF skip reason above.
- `docker compose build --no-cache`: **PASS**, clean multi-stage image build.
- `docker compose up --build -d`: **PASS**, actual frontend on port 3000, persistent named volume created. No .env file or secret keys used.
- Full suite inside Linux image: **29 passed**, 3.38s, one upstream deprecation warning. PDF test now passes, matching worker/employer/wages/witness/contact text.
- `scripts/container_smoke.py`: **PASS** over HTTP. Confirms real frontend/SPA routing, no-key mode, third-day totals INR 2700/1500/1200, duplicate retry, audit verification, Malayalam request amount, and downloaded PDF content.
- Security parser edits and UI queue restart fix compiled in the running image. Actual microphone and provider calls remain untested.

## Persistence and browser first pass
- `docker compose restart` then `scripts/container_smoke.py --verify-persistence`: **PASS**. Third day and INR 1200 outstanding survive restart. `Test-Path .env`: False.
- Browser QA first pass: desktop extraction/confirmation/save/enquiry/Malayalam request/approval/PDF download passed; five 390px mobile screens had no horizontal overflow; microphone consent cancellation passed. Actual screenshots saved in docs/screenshots.
- Browser script **FAILED** at the offline form's exact Employer label selector (30s timeout). Investigating selector vs application behavior; offline workflow is not yet verified.
- `npm audit --omit=dev`: **0 vulnerabilities**. Full audit **FAIL**, four development dependency findings (moderate/high/critical in Vite, Vitest/mocker/tinypool). Updating to recommended patched releases before retest.

## Browser retest and dependency remediation
- Second browser run failed with strict-mode ambiguity after loosening the Employer label. Observed accessible name includes option text. Fixed test to select the Employer combobox by role.
- Third browser run: **PASS, 14 checks**, no JavaScript page errors. Includes cached offline reload, confirmed IndexedDB manual work, automatic reconnect sync and reload idempotency. Seed reset after test. Actual microphone speech remains **not tested**; cancellation is verified.
- Desktop and 390px mobile screenshots visually reviewed; no clipping/overflow. Browser audit evidence in ignored tmp/qa/browser-results.json, reproducible script tracked.
- Vite 6.4.6 + Vitest 3.2.7: build and 4 unit tests **PASS**. Audit still reports 3 dev issues; second remediation to Vitest 4.1.12 in progress.

## Security dependency pass
- Vite 6.4.6 + Vitest 4.1.12: full `npm audit` **0 vulnerabilities**, all 4 frontend tests pass.
- Initial backend requirements audit: **135 advisories across 5 packages** (python-multipart, WeasyPrint, pytest, pypdf and transitive Starlette). This is a dependency scan, not an exploit test.
- First patched backend installation/build **FAILED**: FastAPI 0.165.0 requires Starlette >=1.6.0 but the first patch pinned 1.3.1. The test command following failed installation still used the old environment (28 passed/1 skip); it does **not** verify the new versions.
- Corrected Starlette to current 1.10.0. Fresh installation/build/tests/audit pending.

## Patched runtime results
- FastAPI 0.165.0 + Starlette 1.10.0 compatible installation: **PASS**. Local tests **28 passed, 1 skipped**, 3.02s. New upstream warning recommends httpx2 for TestClient; existing httpx adapter remains functional.
- `pip-audit -r backend/requirements.txt`: **No known vulnerabilities found** after patching.
- Patched Docker rebuild: **PASS**. Final Linux/PDF/browser regression pending.
- Pitch PPTX: Artifact Tool export and finalizer integrity/layout/reimport **PASS**, ten slides generated. Direct Artifact Tool PDF export **FAILED** due to unregistered embeddable Arial font; Chromium HTML-to-PDF fallback is underway.

## Final patched workflow and deck
- Patched Linux suite: **29 passed**, 2.62s. Real HTTP smoke, PDF content and restart persistence **PASS**. Browser regression **14 checks passed**, no page errors, desktop and mobile.
- Chromium pitch PDF export: **PASS**, exactly 10 pages at 960×540 pt, 4081 extracted characters. All ten actual PDF pages visually inspected with no observed overflow or overlap.
- PDF QA renderer: bundled Python import failed (no fitz). Project-local PyMuPDF installed; actual deck and two-page grievance rendered successfully. Grievance first page visually matches INR 2700/1500/1200 demo data.
- Git secret scan before backend commit: 19 tracked files, no findings. Before frontend commit: 63 tracked files and 18 historical blobs, no findings. Pattern scans are not a guarantee of absence of every possible secret.
- Vercel access check: **FAIL**, invalid token. Device authorization initiated. Persistent SQLite is incompatible with Functions' nonpersistent filesystem; architecture/access decision pending. No Vercel deployment claimed.
