# Citizen official-information layer — access review, 9 November 2026

**Official IMD / BMC feeds: NOT CONNECTED. Open-Meteo model weather is now default-enabled under the later extension below; it is not an official observation. NO-GO for real-world emergency deployment remains unchanged.**

## Official-source investigation

Reviewed the [IMD API reference](https://api.imd.gov.in/public/api_reference.html), [access portal](https://api.imd.gov.in/public/), [registration](https://api.imd.gov.in/public/register.php), and [official API contact page](https://api.imd.gov.in/public/contact.php). The portal provides registration/login and an official support channel. It does not establish this project's entitlement to use or redistribute a product. Older [IMD documentation](https://mausam.imd.gov.in/imd_latest/contents/api.pdf) mentions public-IP whitelisting; confirm whether that applies to the current gateway/account. No government API was called during implementation.

Documented candidates under `https://api.imd.gov.in/api/v1/`:

| Product | Documented meaning | Implementation decision |
|---|---|---|
| `current_wx` | Station observations; dated UTC clocks; temperature, humidity and previous-24-hour rainfall units documented | Adapter implemented for these three measurements; access unverified, disabled |
| `stationnowcast`, `districtnowcast` | Official nowcast text, issue clock and validity clock | Station adapter implemented; requires confirmed timezone; district adapter deferred |
| `cityforecast`, `cityforecastloc`, `cityforecast_mapping` | Seven-day city forecasts, station mapping/coordinates | Investigated; deferred; never neighborhood observations |
| `districtwarning` | District issue date/UTC and multi-day warning codes | Investigated; deferred pending official district mapping and validity contract |
| `districtrainfall`, `staterainfall` | Areal daily/weekly/cumulative rainfall | Investigated; deferred; cannot stand in for a local gauge |
| `aws_data`, `aws_data_mapping` | Automatic-station data and mapping; Maharashtra identifier 21 | Investigated; deferred pending units/timezone/field confirmation |

Mumbai station availability, IDs and coordinates must be obtained through authorized mapping products and reviewed. The public reference alone does not verify that any station supports Powai, Kurla or Andheri. BMC's public Disaster Management page is not established as a supported API: no authorized endpoint, schema or reuse terms were verified. BMC remains disabled, with no scraper or undocumented requests.

**Missing access details:** approved products, machine authentication header/scheme/token lifecycle, any IP restrictions, account-specific quotas and minimum intervals, redistribution/caching/retention terms, support/SLA, Mumbai station mappings, and nowcast clock timezone/midnight semantics. No universal rate limit or permissive reuse licence was verified. Configuration is an operator attestation of permission, not an automated verification of entitlement.

## Boundaries and architecture

`backend/live/providers.py` owns IMD field parsing; `normalization.py` owns coverage/freshness; `transport.py` owns bounded HTTPS retrieval; `config.py` reads environment configuration; `service.py` accepts adapters with `key`, `provider`, `product`, `enabled`, `max_age` and `fetch() -> (normalized_records, rejected_count)`; `routes.py` exposes read-only projections. No module imports research predictions or SQLite sandbox records. No training artifact, probability, threshold or historical series is reused. There is no new flood model, dispatch, notification or real report intake.

Current endpoints:

- `GET /api/v1/public/neighborhoods/{Powai|Kurla|Andheri}` — station observations, official station nowcasts within supported validity, per-feed health and coverage limitations.
- `GET /api/v1/public/providers/health` — configuration/connection state and sanitized fetch status, with no credentials or source payloads.

Both return `Cache-Control: no-store`. The service worker excludes API requests. Provider text is escaped in the UI. Data details/provider text are currently English; existing language choices retain translated unavailable/safety messaging. Translation and accessibility review remain pending.

Each record preserves provider/product, measurement type, value/unit (where applicable), official station ID/name/coordinates/provenance, UTC observation/issue time, provider validity where supported, fetch-attempt time, last-success time, source status and limitations. `fetch_at` is the start of the latest attempt; `last_success_at` is the last accepted response completion. All frontend clocks use Asia/Kolkata. `generated_at` is response-generation time, never the observation time.

Units for current weather are taken from the documented product contract, not inferred from numeric strings. Missing/invalid numeric fields, trace strings, sentinels, invalid timestamps, ambiguous clocks and unsupported response envelopes are rejected rather than treated as zero. Only exact approved station IDs/names are matched. Non-list envelopes require an adapter contract update after authorized inspection.

Nearest-station mapping uses great-circle distance from the existing approximate pilot center coordinates. The maximum defaults to **10 km**. The closest configured station is selected without falling back to a more distant fresh reading. A missing reading at that station means local data unavailable. These remain **station observations, not neighborhood measurements**. No district/city value is relabeled as a neighborhood value. Nowcasts have station coverage only; their extent is not extrapolated to the neighborhood.

## Configuration and enabling authorized access

For a completely disconnected application, run `AQUASIGHT_LIVE_OPEN_METEO=false python3 run.py` without IMD authorization variables. No provider requests or test readings are produced. Normal launch now enables Open-Meteo as explained in the later extension; official feeds remain gated. `.env.example` contains empty placeholders only; it is not automatically loaded. Set variables in the server process environment or an approved secret manager. Do not print credentials, enable HTTP debug logging, or paste credentials into fixtures/issues.

1. Register through the official IMD portal and contact its listed support channel. Obtain written access and display/redistribution permission for the exact products, confirm authentication/header/scheme, quota, caching terms, IP restrictions, support and token renewal. Confirm that full-product GETs (one per enabled product per interval, up to two on transport retry) are permitted. This implementation does not assume a bearer-token scheme. If the approved mechanism differs from `Authorization` or `X-API-Key`, update and review the transport before enabling.
2. Obtain documented Mumbai station IDs and coordinates. Create a local reviewed registry (outside version control, e.g. `runtime/live-stations.json`) containing a JSON array. Each entry requires `id`, `name`, numeric `latitude`/`longitude`, and `provenance` pointing to an official HTTPS `*.imd.gov.in` station mapping source. For nowcasts also supply exact unique `nowcast_name`. No usable station registry or invented example reading ships with the app. The operator must verify that the provenance actually establishes those coordinates; a domain check cannot establish that fact.
3. Set `AQUASIGHT_IMD_STATIONS_FILE` to that registry path, `AQUASIGHT_IMD_TOKEN` to the approved secret, `AQUASIGHT_IMD_AUTH_HEADER` to the approved header and `AQUASIGHT_IMD_AUTH_SCHEME` to the confirmed prefix (empty if none). Select `AQUASIGHT_IMD_PRODUCTS=current_wx` or `current_wx,stationnowcast`. For station nowcasts, obtain timezone confirmation and set `AQUASIGHT_IMD_NOWCAST_TIMEZONE` to the confirmed IANA name. Do not assume Asia/Kolkata merely because the display uses it. Same-date issue/end clocks only are currently supported; ambiguous midnight rollover is rejected. If IMD requires a different representation, update the parser and fixtures first.
4. Set the policy variables below to values compatible with the permission and actual cadence. Only then set `AQUASIGHT_IMD_ACCESS_APPROVED=true`. Restart the server. An incomplete authorization configuration never connects a feed; malformed configuration returns `configuration_error: true` without exposing its values.
5. Run the explicitly opted-in check below. Inspect health and the actual authorized response contract; review mapping, time/unit semantics, freshness and all UI failure states before any controlled pilot. A successful connection establishes neither neighborhood coverage nor forecast validity.

| Environment variable | Default / permitted configuration |
|---|---|
| `AQUASIGHT_IMD_PRODUCTS` | Empty; supported products only, comma separated, no spaces |
| `AQUASIGHT_IMD_ACCESS_APPROVED` | Empty/disabled; exact `true` attests authorization and terms review |
| `AQUASIGHT_IMD_TOKEN` | Empty; secret supplied only through environment/secret manager |
| `AQUASIGHT_IMD_AUTH_HEADER` | Empty; `Authorization` or `X-API-Key` supported |
| `AQUASIGHT_IMD_AUTH_SCHEME` | Empty; provider-confirmed prefix if needed |
| `AQUASIGHT_IMD_STATIONS_FILE` | Empty; reviewed official-coordinate registry required |
| `AQUASIGHT_IMD_NOWCAST_TIMEZONE` | Empty; station nowcast disabled until confirmed/configured |
| `AQUASIGHT_LIVE_POLL_SECONDS` | 900; 300–86400, increase if terms require it |
| `AQUASIGHT_LIVE_OBSERVATION_MAX_AGE_SECONDS` | 10800; 60–86400 |
| `AQUASIGHT_LIVE_WARNING_MAX_AGE_SECONDS` | 10800; 60–86400; provider expiry also enforced |
| `AQUASIGHT_LIVE_MAX_STATION_KM` | 10; 0.1–50, requires field validation |
| `AQUASIGHT_LIVE_TIMEOUT_SECONDS` | 5; 1–15 per socket operation |
| `AQUASIGHT_LIVE_RETRIES` | 1; 0–1, transport/timeouts only, 250 ms backoff |
| `AQUASIGHT_RUN_LIVE_INTEGRATION` | Empty; exact `1` explicitly enables the network test |

Policy defaults are conservative engineering choices, **not IMD guarantees or approved polling rates**. Future timestamps more than five minutes ahead are partial. Data older than its feed age limit is stale. Missing fields or missing configured stations make an otherwise successful response partial. Empty/unusable responses are feed errors. HTTP authentication, rate limit and upstream errors are not retried. The body cap is 2 MB and redirects are forbidden; credentials are sent only to fixed official endpoints. JSON logs contain only provider, product, outcome and record count, never payloads/exception text. Freshness does not turn an observation into a safety assessment.

On failed fetches the previous successful records and timestamp are preserved, while feed error and the records' independently computed age remain visible. Expired, future or ambiguous warnings are not displayed as active. A stale cached warning can appear only while its explicit validity still holds, labeled stale/feed error. No warning result is presented as an all-clear. Browser polling every minute updates age/expiry via the cached backend; failed local API checks clear the display and show connection failure. Offline events also clear the current-information display.

## Reliability and outstanding gates

Cache and last-success history are **in memory per process**, lost at restart. A lock prevents concurrent duplicate fetches; demand-driven polling is shared across all places. Health requests can trigger the same bounded refresh. Use a **single server process** for this prototype; multiple workers/replicas would multiply provider traffic. No distributed rate limiter, durable observation cache or background monitoring is claimed. Before scaling, introduce a shared scheduler/cache with global quotas and provider-approved backoff; review socket timeout versus total retrieval deadlines and resource exhaustion protection. Do not expose this local prototype as a production service on the strength of the adapter.

Outstanding: actual IMD permission/credentials and contract validation; BMC agreement; station/area coverage field validation; provider cadence/SLA and outage monitoring; token rotation, hosting/security/privacy review and abuse protection; human translation/accessibility testing; independent five-person usability study and Mac/browser visual testing. Historical licensing and full training reproducibility remain unresolved as previously documented. No deployment decision is upgraded.

## Tests

```bash
python -m pytest -q tests
node --check web/assets/app.js
node tests/frontend_smoke.cjs
```

Offline tests use only fixed test-local fixtures and block urllib network access throughout ordinary QA, even when the shell contains live credentials. They cover parsing, implicit documented units, invalid/missing times/values, missing credentials, coverage radius, freshness, partial fields, failure retention, official validity/expiry, concurrent caching, sanitized transport errors and public data separation. Existing research/session/CSRF/sandbox tests remain in place. Frontend smoke tests exercise unavailable, connection error, current, stale, partial, feed error, IST and escaping; they are render tests, not independent visual/usability validation.

Only after authorization and environment configuration, opt in explicitly:

```bash
AQUASIGHT_RUN_LIVE_INTEGRATION=1 python -m pytest -q tests/test_live_integration.py
```

That check performs actual authorized GETs and may consume quota. It is skipped during ordinary QA and was not run against government systems in this implementation.

## Open-Meteo extension — 9 November 2026 (supersedes the all-providers-not-connected default)

**Model-based weather data (Open-Meteo). Not an official IMD observation.**

The local non-commercial educational challenge prototype now defaults to Open-Meteo; IMD (India Meteorological Department) and BMC (Brihanmumbai Municipal Corporation) access gates remain unchanged. There is no AquaSight flood forecast or neighborhood flood probability. Official observation and warning fields remain separate from the new `weather` field.

### Terms and attribution review

Verified [Open-Meteo terms](https://open-meteo.com/en/terms), [pricing](https://open-meteo.com/en/pricing), [licence](https://open-meteo.com/en/licence), and [Forecast API documentation](https://open-meteo.com/en/docs). Free access is for non-commercial purposes, including educational use; limits are fewer than 10,000 calls/day, 5,000/hour and 600/minute, with a listed 300,000/month limit. It carries no uptime guarantee. Commercial/promotional use needs a paid plan/review; this implementation is for the local educational prototype. Data require CC BY 4.0 attribution and identification of modifications. The UI links to Open-Meteo and the licence and discloses that AquaSight sums hourly precipitation. Ten places at 15-minute intervals consume at most 960 ordinary location requests/day, or 1,920 with every transport retry; keep a single process and account for other apps sharing the IP.

### Contract and calculations

`backend/live/open_meteo.py` implements the existing adapter contract and reuses the shared bounded JSON transport, service cache, quality policy and public routes. No station registry is required. `backend/places.json` is the single citizen place registry; `GET /api/v1/public/places` supplies the frontend's grouped picker and translated names. Add one JSON entry to add a citizen location. The sandbox's original three fictional pilot areas and historical Mumbai-only research scope remain unchanged. Optional other-city expansion is not included.

Requests target `https://api.open-meteo.com/v1/forecast`, with `hourly=precipitation`, explicit `start_hour`/`end_hour` spanning the request-hour boundary minus/plus 24 hours, `timezone=Asia/Kolkata`, `timeformat=unixtime`, and `precipitation_unit=mm`. These bounds provide 49 endpoint timestamps for 48 complete precipitation intervals; the extra endpoint is needed because precipitation labels the **preceding** hour. Explicit bounds also change the URL/cache key each hour; a fresh acceptance check found that relative-hour queries could otherwise return a cached window missing the last endpoint. The boundary is captured before fetching and preserved if retrieval crosses the hour. Earlier dated live-proof sweeps used relative-hour queries before this audit fix. Unix timestamps are UTC; the UI displays Asia/Kolkata. Fetch time is never called model generation time; that API response does not supply model issue time (`model_issue_time: null`). `generationtime_ms` describes API computation duration, not an issue timestamp.

The reference boundary is the latest completed local clock hour at retrieval. Past totals include interval endpoints in `(boundary−3h,boundary]` and `(boundary−24h,boundary]`; future totals use `(boundary,boundary+6h]` and `(boundary,boundary+24h]`. The hourly series contains those 48 non-overlapping intervals. Every total includes explicit valid-from/until times and a kind (`model_past_estimate` or `model_weather_forecast`). Missing hours, duplicate timestamps, invalid units/null values or malformed JSON make the result Unavailable. These are total precipitation values (rain/showers/snow), not flood depth or validated flood forecasts.

Both requested coordinates and the provider-returned model grid coordinates are shown. The point represents a model grid selection, **not a weather station** or the entire neighborhood. Nearby places can share a grid and identical values. Past values remain model estimates. See the coordinate review below.

### Settings and operational behavior

New `.env.example` entries are empty placeholders. Defaults apply when unset/empty. Restart the server after changing environment settings.

| Variable | Default / behavior |
|---|---|
| `AQUASIGHT_LIVE_OPEN_METEO` | Enabled; exact case-insensitive `false` disables |
| `AQUASIGHT_OPEN_METEO_TTL_SECONDS` | 900; minimum 900, maximum 86400 |
| `AQUASIGHT_OPEN_METEO_MAX_AGE_SECONDS` | 5400 (90 minutes); 60–86400 |
| `AQUASIGHT_OPEN_METEO_CIRCUIT_FAILURES` | 3 consecutive failed fetches |
| `AQUASIGHT_OPEN_METEO_CIRCUIT_SECONDS` | 1800 (30 minutes); 900–86400 |
| `AQUASIGHT_FORCE_PROVIDER_FAIL` | `1` forces Unavailable for outage demonstration; no provider request |

Transport uses a five-second socket timeout, one transport retry and a 2 MB body cap; no redirects or retry on HTTP errors. Circuit state is per place and per process; after its threshold, calls are blocked until the cooldown expires, then a successful half-open trial resets the circuit. Cache/lock policy prevents request duplication; each place refreshes on demand, and health can refresh all places. Polling and circuit state are not durable or distributed. Use one process; production scaling still needs global quotas and monitoring.

A failed, partial or stale model-weather result returns **Unavailable with a reason and no totals/hourly values**. Last-success metadata is retained for diagnosis. Browser age checking also suppresses values after the age limit; local connection failures clear the weather card. Official-feed health is distinct from available Open-Meteo model weather. Rainfall cards carry: “Rainfall information only. For warnings, follow official IMD / BMC / NDMA channels.” No green all-clear styling is used.

### Official warnings relay review

[NDMA Sachet's feed page](https://sachet.ndma.gov.in/CapFeed) advertises RSS and links an [agency CAP integration guide](https://sachet.ndma.gov.in/docs/Integration_Guide_For_Agencies.pdf). The guide documents fetching XML by an already-known identifier, and mandates ETag storage, If-None-Match and correct 200/304 handling. It does not establish a verified Mumbai alert-discovery contract or relay permission for this app. The inspected [website policy](https://sachet.ndma.gov.in/WebsitePolicy) permits external linking; its public copyright heading did not establish a redistribution grant. IMD's public API reference still does not establish this project's access permission. No undocumented endpoint was reverse engineered, no alert body scraped, and no official feed is silently substituted. **Warnings remain link-only** through official IMD / BMC / NDMA channels, pending a verified discovery/coverage/relay contract and ETag-capable adapter.

### Running and evidence

Normal launch: `python3 run.py` (network needed for Open-Meteo, no token). Offline launch remains usable with Unavailable reasons. Disable the provider explicitly with `AQUASIGHT_LIVE_OPEN_METEO=false python3 run.py`. For an outage demonstration: `AQUASIGHT_FORCE_PROVIDER_FAIL=1 python3 run.py`.

```bash
python3 -m pytest -q tests
node --check web/assets/app.js
node tests/frontend_smoke.cjs
# Explicit real network checks:
AQUASIGHT_RUN_LIVE_INTEGRATION=1 python3 -m pytest -q tests/test_live_open_meteo_integration.py
python3 scripts/live_check.py --repeat-after 905 --output docs/evidence/live
# Recording tools (Node/ffmpeg are optional, not app runtime dependencies):
npm install --prefix scripts
node scripts/node_modules/playwright/cli.js install chromium ffmpeg
# Start app on 8018, forced outage server on 8019 for evidence:
AQUASIGHT_OUTAGE_URL=http://127.0.0.1:8019 node scripts/capture_evidence.js
node scripts/record_demo.js
```

Set `AQUASIGHT_DEMO_URL` to change recording/capture base URL (default `http://127.0.0.1:8018`); `PLAYWRIGHT_CHROMIUM_EXECUTABLE` may point to an installed Chromium. A supplied `assets/voiceover.wav`, `.mp3`, or `.m4a` is muxed as human narration; otherwise export is silent with captions. See [VOICEOVER_SCRIPT.md](VOICEOVER_SCRIPT.md), [LIVE_PROOF.md](LIVE_PROOF.md), and the updated QA report.

All earlier deployment restrictions still apply: real-world emergency use is **NO-GO**, despite a functioning weather API connection. Human usability, field coverage, translations, security, operational reliability and independent model validation are not established by these checks.

### Coordinate gazetteer review

The supplied points are retained as **approximate requested model points**, not official neighborhood boundaries, weather stations or uniquely defined centers. Cross-checked place identities/coordinates against GeoNames via the [Open-Meteo geocoding API](https://open-meteo.com/en/docs/geocoding-api); raw queries are saved as `docs/evidence/gazetteer-*.json`. Dadar was absent from that API search, so its [GeoNames area listing](https://www.geonames.org/advanced-search.html?q=Maharashtra%2C+India&startRow=150) supplies the comparison. These are proximity checks, not field validation. For example, the supplied Andheri point is nearer Andheri East than GeoNames' general Andheri point; Thane differs from its gazetteer center by about 2.8 km. No supplied coordinates were silently replaced.

| Place | Supplied point | Closest relevant gazetteer entry | Distance |
|---|---|---|---|
| Powai | 19.1176, 72.906 | Powai (19.1164, 72.90471) | 0.19 km |
| Kurla | 19.0726, 72.8845 | Kurla (19.07128, 72.88304) | 0.21 km |
| Andheri | 19.1136, 72.8697 | Andheri East (19.11446, 72.8712) | 0.18 km |
| Bandra | 19.0596, 72.8295 | Bandra (19.06667, 72.83333) | 0.88 km |
| Dadar | 19.0178, 72.8478 | GeoNames Dadar area: 19.0166667, 72.85 (web reference below) | 0.26 km |
| Colaba | 18.9067, 72.8147 | Colāba (18.90694, 72.81056) | 0.44 km |
| Borivali | 19.2307, 72.8567 | Borivali (19.23496, 72.85976) | 0.57 km |
| Ghatkopar | 19.086, 72.9081 | Ghātkopar (19.08386, 72.89969) | 0.92 km |
| Thane | 19.2183, 72.9781 | Thane (19.19704, 72.96355) | 2.81 km |
| Navi Mumbai (Vashi) | 19.0771, 72.9986 | Vashi (19.07867, 73.00055) | 0.27 km |

GeoNames identity/coordinate checks do not validate model resolution, station coverage or flood prediction capability.
