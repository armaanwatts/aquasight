# Hosting extension QA — 9 November 2026

**Controlled, non-commercial demonstration only. Not a real emergency service.** **Account-owned production deployment completed:** https://aquasight-dusky.vercel.app. Public remote readiness, Citizen Home, all ten weather points and the hosted browser lifecycle passed after account sign-in.

## Verified

- Python 3.12 clean environment using pinned runtime requirements: **60 passed, 2 opt-in tests skipped**. All original 48 tests remain green. The added tests cover hosted lifecycle across fresh request databases, signed state/cookie flags, cross-session/tamper protection, CSRF/origin checks, cookie capacity and rollback, decoded-state bounds, upload exclusions, readiness, security headers, chunked request limits, CDN freshness limits, and health reads without upstream polling.
- JavaScript syntax and the extended frontend smoke checks pass. The frontend checks cover the original live honesty states, grouped places, source wording, English/Hindi/Marathi weather strings, freshness boundaries, independent startup, team identity, honest roadmap, hosted storage disclosure and selected-year chart labels.
- Real HTTPS browser checks on local hosted mode: **passed** at desktop and 390×844 mobile. The test completed the real fictional report → verify → dispatch → en_route → on_site → resolved → audit → reset lifecycle, checked the 2021 assessment/chart alignment, received real current Open-Meteo weather, hid values when offline, checked no page errors and captured `/about` screenshots. See `evidence/hosting-browser-check.json`, `hosting-about-desktop.png`, `hosting-about-mobile.png`.
- Explicit real Open-Meteo check for all ten places: **1 passed**. The first macOS Python 3.12 attempt failed because that interpreter's certificate trust store was incomplete; using a valid CA bundle through `SSL_CERT_FILE` fixed the environment. TLS verification was retained for real providers. Only the controlled local self-signed HTTPS browser test ignores its local certificate warning.
- `pip-audit -r requirements.txt`: **no known vulnerabilities found** in the resolved runtime dependency set. See `evidence/hosting-dependency-audit.json`. This is a package advisory check, not an independent security review.
- Vercel CLI 65.12.1 produced a Python 3.12 FastAPI function bundle and reported the temporary deployment **READY**. The old system CLI and uv were insufficient; a current isolated uv was used. No `.env`, narration credentials, private claim link or runtime data was uploaded.

## Production deployment and remote acceptance

Public application: **https://aquasight-dusky.vercel.app**

Vercel project: `ppotdars-projects/aquasight`. Deployment: `dpl_8nT6T6WMGNEFSXU6RJrjkDzDU6wt`; CLI reported READY and assigned the stable production alias. The session signing key is stored as a Vercel Secret for Production and Preview; no key was committed or placed in the upload directory. IMD/BMC gates remain disabled.

Public requests, without a protection bypass, returned HTTP 200 for `/health/ready`, `/citizen`, `/assets/app.js` and the public rainfall endpoint. Readiness returned `ready: true`. All **ten configured places returned current Open-Meteo model weather** in the production sweep. This proves availability at capture time only. See `evidence/production-live-check.json` for original fetched-at values and totals, and `production-citizen-1440.png` / `production-citizen-390.png` for actual production screenshots.

The full `tests/hosting_browser.cjs` check passed against the production URL: team/roadmap page, 2021 assessment/chart alignment, report → verify → dispatch → field updates → resolved → audit → reset, current weather, offline value suppression, no page errors, and mobile layout. `evidence/hosting-browser-check.json` now records the production host. The earlier local HTTPS run also passed; it is not substituted for this remote run.

The earlier anonymous temporary URL received a platform 403. After the user completed account sign-in, the ordinary production alias worked publicly; no firewall or authentication bypass was used. The temporary URL is superseded. Hosting was deployed through the CLI; automatic Git-triggered deployments are not configured. Redeploy reviewed code through the linked Vercel project.

## Presentation reconciliation and remaining work

The supplied PDF and generated deck include both implemented features and future research. The app now exposes team/mentor identity and the same distinctions on `/about`. The missing selected-year chart behavior is fixed. Tide/drainage/sensor ingestion, hyperlocal calibration, official warning relay and validated flood forecasting were not invented. No historical metrics, artifacts, sandbox roles or CSRF rules were weakened.

Broader/high-traffic production readiness still requires shared provider scheduling/global quota enforcement and monitoring. Real operations require durable multi-user storage, actual identity controls, privacy/security review, official-feed authorization and field validation. The independent five-person usability study and translation/accessibility review remain pending. Emergency deployment remains **NO-GO**.
