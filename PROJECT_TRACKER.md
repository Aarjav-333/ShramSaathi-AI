# ShramSaathi AI requirement tracker

Updated: 2026-11-30 (Asia/Kolkata). Repository initially empty except .git; no existing instructions to preserve.

Statuses: pending, implemented/unverified, verified, failed, blocked, deferred. Verification requires execution. Each row includes acceptance criteria, files/evidence and blockers.

| ID | Priority | Requirement and acceptance | Status | Files / evidence / blockers |
|---|---|---|---|---|
| R01 | P0 | Original substantive source >=300 lines; specified stack; maintainable modules | pending | Empty repo |
| R02 | P0 | Relational users/employers/work/payments/allocations/audit, constraints, paise | pending | |
| R03 | P0 | Daily/hourly/piece calculations, partial/advance/lump payments, FIFO and scoped allocation, excess credit, corrections, idempotency | pending | |
| R04 | P0 | REST health/capabilities/dashboard/employers/work/payments/extract/assistant/voice/requests/grievance/sync/audit; consistent errors | pending | |
| R05 | P0 | Five responsive accessible screens, profile/language/status, large mic, feedback, loading/empty/error and manual fallback | pending | |
| R06 | P0 | Consent-based browser voice recognition/synthesis, actual capabilities, supported languages, spoken confirmation | pending | Actual microphone needs manual verification |
| R07 | P0 | Deterministic multilingual extraction with all 14 supplied fixtures; missing/ambiguous fields; mixed speech, dates, nicknames | pending | |
| R08 | P0 | Optional Sarvam STT/TTS/translation and Gemini JSON extraction; verify current docs, truthful fallback | pending | No keys yet inspected |
| R09 | P0 | Editable confirmation before financial writes, work + payment atomic | pending | |
| R10 | P0 | Database-grounded nine intents, period/employer queries, spoken/visual responses | pending | |
| R11 | P0 | Accurate multilingual requests, preserve names/dates/amount, consented copy/share, no auto-send | pending | |
| R12 | P0 | WeasyPrint grievance, Indian fonts, all ledger details/witness/timestamp/audit/disclaimer, official verified Kerala assistance | pending | |
| R13 | P0 | Fictional Rahim Bengali Kochi, 1800/1000/800 seed, third day 2700/1500/1200, explicit reset | pending | |
| R14 | P0 | Backend-only keys, validation, upload limits, no raw retention, consent, single-user warning, secret scans | pending | |
| R15 | P0 | Multi-stage production Docker, root compose, persistent volume, port 3000, health, SPA, no env/keys, clean actual build/restart | pending | Docker installed, daemon unverified |
| R16 | P0 | Pytest/frontend unit/integration/browser/mobile/API failure/PDF/content/persistence tests, actual evidence | pending | |
| R17 | P1 | Append-only canonical SHA256 audit, verify endpoint, correction events, attacker caveat | pending | |
| R18 | P1 | Manifest/service worker/cache/IndexedDB, confirmed manual offline queue, retry/idempotency/status, honest offline audio limitation | pending | |
| R19 | P2 | Multi-profile, PIN, analytics, comprehensive auth only after core stability | deferred | Single-user demo priority |
| R20 | P0 | README architecture/setup/options/languages/demo/privacy/limitations/screenshots; IMPLEMENTATION_STATUS | pending | |
| R21 | P0 | Git ignore, staged meaningful commits, history/source scan, public repo prep and authorized publication | pending | Unborn master; authorization conditional |
| R22 | P0 | <=3 minute full narration/storyboard, repeatable data, optional actual recording MP4/subtitles and authorized YouTube upload | pending | Mic and upload access unverified |
| R23 | P0 | Actual 10-slide 16:9 selectable-text PDF + editable PPTX/HTML, brand, cited market estimates, screenshots/architecture, visual QA | pending | |
| R24 | P1 | Docker-compatible optional deployment config HTTPS/disk/env/health; actual public tests only if authorized/access | pending | |
| R25 | P0 | submission files that actually exist, honest links and individual mandatory checklist, comprehensive final audit | pending | |
| R26 | P0 | Persistent instructions/traceability/milestone/test/failure log, final engineering report and next steps | implemented/unverified | AGENTS.md, this file |

## Execution log

### M01 Repository inspection and planning
- Requirements: R01, R15, R21, R26.
- Created AGENTS.md and this requirement register. Plan: backend and ledger; frontend/voice; integrations/PDF; P0 tests; audit/offline; Docker; Git; pitch; video/deployment; final audit.
- Tests: initial sandbox process launch failed with HRESULT 0x8007000F. Approved unsandboxed read succeeded. Python, Node, npm, Docker, Git, gh, FFmpeg present. Git has no commits. No application tests yet.
- Limitation: installing a tool is not proof its runtime or account works. Next: implement scaffold and verify external API documentation.

### M02 Backend and voice scaffold
- Requirements R01–R14, R17: created backend database/models/schemas/main and services for ledger, extraction, integrations, documents; grievance template; React scaffold, voice hook, offline storage module, manifest/service worker. All are implemented but unverified until tests run. Audit and queue foundations are integrated with writes, with activation/verification after core tests.
- Decisions: one fictional user; serialized SQLite transactions; derived allocations recomputed with explicit work references first then FIFO, period-bound payment credit never escapes its period; correction snapshots/version checks; integer paise with half-up rounding. No offline audio retention; manual confirmed queue only.
- External verification: Sarvam current REST docs specify saaras:v4 STT, bulbul:v3 TTS accepts text/language_code, /translate accepts input/source_language_code/target_language_code. Kerala official homepage confirms 1800 42555 214 and 0471 278 3900. Gemini current model/schema selection still being reconciled with documentation. Provider calls require optional keys and are not live-tested.
- Tests: Docker client works but engine pipe missing (FAIL). Started installed Docker Desktop hidden; retest pending. gh reports authenticated account Aarjav-333; publication not yet authorized separately. Created venv; dependency installations running.
- Next: complete UI, fixtures, API integration tests; fix failures before declaring P0 stable.

### M03 Core implementation and first test pass
- Requirements R01–R13, R16: completed React five-screen UI, confirmation forms, real browser/Sarvam recording, manual fallback, assistant, corrections, multilingual requests, PDF endpoint and all required API paths. Added Docker/Compose, frontend money/IndexedDB tests and Pytest fixtures. Files: frontend/src/**, frontend/public/**, Dockerfile, docker-compose.yml, tests/**, pytest.ini.
- Executed `.venv/Scripts/python -m pytest -q`: **27 passed, 1 skipped**. Fourteen multilingual fixtures, date ambiguity/timezone, unknown aliases, demonstration totals, confirmation rejection, duplicates/conflicts, wage types, credits/FIFO/employer isolation, corrections/tampering, sync retries, upload validation and no-key API failure checks passed. PDF skipped because native WeasyPrint dependencies are unavailable on Windows; mandatory container retest pending.
- Docker Desktop now responds with server 29.5.3. Clean no-cache build started with no .env. Frontend type check passed, Vite build/unit tests in progress.
- Gemini official model page and generateContent endpoint verified; configurable default gemini-3-flash-preview. No live API execution claimed.
- Next: collect frontend/container results, test actual PDF in Linux, inspect browser desktop/mobile and genuine microphone limitations.

### M04 Container build and PDF verification
- Requirements R03, R07, R10, R12, R15, R16, R18: first frontend build **PASS**, four Vitest tests **PASS**. Fixed payment scope so “for yesterday's work” does not invent payment date, unknown named balance enquiries cannot silently aggregate all employers, malformed sync items report per-item failure, and queued work retries after reopening. Added tests; local retest **28 passed, 1 skipped** (native PDF dependency).
- `docker compose build --no-cache`: **PASS**. `docker compose up --build -d`: **PASS**, no .env file and empty optional keys, actual app on port 3000 with named volume. Docker runs as UID 10001 with capabilities dropped.
- `docker run ... python -m pytest -q -p no:cacheprovider`: **29 passed** including PDF, no skips, 3.38s. The prior local PDF limitation is resolved in the required Linux container.
- `python scripts/container_smoke.py`: **PASS** for real homepage/SPA fallback/health/no-key capability, third-day 2700/1500/1200 totals, duplicate retry, audit, Malayalam request and actual PDF text matching records. PDF saved only as ignored QA output.
- Added scripts/browser_qa.cjs and scripts/container_smoke.py. Browser tests and persistence restart check next. Raw audio and real microphone recognition remain unverified.

### M05 Browser QA and dependency audit
- R15 persistence: **verified** across container restart with third-day totals intact; no .env exists.
- R05/R09/R11/R12: actual headless Edge UI successfully traversed core manual-transcript workflow, saved only after confirmation, showed 2700/1500/1200, answered the balance enquiry, generated Malayalam request, gated copy behind approval and downloaded PDF. Desktop and five mobile screenshots captured; 390px overflow assertions passed.
- R18 verification **failed/in progress** at exact Employer label selector in offline confirmation. Adjusting selector and rerunning. This is not evidence of successful offline sync yet.
- R14: production npm audit zero vulnerabilities. Full dev audit found 4 issues; patched Vite/Vitest updates next. Documentation retains the original failure.

### M06 Offline/browser verification and first visual review
- R05/R09/R11/R12/R18: browser QA **PASS**, all 14 checks, no page errors. The selector failed because wrapping label text included select options; a role-based combobox selector fixed the test. Cached offline reload, confirmed manual entry, IndexedDB queue, reconnect synchronisation and reload without duplicate writes now **verified** in real Edge.
- Reviewed actual desktop and mobile screenshot: no clipping or horizontal overflow. Microphone cancellation verified, human speech recognition still manual. No simulated microphone used.
- Updated Vite 6.4.6 and Vitest 3.2.7, build and 4 tests pass. Second audit reduced findings to 3 test-runner issues; upgrading Vitest to 4.1.12 and running backend dependency audit next.
- Next: finish dependency remediation, source/history secret scan and staged Git commits; then actual pitch deck and genuine demo recording deliverables.

### M07 Security updates and deployment preparation
- R14: final frontend full audit **0 vulnerabilities**, Vitest 4.1.12 suite **4 passed**. Backend audit found 135 advisories in 5 packages; updated FastAPI, Starlette, multipart, WeasyPrint, pytest and pypdf. First dependency resolution failed due to Starlette pin mismatch; corrected to 1.10.0. Reverification required, prior successful application evidence remains recorded separately.
- R20/R24: created comprehensive README, architecture, implementation status, optional Render Blueprint and exact deployment steps. Render official docs verified: persistent disks need paid service. No hosting account action, spending or deployment performed.
- R21: secret scanning script added; Git commit and scan execution pending patched dependency test result. Next: retest patched core, commit stages, create actual pitch deck.

### M08 Patched runtime and pitch generation
- R14: compatible backend versions installed. Local tests **28 passed, 1 skipped** (Windows PDF libraries), current requirements audit **no known vulnerabilities**. Docker rebuild with FastAPI 0.165.0, Starlette 1.10.0, WeasyPrint 70.0 and patched multipart/pytest/pypdf **PASS**. Final Linux regression still to run.
- R23: ten-slide editable PPTX **generated and finalized** with Artifact Tool integrity/layout/import checks. Source: scripts/build_pitch.mjs. Actual screenshots embedded; ILO/IHD national informal employment estimate cited and distinguished from adoption/market capture. Local HTML generated as editable alternative.
- Artifact direct PDF export **failed** because the bundled renderer has no registered embeddable Arial face. Proceeding with Chromium print of the same editable HTML and visual verification; no PDF success claimed yet.
- Next: final patched Docker test, deck PDF/visual verification, staged Git commits and secret/history scan, then recording package.

### M09 Submission artifacts and publication authorization
- R15/R16: patched Linux suite **29 passed**, 2.62s. Patched actual HTTP smoke/PDF, restart persistence and all 14 browser checks **PASS**. Full frontend/backend dependency audits report no known vulnerabilities.
- R23: PDF **generated and verified**, 10 pages at 960×540 pt (16:9), 4081 selectable characters. All 10 actual PDF pages visually inspected; no observed clipping/overlap. PPTX finalizer passes, HTML source retained. Initial bundled Python lacked PyMuPDF; installed QA renderer in project venv and rendered actual deck/report files.
- R21: meaningful commits f778132 (backend) and 67e62a6 (UI/offline/Docker) created. Source/history pattern scans passed with no findings. User explicitly authorized GitHub publication to Aarjav-333 and requested Vercel deployment in a new message. Authenticated GitHub access already present; repository not yet exists.
- R22: full human narration/storyboard and actual-browser recording/narration/assembly scripts created. Recording underway, explicitly manual-transcript fallback with synthetic narration; genuine microphone sections still require the user.
- R24: Vercel CLI 60.1.3 installed but token invalid. CLI device login pending; user given the returned authorization URL. Official Vercel docs confirm functions have read-only filesystem with temporary scratch; persistent SQLite cannot be moved unchanged. Asked user for Vercel frontend + durable Docker backend versus hosted-database adaptation. No public deployment invented.
- R25: submission links/checklist created with honest pending entries. Next: publish reviewed GitHub files, finish labelled MP4, complete Vercel access/architecture when user responds, final audit.
