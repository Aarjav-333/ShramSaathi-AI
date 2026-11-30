# Optional public deployment

Status: configuration prepared; **no public application has been deployed or URL verified**. Hosting credentials and explicit approval for a paid public service are not available in this task. Mandatory local Docker functionality is independently tested.

Render's official documentation supports Docker web services and persistent disks on paid plans. Its free ephemeral filesystem is unsuitable for this SQLite ledger. Pricing changes; review the current account quote before purchasing. Sources verified 30 November 2026: [Docker](https://render.com/docs/docker), [persistent disks](https://render.com/docs/disks), [Blueprint schema](https://render.com/docs/blueprint-spec).

## Manual deployment

1. Publish the reviewed GitHub repository using the README commands, if authorized.
2. Sign into Render and create a Blueprint from that repository, selecting `render.yaml`. Review the **Starter paid service and 1 GB disk** before confirming billing. Alternatively create a Docker Web Service with root `Dockerfile` and the same settings.
3. Use one instance, `/api/health` as the health path, and `PORT=3000`. The Docker CMD runs `uvicorn backend.app.main:app --host 0.0.0.0 --port 3000 --no-access-log`.
4. Attach a persistent disk at `/data`; set `DATABASE_URL=sqlite:////data/shramsaathi.db`. Verify the runtime UID 10001 can write the mounted directory. Do not switch to ephemeral storage to bypass a disk permission problem; arrange disk ownership through the platform's supported console and redeploy.
5. Leave API keys absent for no-key mode. Add `SARVAM_API_KEY` and `GEMINI_API_KEY` only as backend secret environment variables if desired. Keep `ALLOW_DEMO_RESET=false` on a public instance.
6. Render supplies the actual HTTPS URL after deployment. Record it in `submission/SUBMISSION_LINKS.md` only after opening and testing it. HTTPS is required for remote microphone permissions.
7. Use fictional data only. The public app is a shared unauthenticated demo and allows financial writes by visitors. Keep it private for real information; disabling reset does not provide authentication.

## Public URL acceptance checks

- Open homepage and `/api/health`; confirm actual frontend and healthy database.
- Grant microphone permission manually, speak the demonstration sentence, review and confirm it.
- Verify initial seed then third-day totals; retry one request with the same ID and check no duplicate.
- Generate Malayalam request, download/open PDF, and check the same amount.
- Check at 390px and on a real phone, including mic denial and fallback.
- Restart/redeploy and verify ledger persistence on `/data`.
- Confirm no keys in browser source/network responses and reset endpoint returns 403.

This configuration is implemented but unverified on Render. No account creation, spending, public deployment or invented URL is implied.
