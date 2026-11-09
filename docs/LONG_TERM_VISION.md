# AQUASIGHT 2.0
## Product & Engineering Development Blueprint

**Team Yorkers | PCCOE International Grand Challenge 2026 | AI for Climate Change**  
**Planning baseline:** 50 agreed product decisions | **Version:** 1.0 | **Prepared:** 1 November 2026  
**Stage 2 deadline:** 10 November 2026 | **Stage 3 finale:** 20–21 January 2027  
**Status:** Design specification; proposed architecture and planned functionality, NOT a claim of deployed capability.

> **North star:** Turn trustworthy flood intelligence and verified citizen observations into explainable, human-approved disaster-response decisions. AquaSight is a research and demonstration platform; it must not present experimental forecasts or simulations as official emergency warnings.

---

# 1. Executive decisions

AquaSight 2.0 is a unified **Progressive Web App (PWA)** containing four deliberately different experiences: **Citizen Safety Hub** (`/citizen`), **Authority Command Centre** (`/command`), **Mobile Field Operations** (`/field`), and **isolated Hackathon Sandbox** (`/demo`). The first pilot covers **Powai, Kurla and Andheri**. The selected visual direction is **professional government-grade**: restrained navy/blue/white, dense but readable maps, accessible typography, minimal decoration.

AquaSight's long-term research target is **multi-horizon (1–72-hour)**, multimodal **flood probability plus independently assessed severity**, with experimental neighborhood-level intelligence. For the Stage 2 video we will only demonstrate forecast horizons, local predictions, or tide/drainage contributions that are supported by actual data, evaluated models, and working code. The existing *city-level daily historical* model is kept as a benchmark and fallback demonstration asset, not misrepresented as a verified 72-hour forecast.

The operational story is **AI environmental assessment + citizen report → AI-assisted verification → officer approval → human-approved warning → smart dispatch recommendation → field update → resolution**. All hackathon operational incidents, response teams, shelter capacity, and notifications are sandbox-only and explicitly labeled **SIMULATED**.

**Three non-negotiables:** (1) real and simulated data never contaminate one another; (2) public warnings and dispatch are never autonomously executed by experimental AI; (3) a missing or unreliable forecast is displayed as **Unavailable**, not fabricated or silently replaced.

## 1.1 Scope by delivery horizon

| Component | Stage 2: Nov 10 — committed demo target | Stage 3: Jan 20–21 — expansion | Beyond hackathon |
|---|---|---|---|
| AI | Reuse verified city-level historical baseline; reproducible training/evaluation and safe real inference | Improved local/temporal models if verified data supports them | Prospective monitored forecasting and calibration |
| Geography | Three-neighborhood incident and map pilot; clearly label city-level baseline | Extend validated observations and local datasets | Wider Mumbai with verified local forecast performance |
| Product | Working Citizen → Officer → Dispatcher → Field loop | More workflows, reports and resource coordination | Genuine partner integrations |
| Simulation | One replayable multi-incident sandbox with reset and deterministic sample data | Customizable scenarios if validated | Research-grade simulation after scientific calibration |
| Alerts | Draft, approve, preview and log simulated notifications | Controlled tested notification channels | Authorized live distribution after legal, safety and operational review |
| Mobile & accessibility | Responsive PWA, clear data labels, essential core translations | Offline drafts, tested push and extended language support | Resilient operational/offline program |

**Definition of Stage 2 success:** a judge can use a working online demo to see authentic historical AI inference, submit a synthetic waterlogging report, switch to the isolated authority role, verify it, approve a warning preview, approve a suggested team assignment, update field status, and see the citizen's report update. The application makes clear what is simulated and what was evaluated on historical data.

# 2. Evidence baseline: what we inherit

The supplied ten-page AquaSight idea PDF proposes rainfall + tide + drainage/water-level + geospatial features → ML model → Low/Moderate/High/Critical map and alert, with a **proposed** 6–24-hour prediction horizon. Its architecture names IMD, INCOIS, BMC Open Data where accessible, Sentinel-2 / Earth Engine and SRTM as planned data sources. The PDF describes a **prototype in progress**, with performance contingent on validation. It is the original intent, not evidence that all inputs or capabilities exist.

The supplied `aquasight 2.zip` is more specific and conservative. Its root `README.md`, `TARGET_DEFINITION.md`, `DATA_SOURCES.md`, `MODEL_CARD.md`, `LIMITATIONS.md`, `reports/metrics.json` and `src/api/app.py` identify a real-data, **Mumbai city-level daily historical flood-onset risk prototype**. It includes IMD-gridded rainfall through 2023, an IMD flood-event inventory, ERA5 data for comparative QC/visualization, BMC ward geometry, a FastAPI service, static frontend, tests, and alert replay. Current deployment is **not ward-specific**, **not tide-aware**, **not a validated live forecast**, and has **no production authentication/database**. Ward polygons are orientation, not localized predictions.

Important existing evaluation facts (from `MODEL_CARD.md` and `reports/metrics.json`): held-out **2017–2023** set has **853 monsoon days with 20 event starts**; model PR-AUC **0.120** vs rainfall-persistence **0.106**, with overlapping uncertainty intervals. At the High classification, **11/20** flood-event starts were captured and **56** false-alarm days were recorded. The source model card identifies the selected deployed model as **non-negative logistic regression**, despite XGBoost being among the tested candidate models. **Do not describe the deployed model as an XGBoost model.** The bundled model is primarily useful as a reproducible, qualified baseline.

**Reuse policy:** preserve source datasets, provenance hashes, tests, existing model bundle, and historical evaluation in a read-only legacy directory. Rebuild the application architecture and compare new candidates against the baseline. Do not train with known fabricated, unsourced, or synthetic flood-event labels. Review third-party dataset redistribution terms before publicly hosting original data files.

# 3. Users, authorization and operating model

| Persona | Entry | Primary capabilities | Hard restriction |
|---|---|---|---|
| Public visitor | `/citizen` | Read available verified observations, approved warnings, public map and emergency resources | No submission without verification; no access to precise private details |
| Verified citizen | OTP email/mobile | Save locations; submit reports with photos and locations; see own report timeline; manage alert subscriptions | Cannot verify own report, access other reporters' contact details or issue warnings |
| Super Admin | Invite-only authority auth | Manage organizations, accounts, roles, audit access, configurations | No bypass of immutable audit history |
| Command Centre Administrator | Invite-only authority auth | Operational oversight; approve/suspend public warning distribution; manage resources | All approvals logged and permission-checked |
| Incident Verification Officer | Invite-only authority auth | Review evidence, check duplicates, accept/reject/update reports, set verified severity | Cannot silently dispatch teams or broadcast messages without respective permissions |
| Emergency Dispatcher | Invite-only authority auth | Inspect priorities and team suggestions; approve assignment and escalation | Cannot overwrite verified evidence or publish unapproved alerts |
| Field Team member | Assigned secure role | Accept/decline assignments, map view, status, field photos, notes, closure evidence | Only assigned incidents and need-to-know contact/coordinates |
| Demo judge | `/demo` isolated role switch | Try synthetic citizen, officer, dispatcher, field accounts; reset scenario | No connection to production users, external alert endpoints, or actual dispatch systems |

**Authority identity is not governmental identity.** For the hackathon label accounts `DEMO OFFICER` and `SIMULATED COMMAND CENTRE` and do not use BMC insignia or imply BMC authorization without permission. In real operation, staff access is invite-only and subject to organization validation and stronger authentication.

# 4. Product experience and design system

## 4.1 Information architecture

- **Citizen Safety Hub:** Home / Saved places / Explore map / Report an incident / My reports / Approved alerts / Shelters & resources / Settings & language. A first-time visitor can check conditions without an account; OTP is required for personal actions.
- **Authority Command Centre:** Overview / Intelligence map / Incident review / Priority queue / Dispatch / Warning approvals / Resources / Historical analytics / Data & model health / Audit & administration.
- **Field Operations PWA:** My assignments / Incident detail / Navigate (external maps where suitable) / Field notes & photos / Update status / Offline drafts / Profile.
- **Hackathon Sandbox:** Overview of demo, scenario selection, timeline controls, role switch, sample data legend, source provenance, reset action, evaluation evidence.

## 4.2 Visual specification

- Brand palette: **Deep navy `#102A43`**, **blue `#2563EB`**, white `#FFFFFF`, background slate `#F1F5F9`, success green `#16A34A`; reserve amber/red for meaningful risk and errors.
- Accessible type: system/Inter-like sans-serif; clear hierarchy; tabular digits on quantitative metrics; at least 44 × 44 px mobile touch targets; responsive labels and sufficient contrast.
- Layout: desktop command centre uses a persistent sidebar, top status strip and large central map; details appear in a contextual right panel. Citizen experience is mobile-first with bottom navigation and one prominent primary action: **Report flooding**.
- Every data card shows **source, geographic scope, observation/valid time, last updated, and data mode** (`HISTORICAL`, `LIVE OBSERVATION`, `EXPERIMENTAL FORECAST`, `SIMULATION`). No unlabeled confidence gauge or green “safe” indicator.
- Risk classes use icon/text/pattern as well as color. “High” risk and “High” observed impact are distinct labels.
- Localized map markers are real verified incidents or labeled demo markers. Never paint all BMC wards as independently predicted when only a city-level score exists.
- Prioritize usable information density over glassmorphism, glowing animation, or decorative illustrations.

## 4.3 Core screens and acceptance criteria

| Screen | Must show | Working interaction |
|---|---|---|
| Citizen home | Location, latest supported observations, approved warnings, data freshness, direct report CTA | Search/change saved place and reach report flow |
| Report flow | Map pin, incident type, urgency, optional photo, description, consent | Validation, submit, receive report ID, see `Pending review` |
| My reports | Status timeline, approved updates, timestamp, privacy-safe map | Refresh reports across roles/devices |
| Authority overview | Incident counts, map, actionable queue, model/data status | Open report and inspect evidence |
| Review queue | Photo/evidence, duplicate candidates, model suggestion rationale | Verify, reject, request more info, log decision |
| Dispatch | Verified case, available simulated teams, suggested match and reasons | Human approve/override assignment; update case |
| Field | Assigned incident, coordinates when authorized, status & evidence | Accept, en route, on site, resolve with note |
| Warning approvals | Draft, geographic scope, translations, source limitations | Approve/reject and preview a **simulated** delivery |
| History & Evidence | Time-split evaluation, PR-AUC baselines, misses/false alarms, provenance | Inspect the exact historical date, method and uncertainty |
| Sandbox | Three synthetic incidents, editable simulation time, role switch, reset | Deterministic replay; no real-message sends |

# 5. End-to-end workflows and state machines

## 5.1 Citizen incident lifecycle

`draft → submitted → pending_review → verified / rejected / needs_info → assigned → accepted → en_route → on_scene → resolved → closed`

- A report may remain `pending_review` while corroboration is incomplete; it must not appear as **verified** on public maps.
- A verified case can require **immediate human escalation** independent of AI prioritization. Rules for life-threatening reports take precedence over experiment scores.
- Every transition stores actor, timestamp, reason and prior state. Reporters see a privacy-safe subset of the timeline.
- Cancellation, duplicate merges, re-opening after resolution, and rejection reasons must be explicit transitions—not destructive record edits.

## 5.2 AI-assisted review and dispatch

1. Citizen submits verified identity + location + description; photo optional. Strip unnecessary image metadata before storage.
2. Rules and/or models generate **advisory** duplicate candidates, urgency suggestion, and evidence gaps, each with reasons. Recommendations do not assert a confirmed disaster.
3. Verification Officer reviews the original evidence and independently verifies or rejects.
4. Dispatcher views approved incident with eligible demo teams. A deterministic initial ranking may use capability match, availability, approximate distance, incident severity and waiting time; label **rules-based** unless a trained and evaluated ML ranking model is actually used.
5. Dispatcher approves or overrides. Field member accepts/declines and updates progress. Citizen receives appropriate status updates.
6. An approved warning uses a separate authority approval flow and simulation-only delivery adapter.

## 5.3 Alerts and resource updates

Warning state: `draft → pending_approval → approved / rejected → scheduled_or_previewed → recorded_delivery_status → archived`. **No public delivery** in the sandbox. Templates must include affected geography, valid time, information source, confidence/limitations, action to consult official advice, language and approving operator.

Shelter/resource status: `draft → verified → available / limited / unavailable / unknown → expired`. Capacity and opening status require a last-verified timestamp and provenance; unverified shelter information cannot be presented as current availability.

# 6. Technical architecture and repository

**Recommended topology (modular monolith, not microservices):**

```text
React + TypeScript + Vite + PWA (single frontend)
  ├── /citizen           ├── /command
  ├── /field             └── /demo (isolated sandbox)
          │ HTTPS / versioned REST
          ▼
FastAPI backend (Python; one deployable service)
  ├── auth & RBAC          ├── incident workflows
  ├── verification         ├── dispatch ranking
  ├── alerts/approvals     ├── resources & analytics
  ├── simulation service   └── data quality & provenance
          ├───────────┬─────────────┐
          ▼           ▼             ▼
 PostgreSQL +     ML inference   Object storage
    PostGIS       & evaluation   (private photos)
          ▲           ▲
          └──── environmental ingestion + dataset snapshots
```

**Repository plan** (proposed):

```text
aquasight-2/
  apps/web/                  # React routes, components, maps, PWA
  services/api/              # FastAPI: routers, domain services, RBAC
  packages/contracts/        # JSON schemas/OpenAPI-generated types
  ml/                        # datasets, features, train, evaluate, bundles
  data/metadata/             # provenance only; no private report photos
  migrations/                # versioned PostgreSQL/PostGIS migrations
  demo/                      # synthetic seeds & deterministic scenario scripts
  tests/                     # unit, integration, auth and E2E
  docs/                      # ADRs, sources, model cards, setup and runbook
  .github/workflows/         # automated checks where quotas permit
```

**Implementation guidelines:** TypeScript strict mode; FastAPI/Pydantic request validation; SQLAlchemy/Alembic (or equivalent versioned migrations); PostgreSQL transactions for multi-step state transitions; DB roles and backend RBAC checks; OpenAPI contracts shared with frontend; immutable events for lifecycle; idempotency keys for submissions/approvals; UTC in storage and `Asia/Kolkata` display; rate limiting on OTP, uploads and public endpoints.

# 7. Database blueprint (PostgreSQL + PostGIS)

In the schema below, most tables also have `id`, `created_at`, `updated_at`, `created_by`, and `demo_scope_id` or an equivalent tenant/environment key where relevant. Exact physical types and constraints will be finalized during implementation. Public reads use views or API projections, not raw private tables.

| Entity | Key fields / relationships | Notes |
|---|---|---|
| `accounts` | auth_subject, verified_email/phone, locale, status | Minimize personally identifying data; do not store plaintext OTP |
| `authority_memberships` | account_id, organization_id, role, approved_by | Invite-only; server-side role checks |
| `organizations` | name, kind, service_area, verification_state | Demo organizations never masquerade as government partners |
| `saved_locations` | account_id, nickname, private geometry | Private to owner; opt-in retention |
| `reports` | reporter_id, type, urgency_claim, exact_point, public_generalized_point, description, status | Precise geolocation accessible only to authorized responders |
| `report_media` | report_id, storage_key, content_type, scan_state, metadata_stripped_at | Private bucket + signed retrieval; retention/consent fields |
| `report_reviews` | report_id, reviewer_id, decision, reasoning, verified_severity, evidence_ids | Append-only history of review and override |
| `incident_events` | report_id, from_status, to_status, actor_id, reason, event_time | Audit-friendly state machine and progress timeline |
| `response_teams` | org_id, capabilities, availability, consented_current_location | Pilot uses synthetic teams only |
| `assignments` | report_id, team_id, suggested_rank, assigned_by, accepted_at, status | Dispatcher approval required |
| `field_updates` | assignment_id, author, status, notes, media_refs, occurred_at | Append-only, offline sync idempotency |
| `environment_observations` | source_id, variable, value, units, observed_at, received_at, footprint, quality | Track time and spatial resolution |
| `data_sources` | publisher, attribution, licence, access_method, cadence, health | Prevent unsupported “live” badges |
| `forecast_runs` | model_version, horizon, issued_at, valid_at, region, raw_score, calibrated_prob, quality_state | Null/withheld when unsupported; no invented values |
| `model_versions` | model_id, training_snapshot, feature_schema, metrics, approval, artifact_hash | Human-approved releases only |
| `warnings` | geography, level, text_by_locale, draft_source, approved_by, approval_time, status | Separate drafting from external sending |
| `warning_deliveries` | warning_id, channel, sandbox_only, status, attempt_time | No real external delivery in demo |
| `alert_subscriptions` | account_id, geographies, channels, opt_in | Consent and unsubscribe retained |
| `resources` | name, type, verified_point, contact, verification_source | Shelter/hospital only if source verified |
| `resource_status_events` | resource_id, availability, capacity, verified_by, valid_until | Unknown when stale |
| `audit_events` | actor, entity_type/id, action, previous/new, request_id, time | Protected append-only operational log |
| `demo_scopes` | session_id, seed_version, reset_version, owner, expires_at | Hard isolation from production tables/alerts |

**Geospatial rules:** use PostGIS `geography(Point,4326)` or geometry with explicit SRID, spatial GiST indexes, verified ward boundaries, and server-side exact/public-coordinate separation. **Do not compute public fuzzing client-side** and then expose precise values in the API response.

# 8. API contract: initial version (`/api/v1`)

Every endpoint returns a consistent envelope with `data`, `error`, `request_id`, `mode` and timestamp where appropriate. Protected mutations enforce server-side authorization and environment isolation. These routes are **proposed endpoints**, not existing ZIP routes.

| Method | Route | Purpose / access |
|---|---|---|
| GET | `/health` | Liveness, readiness and model-load state (no secrets) |
| GET | `/api/v1/places` | Search supported neighborhoods / public |
| GET | `/api/v1/map/layers` | Layer catalogue with source/temporal metadata / public |
| GET | `/api/v1/map/features` | Sanitized polygons and incident tiles / filtered public |
| GET | `/api/v1/observations` | Historical/live observations with quality / public |
| GET | `/api/v1/forecasts` | Only released/evaluated predictions; withhold unsupported / public |
| GET | `/api/v1/models/evidence` | Model cards and benchmark metrics / public |
| POST | `/api/v1/auth/otp/request` | OTP request with cooldown/rate limits / public |
| POST | `/api/v1/auth/otp/verify` | Verify identity and issue scoped session |
| POST | `/api/v1/reports` | Submit incident with idempotency key / verified citizen |
| GET | `/api/v1/reports/mine` | Owner-only case history / citizen |
| GET | `/api/v1/reports/{id}` | Role-scoped fields / owner or permitted officer |
| POST | `/api/v1/reports/{id}/review` | Verify, reject, request info / officer |
| GET | `/api/v1/incidents/queue` | Prioritized queue with rationale / authority |
| GET | `/api/v1/dispatch/suggestions` | Eligible teams and explanation / dispatcher |
| POST | `/api/v1/assignments` | Human-approved assignment / dispatcher |
| POST | `/api/v1/assignments/{id}/status` | Field progress event / assigned team |
| POST | `/api/v1/warnings/draft` | Create drafted warning / authorized officer |
| POST | `/api/v1/warnings/{id}/approve` | Approve or reject warning / authorized approver |
| GET | `/api/v1/resources` | Verified current/unknown resource statuses / public |
| POST | `/api/v1/resources/{id}/status` | Update with source and expiry / authority |
| GET | `/api/v1/analytics/summary` | Time-scoped audited metrics / authority |
| GET | `/api/v1/data/health` | Ingestion freshness and completeness / authority |
| POST | `/api/v1/demo/scenarios/{id}/start` | Start sandbox scenario / demo-only |
| POST | `/api/v1/demo/reset` | Reset only caller's simulation scope / demo-only |
| POST | `/api/v1/demo/role` | Switch **synthetic** demo roles / demo-only |

The legacy ZIP's existing `/api/assess/{day}`, `/api/whatif`, `/api/evaluation` and `/api/provenance` may be wrapped in a read-only compatibility adapter, but are **not** automatically a safe multi-user API. The new app must have explicit permission and quality gates.

# 9. Environmental ingestion and dataset governance

**Data families:** observed rainfall, forecast rainfall, tides and water level where legally accessible, elevation/topography, land use, verified drainage/network context, historical flood-event labels, and independently verified incidents. Record publisher, acquisition date, location/coverage, time zone, observation period, spatial resolution, units, licence and last validation.

**Pipeline:** `fetch → preserve raw snapshot + hash → schema/unit/time checks → spatial/temporal alignment → missingness/quality flags → approved feature store → model inference → sourced display`. Different feeds have different cadences; an hourly forecast cannot be asserted from daily historical labels alone.

**Initial data reuse:** existing IMD data and event inventory, BMC polygons and ERA5 comparative data from ZIP. Do not silently fill missing whole years. Check source licences and coordinate/date conventions before external release. Existing Open-Meteo adapter is a candidate for **weather information**, but the source explicitly warns of mismatch with IMD-trained features; do not treat adapter output as validated localized flood forecasting.

**Quality statuses:** `current`, `delayed`, `stale`, `missing`, `rejected`, `experimental`. Define per-source freshness thresholds from actual data frequency and intended use; display cutoff and last observation. Missing inputs that the model requires result in `prediction_status: unavailable` plus a reason; existing authoritative public warnings remain visible independently.

**Neighborhood label plan:** verified events need a timestamp/window, coordinate or area, hazard type, evidence links, verification status, confidence in location, and observations of actual impact (if any). Verified citizen reports may be reviewed as auxiliary labels after provenance and selection-bias checks. They are not equivalent to complete flood surveillance: no report does not mean no flood.

# 10. AI/ML methodology and release gates

## 10.1 Targets and horizons

1. **Occurrence:** probability of a verified flood-event start within a clearly defined spatial unit and future time window.
2. **Severity:** separate impact assessment from validated depth/disruption/harm evidence; use `Unknown` when evidence is insufficient.
3. **Operational priority:** transparent recommendation that considers verified life-safety signals and available teams; avoid claiming this is an ML model unless trained and tested.
4. **Forecast horizons:** intended 1–6 h, 6–24 h, 24–72 h. **No horizon is publicly released** until forecast-time predictors and held-out target labels exist for that horizon.

Do **not** train an hourly 1–6-hour model on daily event labels and call it validated. Do **not** use observations from after issue time when backtesting. Keep `issued_at`, `valid_at`, `horizon`, `input_cutoff`, `location_scale` and `model_version` in every prediction record.

## 10.2 Modelling program

- Baselines: no-skill climatology, recent rainfall persistence, transparent rainfall threshold, and existing non-negative logistic regression from the ZIP.
- Candidates: regularized Logistic Regression, Random Forest, calibrated XGBoost, and spatial/temporal features **only if labels justify them**. Compare on identical evaluation windows.
- Features (subject to source availability): antecedent rainfall windows, forecast precipitation, tide phase/level, topography, imperviousness, drainage observations, seasonality, and geographical context. Distinguish observed vs forecast data.
- Splitting: chronological train/validation/test, plus geographic generalization testing when sufficient location labels exist. Freeze hold-out tests, prevent station/neighbor leakage, and bootstrap by storm/year rather than pretending days are independent.
- Metrics: PR-AUC (rare events), recall and precision at operating points, false alarm and missed event counts, calibration curves/Brier score, lead time, and performance by location/horizon. Compare confidence intervals and costs of missed events.
- Explanations: true model feature contribution or supported post-hoc explanations, separate from conversational summaries. Never label a heuristic number “AI confidence”.
- Versioning: immutable feature schema, dataset snapshot hash, code commit, training seed, metric report, model card, approval, roll-back artifact.

## 10.3 Model publication gate

A model cannot power public emergency warnings unless all of these are true: legal access to input sources; independently evaluated horizon/location performance; operational calibration and documented failure modes; current data passes quality tests; qualified human reviewer approves deployment; warnings have a safe human-approval process. The **hackathon build does not meet that gate**, so its predictions remain research/experimental and its warning deliveries simulated.

# 11. Privacy, security, multilingual and offline behavior

**Privacy:** user consent for location/uploads; pseudonymous IDs in analytics; restrict exact coordinates, photos and contact fields to need-to-know roles; generalize public pins on the server; malware/media checks and EXIF removal; private signed media URLs; deletion/retention schedule and user access requests; no real sensitive incident photos in public demo datasets.

**Security:** server-side RBAC per action and row/environment; separate demo database/schema or enforced tenant + dedicated credentials; token expiry/rotation; OTP expiry and anti-abuse limits; upload size/type limits; secure cookie/session policy; CORS allowlist; no exposed service keys in frontend; audit all operational changes; dependency and secrets scans. Role switching is permitted **only** for synthetic demo identities within the sandbox.

**Languages:** English/Hindi/Marathi citizen UI; English initial authority console. Store translated strings outside components. Important warnings use human-reviewed localized templates. Test Unicode, truncation and screen-reader support. Never translate place names or severity labels inconsistently.

**Offline PWA:** installability, cached shell, previously viewed observations with explicit stale time, offline safety resources, local report draft with image references and consent, and queued submission upon reconnection after re-authentication. **An offline draft is not a submitted report.** Never cache precise coordinates/contact data in shared/public storage without explicit need and protection. All live decision functions require online verification.

# 12. Maps and situational awareness

- Use an open mapping library (MapLibre GL JS or Leaflet) with licensed/open basemap services and properly attributed geo-data; no assumption of unlimited free tile usage.
- Layer control: rainfall observations, tide/water level where available, terrain/elevation, historical events, verified incidents, response-team positions (authority/field only), shelters/resources, and experimental forecast layers where validated.
- Time control: `historical`, `observed current`, `forecast valid time`, `simulation timeline`. These modes have distinct visual treatments and legends.
- Popover data: place name, data provenance, risk scope, observed/valid times, status and evidence links. Unsupported local predictions render **no prediction**, not a duplicated city estimate colored by ward.
- Route advisory (planned): show route intersections with **verified** hazards and reported closures. A route lacking hazards is **not certified safe**; do not provide evacuation instructions based solely on experimental estimates.

# 13. Hackathon sandbox specification

The minimum complete scenario contains three **synthetic** incidents: Powai road waterlogging, Kurla residential flooding report, and Andheri underpass obstruction. They are invented test records; do not imply they happened in a particular real event. The historical AI panel independently references real evaluated historical dates and maintains source citations.

**Sandbox sequence:**

1. Launch preseeded scenario in `/demo`; banner: **SIMULATION — No real emergencies, public alerts, or dispatch**.
2. Move simulated clock and inspect neighborhood locations plus the **city-level historical model** panel with clear scope disclaimer.
3. Switch to Citizen (demo identity); submit incident with location, optional test image and description; receive synthetic case ID.
4. Switch to Verification Officer; see report and optional heuristic duplicate/urgency recommendations; approve with reason.
5. Command Centre Administrator drafts and approves a **preview warning**; log three-language draft/approved content, with external delivery disabled.
6. Dispatcher receives rules-based team suggestions; approves simulated assignment and records reason.
7. Field Team accepts, marks en route/on scene, uploads demo evidence and resolves.
8. Citizen sees updated timeline. Command Centre analytics reflects the new event count; `Reset simulation` restores identical initial state.

**Isolation tests:** synthetic identifiers have dedicated namespace; reset never deletes real data; URL, UI and API are visibly labeled; email/SMS/WhatsApp channels mocked/off; no actual emergency number, authority logo or live team location present; demo credentials cannot access production authority endpoints.

# 14. Stage 2 implementation plan (Nov 1–10, 2026)

The full product vision is too broad to implement and validate in nine days. Therefore Stage 2 is intentionally a **thin, connected vertical slice**. The following calendar is a proposed sequence, not a guaranteed completion promise.

| Dates | Milestone | Deliverable / exit gate |
|---|---|---|
| Nov 1–2 | M0: specification & scaffolding | Git repo, contracts, design tokens, FastAPI app, React/PWA shell, env separation, local startup instructions |
| Nov 3 | M1: historical AI service | Existing legacy model read-only adapter; `/models/evidence` and historical assess page; known input date + source + safe caveat |
| Nov 4 | M2: incidents & persistence | PostgreSQL migrations, demo seeded accounts, report submit/view, append-only events, server auth test |
| Nov 5 | M3: verification | Review queue, role restriction, approve/reject, audit entry, privacy-safe citizen timeline |
| Nov 6 | M4: dispatch + field | Team suggestions, dispatcher approval, synthetic field lifecycle, persistent status history |
| Nov 7 | M5: warnings + map + scenario | Approval-only simulated alert preview, multi-incident map, role switch, scenario reset |
| Nov 8 | M6: polish & evidence | Mobile flows, EN/HI/MR core text, visible mode labels, metrics/evaluation screen, accessibility checks |
| Nov 9 | M7: reliability & video | Smoke/E2E runs, reset rehearsal, recording, judge FAQ, submit if ready |
| Nov 10 | Submission deadline | Final verified video and artifacts uploaded through official portal; backup local recording available |

## 14.1 P0 feature freeze: must work

- React routes load on mobile and desktop; visible DEMO/HISTORICAL indicators; no dead-end navigation.
- Existing historical model returns a real reproducible inference and evaluation summary. If model unavailable, proper `Unavailable` behavior.
- Seeded citizen submits a synthetic report that persists after refresh.
- Verification Officer sees the report and changes state through backend permission checks.
- Dispatcher authorizes a synthetic team assignment; Field Team updates it; citizen sees status.
- Approved warning preview is stored, but **all external delivery is disabled**.
- Three incident markers appear with correct simulated status; scenario reset works safely.
- Site is reachable by URL; a recorded demo works without network-dependent critical steps.

## 14.2 P1 if P0 passes

- Basic map-layer toggles, case photo upload with access control, data provenance panel, and notification inbox.
- Reviewed Hindi and Marathi translations for primary screens and warning sample.
- Offline report draft/queued sync with explicit pending label.
- Simple resource management: one **simulated** verified/available/unavailable shelter card.
- Downloadable CSV; PDF reporting deferred unless essential for judging.

## 14.3 Explicitly deferred from Stage 2

- Reliable 1–72-hour *operational* forecasts; independent verified ward forecasts; trained severity based on depth/impact labels.
- Real OTP telecom delivery, real SMS/WhatsApp emergency broadcasts, actual BMC approvals or real team dispatch.
- Verified live shelter capacities, route safety guidance, sophisticated autonomous optimizers, three-dimensional flood digital twins.
- Continuous model retraining/deployment, nationwide expansion and multi-agency integration.

If schedule slips: retain existing historical AI evidence and the complete report→review→dispatch→field workflow; remove optional displays rather than misrepresenting partial functionality.

# 15. Quality assurance, demo and acceptance

## 15.1 Test matrix

| Test suite | Required cases |
|---|---|
| Unit | Risk label mapping, date parsing, priority logic, status transitions, stale/missing handling |
| API integration | Report submit persists; review/dispatch transactions; idempotency; permission denial; audit events |
| Security | Citizen forbidden from officer endpoints; exact coordinates withheld publicly; demo cannot touch production |
| AI/data | Provenance hash, deterministic historical inference, time-window leakage prevention, model fallback, unsupported-horizon suppression |
| PWA/mobile | iPhone Safari and Android Chrome smoke tests; viewport; offline stale labels; language change |
| Simulation E2E | Entire three-incident scenario; warning remains simulated; reset restores original seed |
| Deployment | Cold-start behavior, health/readiness endpoints, safe secret configuration, 1-minute walk-through from fresh browser |

**Video proof pack:** 4–5-minute draft subject to official rules; screen recording of a complete end-to-end workflow, 1 evaluation chart (with confidence/uncertainty), 1 real historical data/provenance view, 1 map, and a short limitations/roadmap slide. Avoid assertions of measured forecast accuracy for horizons not evaluated.

## 15.2 Stage 2 acceptance gates

- **G1 Accuracy:** All demo model labels and statistics match the source evaluation; no false “ward-specific” forecast.
- **G2 End-to-end:** A new synthetic report successfully reaches field resolution via permission-controlled transitions.
- **G3 Isolation:** No actual citizen/private data, emergency dispatch or external message can be reached from sandbox.
- **G4 Usability:** One judge can finish the demo with clear affordances; mobile citizen flow tested.
- **G5 Reproducibility:** Fresh installation and API start documented; seeded demo reset repeatable.
- **G6 Submission:** Recorded prototype video adheres to official duration/file rules once confirmed; on-time upload is verified.

# 16. Deployment and zero-cost architecture

**Recommended zero-budget pilot candidates (not commitments):**

- **Frontend:** Vercel Hobby static React PWA (or another static free host); check educational/non-commercial eligibility and usage terms. Official Hobby plan is restricted to personal/non-commercial use.
- **API:** Render Free Python/FastAPI service; prepare for idle spin-down and approximately minute-scale cold starts. Keep a locally recorded video backup; no persistent local file reliance.
- **Database/PostGIS:** Supabase Free PostgreSQL with enabled PostGIS extension; note quotas and possible inactivity pausing. Keep encrypted/exportable backup copies of demo seeds/schema outside the service.
- **Weather observation/forecast candidate:** Open-Meteo free non-commercial API under attribution and documented rate limits; **a weather API alone does not validate a flood prediction model**.
- **Photos:** for Stage 2 use tiny synthetic test images or a storage bucket confirmed to be within free allowance, private by default. For zero cost, disable public file upload if a secure storage option is not configured.
- **Monitoring:** health/readiness endpoint, structured logs, manual pre-demo smoke check. Do not promise an always-on emergency service from free infrastructure.

**Pre-demo operational checklist:** confirm frontend opens; wake backend and health check; validate database not paused; confirm test model loaded; reset sandbox; disable external channels; perform one complete incident lifecycle; capture offline backup recording. Confirm service terms/quotas before publishing any shared judge URL.

# 17. Risks and decisions requiring verification

| Risk / unknown | Severity | Mitigation or decision gate |
|---|---|---|
| Local flood-event labels not available | Critical | Keep city-level research estimate; local predictions marked experimental/unavailable until testable |
| Multi-horizon forecast not validated | Critical | No 1–72 h reliability claims; use historical replay and explicit research roadmap |
| Public safety confusion | Critical | SIMULATED/EXPERIMENTAL banners; human-approved warnings; links to official notices |
| Source licence unresolved | High | Verify redistribution terms; do not serve entire raw third-party datasets publicly |
| Hosting cold starts, data pauses | High | Preflight, offline video backup, resettable scenarios, exportable seeds |
| OTP/email provider unavailable at ₹0 | High | Demo-only test identity; no fictional claim of real email/SMS delivery |
| Geolocation/photo privacy | High | Exact/private segregation, access checks, synthetic photos, retention policy |
| Poor or biased model performance | High | Baseline comparisons, calibrated uncertainty, explicit missing-data suppression |
| Nine-day schedule overrun | High | P0 vertical slice only; P1 optional; freeze scope |
| Ambiguous institutional authorization | High | Use simulated authority labels; no government logo/endorsement claims |
| Unverified shelter/route safety | High | Mark unknown; show official advisories; no guarantee route is safe |

**Open implementation choices to close in M0:** repository owner and teammate responsibilities; actual hosting accounts; acceptable upload privacy/retention period; OTP provider for non-demo phase; chosen map tile service/license; exact demo identity handling; one canonical evaluation event/date; approved Hindi and Marathi warning text; official video file/length specification. These do not reopen the 50 product decisions.

# 18. Workstream ownership (assign at kickoff)

| Workstream | Output | Owner |
|---|---|---|
| Product & demo story | Scope freeze, acceptance gates, video script | TBD by team |
| Frontend/PWA | Four routes, accessible components, map, offline shell | TBD by team |
| Backend/database | RBAC, incident transactions, audit, sandbox isolation | TBD by team |
| ML/data | Existing baseline integration, provenance, model evaluation | TBD by team |
| QA/deployment | Tests, free hosting, backup demo, release checklists | TBD by team |

Maintain a single kanban board with **P0 / P1 / Deferred**, accountable owner, proof-of-done link and blocker. No feature is considered finished without a successful functional test.

# Appendix A — Decision register: all 50 decisions

| # | Final decision | # | Final decision |
|---|---|---|---|
| 1 | Citizens + authorities, two interfaces | 26 | Three modes + interactive simulation |
| 2 | Hybrid historical + live development direction | 27 | Multi-incident dynamic simulation |
| 3 | Ward/neighborhood intelligence goal | 28 | Real AI + simulated operations |
| 4 | Citizen info + alerts + community reporting | 29 | Explainable AI + model uncertainty |
| 5 | Complete disaster-response command centre | 30 | Modular React/FastAPI/PostGIS/ML architecture |
| 6 | Flood prediction + decision intelligence | 31 | Cloud-hosted hackathon prototype |
| 7 | Professional government-grade design | 32 | Dedicated hackathon sandbox |
| 8 | Balanced working prototype | 33 | ₹0/month infrastructure target |
| 9 | Rebuild and improve AI pipeline | 34 | End-to-end development in milestones |
| 10 | Multi-horizon target: 1–72 hours | 35 | Combined predictive + community response |
| 11 | Multimodal environmental intelligence | 36 | Powai, Kurla, Andheri pilot |
| 12 | Passwordless citizen verification | 37 | Experimental neighborhood risk intelligence |
| 13 | AI-assisted incident verification | 38 | Hybrid verified training data collection |
| 14 | Human-approved smart dispatch | 39 | Multi-model scientific evaluation |
| 15 | AI-drafted, officer-approved warnings | 40 | Flood probability + separate severity |
| 16 | Advanced multi-layer map | 41 | Evidence-based risk–severity matrix |
| 17 | Personalized citizen safety hub | 42 | Intelligent data-quality safety controls |
| 18 | Installable PWA | 43 | Automated environmental data ingestion |
| 19 | Essential offline support | 44 | Automated candidate retraining + human approval |
| 20 | English, Hindi, Marathi | 45 | AI-assisted emergency prioritization |
| 21 | Multichannel alert-network vision | 46 | Flood-aware route advisory |
| 22 | Privacy-first architecture | 47 | Live emergency resource management goal |
| 23 | Five structured authority roles | 48 | Functional platform + simulated emergency data |
| 24 | Mobile field operations PWA | 49 | Unified platform, dedicated interfaces |
| 25 | Advanced analytics and automated reports | 50 | Complete development blueprint before code |

# Appendix B — Source basis and external reference notes

**Original user-provided material**

- `DOC-20260917-WA0002.pdf`, pp. 1–10: idea presentation, expected inputs, proposed 6–24-hour horizon, objectives and stage scope.
- `aquasight 2.zip` root documents: `README.md`, `DATA_SOURCES.md`, `TARGET_DEFINITION.md`, `MODEL_CARD.md`, `LIMITATIONS.md`, `ARCHITECTURE.md`, `reports/metrics.json`, `src/api/app.py`, and tests. These support the baseline description; they do not support production/live/local forecasting claims.
- User-provided hackathon schedule and 30% idea / 30% prototype / 40% finale weightings, plus all 50 decisions in the planning conversation.

**Official external documentation checked on 1 November 2026 for hosting/API planning**

- Supabase PostGIS: https://supabase.com/docs/guides/database/extensions/postgis
- Supabase Free plan and pausing: https://supabase.com/pricing and https://supabase.com/docs/guides/platform/free-project-pausing
- Render Free instances: https://render.com/docs/free
- Vercel Hobby conditions: https://vercel.com/docs/plans/hobby
- Open-Meteo free API terms: https://open-meteo.com/en/terms

**Source caution:** plan terms, quotas, dataset licensing, actual API access and data availability can change. Verify them again when configuring deployment. None of the proposed architecture, schema, endpoints, future forecasts or operational integrations is claimed to exist in the original ZIP.
