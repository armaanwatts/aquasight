# AquaSight 2.0 — Citizen-First Stage 2 Prototype (QA v0.3)

**Team Yorkers · PCCOE International Grand Challenge 2026 · AI for Climate Change**

This is the refactored **Stage 2 working prototype**, built from the team's existing AquaSight 2.0 prototype, preserving the original historical rainfall model. It is **NOT a live flood-warning or emergency-response service**.

**Final technical decision:** GO for a controlled hackathon demonstration. Full Stage 2 acceptance still requires the independent five-person study; real-world emergency use remains NO-GO. See [FINAL_RELEASE_DECISION.md](docs/FINAL_RELEASE_DECISION.md). The local handoff is `dist/AquaSight-Stage2-Demo.zip`, with a SHA-256 sidecar.

## Open on a Mac

**Easiest:** Extract the ZIP, open the folder and double-click `Open AquaSight.command` (if macOS permits downloaded scripts). Keep the Terminal window open. The citizen home will open automatically in your browser.

**Terminal alternative:**

```bash
cd ~/Desktop/AquaSight-2-Stage2-MVP
zsh start_mac.sh
```

Or activate a Python 3.11+ environment, `pip install -r requirements.txt`, then `python run.py`. The default URL is **http://127.0.0.1:8000/citizen**. You don't need Node.js, Homebrew, XGBoost, or paid services for this version. If your Desktop path differs, run `cd` into the actual extracted folder first.

**QA update:** The Citizen Home now reads the public information-status API, places the language selector before the status card, and distinguishes an unavailable local feed from a failed API connection. Authority Alerts/Resources tabs and guided demo role transitions were fixed. See `docs/QA_REPORT.md` for passed tests and outstanding visual/user testing.

## Three primary views

- `/citizen` — readable mobile-first home, location picker (Powai/Kurla/Andheri), explicit no-live-data state, government-source links and clear entry points to research and simulation. **No real public reporting.**
- `/research` — original Mumbai-wide historical flood-event assessment for user-selected dates, actual IMD dataset, rainfall chart, and original model-evidence comparison. **Not a live or ward forecast.**
- `/demo` — isolated fictional incident workflow with accessible role switching and one guided five-stage journey. Optional deeper demonstration views: `/command` (moderator/dispatcher) and `/field` (team updates).

## Recommended judging walkthrough

1. Open **Citizen Home** and select Powai. See **Current local flood conditions unavailable** and the warning that absence of verified data does *not* mean safety.
2. Select **Historical AI**. Examine 15 July 2022: read-only Mumbai city-wide historical research; the held-out model estimate is approximately 13.1% for the recorded event-start definition, **not** a current Powai probability.
3. Select **Try Simulation**. Choose step **Report**; use the **Citizen** demo identity to enter a fictional waterlogging report without real personal data.
4. Open **Authority Review**, switch to **Verification Officer** and verify the incident. Switch to **Dispatcher** and assign an indicated fictional team.
5. Open **Field Tasks**, switch to **Field Team**, and mark **En Route → On Site → Resolved**. Verify the audit history and that case state survives refresh.
6. Return to the simulation and **Reset my demo**. The sandbox resets only your browser's demonstration database.

The **demo identity picker is deliberately not real authentication**; it issues a signed browser session tied to an isolated fictional database. Backend operations validate that session's role, not any `X-Demo-Role` header. CSRF protections and strict same-site cookies also apply. Different browsers get distinct sandboxes. Never enter real citizen personal data or emergency requests.

## What is genuine / what is not

| Component | Nature |
|---|---|
| IMD historical rainfall and event records | Original archived data supplied by team; source/licensing review needed before publication |
| Historical model | Original logistic regression; actual historical inference and bundled evidence |
| Model test PR-AUC | Approximately 0.120 vs 0.106 rainfall persistence baseline; uncertainty intervals overlap |
| 1–6-hour local or 24–72-hour forecasts | **Not built or validated** |
| Live Powai/Kurla/Andheri flood conditions | **Not connected — explicitly unavailable** |
| Incident reports, teams, resources and warnings | **Fictional sandbox only** |
| Dispatch recommendations | Transparent location-matching heuristic, not trained dispatch AI |
| Notifications | Recorded in demo DB only; **nothing sent to real people** |
| Production identity | **Not implemented** |
| Official feed adapters | Implemented but **not authorized/connected here** |
| Open-Meteo model weather | Default-enabled real API requests; clearly labeled model weather, not official observation |

## Run automated checks

```bash
python -m pip install pytest httpx
python -m pytest -q tests
```

Automated tests cover original historical inference, unavailable status, signed role session enforcement, CSRF, permissions, state transitions, persistence, browser isolation, reset, and simulated-warning isolation. These **do not substitute** for independent user testing, a real macOS test, or complete scientific model retraining reproducibility.

## Current rainfall information

Citizen Home defaults to real requests to Open-Meteo for ten configured Mumbai/MMR points, without credentials. Every rainfall card states **“Model-based weather data (Open-Meteo). Not an official IMD observation.”** Past values are model estimates; future values are provider weather forecasts. Neither is an AquaSight flood forecast. Official IMD / BMC feeds remain gated and not connected here. Rainfall availability never establishes flood safety.

`backend/places.json` is the single citizen place registry, exposed through `/api/v1/public/places` for the grouped English / हिन्दी / मराठी picker. It contains Powai, Kurla, Andheri, Bandra, Dadar, Colaba, Borivali, Ghatkopar, Thane and Navi Mumbai (Vashi). The fictional sandbox retains its original three pilot areas; historical research remains Mumbai-wide.

Normal launch: `python3 run.py`. Network access is required for rainfall; no network gives **Unavailable** with a reason. Disable model weather with `AQUASIGHT_LIVE_OPEN_METEO=false`; demonstrate an outage with `AQUASIGHT_FORCE_PROVIDER_FAIL=1`. Restart after environment changes. Failed, stale or partial model data returns no totals. Default cache TTL is 15 minutes; stale after 90 minutes, five-second transport timeout with one retry, and a circuit breaker. Settings are documented in [.env.example](.env.example), whose placeholders are empty and are not automatically loaded.

Open-Meteo's free service permits this non-commercial educational prototype within published quotas and requires attribution. Commercial/promotion use needs separate review/paid access. See [LIVE_INFORMATION.md](docs/LIVE_INFORMATION.md) for terms, calculation boundaries, point-versus-grid coverage, all environment variables, official-feed gates and remaining approvals. No official warning relay permission/discovery contract was verified; IMD / BMC / NDMA links remain available.

[Live proof and screenshots](docs/LIVE_PROOF.md) record actual requests, cache-expiry refetches and independent direct-response comparisons. [The demo video](docs/evidence/video/AquaSight-demo.mp4) is a **53-second silent captioned 1080p MP4**, pending a human Indian-English recording; [VOICEOVER_SCRIPT.md](docs/VOICEOVER_SCRIPT.md) supplies narration/timing/pronunciation notes. Recordings are dated evidence, never replayed as runtime live data.

```bash
node --check web/assets/app.js
node tests/frontend_smoke.cjs
# Explicit real-weather network checks:
AQUASIGHT_RUN_LIVE_INTEGRATION=1 python3 -m pytest -q tests/test_live_open_meteo_integration.py
python3 scripts/live_check.py --repeat-after 905 --output docs/evidence/live
```

Recording/capture tools require Node, Playwright and ffmpeg; the app does not. Run `npm install --prefix scripts`, then install Chromium/Playwright ffmpeg with `node scripts/node_modules/playwright/cli.js install chromium ffmpeg`. Start the app on port 8018 (or set `AQUASIGHT_DEMO_URL`), then run `node scripts/record_demo.js`. Add a team recording at `assets/voiceover.wav`, `.mp3`, or `.m4a` to mux human narration; no voice is synthesized automatically. See the live guide for the screenshot/outage commands.

## Engineering notes

- Stack: FastAPI + plain JS/CSS/HTML + SQLite per demo browser. React and PostgreSQL/PostGIS migration **deferred** per final signoff.
- Sandbox files are generated under `runtime/sandboxes/` and a local signing key under `runtime/.sandbox_signing_key`. **Do not upload these runtime files.** Clean out stale demo databases periodically if running an online demo for many visitors.
- Real-world deployment is explicitly **NO-GO** pending authentic data feeds, operational partners, security review and validated forecasts.
- The API is exposed at `/api/docs` for local development only.
- We couldn't run an independent human usability study as part of the code refactor; the required five-person study remains pending before release signoff.

## Narrated jury presentation

The [86-second narrated jury video](docs/evidence/video/AquaSight-jury-with-voice.mp4) includes AI-generated Indian-English delivery through ElevenLabs; an [audio-only track](docs/evidence/video/AquaSight-jury-narration.mp3) is also available. Source spelling, weather-source labels and fictional-workflow boundaries are retained. [ElevenLabs setup](docs/ELEVENLABS_SETUP.md) documents the official CLI onboarding, ignored environment key, SDK integration, pronunciation hints and media-production commands. Narration is a standalone production tool, not a public app API.

## Latest jury deliverables

- [Clean 86-second narrated jury video](docs/evidence/video/AquaSight-jury-with-voice-clean.mp4)
- [Audio-only narration](docs/evidence/video/AquaSight-jury-narration.mp3)

The clean video preserves narration and captions without the extra provider overlay. Narration remains AI-generated; [ElevenLabs setup and provenance](docs/ELEVENLABS_SETUP.md) records its source. Account keys are not included.

The original `AquaSight-2-Stage2-QA-v0.3.zip` is retained as the earlier archive. The source files in this repository contain the updated working project.


## Vercel-hosted demonstration

**Live app:** https://aquasight-dusky.vercel.app — non-commercial demonstration; not an emergency service. Production remote browser checks and current weather for all ten configured places passed at capture time.

The app now includes a Vercel FastAPI entrypoint and deployment configuration, pinned runtime dependencies, security headers/body limits, health checks, serverless-compatible fictional demo sessions, and `/about` with the presentation's team identity and honest roadmap. The historical chart follows the selected year. Narration dependencies are optional: install `requirements-media.txt` only for media work.

See [Vercel setup and limitations](docs/VERCEL_DEPLOYMENT.md) and [hosting verification](docs/HOSTING_QA.md). A hosted fictional exercise uses a signed, readable browser cookie for up to 12 hours; enter fictional information only. It is not a durable operational database. Local SQLite behavior remains available. Provider caches/CDN do not guarantee global quotas at arbitrary scale. Emergency deployment remains **NO-GO**.

## Final video description and local environment

[VIDEO_DESCRIPTION.md](VIDEO_DESCRIPTION.md) contains the final publishing text. Local `python run.py` loads the ignored `.env` with shell environment variables taking precedence. `.env.example` contains empty placeholders only. The configured local settings enable Open-Meteo, disable forced outages and unauthorized official feeds, and use local SQLite. Vercel continues to use its own environment and secret settings; do not upload the local `.env`.
