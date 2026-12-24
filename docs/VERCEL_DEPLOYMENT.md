# Vercel hosting — non-commercial AquaSight demonstrator

This release hardens **hosting of the demonstration**. It does not approve an emergency service or a validated live flood forecast. Deployment remains NO-GO for emergency use. Full Stage 2 acceptance still needs the independent five-person study and other external checks.

## What changed

- Vercel FastAPI root entrypoint, Python 3.12 selection, explicit bundled historical assets and 30-second function duration. Runtime dependencies are tested and pinned. ElevenLabs and video generation dependencies moved to `requirements-media.txt`; no voice credentials are needed or uploaded to host the app.
- Strict upload exclusions and an optional source allowlist preparer. Local `.env`, signing keys, runtime databases, videos, decks, dependencies and raw recordings are excluded from deployment.
- HTTP security headers, same-origin CSP, secure hosted cookies, structured request IDs/logs without bodies or query strings, bounded 16 KiB mutation bodies, genuine unknown-page 404s and `/health/ready`. Hosted OpenAPI/documentation routes are disabled. Role/session and CSRF enforcement remain.
- Provider health inspection no longer fetches ten feeds. Model-only public responses have Vercel CDN TTLs of 15 minutes on success or 30 seconds on failure; browsers still receive no-store and derive freshness from the original retrieval timestamp. Configured official feeds bypass this CDN policy. No stale-while-revalidate of readings is enabled.
- New `/about` page includes Team Yorkers, University of York, Mumbai Campus, Prabhat Potdar, Arman, Shantanu, Nisarg and faculty mentor Shipa Gite, using the supplied PDF. The implemented/proposed/gated distinctions and hosted data handling are visible.
- Research assessment and rainfall chart now use the same selected historical year. Existing model files, thresholds, metrics and provenance are unchanged.

## Fictional sandbox on serverless hosting

A local SQLite file cannot coordinate separate serverless instances. Rather than claim durable remote storage, the hosted **fictional exercise** is carried in a signed HttpOnly, Secure, SameSite=Strict browser cookie. Every request creates its own temporary SQLite scratch file, restores only authenticated, bounded state, runs the existing transitions and deletes the scratch file. Independent workers can continue the same exercise without a shared disk.

The state cookie is **readable, not encrypted**, and contains fictional descriptions, resources and audit entries. It is never appropriate for personal information or operational reports. Session identity and state are independently authenticated with domain-separated HMACs; state must match the session ID and expiration. Hosted starts require a stable environment secret of at least 32 bytes. A tampered or expired state is rejected rather than silently accepted. Clear site cookies to restart an invalid exercise.

Limits: 12 hours, 12 incidents, 12 draft warnings, latest 50 history entries, 64 KiB decoded state and a 3,500-character signed token. A full exercise rejects the mutation with 413 and retains the last accepted browser state; reset the demo to continue. Clearing cookies, expiration or changing the signing key discards the exercise. Concurrent browser tabs use last-write-wins; replay and rollback of a previously valid exercise are possible. This is intentional demo functionality, not production authentication, durable audit or real multi-user operations. Local hosting preserves the original per-session SQLite behavior.

## Current deployment

**Live:** https://aquasight-dusky.vercel.app. Project: `ppotdars-projects/aquasight`. Production and Preview have the stable Vercel signing secret and hosted-demo setting. Remote browser acceptance and all ten model weather locations passed. Deployed via CLI; automatic Git deployments are not configured.

## Permanent deployment

Use a current Vercel CLI (FastAPI requires at least 48.1.8) and a current `uv` (the tested CLI requires 0.9.25+). The system's older CLI/uv were not sufficient. Node 22 and Python 3.12 were used in the hosting checks.

1. `npx -y vercel@latest login` and sign in to the intended account/team.
2. From the project root, link/create the intended Vercel project with `npx -y vercel@latest link`. Do not import or deploy your entire home directory; this workspace inherits an unrelated parent Git repository.
3. In the project's environment settings, generate and store `AQUASIGHT_SESSION_SECRET` with at least 32 cryptographically random bytes (for example `python -c 'import secrets; print(secrets.token_urlsafe(48))'` **in your own terminal**, then save directly to Vercel; do not paste it in chat or commit it). Configure it for the intended preview/production environments. The app reads it only from the environment. Retain the same key across revisions if demo sessions should survive.
4. Set `AQUASIGHT_HOSTED_DEMO=true` for preview and production. `VERCEL=1` also selects hosted behavior automatically. Leave IMD/BMC gates disabled. No Open-Meteo credential is required; keep the non-commercial scope and attribution. Leave ElevenLabs secrets out of this deployment.
5. Run `npx -y vercel@latest deploy --prod --yes`. Check `/health/ready`, `/citizen`, `/research`, `/demo`, `/about` and a full fictional lifecycle over HTTPS. Run the browser check below against the resulting URL.
6. Review deployment protection, Vercel spend limits/WAF, provider traffic monitoring and the intended account/domain. Configure alerts for 5xx, readiness and provider-error rates. A platform function-duration cap is not a total upstream retrieval deadline.

For a completely allowlisted upload outside this workspace:

```bash
python scripts/prepare_vercel.py /tmp/aquasight-vercel-upload
cd /tmp/aquasight-vercel-upload
npx -y vercel@latest link
# Configure the same required environment variables in the linked project.
npx -y vercel@latest deploy --prod --yes
```

Do not run the preparer into an existing source directory. It copies no local secrets. Normal root deployment is also supported through `.vercelignore`.

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
node --check web/assets/app.js
node --check web/sw.js
node tests/frontend_smoke.cjs
python -m pip_audit -r requirements.txt
# Browser acceptance with real reachable weather; no fake rainfall:
AQUASIGHT_DEMO_URL=https://YOUR-DEPLOYMENT.vercel.app node tests/hosting_browser.cjs
# Existing explicitly opt-in all-place provider check:
AQUASIGHT_RUN_LIVE_INTEGRATION=1 python -m pytest tests/test_live_open_meteo_integration.py -q
```

Ordinary tests remain offline and use fixed fixtures; they do not contact government systems. Browser checks require the Playwright tooling in `scripts/` and a Chromium installation. They mutate only their own fictional browser session. Dependency installation/audit uses package registries, not weather services. GitHub Actions runs Python 3.12 regression/smoke checks and the dependency audit.

## Presentation feature reconciliation

| Presentation feature | Actual status |
| --- | --- |
| Citizen rainfall with source/time/point coordinates | Implemented Open-Meteo model estimates and weather forecasts; not official IMD observations |
| Ten neighborhoods and MMR points | Implemented in `backend/places.json` |
| English, हिन्दी, मराठी | Citizen information interface implemented; independent translation review pending |
| Historical research, date picker, chart, ward map | Implemented; historical city-wide scope retained; selected-year chart fixed |
| Report → verify → dispatch → field → resolved, audit/reset | Fictional local or hosted exercise; hosted retention/concurrency limits disclosed |
| Team and mentor identity | Added `/about` using DOC-20260917-WA0002.pdf |
| Tide/drainage/sensors, hyperlocal flood model, explainability | Original proposal/future research only; no validated feed or model evidence supplied |
| Official IMD/BMC warnings | Access remains gated; official links retained; no invented relay or permission |

## Scaling and remaining production gates

Open-Meteo free access is non-commercial and limited; review the terms in `LIVE_INFORMATION.md` before changing audience or business model. Per-instance adapter caches/circuit breakers and CDN caching reduce traffic but are **not a distributed global quota guarantee**. Adversarial/cache-bypassing traffic and additional regions can multiply requests. Shared provider scheduling/cache, global rate controls and monitored quotas are required before any broad/high-traffic launch; no arbitrary scale readiness is claimed.

Real operations would additionally need a durable shared database, actual authentication/authorization, incident retention/privacy controls, concurrency handling, independent security review, authorization from official data providers, field validation and operational agreements. No deployment supplies those approvals. The historical data licensing/retraining questions and independent usability/accessibility review remain open.

Vercel documentation reviewed: [FastAPI](https://vercel.com/docs/frameworks/backend/fastapi), [Python runtime and bundled files](https://vercel.com/docs/functions/runtimes/python), [deployment CLI](https://vercel.com/docs/cli/deploy). See `HOSTING_QA.md` for actual results and deployment status.
