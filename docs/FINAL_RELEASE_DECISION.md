# AquaSight — final technical demonstration decision

**Decision: GO for a controlled, non-commercial hackathon demonstration of the tested build.**

**Full Stage 2 acceptance remains pending the independent five-person usability study. Real-world emergency deployment remains NO-GO.** No human-study results, official-feed permissions or operational approval have been invented or waived.

## Included and verified

- Default-enabled, honestly labeled Open-Meteo point-model weather for all ten configured places, with source, kind, validity intervals, retrieval time/age, attribution and coverage caveats.
- IMD / BMC feeds remain gated. Official warnings remain link-only pending verified access/relay contracts.
- Historical Mumbai research and the original artifacts remain separate from the fictional, signed-session/CSRF-protected incident sandbox.
- The real UI supports grouped place selection, English / हिन्दी / मराठी weather text, research charts/map, a complete fictional workflow, persisted audit trail and reset.
- Captured live proof includes all places, cache expiry/refetch, independent two-place API comparisons, desktop/mobile screens and a forced outage. The final browser check additionally verifies offline value suppression and startup while a weather request is stalled.
- The 53-second captioned 1080p H.264/AAC video is silent pending a human recording; that is the explicitly accepted fallback, not a claimed voiceover.

## Final audit fixes

A fresh real-network acceptance check initially failed because a cached relative-hour upstream response did not contain the last endpoint needed after the clock hour advanced. Failure correctly produced Unavailable. The final adapter requests explicit `start_hour`/`end_hour` boundaries, so the cache key changes each hour; it preserves the original request boundary if a fetch crosses the hour. Fixed-fixture tests cover both cases, and the corrected build passed the all-place real integration test.

The frontend now checks elapsed seconds rather than rounded display minutes at the freshness boundary, rejects unexpectedly future retrieval times, and initializes research/sandbox while weather loads independently. Failure and startup tests passed. No provider gate, safety boundary, role or CSRF requirement was weakened.

## Verification evidence

- Offline Python regression suite: **48 passed, 2 opt-in checks skipped**.
- Explicit Open-Meteo all-place integration: **1 passed** on the corrected build.
- Frontend smoke: original checks, grouped places, translations, exact source wording, stale/failed value suppression, exact freshness cutoff and stalled-weather startup passed.
- Real browser acceptance at desktop/mobile sizes: passed with no page errors. See `docs/evidence/final-browser-check.json`.
- JavaScript syntax, Python compilation and shell launcher syntax passed.
- `scripts/check_release.py` verifies archive membership, every manifest checksum, empty secret placeholders, preserved launcher execute bits, and reruns regressions against an extracted copy. Its final result is `docs/evidence/release-package-check.json` in the workspace and `dist/AquaSight-Stage2-Demo.check.json` alongside the ZIP. The generated check report is deliberately outside the ZIP to avoid a circular archive checksum.

## Handoff

`dist/AquaSight-Stage2-Demo.zip` contains source, documentation, tests, dated evidence and the final video. Runtime databases, signing keys, actual environment files, dependencies, caches and intermediate raw video attempts are excluded. The ZIP's SHA-256 is supplied in `dist/AquaSight-Stage2-Demo.zip.sha256`; `MANIFEST.sha256` verifies source/evidence files inside it.

Extract the ZIP. From the extracted directory, install `requirements.txt` in a Python 3.11+ environment and run `python3 run.py`; open `http://127.0.0.1:8000/citizen`. The existing `Open AquaSight.command` is also included for Mac use. Its shell syntax and executable bits were checked; an actual user double-click and macOS download/Gatekeeper interaction are not claimed as tested. Network access is needed for live model weather; offline results remain Unavailable. No paid service or credential is required for the local educational demonstration.

Do not publish this as a real emergency service or claim a validated flood forecast. Keep one server process for this prototype. The recording/evidence show availability at capture time, not a provider availability guarantee.

## Remaining external acceptance

The five-person study in `docs/USABILITY_TEST.md` still requires five unfamiliar real people and recorded answers. Other uncompleted gates are independent translation/accessibility review, field validation, historical data/licensing/retraining review, official feed authorization, reliability monitoring, security/privacy review and any actual operational agreement. These do not prevent a supervised local technical demonstration, but this technical GO is not full Stage 2 release signoff or emergency-use authorization.
