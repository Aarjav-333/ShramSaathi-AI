# Free Vercel deployment

Public application: https://shramsaathi-ai.vercel.app. HTTPS homepage and database health have been verified; detailed workflow evidence is recorded in TEST_REPORT.md.

The project uses **Vercel Hobby** and **Neon Free (free_v3)**, both verified through the authenticated CLI. No paid plan, trial, billing activation or optional AI service was enabled. Free-tier quotas may pause or limit availability; do not upgrade automatically. Official references: [Neon Free](https://neon.com/pricing), [Vercel FastAPI](https://vercel.com/docs/frameworks/backend/fastapi), [Vercel integrations](https://vercel.com/docs/cli/integration).

## Architecture

vercel.json defines Vite frontend and FastAPI backend services. /api/* routes to the backend; other routes go to the frontend. The hosted builder uses Python 3.12. Docker independently remains Python 3.11, SQLite and WeasyPrint on port 3000.

Neon stores the SQLAlchemy schema durably. Vercel explicitly refuses temporary SQLite. PostgreSQL transaction advisory locks preserve atomic writes and audit-head consistency. FPDF2/HarfBuzz supplies Unicode PDFs with bundled Noto fonts without Pango system dependencies.

## Deploy changes to this existing project

```sh
vercel login
vercel link --yes --project shramsaathi-ai --scope aarjav-333s-projects
vercel deploy --prod --yes
```

The project and free database already exist. **Do not provision another database to redeploy.** Automatic GitHub linkage failed during setup, so deployment uses CLI uploads. Pushing Git alone is not currently a deployment trigger.

| Production variable | Value / source |
|---|---|
| DATABASE_URL | Backend secret supplied by linked Neon integration |
| PDF_RENDERER | fpdf |
| DEMO_SEED | true |
| ALLOW_DEMO_RESET | true: intentionally repeatable fictional public demo |
| SARVAM_API_KEY / GEMINI_API_KEY | absent: browser/rules/template mode |

For a separate owner's fresh free project, confirm a Hobby account and inspect `vercel integration add neon --help`. Provision only its explicit Free plan, currently:

```sh
vercel integration add neon --plan free_v3 --name shramsaathi-ai-db --metadata region=sin1 --metadata auth=false --no-env-pull --environment production
vercel env add PDF_RENDERER production --value fpdf --yes
vercel env add DEMO_SEED production --value true --yes
vercel env add ALLOW_DEMO_RESET production --value true --yes
vercel deploy --prod --yes
```

Stop if free provisioning is unavailable or payment is requested. Never print, commit or send database credentials in chat.

## Verification

```powershell
$env:APP_URL='https://shramsaathi-ai.vercel.app'
python scripts/container_smoke.py
node scripts/browser_qa.cjs
```

Scripts intentionally reset and modify fictional demo data. Run sequentially, without other visitors editing simultaneously. Browser QA needs installed Edge/Playwright; see README. Test real microphone permission and speech manually, then check a reminder and PDF. Verify persistence after redeploy.

The public app has no authentication: visitors share Rahim's fictional ledger, and reset is available with confirmation. Do not use real worker information. HTTPS does not provide per-worker authorization.
