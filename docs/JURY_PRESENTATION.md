# AquaSight — jury presentation

**Narrated artifact:** `docs/evidence/video/AquaSight-jury-with-voice.mp4`

**Audio-only track:** `docs/evidence/video/AquaSight-jury-narration.mp3`

The original silent version remains at `docs/evidence/video/AquaSight-jury-presentation.mp4`.

Target duration: **86 seconds**, below the 90-second limit. Format: 1920×1080, H.264, AAC, yuv420p. The latest presentation includes **AI-generated Indian-English narration through ElevenLabs**, with the original explanatory captions retained. The video visibly credits ElevenLabs and labels the narration as AI-generated. No human recording or team-member voice clone is claimed. See [ELEVENLABS_SETUP.md](ELEVENLABS_SETUP.md).

The video explains the project to the jury through introduction/architecture cards and the actual working interface. Weather values come from the reachable real app; presentation overlays do not inject application data. The original 53-second demo remains available separately.

## Scenes

| Time | Explanation |
|---|---|
| 0–6 s | AquaSight · Team Yorkers · PCCOE International Grand Challenge 2026; citizen information, historical research and coordinated response simulation |
| 6–10 s | Actual grouped neighborhood picker for Mumbai and Mumbai Metropolitan Region |
| 10–18 s | Powai rainfall card: past model estimates, upcoming weather forecasts, source, valid intervals and retrieval age |
| 18–26 s | Bandra and Thane; exact Open-Meteo source distinction and model-point/grid coordinates |
| 26–32 s | English · हिन्दी · मराठी |
| 32–37 s | Official IMD (India Meteorological Department), BMC (Brihanmumbai Municipal Corporation) and NDMA links |
| 37–52 s | Historical Flood AI: date selection, archived rainfall chart and Mumbai ward map; distinct from current neighborhood forecasts |
| 52–58 s | Citizen submits a fictional report in the sandbox |
| 58–66 s | Verification officer review and dispatcher assignment |
| 66–75 s | Field progress through Resolved, persisted audit trail, and reset |
| 75–81 s | FastAPI, JavaScript/HTML/CSS and SQLite; separate data paths and signed demo sessions, roles and CSRF protection |
| 81–86 s | AquaSight · Clear flood information. Coordinated response. Built for Mumbai. |

Navigation and encoding can shift transitions slightly. Original recording/preflight/workflow evidence is in `docs/evidence/video/jury-recording.json`. Narrated output codec/duration metadata is in `docs/evidence/video/AquaSight-jury-with-voice.json`; source audio wording and chapter alignment metadata remain under ignored `assets/elevenlabs/`.

## Re-record

Run the real app on an available local port, then:

```bash
AQUASIGHT_DEMO_URL=http://127.0.0.1:8038 node scripts/record_demo.js --jury
```

Recording requires the existing Playwright tools and ffmpeg. An optional matching human Indian-English recording can be supplied at `assets/jury_voiceover.wav`, `.mp3`, or `.m4a`. The jury mode uses its own voice filename so the older, shorter demo narration is not accidentally reused. Supplied audio is normalized to −16 LUFS, with at most ±8% time stretching and a maximum final duration of 89 seconds. If no recording exists, it exports silent captions.

## Optional human narration

“Meet AquaSight, built by Team Yorkers for the PCCOE International Grand Challenge 2026. Our project brings together understandable rainfall information, historical research and a coordinated response simulation for Mumbai.

On Citizen Home, choose from ten Mumbai and metropolitan locations. See past rainfall estimates and upcoming weather forecasts, with the source, valid time and retrieval age. Open-Meteo supplies model-based weather data, not official IMD observations. Read the information in English, Hindi or Marathi, and consult official IMD, BMC and NDMA channels for warnings.

The Historical Flood AI view explores past monsoon dates with archived rainfall, research results and a Mumbai ward map. Historical research stays separate from current weather.

Next, try the fictional response workflow. A citizen submits a report. An officer verifies it. A dispatcher assigns a demonstration team, and the field team updates progress until resolution. Every transition is recorded in the audit trail.

Built with FastAPI, JavaScript and SQLite, AquaSight keeps its data sources separate and its simulated actions traceable.

AquaSight. Clear flood information. Coordinated response. Built for Mumbai.”

Pronunciations: Powai “POW-eye”, Kurla “KOOR-la”, Andheri “un-DHAY-ree”, Ghatkopar “GHUT-ko-par”; PCCOE and IMD letter by letter. Keep AquaSight one word, and spell Team Yorkers, Bandra, Dadar, Colaba, Borivali, Thane and Navi Mumbai (Vashi) as shown in the app.

## Scope retained

The video does not claim a validated live flood forecast, official-observation status for Open-Meteo, live flood probabilities, real dispatch or notifications. Official feed access remains gated. The project remains a demonstration prototype; emergency deployment is not approved. No accuracy claims appear in the explanatory captions or narration.

## Narrated output verification

The narration is aligned by chapter to the existing 86-second video, with no more than ±8% speech speed adjustment. The architecture narration begins during the transition into its card; the original introduction and closing use the preview whose automated transcript recognized Team Yorkers and Mumbai correctly. Scribe transcription also recognized Powai, Bandra, Thane, PCCOE, IMD, BMC and NDMA. Automated transcription checks wording, not subjective accent quality or independent human listening approval. Voice generation does not change the app's data sources or deployment status.
