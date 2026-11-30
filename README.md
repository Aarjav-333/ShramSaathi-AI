# ShramSaathi AI

### Free on-device speech beta
English now uses pinned `onnx-community/whisper-base.en`; other languages retain `onnx-community/whisper-tiny`. English first download is roughly 120 MB including runtime; a consent prompt appears before download. [Model documentation](https://huggingface.co/onnx-community/whisper-base.en). A larger model is not an accuracy guarantee. Optional captured-audio playback stays in tab memory only and requires explicit opt-in.
If browser recognition is inaccurate, choose **Free on-device Whisper (beta)** in the speech engine selector. First use asks permission to download model/runtime files (tens of MB). Record, tap Stop, then wait for local transcription. Audio stays in memory on your device; no paid API is used. Downloaded model assets may be browser-cached. Processing can be slow and accuracy varies, especially across languages and accents; always review and correct the transcript. This does not replace confirmation before saving. Real prerecorded English inference has been tested; human microphone and multilingual accuracy remain unverified. Browser speech and manual input remain available.

**Your Voice. Your Work. Your Rights.**

A working voice-first wage documentation prototype for the **Wispr Flow × Scaler Build for Bharat Hackathon**, theme **Livelihoods and Small Business**.

**Public demo:** [shramsaathi-ai.vercel.app](https://shramsaathi-ai.vercel.app) · **Source:** [Aarjav-333/ShramSaathi-AI](https://github.com/Aarjav-333/ShramSaathi-AI). Vercel Hobby and Neon Free are used; no paid plan or AI key is configured. Free-tier quotas and availability apply.

Informal workers often rely on spoken agreements. ShramSaathi records what a worker says, asks them to check the details, calculates unpaid wages, and prepares a multilingual payment request or a downloadable grievance statement. It does not verify employment claims, determine legal liability or promise recovery.

> **Fictional single-user demonstration.** Everyone using the same server sees Rahim's records. Authentication, tenant isolation and production privacy controls are not implemented. Do not store real worker information or expose this prototype as a real worker service.

![Actual application dashboard](docs/screenshots/dashboard-desktop.png)

## Run in one command

Install and start Docker Desktop (Linux containers), then run from this repository:

```sh
docker compose up --build
```

Open **http://localhost:3000**. No `.env` file or API keys are required. React assets and the API share one origin. SQLite lives in the `wage_data` Docker volume. `docker compose down` preserves it; `docker compose down -v` deletes it.

```sh
docker compose up --build -d    # background
docker compose ps              # includes health status
docker compose logs app
docker compose restart         # records persist
docker compose down            # stop, keep records
```

## Core features

- Large microphone action with recording consent, transcript review and manual fallback.
- English, Hindi, Malayalam, Bengali and Tamil transcript fixtures, plus a limited Hinglish/Manglish phrase vocabulary.
- Editable confirmation for work and payments. Spoken confirm/cancel is supported where browser recognition works.
- Daily, hourly and piece-rate wages; partial, advance and lump-sum payments; integer-paise arithmetic.
- Employer balances, work/payment history, search, filters and audited corrections.
- Database-grounded voice enquiries and action routing. Assistant answers currently use English.
- Five-language payment templates, optional translation, explicit review before copy/share. Messages are never sent automatically.
- WeasyPrint grievance PDF with employment/payments/witness details, verified Kerala assistance contact and audit result.
- Optional Vercel adapter: persistent Neon PostgreSQL and FPDF2/HarfBuzz PDFs with bundled Noto fonts.
- SHA-256 audit history, current financial snapshot verification, offline confirmed manual queue and cached PWA interface.
- Fictional repeatable demo with a clearly labelled reset button.

## Demonstration

Rahim is a fictional Bengali-speaking worker in Kochi. Raju Contractor has two seeded days, each earning ₹900 with ₹500 received:

| Step | Earned | Received | Outstanding |
|---|---:|---:|---:|
| Initial seed | ₹1,800 | ₹1,000 | ₹800 |
| Third day confirmed | ₹2,700 | ₹1,500 | ₹1,200 |

1. Choose English or your spoken language. Tap the microphone, accept the app's consent prompt and the browser microphone permission.
2. Say: “I worked eight hours today for Raju contractor. My agreed wage was 900 rupees, but I received only 500 rupees.”
3. Select **Review my words**. Check employer, date, rate and received payment, then **Confirm & save**. Extraction alone does not save.
4. Ask “How much money does Raju owe me?”
5. In Grievance Centre, select Malayalam, generate and review a payment request.
6. Download the grievance PDF. Nothing is automatically submitted.
7. Use **Reset demo data** to repeat. The reset explicitly deletes the fictional ledger, audit history and local queue after confirmation.

If speech is unavailable, type the transcript and label it as manual entry in demonstrations. Do not present typed text as live recognition. See [the 2:50 narration](docs/DEMO_SCRIPT.md) and [recording storyboard](docs/DEMO_STORYBOARD.md).

## Speech modes and truthful fallbacks

| Capability | Optional enhanced mode | No-key / failure mode |
|---|---|---|
| Speech recognition | Sarvam `/speech-to-text`, `saaras:v4`, ≤25-second browser recording | Web Speech API if available; otherwise manual transcript |
| Speech output | Sarvam `/text-to-speech`, `bulbul:v3` | Matching installed browser voice; visible explanation if absent |
| Extraction | Gemini validated JSON | Deterministic phrase rules with missing-field questions |
| Translation | Sarvam `/translate`, protected factual placeholders | Clearly labelled predefined multilingual templates |
| Offline | Confirmed manual forms and cached interface | No cloud speech, no claimed offline recognition, no stored audio |

Language support depends on the actual provider/browser/installed voice. Recognition presence does not establish accuracy or dialect coverage. All 14 transcript fixtures test extraction, not speech quality. Rule extraction is intentionally limited and may require manual corrections. “Kal” requests a date. Relative dates use the original timestamp in Asia/Kolkata. Payment date and work-allocation period are separate.

On localhost microphones work in supporting browsers; remote access requires HTTPS. Chrome or Edge are recommended for manual browser testing. On iOS/browser configurations without recognition, use manual entry. Browser recognition may use a remote service even without our API keys.

## Architecture and stack

```mermaid
flowchart LR
    Worker[Worker speaks] --> Browser[React + Vite + TypeScript + Tailwind]
    Browser --> Review[Transcript + editable confirmation]
    Review --> API[FastAPI + Pydantic]
    API --> Ledger[Integer-paise wage engine]
    Ledger --> DB[(SQLite + SQLAlchemy)]
    Ledger --> Audit[SHA-256 audit events]
    DB --> Request[Multilingual payment request]
    DB --> PDF[WeasyPrint grievance PDF]
    Browser <--> Offline[IndexedDB queue + service worker]
    API -. optional .-> Providers[Sarvam + Gemini]
```

See [architecture and data flow](docs/ARCHITECTURE.md). Docker builds React with Node 22 and serves the output from a non-root Python 3.11 image with Pango and Noto fonts. No frontend secret configuration is used.

## Financial rules

All persisted currency uses integer paise. Daily wages equal the daily rate; hourly wages multiply hours by the rate; piece-rate wages multiply quantity by rate. Decimal multiplication rounds half up to one paise. Total days counts distinct dates, not the number of entries.

Explicit work-linked payments reserve that work first. Other payments allocate to the oldest eligible wages for the **same worker and employer**. Optional work periods constrain eligibility. Excess remains unapplied employer credit. It never covers a different employer or escapes an explicit work/period constraint. Therefore outstanding means earnings minus **allocated** payments, which can differ from earnings minus total received when restricted credit exists.

Creating work and its initial payment is one transaction. Client-generated IDs prevent duplicate processing; reusing an ID with different data returns 409. Corrections require a version and reason, append before/after audit snapshots, and recalculate allocations. Work corrections in the UI edit rates; the API also supports hours and piece quantities. Payment amounts can be corrected to zero with a reason, preserving the original audit record.

## Optional configuration

Copy `.env.example` to `.env` only if needed. Never commit it. Docker Compose reads optional variables with safe defaults.

| Variable | Default | Purpose |
|---|---|---|
| `SARVAM_API_KEY` | empty | Backend-only STT/TTS/translation |
| `GEMINI_API_KEY` | empty | Backend-only structured extraction |
| `SARVAM_STT_MODEL` | `saaras:v4` | Verified current REST model |
| `SARVAM_TTS_MODEL` | `bulbul:v3` | Supports the requested five-language set |
| `SARVAM_TRANSLATE_MODEL` | `mayura:v1` | Translation model |
| `GEMINI_MODEL` | `gemini-3-flash-preview` | Configurable documented model; availability depends on account |
| `DATABASE_URL` | local `sqlite:///./data/shramsaathi.db` | Compose explicitly uses `sqlite:////data/shramsaathi.db` |
| `DEMO_SEED` | `true` | Seed fictional records on an empty database |
| `ALLOW_DEMO_RESET` | `true` | Allow explicit demo reset |
| `FRONTEND_DIST` | repository `frontend/dist` | Compiled assets; Docker sets this automatically |
| `PDF_RENDERER` | `weasyprint` | Vercel uses `fpdf`; both render real ledger data |

No required environment variables for Docker/local startup. Vercel requires a hosted `DATABASE_URL` and `PDF_RENDERER=fpdf`; the connected free Neon integration supplies credentials server-side. Local Uvicorn does not load `.env` automatically: export values in the shell or pass `--env-file .env`. Do not put secrets in frontend variables. Provider calls time out and visibly fall back; configured does not mean tested or available. Optional AI providers may charge, so leave their keys absent for the free configuration.

## Local development

Python 3.11+, Node 22+ and npm are required. For PDF rendering, use Docker or install WeasyPrint's platform-native Pango dependencies and appropriate Noto fonts.

```sh
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
cd frontend
npm ci
npm run build
cd ..
uvicorn backend.app.main:app --host 127.0.0.1 --port 3000 --reload
```

For frontend development run `npm run dev` inside `frontend` in a second terminal; Vite proxies `/api` to port 3000. The single-origin Docker production path is the submission target.

## Tests and actual evidence

```sh
python -m pytest -q
cd frontend
npm test
npm run build
cd ..
python scripts/container_smoke.py
docker compose restart
python scripts/container_smoke.py --verify-persistence
```

The HTTP smoke script resets fictional demo data and adds the third day. Browser QA also resets demo data. Use only a demo instance.

For browser QA install Playwright in a separate tooling directory, or set `RUNTIME_NODE_MODULES` to an existing directory containing Playwright. Use an installed Edge browser (default), or set `BROWSER_CHANNEL=chrome`:

```sh
node scripts/browser_qa.cjs
```

Actual results, failures and fixes are in [docs/TEST_REPORT.md](docs/TEST_REPORT.md). Human microphone recognition, optional AI providers and YouTube upload are separate manual checks; automated transcript tests do not prove them.

## Privacy, integrity and limitations

- No authentication or multiple worker profiles. IndexedDB and SQLite are not application-encrypted. Use fictional data only.
- Recording requires explicit consent. Raw audio is held transiently in memory, uploaded only to the configured speech endpoint and discarded; there is no recording retention feature. Provider retention is governed by provider terms.
- Confirmed offline records remain in the browser queue; reset clears the local queue/cache. Pending records are not included in server totals until synchronised. A failed record stays visible with retry status.
- Missing recognition/voice, network failure and invalid AI output are reported. No fake successful AI calls or invented balances.
- Hash chaining is **tamper-evident**, not tamper-proof or blockchain. A privileged attacker can rewrite the entire database and recompute hashes. Independent external anchoring is future work.
- A grievance is self-reported employment documentation, not independently verified legal evidence. No legal citations or findings are generated. Kerala contacts were verified against [the official homepage](https://lc.kerala.gov.in/en) on 30 November 2026.
- No automatic employer messages or government complaint submission. Copy/share requires review; browser share opens the user's share sheet.
- PWA installation varies by browser. Offline audio capture is deliberately deferred because secure retained audio is not implemented.
- Local PIN, multi-profile support, comprehensive auth and analytics are deferred. Pilot use needs consent design, independent security review, trained language validation, backup/restore policies and NGO-led user testing.

## Submission and deployment

See [submission checklist](submission/SUBMISSION_CHECKLIST.md), [submission links](submission/SUBMISSION_LINKS.md), [deployment instructions](docs/DEPLOYMENT.md), and [implementation status](IMPLEMENTATION_STATUS.md). Unavailable links are marked pending. Source preparation does not imply publication.

The authorized public deployment uses **Vercel Hobby + Neon Free**, with frontend and API on the same HTTPS origin. PostgreSQL transaction advisory locks serialize ledger/audit writes across function instances. Docker retains SQLite, its persistent volume and WeasyPrint. The earlier unused paid Render configuration was removed in response to the free-only requirement. Never enable a paid plan, trial or billing without a new explicit instruction.

The public repository has already been created. To publish subsequent reviewed commits:

```sh
git push origin codex/shramsaathi-ai
vercel deploy --prod
```

If the repository already exists, use its actual remote rather than creating a second one. See the links file for the observed publication state.

## Repository map

`frontend/src` contains UI, voice hooks, API/offline services and unit tests. `backend/app` contains validated schemas, relational models, financial services, extraction/integrations and PDF templates. `tests` covers extraction/API/ledger behavior. `scripts` contains reproducible QA and submission asset generation. `AGENTS.md` and `PROJECT_TRACKER.md` preserve instructions, requirements and execution evidence.
