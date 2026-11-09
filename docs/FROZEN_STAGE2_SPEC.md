# AquaSight 2.0 — Frozen Stage 2 Contract

**Decision:** GO for controlled hackathon implementation; NO-GO for real-world emergency deployment.

**Submission deadline:** 10 November 2026. **Feature freeze:** 7 November 2026.

## Required modules

1. **Citizen Home:** Powai, Kurla, Andheri selection; truthful missing-data state; no fake current warnings; links to official agencies; clear separation of historical research and simulation.
2. **Historical AI:** Retain the original read-only IMD-based model and data, disclose Mumbai-wide historical scope, held-out evaluation results, baseline comparison and uncertainty.
3. **Incident Sandbox:** Fictional citizen report → verified/rejected → dispatcher assignment → field en route → on site → resolved; persistent, auditable, role-restricted and resettable within the user's own sandbox.

## Enforced boundaries

- No live flood forecast, current neighborhood probability, authoritative road safety status, or real emergency-report intake.
- No actual government identities, dispatches, SMS, email, WhatsApp or push notifications.
- Sandbox is isolated by signed browser-session identity and per-session SQLite storage. Role selection is **intentionally available to judges** and therefore is **NOT real-world authentication**.
- Public information endpoints never include synthetic incidents or experimental forecasts.
- New risk models remain outside Stage 2. The user-authorized current-information extension below permits official observation/warning adapters only.

## Acceptance gates

- Five unfamiliar testers: 4/5 identify information availability within 10 seconds; 0/5 interpret unavailable as safe. **Requires real people; pending.**
- Existing historical test prediction and metrics reproducibly available; separate full training/evaluation reproducibility requires independent verification.
- One full persisted incident workflow; invalid transitions and forged-role writes rejected.
- Browser sandbox separation and notification non-delivery tested; no trusted training-data export path from the sandbox.
- Tested local launcher; independent Mac execution to be confirmed by the team.
- Hosted demo is optional; never publish as a live emergency service without separate security and operational approvals.

## Deferred

React/PostGIS migration, public submissions and moderation service, valid 1–6-hour neighborhood forecasts, 24–72-hour forecasts, real alerts and dispatch, routing, shelters, offline sync and production authentication.

## Authorized current-information extension — 9 November 2026

The explicit request for a live information layer permits provider adapters and official observations/nowcasts, conditional on verified access. It does not permit a validated-AI claim or an operational emergency service. See [LIVE_INFORMATION.md](LIVE_INFORMATION.md) for the contract, source review and configuration.

Citizen Home displays station provenance, distance, UTC-derived IST times, source/freshness states and official warning validity. No configured feed is represented as connected until actual accepted data exists; no live credentials or official station registry have been supplied. BMC remains disabled. Public data remains independent of research and synthetic sandbox records. Unavailable never means safe; stale, partial and feed error states also retain that boundary.

Acceptance includes fixed-fixture normalization, time/unit rejection, coverage limits, freshness/failure retention, warning expiry, public separation and frontend rendering checks. Actual provider authorization, field validation, reliability/security review, visual and user testing remain outstanding. The original NO-GO for real-world emergency deployment is unchanged.

## Authorized model-weather demonstration extension — 9 November 2026

The follow-up request authorizes default-enabled Open-Meteo point-model weather alongside the unchanged IMD / BMC access gates. It supersedes the earlier official-only live-source restriction for this separately labeled weather product only. Ten configured places, multilingual rainfall cards, cache/failure controls, genuine network evidence, screenshots and a silent captioned video are included. Official warnings remain link-only where authorization/discovery is not verified. No mock or archived values enter runtime live results. Existing historical evidence, three-area fictional sandbox, role/session/CSRF boundaries and NO-GO emergency deployment remain unchanged. See LIVE_INFORMATION.md and LIVE_PROOF.md for the reviewed contract and evidence limits.

## Hosting extension (v0.4)

The Vercel deployment extension does not alter frozen historical evidence or approve operational use. See `VERCEL_DEPLOYMENT.md`: hosted fictional state uses bounded signed browser cookies, local state remains SQLite, and `/about` distinguishes implemented capabilities from proposal items. Historical charts now follow the selected assessment year. Emergency-use and independent acceptance gates remain unchanged.
