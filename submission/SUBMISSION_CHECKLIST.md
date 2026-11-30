# Submission checklist

State: working local prototype and pitch assets verified. Public GitHub and free Vercel/Neon deployment exist; genuine microphone video and YouTube remain outstanding. Read PROJECT_TRACKER.md and docs/TEST_REPORT.md for exact execution evidence.

| Requirement | Result / evidence |
|---|---|
| Original substantive application code >300 lines | PASS: backend alone has >1000 source/test lines; meaningful Git commits |
| Root docker-compose.yml | PASS: actual clean Compose build |
| Multi-stage Dockerfile | PASS: Node build + non-root Python runtime |
| Port 3000 main interface | PASS: HTTP smoke and actual browser screenshots |
| `docker compose up --build` | PASS: executed, actual frontend/API served |
| Starts without `.env` | PASS: no .env exists; defaults used |
| Starts without API keys | PASS: real no-key workflow tested |
| `.env.example` placeholders | PASS: empty optional keys and documented defaults |
| Persistent database volume | PASS: third-day data survives restart |
| Health check and SPA refresh | PASS: health endpoint and direct /ledger HTTP route |
| React/Vite/TypeScript/Tailwind | PASS: build/typecheck and browser execution |
| FastAPI/SQLAlchemy/Pydantic/SQLite | PASS: full container suite |
| Relational users/employers/work/payments/allocations/audit | PASS: implemented with constraints and transactions |
| Integer paise; daily/hourly/piece wages | PASS: API tests |
| Partial/advance/lump payments and FIFO | PASS for monetary allocation path; advance/lump classifications implemented |
| Excess credit, explicit/period scope, employer isolation | PASS: backend assertions |
| Duplicate work/payment/sync retry prevention | PASS: API and real offline browser tests |
| Worker confirmation before writes | PASS: extraction does not save, false confirmation rejected |
| Editable confirmation / manual fallback | PASS: browser workflow |
| Actual microphone implementation | IMPLEMENTED, human recognition still UNVERIFIED |
| Actual spoken confirmation | IMPLEMENTED, human microphone test PENDING |
| Matching browser synthesis / capability errors | IMPLEMENTED; actual installed voices need manual listening |
| Five language extraction fixtures | PASS: all 14 supplied fixtures; not speech accuracy evidence |
| Missing data / kal ambiguity / original timestamp | PASS: backend tests |
| Nicknames / Hinglish / Manglish | LIMITED supported vocabulary; unknown aliases require selection |
| Current external API documentation | PASS: official contracts cited in docs/ARCHITECTURE.md |
| Sarvam/Gemini live calls | IMPLEMENTED but UNVERIFIED without valid API keys |
| Transparent no-key/provider-failure behavior | PASS: no-key capabilities and error tests; no fabricated success |
| Grounded wage enquiries | PASS: actual persisted balance; no LLM arithmetic |
| Nine intent routes | IMPLEMENTED; core workflow exercised; broad natural-language coverage limited |
| Five screens, desktop/mobile | PASS: actual screenshots, five 390px overflow checks |
| Touch/keyboard/confirmation/error states | IMPLEMENTED and browser exercised; no independent accessibility certification |
| Employer/payment/work search and corrections | IMPLEMENTED; correction/version/audit API tested |
| Accurate multilingual request | PASS: Malayalam amount verified; five templates supplied |
| Review before copy/share / no automatic send | PASS: browser approval test |
| Actual downloadable grievance PDF | PASS: Linux WeasyPrint, HTTP and UI download |
| PDF matches ledger and includes witness/audit/disclaimer | PASS: text assertions and rendered review |
| Indian fonts | Noto Indic fonts installed in Docker; physical PDF script review remains recommended |
| Verified Kerala assistance information | PASS: official site verified 30 November 2026 |
| No fabricated legal citations/outcomes | PASS: predefined factual template, explicit limitation |
| Tamper-evident audit / corrections preserved | PASS: hash and current-snapshot modification tests |
| No tamper-proof/blockchain claim | PASS: limitation documented in UI/PDF/README |
| PWA manifest/service worker/cache | PASS: cached offline reload in Edge; installation on physical devices PENDING |
| IndexedDB queue/retry/status/idempotency | PASS: unit and real browser reconnect tests |
| Offline audio | DEFERRED: no secure retention, manual entry prioritized and disclosed |
| Backend-only keys / upload bounds / input validation | IMPLEMENTED; invalid type/signature/origin tests PASS |
| Fictional single-user demo warning | PASS: UI and PDF visible |
| Correct 2-day seed / third-day demo / reset | PASS: 1800/1000/800 then 2700/1500/1200 |
| Secrets excluded / source and Git history scanned | PASS: deployment scan 88 files/79 historical blobs, zero findings; final artifact scan pending |
| Meaningful staged commits | PASS: four meaningful stage commits through c0179f3; final artifact commit/push pending |
| Public GitHub repository | PASS: https://github.com/Aarjav-333/ShramSaathi-AI verified PUBLIC |
| Comprehensive README / architecture / test report | PRESENT, updated with actual results |
| AGENTS / tracker / implementation status | PASS: all R01-R26 reconciled, final audit and manual gaps recorded |
| <=3-minute narration and storyboard | PRESENT: complete 2:50 human recording script |
| Actual MP4 | PASS: actual generated MP4, 170 seconds; disclosed manual transcript fallback, not live speech evidence |
| YouTube public/unlisted link | PENDING: authorized upload access unavailable; manual steps provided |
| Ten-slide landscape pitch PDF | PASS: 10 pages, 960×540 pt, 4081 selectable characters |
| Editable pitch source | PASS: PPTX finalized + HTML + builder source |
| Actual screenshots and architecture | PASS: actual app screenshots and editable diagrams |
| Credible cited market estimate | PASS: ILO/IHD 2024; proposed impact separated from outcomes |
| Pitch visual QA | PASS: all ten PDF pages inspected; no observed clipping/overlap |
| Optional live deployment | PASS: Vercel Hobby + Neon Free; public HTTP/browser/mobile/PDF/offline and redeploy persistence verified |
| Honest final links and blockers | PASS: observed GitHub/Vercel URLs; YouTube explicitly pending |

## Final actions before competition submission

1. Push final deployment and documentation commit after secret scan.
2. Record real Hindi/English microphone segments and listen to the full <=180-second video.
3. Upload reviewed video to YouTube as public/unlisted and verify the URL signed out.
4. Public Vercel workflow and redeploy persistence are verified; keep free plans and fictional data only.
5. Update all pending links and rerun source/history scan plus final requirements audit.
