# AquaSight demo — human voiceover plan

**Current export is silent and captioned, pending a human recording.** No neural voice was generated. No `assets/voiceover.wav`, `.mp3`, or `.m4a` was supplied. Add a human Indian-English recording there and rerun `node scripts/record_demo.js`. The encoder normalizes supplied audio with `loudnorm=I=-16`; duration adjustment is limited to ±8%. The recorder adapts scene dwell times to the recording and rejects a recording that cannot fit within 60 seconds.

## Script (provided wording)

“Meet AquaSight, a flood information app for Mumbai, built by Team Yorkers for the PCCOE International Grand Challenge. Choose your area, Powai, Bandra, Dadar, Thane and more, and see up-to-date rainfall with the source and time of every reading. Read it in English, Hindi or Marathi, with quick links to IMD, BMC and NDMA. Explore the Historical Flood AI to understand past monsoon days, with rainfall charts and a Mumbai ward map. Then try the response simulation: a citizen reports waterlogging, an officer verifies it, a dispatcher assigns a team, and the field team updates until it is resolved, with every step tracked. AquaSight. Clear flood information, coordinated response, built for Mumbai.”

## Target scene timing for the silent 53-second version

| Time | Screen and caption emphasis |
|---|---|
| 0–3 s | AquaSight · Team Yorkers · PCCOE International Grand Challenge 2026; actual grouped neighborhood picker |
| 3–12 s | Powai, Bandra, Thane rainfall; source, valid time, retrieval age; exact model-based attribution |
| 12–16 s | हिन्दी and मराठी; translated rainfall cards |
| 16–20 s | Official IMD / BMC / NDMA links |
| 20–32 s | `/research`: historical date picker, rainfall chart, Mumbai ward map |
| 32–47 s | `/demo`: fictional report, officer verification, dispatcher assignment, field updates to resolved, audit trail and reset |
| 47–53 s | AquaSight · Clear flood information. Coordinated response. Built for Mumbai. |

Capture/encoding can shift transitions slightly; the exported file's metadata is in `docs/evidence/video/recording.json`. There are no accuracy claims in captions or this narration. Open-Meteo weather forecasts are point model values, not AquaSight flood forecasts. Official warning feeds remain unconnected unless separately authorized.

## Pronunciation and exact on-screen spelling

- AquaSight: one word, “Aqua Sight”. Team Yorkers.
- Powai: “POW-eye”; Kurla: “KOOR-la”; Andheri: “un-DHAY-ree”; Ghatkopar: “GHUT-ko-par”.
- PCCOE and IMD: letters individually. BMC and NDMA: letters individually.
- Bandra · Dadar · Colaba · Borivali · Thane · Navi Mumbai (Vashi) · Mumbai.
- PCCOE International Grand Challenge 2026.
- IMD (India Meteorological Department); BMC (Brihanmumbai Municipal Corporation); NDMA.
- English · हिन्दी · मराठी. Use “neighborhood”.

Do not imply that any past model estimate is a gauge reading, or that absence of rainfall/alerts establishes safety. Record against actual reachable app data. If networking fails during a later capture, retain the true Unavailable state and re-record the live scene on a networked machine.
