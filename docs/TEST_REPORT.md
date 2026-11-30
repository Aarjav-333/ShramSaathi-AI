# Actual test report

## Voice reliability follow-up — 2026-11-30
- Retest PASS locally and at https://shramsaathi-ai.vercel.app: Base English returned "I worked 8 hours today." with corrected digit expectation. Public mobile UI checks PASS. Docker Compose rebuild/start PASS and healthy; Vercel production deployment READY. 103 tracked files/159 history blobs scanned with zero findings. Commit 16833e2 pushed. These are synthetic-audio inference checks, not a claim of improved human accent accuracy; user retest pending.
- English-model checks: frontend build PASS and 21 unit tests PASS. Starting an additional Vite preview failed because port 4173 already served the current build; reused existing preview. Actual Base English inference returned "I worked 8 hours today." from synthetic spoken "I worked eight hours today." Initial exact-word assertion FAIL because it expected "eight"; rerun uses semantically equivalent digit output. This does not establish human accent accuracy.
- Latest user clarification: captured audio clear, transcription wrong. Previous capture-failure hypothesis is not established. English model upgrade implemented, verification pending. Synthetic spoken fixture "I worked eight hours today" created for actual inference testing, explicitly not human microphone evidence.
- Playback diagnostic: frontend build and **20 unit tests PASS**; actual public mobile controls/unchecked consent/language visibility/no overflow PASS. Vercel deploy READY. Unit tests verify URL retention consent and revocation, not microphone accuracy.
- Human captured-audio playback: user selected quiet/cut-off/distorted/other speech. Capture quality remains FAIL, exact cause unknown. Built-in mic versus Bluetooth comparison is the next manual diagnostic. Avoid attributing all errors to Whisper without clear audio.
- User identifies on-device Whisper mismatch: "I worked eight hours today" -> "I am Raju contractor". Recognition accuracy FAIL. Added opt-in tab-memory playback and language visibility to diagnose; no model accuracy improvement claimed.
- Source/history scan before publication: **98 tracked files, 135 historical blobs, zero findings**. Two meaningful implementation commits pushed successfully. Speech quality remains unresolved despite successful infrastructure/regression tests.
- Subsequent human test of newly offered on-device option: **FAIL — user reports still inaccurate**. Real model execution passes do not establish recognition accuracy. Exact input/output example requested for diagnosis; unresolved.
- User Chrome microphone test: recognition quality still poor. No human accuracy pass claimed.
- Frontend build PASS; 18 unit tests PASS (continuous recognition lifecycle, final-only confirmation, synthesis error/completion, previous offline/currency tests). Browser-engine event tests use doubles and are not speech accuracy tests.
- Transformers.js 3.8.1 dependency audit failed with two high advisories; upgraded to 4.3.2. Production npm audit now reports zero vulnerabilities.
- Actual local Edge worker/model inference PASS using a 12.71-second synthetic prerecorded narration. Output correctly describes informal workers, spoken agreements and fictional demonstration records. This test uses real Whisper inference, not mocked recognition, and is not a live microphone test.
- Docker rebuild/deployed inference and human microphone retest pending at this checkpoint.
- Retest: `docker compose up --build -d` PASS and healthy port 3000. Linux container pytest **36 passed**, with non-failing httpx deprecation/cache-permission warnings. Local Windows pytest **35 passed, 1 skipped** (native PDF rendering limitation).
- Actual local browser regression **14 passed**, including 390px mobile screens, confirmation/ledger/PDF/offline queue; no microphone simulation.
- Production Vercel deployment **PASS**, alias https://shramsaathi-ai.vercel.app. Actual public worker inference **PASS** using the real downloaded model and synthetic audio under production CSP. No live financial records changed by this test. Human speech accuracy remains pending.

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
# Free Vercel adaptation — 30 November 2026

## Continued voice work
- Human microphone test **FAIL (user report)**: recognition stops after about four words. Code used single-result mode. Implemented bounded continuous capture/restart retaining final phrases and timestamp.
- After correction, **18 frontend tests PASS** (5 files, 2.61s); production build **PASS** (6.15s). Includes seven restart/stop/error/finality/time-limit control tests with explicitly synthetic engine events. Human retest is pending deployment.
- Playback event tests: 8 frontend tests passed, including new actual-completion/error/missing-voice/stall logic (browser doubles, not live speech).
- First UTF-8-sensitive confirmation edit failed under Windows default encoding; TypeScript then failed on a missing final-transcript argument. Fixed with explicit UTF-8; build and 8 tests passed.
- Final/exact financial confirmation tests added: **11 frontend tests passed**, including interim rejection, negated phrases and supported-language commands. Human speech testing remains pending.

- GitHub publication verified PUBLIC with three commits through f0c905f.
- MP4 ffprobe: 170.000 seconds, 7,112,361 bytes. Actual browser recording, visibly labelled manual transcript fallback and synthetic narration. Genuine microphone recognition remains unverified.
- Vercel authentication PASS; Hobby plan verified. Neon resource provisioning PASS with explicit free_v3; resource inspection confirms Free. No paid service selected.
- Local regression after PostgreSQL/PDF adapters: **29 passed, 1 skipped**, 5.69s. New FPDF2 PDF test includes Hindi/Bengali/Malayalam/Tamil witness text and checks actual balances.
- Hosted DB smoke FAILED at DNS resolution of the newly provisioned endpoint, before any database operation. Pending remote deployment verification. GitHub auto-link during Vercel setup also failed; public repository itself exists and CLI deploy is available.
- First Vercel build FAILED: Python 3.11 unavailable in current builder. Updated backend/.python-version to supported 3.12. DNS retest resolves Neon endpoint after propagation; hosted smoke retest pending.
- Hosted DB retest **PASS**: real Neon seed, atomic work/payment, duplicate retry, 2700/1500/1200 totals, audit, Malayalam request, Unicode PDF and reopened application persistence. Two actual PDF pages visually inspected, including Indic witness text.
- Second Vercel build **PASS**, public https://shramsaathi-ai.vercel.app. Unauthenticated homepage, health and dashboard HTTP 200.
- Final Docker backend regression **30 passed**, 3.47s, including both PDF adapters. Updated requirements audit: no known vulnerabilities.
- Public browser attempt FAILED with ECONNRESET before UI assertions. HTTP smoke FAILED because /ledger returned 404. Added Vite service SPA rewrite and static security headers; redeploy/retest pending. An overlapping QA launch was aborted to keep shared-demo mutations sequential.
- Routing retest still 404: nested frontend/vercel.json is ignored by Services mode. Moved rewrite to root services.frontend and headers to root. Service-level regions setting failed schema validation; moved regions=[sin1] to the documented root setting. Reset call also exceeded 30-second client timeout before backend/database colocation. Retests pending.
- Public HTTP smoke after corrected Services routing/region: **PASS**, 9.81s for the whole sequence. Homepage, SPA route, health, no-key mode, third-day totals, duplicate retry, audit, Malayalam request and actual PDF content all passed.
- Final Docker startup smoke first raced startup and got a closed connection; no application assertion passed in that attempt. Added readiness wait to the execution sequence. `docker compose up -d --wait` then smoke **PASS**, 4.32s including readiness. Restart, readiness and persistence **PASS**, 8.25s.
- Final MP4 reassembled with smaller subtitles; 170.00s verified and final frame visually reviewed. Actual narration listening and real speech replacement remain manual.


## Public deployment acceptance completed
- Actual public Edge browser run: **PASS, 14 checks**, no page errors. Same core/mobile/offline checks as local, with real public API and PDF, no speech stubs.
- Repeated public HTTP smoke followed by actual Vercel production redeployment and persisted third-day totals check: **PASS**. URL: https://shramsaathi-ai.vercel.app.
- Public desktop/mobile screenshots captured under ignored tmp/qa/vercel-screenshots. Full-page captures taken while scrolled may show fixed controls at their viewport offset; actual mobile overflow assertions pass.
- Source/history scan before deployment commit c0179f3: **88 tracked files, 79 historical blobs, 0 findings**.
- Remaining manual checks: human microphone recognition/confirmation, synthesis listening, physical PWA install, full final-video listening, real-voice footage replacement and YouTube upload. No paid API calls tested or configured.

## Final publication and artifact audit
- Final scan: **89 tracked files and 107 historical blobs; zero findings**. Git commit 950152d and push succeeded, including the actual MP4. Deployment commit c0179f3 also pushed.
- Required-file existence audit PASS; pitch PDF/PPTX 10 pages/slides each; final MP4 170.000s, 7,059,188 bytes. No .env file; ignored Vercel credentials confirmed excluded.
- Both local/public demo resets PASS; 1800/1000/800 totals and absent Sarvam/Gemini keys verified. Vercel Hobby and Neon Free reconfirmed. Remaining manual tests are unchanged.
