# Architecture and data flow

The deployment has one origin and one fictional user. FastAPI serves `/api/*`, compiled React assets and SPA fallback routes. The Docker runtime listens on 3000. SQLite persists in `/data` through a named Docker volume. Browser data is cached only through explicit IndexedDB storage; the service worker excludes API responses.

The optional public deployment uses Vercel Services: Vite frontend plus FastAPI service, with `/api/*` routed to the backend on the same origin. Neon Free PostgreSQL provides durable storage. A transaction-scoped advisory lock serializes schema initialization, financial writes, allocation and audit appends. Connections use NullPool behind Neon's pooled endpoint. Vercel explicitly refuses ephemeral SQLite. The local Docker architecture remains unchanged.

Vercel PDFs use FPDF2 and HarfBuzz with licensed bundled Noto fonts; the Docker default remains WeasyPrint. Both consume the same `report_data` derived from ledger rows. Neither renderer calls an LLM, downloads remote assets or stores generated files permanently.

## Voice-to-record flow

1. User chooses a language and grants recording consent. Sarvam-configured browsers capture up to 25 seconds with MediaRecorder, send it to the backend and release memory/tracks. Otherwise Web Speech recognition provides text, subject to browser connectivity and language support.
2. The client sends the transcript, language and original timezone-aware timestamp. Deterministic extraction or optional Gemini returns a Pydantic-validated draft. Missing essential values remain null. Relative dates use Asia/Kolkata. Ambiguous kal requires clarification.
3. The worker edits and confirms the form. Online writes go to `/api/work-entries` or `/api/payments`. Offline confirmed manual records go to IndexedDB with a unique client ID. No automatic cloud transcription is claimed offline.
4. The server validates the confirmed payload independently. A serialized SQLite transaction prevents concurrent allocations and audit-head races. Currency multiplication uses Decimal and rounds to integer paise. Work plus associated payment commit atomically.
5. Explicit work-linked payments reserve their entry first. Remaining unlinked payments apply FIFO within employer and optional period. Excess remains credit. All monetary responses come from server calculations.
6. On reconnection/reopening the confirmed queue retries `/api/sync`. Each item has a savepoint and success/failure status. Duplicate payloads are idempotent, conflicting reuse returns failure. Server totals change only after sync.

## Data relationships

```mermaid
erDiagram
    USERS ||--o{ EMPLOYERS : owns
    USERS ||--o{ WORK_ENTRIES : records
    EMPLOYERS ||--o{ WORK_ENTRIES : owes
    EMPLOYERS ||--o{ PAYMENTS : pays
    PAYMENTS ||--o{ PAYMENT_ALLOCATIONS : allocates
    WORK_ENTRIES ||--o{ PAYMENT_ALLOCATIONS : receives
    USERS ||--o{ AUDIT_EVENTS : records
```

All entities have keys and timestamps. Work and payment client IDs are unique, carry immutable original request hashes and use optimistic versions for corrections. Employer aliases are a JSON array on the employer row. Explicit foreign keys, date/employer indexes and non-negative DB constraints complement Pydantic validation.

## Audit and corrections

Events contain canonical UTF-8 JSON with sorted keys and compact separators, timestamp, previous SHA-256 hash, user, event type and record ID. Every correction appends before/after snapshots and reason; previous events remain unchanged through application APIs. Verification recomputes the chain and compares current work/payment snapshots with the latest events. Derived allocations are recalculated after writes. This is not externally anchored and cannot detect a fully rewritten/rehashed database by a privileged attacker.

## Enquiries and documents

The assistant classifies nine intents, then queries persisted work/payments. Date periods filter relevant records. Unknown named employers prompt selection rather than returning another employer's balance. Mutation intents open a confirmation card; grievance/request intents open the relevant screen. English is the current assistant response language.

Payment templates populate actual dates, amount and optionally the worker name. Optional Sarvam translation must preserve protected factual tokens or the predefined template is used. Copy/share requires user review. WeasyPrint renders an escaped Jinja template with no external resource fetching and Noto Indic fonts. The report includes a current audit check, chronological records and verified assistance sources.

## Security boundaries

Keys stay in server environment variables and never appear in capabilities. Same-origin write checks, CSP, upload type/signature/8 MB bounds and input limits reduce prototype risk. SQLAlchemy parameterises queries. Raw audio is not written to disk. Access logging is disabled in the container command. This does not provide identity, per-user authorization, app-layer encryption or rate limiting. It is not suitable for real worker information or untrusted public multi-user operation.

## External contracts verified 2026-11-30

- [Sarvam STT](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe): multipart `/speech-to-text`, key header, saaras:v4, transcribe mode, language_code.
- [Sarvam TTS](https://docs.sarvam.ai/api-reference/text-to-speech/convert): `/text-to-speech`, text, language_code, bulbul:v3, speaker shubh, base64 WAV response.
- [Sarvam translation](https://docs.sarvam.ai/api-reference/text/translate-text): `/translate`, input/source_language_code/target_language_code, mayura:v1, formal mode.
- [Gemini generateContent](https://ai.google.dev/api/generate-content) and [model](https://ai.google.dev/gemini-api/docs/models/gemini-3-flash-preview): v1beta endpoint, x-goog-api-key, validated JSON response schema. Provider calls remain unverified without keys.
- [Kerala Labour Commissionerate](https://lc.kerala.gov.in/en): Labour Call Center 1800 42555 214, office 0471 278 3900.
