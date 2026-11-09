# AquaSight Stage 2 — QA pass (v0.3)

## Changes in this pass

- Connected the citizen status display to the public neighborhood-information endpoint, instead of hard-coding a success-state. If this endpoint cannot be reached, the citizen page displays a **connection failure** and never claims the area is safe.
- Moved the English/Hindi/Marathi language selector above the citizen status card, and translated the new status, connection and freshness messages. The other research and command-centre pages are English-only in this prototype.
- Repaired previously unreachable **Alerts** and **Resources** tabs in the Authority Console. Added visible tab selection states.
- Removed verification actions on rejected incidents and hid privileged operations unless the currently selected sandbox identity has the appropriate role. Backend permissions remain the source of truth.
- Simplified the guided scenario: each step selects the appropriate **fictional sandbox role**, and a submitted test report advances to the verification step.
- Added keyboard activation for SVG demo map pins, improved focus styles, and incremented the offline shell cache revision.
- Added a dependency-free Node.js frontend rendering smoke test (for developers only; Node is **not** needed to run AquaSight on Mac).

## QA evidence

- **8 Python FastAPI/backend tests passed.** Covers historical model inference, no-data public status, signed sandbox session and CSRF, backend authorization, state transitions, persistence between requests, separate browser sandboxes, reset isolation, warning non-delivery, and cookie tampering.
- **Frontend Node rendering smoke tests passed.** Checks citizen unavailable/connection error states, Hindi content, all authority panels are accessible, and terminal/role-based action visibility.
- **JavaScript syntax check passed** with `node --check`.
- **API health test passed:** historical research model loads, external notification delivery disabled.

## Outstanding / not tested here

- A controlled graphical browser screenshot/interaction test was **blocked by the managed Chromium browser's local-network policy** in the QA environment. UI layout on the user's Mac is NOT independently verified by this pass.
- The agreed independent **five-person usability test** is still pending. Do not claim the citizen UI has been validated for general-public use.
- Mac double-click launcher has not been tested on the user's own Mac. macOS may require the user to approve a downloaded script in System Settings.
- Historical model results are read-only from the original bundled artifact; **full scientific retraining reproducibility** and source licensing are not independently audited in this QA pass.
- No live flood warnings, 1–6-hour neighborhood model, public emergency intake, real dispatch, or external notification delivery are implemented.

## Developer QA commands

```bash
python -m pip install -r requirements.txt pytest httpx
python -m pytest -q tests
# Optional when Node is installed:
node --check web/assets/app.js
node tests/frontend_smoke.cjs
```

## Release decision

**GO for continued local demonstration and user testing. NO-GO for public operational use and final Stage 2 release signoff** until a real Mac visual QA check and independent user testing are completed. Never enter real emergency reports or personal contact information in the sandbox.

## Official-information extension QA — 9 November 2026

This section supersedes the earlier statement that there are no official-feed adapters. It does **not** supersede the NO-GO deployment decision or establish an authorized live connection.

Implemented: a provider-neutral backend under `backend/live/`, documented IMD current-weather and station-nowcast parsers, environment-only access configuration, reviewed-station mapping with a distance limit, separate freshness/validity checks, bounded HTTPS transport, cache/poll control, sanitized JSON logs, public read-only health/information routes and Citizen Home observation/warning panels. BMC remains disabled; its public page is not treated as an API. Research artifacts, historical inference, sandbox identity/session/CSRF and synthetic notifications remain separate and unchanged.

Verified official documentation and unresolved access conditions are recorded in [LIVE_INFORMATION.md](LIVE_INFORMATION.md). **No approved credential, actual Mumbai station registry, account-specific authentication/quota/terms confirmation, or usable authorized feed was supplied.** Runtime therefore remains not connected. Tests contain the only mock readings. There is no new flood forecast or AquaSight emergency alert service.

Validation completed:

- `python3 -m pytest -q tests`: **35 passed, 1 skipped** (the explicitly opt-in government integration check).
- `node --check web/assets/app.js`: passed.
- `node tests/frontend_smoke.cjs`: existing rendering checks and live current/stale/partial/feed-error/IST/escaping checks passed.
- `python3 -m compileall -q backend`: passed.

The Python checks include the original eight regression tests plus provider normalization, documented units, invalid/missing timestamps and fields, disabled access, coverage/no-fallback behavior, freshness, partial response handling, retained last success on upstream/malformed failure, warning validity and expiry, concurrent cache control, transport/authentication/rate-limit handling, secret exclusion and public-data separation. Ordinary QA blocks urllib network use and replaces the public service with an unconfigured one, even if a developer shell has credentials. Government integration testing was not performed.

Changed files: `backend/app.py`; new `backend/live/{__init__,config,normalization,providers,transport,service,routes}.py`; `web/assets/app.js`, `web/assets/style.css`, `web/sw.js`; `.env.example`, `.gitignore`; new `tests/conftest.py`, `tests/test_live.py`, `tests/test_live_integration.py`; expanded `tests/frontend_smoke.cjs`; `README.md`, `docs/FROZEN_STAGE2_SPEC.md`, this report, and new `docs/LIVE_INFORMATION.md`.

Outstanding gates remain: official access permission and actual response-contract check; Mumbai station mapping/field validation; confirmed nowcast timezone and rollover semantics; BMC agreement; reliability monitoring/shared scheduling before scaling; security and privacy review; Mac/browser visual QA; translation/accessibility review and independent human usability tests. Cache history is process-local and resets on restart. A working connection alone never upgrades the application to real-world emergency use.

## Open-Meteo, expanded places and recorded demo — 9 November 2026

The follow-up extension adds default-enabled real Open-Meteo point-model precipitation for Powai, Kurla, Andheri, Bandra, Dadar, Colaba, Borivali, Ghatkopar, Thane and Navi Mumbai (Vashi). Its exact source disclaimer is **“Model-based weather data (Open-Meteo). Not an official IMD observation.”** The original IMD (India Meteorological Department) / BMC (Brihanmumbai Municipal Corporation) authorization gates remain unchanged. NDMA Sachet documentation was reviewed, but alert discovery/relay terms were not verified sufficiently to enable a relay; official warnings remain link-only.

The provider follows the existing adapter interface and shares transport, normalization/quality and caching infrastructure. Per-point 15-minute TTL, 90-minute age limit, five-second timeout/one retry, configurable circuit breaker, disabled/forced-failure states and no-values-on-failure behavior are covered. The backend's single `places.json` supplies the grouped English / हिन्दी / मराठी citizen picker. Sandbox places/coordinates, historical research artifacts and session/CSRF permissions remain unchanged. A visible sandbox audit trail now renders the persisted events already stored by the existing backend.

Validation:

- `python3 -m pytest -q tests`: **46 passed, 2 skipped** (both opt-in live integration modules). All original 35 passing tests remain green.
- `AQUASIGHT_RUN_LIVE_INTEGRATION=1 python3 -m pytest -q tests/test_live_open_meteo_integration.py`: **1 passed**, real network requests for all ten places. Official IMD integration was not run or enabled.
- JavaScript syntax checks passed for `web/assets/app.js`, `scripts/record_demo.js` and the evidence capture tooling.
- `node tests/frontend_smoke.cjs`: passed existing checks plus grouped picker, required model-based wording, Hindi/Marathi weather strings, IST and no-stale-values checks.
- Real Playwright captures: four places at desktop 1440×1080 and mobile 390×844, full-page companions, zero page errors, direct independent total comparisons for Powai/Thane, and a forced-failure screenshot with no rendered numeric totals.
- `scripts/live_check.py` succeeded twice in the same process, separated by 905 seconds after the first sweep. All ten `fetched_at` values advanced after TTL expiry. See [LIVE_PROOF.md](LIVE_PROOF.md) for raw output and per-place timestamps.
- A 53-second 1920×1080 captioned video was recorded from the genuine app via Playwright recordVideo and encoded by ffmpeg as H.264/AAC, yuv420p. Voice is **silent, pending a human recording**. No fake live values or synthesized narration were used. Codec/preflight/workflow metadata are stored with the video.

Changed source/config files in this extension: `backend/places.json`, `backend/places.py`, `backend/live/open_meteo.py`, `backend/live/__init__.py`, `config.py`, `normalization.py`, `routes.py`, `service.py`, `transport.py`; `web/assets/app.js`, `style.css`, `web/sw.js`; `.env.example`, `.gitignore`; `tests/conftest.py`, `tests/frontend_smoke.cjs`, new `tests/test_open_meteo.py`, `tests/test_live_open_meteo_integration.py`; `scripts/live_check.py`, `browser_helpers.cjs`, `capture_evidence.js`, `record_demo.js`, `package.json`, `package-lock.json`; README, frozen spec, live guide, this report, new live-proof/voiceover documents and the dated evidence artifacts under `docs/evidence/`.

Evidence limits: model retrieval time is not model-generation time; all captured rainfall totals happened to be zero and do not establish safety. Gazetteer checks establish approximate place proximity, not neighborhood boundaries or field validation. No official feed entitlement, long-running reliability, public emergency suitability, scientific flood-model validation, independent translation review or human usability testing is established. **Real-world emergency deployment remains NO-GO.**

## Final technical demo gate

See [FINAL_RELEASE_DECISION.md](FINAL_RELEASE_DECISION.md): **GO for controlled technical demonstration only.** Full Stage 2 human acceptance and emergency deployment are not approved. A final live check exposed cached relative-hour windows; explicit request boundaries corrected the issue without using missing data. Exact frontend freshness cutoffs and independent research/sandbox startup were also repaired. Final regression count is **48 passed, 2 skipped**; the corrected all-place live integration and desktop/mobile/offline/stalled-provider browser checks passed. Source ZIP assembly excludes credentials/runtime state and is checked after extraction. The existing human-test gate remains pending.

## Vercel hosting extension

See [HOSTING_QA.md](HOSTING_QA.md) for the current 60-test hosting regression result, real HTTPS browser evidence, explicit all-place Open-Meteo check, dependency audit and temporary Vercel deployment status. Account-owned production deployment is live at https://aquasight-dusky.vercel.app; public remote browser checks and all ten weather points passed. The earlier anonymous preview’s platform 403 was superseded by the authenticated production deployment. This does not override the earlier research or emergency-deployment decisions.
