# Recording storyboard

Target: 1920×1080 or 1600×900, 30 fps, 2:50. Use an uncluttered browser and fictional seeded data. Turn off unrelated notifications manually. Record the actual app, not slides or mockups.

| Time | Scene | Action and visible evidence |
|---|---|---|
| 0:00–0:15 | Home | Show Rahim, Kochi and initial ₹1800 / ₹1000 / ₹800. Introduce the problem. |
| 0:15–0:30 | Microphone | Highlight the prominent mic and language selector. Explain consent and review. |
| 0:30–1:05 | Hindi recording | Select Hindi, grant mic access, speak the Hindi sentence in DEMO_SCRIPT. Keep actual transcription and service status visible. Click Review. |
| 1:05–1:25 | Confirmation | Show employer/date/8 hours/₹900/₹500. Explain that nothing is saved yet. Confirm around 1:18. |
| 1:25–1:45 | Dashboard | Hold the new totals ₹2700 / ₹1500 / ₹1200 long enough to read. Show the third row. |
| 1:45–2:05 | Voice enquiry | Select English, genuinely speak “How much money does Raju owe me?” Show the database-grounded ₹1200 answer. |
| 2:05–2:20 | Request | Open Grievance Centre, choose Malayalam, generate, show source label and amount. Tick review approval if copying. Do not actually send a message. |
| 2:20–2:40 | PDF | Download and open the generated file. Show the ledger and audit/disclaimer sections. |
| 2:40–2:50 | Home | Return to the app and close with proposed impact and roadmap. |

## Human microphone recording

1. Start Docker, open Chrome or Edge at http://localhost:3000 and reset demo data.
2. Use a screen recorder with microphone input (for example an already installed recorder). Select only the app window and the intended microphone. Do not capture unrelated personal windows.
3. Follow the narration. Keep the microphone permission and speech source truthful. If an installed regional synthesis voice is missing, the UI says so; do not narrate successful output over the error.
4. Save the real recording to `submission/ShramSaathi_AI_Demo.mp4` after replacing the fallback walkthrough. Review the entire video before publication.
5. Confirm duration with:

```sh
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 submission/ShramSaathi_AI_Demo.mp4
```

## Automated recording helper

`scripts/record_demo.cjs` drives the actual running app through the manual transcript workflow. It records the browser, not screenshots, and never stubs speech or injects a fabricated transcript into a speech engine. `scripts/narrate_demo.ps1` uses Windows SAPI for clearly disclosed synthesized narration. `scripts/assemble_demo.py` combines that recording with timed narration and subtitles using FFmpeg.

Prerequisites: installed Edge/Chrome, Playwright, FFmpeg/ffprobe, Python with PyMuPDF for previewing the downloaded PDF. Set `RUNTIME_NODE_MODULES` if using an existing Playwright installation; `BROWSER_CHANNEL` defaults to `msedge`. Run from repository root:

```powershell
node scripts/record_demo.cjs
powershell -NoProfile -File scripts/narrate_demo.ps1
.venv\Scripts\python scripts/assemble_demo.py
```

If Playwright requests FFmpeg, use its installed CLI's `install ffmpeg` command. The helper recording is explicitly marked **manual transcript fallback**, including the enquiry. Its narration is computer generated. It is useful for rehearsal and a transparent fallback, but the requested genuine multilingual microphone scenes remain a human task.

## YouTube upload

No authorized YouTube upload tool/account is available in this task. After final review:

1. Sign into the intended YouTube account and open YouTube Studio.
2. Choose Create → Upload videos and select the reviewed final MP4.
3. Title: “ShramSaathi AI | Build for Bharat | Voice-first wage documentation”.
4. In the description, link the **actual** public GitHub repository. Describe the fictional single-user prototype and any manual fallback shown. Do not claim live speech if it is not present.
5. Complete the audience and other account-required declarations accurately. Choose Public or Unlisted as the competition permits.
6. Wait for processing and open the link in a signed-out browser. Record the verified URL in `submission/SUBMISSION_LINKS.md`.

Do not mark upload complete until the video is actually accessible at the verified URL.
