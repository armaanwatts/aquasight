# Hosting extension QA — 9 November 2026

**Controlled, non-commercial demonstration only. Not a real emergency service.** A permanent, account-owned Vercel production deployment is not complete: Vercel CLI reports no authenticated account. The user login request is pending.

## Verified

- Python 3.12 clean environment using pinned runtime requirements: **60 passed, 2 opt-in tests skipped**. All original 48 tests remain green. The added tests cover hosted lifecycle across fresh request databases, signed state/cookie flags, cross-session/tamper protection, CSRF/origin checks, cookie capacity and rollback, decoded-state bounds, upload exclusions, readiness, security headers, chunked request limits, CDN freshness limits, and health reads without upstream polling.
- JavaScript syntax and the extended frontend smoke checks pass. The frontend checks cover the original live honesty states, grouped places, source wording, English/Hindi/Marathi weather strings, freshness boundaries, independent startup, team identity, honest roadmap, hosted storage disclosure and selected-year chart labels.
- Real HTTPS browser checks on local hosted mode: **passed** at desktop and 390×844 mobile. The test completed the real fictional report → verify → dispatch → en_route → on_site → resolved → audit → reset lifecycle, checked the 2021 assessment/chart alignment, received real current Open-Meteo weather, hid values when offline, checked no page errors and captured `/about` screenshots. See `evidence/hosting-browser-check.json`, `hosting-about-desktop.png`, `hosting-about-mobile.png`.
- Explicit real Open-Meteo check for all ten places: **1 passed**. The first macOS Python 3.12 attempt failed because that interpreter's certificate trust store was incomplete; using a valid CA bundle through `SSL_CERT_FILE` fixed the environment. TLS verification was retained for real providers. Only the controlled local self-signed HTTPS browser test ignores its local certificate warning.
- `pip-audit -r requirements.txt`: **no known vulnerabilities found** in the resolved runtime dependency set. See `evidence/hosting-dependency-audit.json`. This is a package advisory check, not an independent security review.
- Vercel CLI 65.12.1 produced a Python 3.12 FastAPI function bundle and reported the temporary deployment **READY**. The old system CLI and uv were insufficient; a current isolated uv was used. No `.env`, narration credentials, private claim link or runtime data was uploaded.

## Temporary deployment and blocked verification

Temporary preview: <https://instant-summit-h8ha5em.tmp.now>

Vercel reports expiry **9 November 2026, 11:44 pm IST**. This is not a permanent application URL or claimed account project. The private ownership claim URL is retained only in the ignored local `runtime/VERCEL_CLAIM.md`; it is excluded from source control, release packaging and uploads.

Requests to the deployment from this machine received HTTP **403** with **`X-Vercel-Mitigated: deny`** before application responses. The remote browser check therefore could not initialize the app. No authentication or firewall bypass was attempted. **Remote usability, live rainfall and remote sandbox lifecycle remain unverified.** The local HTTPS/browser and provider integration results must not be substituted for remote acceptance.

Finish by signing into the intended Vercel account, claiming/importing the project and confirming the account's protection/firewall settings. Follow `VERCEL_DEPLOYMENT.md` to set a stable environment secret and deploy the production project. Then rerun `tests/hosting_browser.cjs` against the permanent URL and update this report with actual results. Keep the gates and the Unavailable state; do not inject example readings to pass acceptance.

## Presentation reconciliation and remaining work

The supplied PDF and generated deck include both implemented features and future research. The app now exposes team/mentor identity and the same distinctions on `/about`. The missing selected-year chart behavior is fixed. Tide/drainage/sensor ingestion, hyperlocal calibration, official warning relay and validated flood forecasting were not invented. No historical metrics, artifacts, sandbox roles or CSRF rules were weakened.

Broader/high-traffic production readiness still requires shared provider scheduling/global quota enforcement and monitoring. Real operations require durable multi-user storage, actual identity controls, privacy/security review, official-feed authorization and field validation. The independent five-person usability study and translation/accessibility review remain pending. Emergency deployment remains **NO-GO**.
