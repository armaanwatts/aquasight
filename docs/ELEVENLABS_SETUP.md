# AquaSight — ElevenLabs narration integration

The requested official onboarding was completed with:

```bash
npx -y @elevenlabs/cli@latest onboard init
npx -y @elevenlabs/cli@latest onboard connect --env-path .env
npx -y @elevenlabs/cli@latest onboard check --answered --env-path .env
npx -y @elevenlabs/cli@latest onboard test --env-path .env
```

The CLI created the project key, confirmed `.env` is gitignored, verified SDK declaration/import, and completed its short test request with HTTP 200. The key is never printed or embedded in code, frontend assets, fixtures, metadata or release archives. No subscription was upgraded. Do not commit or distribute `.env`; its permissions are restricted to the owner.

## Project code

- `backend/narration.py`: official Python ElevenLabs SDK, `python-dotenv` environment loading, reusable speech synthesis. This module has no public API route and is not imported by Citizen Home or the fictional sandbox.
- `requirements-media.txt`: declares the optional SDK and Pillow; runtime requirements provide dotenv for local launcher configuration. The web runtime requirements contain no speech SDK; ffmpeg remains an external media-production tool.
- `scripts/generate_jury_audio.py`: generates the authorized narration and optionally uses Scribe transcription to check wording.
- `scripts/finish_jury_audio.py`: short pronunciation/architecture corrections and per-chapter timing, with no more than ±8% audio speed change and natural pauses between chapters.
- `scripts/add_jury_voiceover.py`: normalizes audio toward −16 LUFS, overlays an AI-generated narration/ElevenLabs credit, and muxes H.264/AAC into the existing video, retaining the 86-second duration.

All generation is explicitly invoked for media production. Nothing sends real emergency notifications or changes the IMD / BMC authorization gates.

## Voice selection and pronunciation

This account's free tier rejected the selected Indian library voice with `payment_required`, and rejected Voice Design API access with `feature_unavailable`. Those controls were respected; no paid voice, model entitlement or subscription restriction was bypassed.

The final track uses an available premade narrator (`George`, `eleven_v4`) with explicit Indian-English delivery direction. It is **AI-generated narration**, not a human recording or a cloned team member. The requested delivery uses a warm, professional tone. Local-script pronunciation hints are applied to Mumbai (मुंबई), Powai (पवई), Bandra (बांद्रा), Thane (ठाणे), . Team Yorkers retains the English pronunciation from the preview whose transcript recognized the name correctly. AquaSight is spoken as “Aqua Sight”; PCCOE and the official-agency acronyms are expanded into letters. The displayed brand/place spellings remain unchanged.

Automated transcription recognized Powai, Bandra, Thane, Mumbai and the principal acronyms. This is a content check, not a guarantee of accent quality or an independent human listening review. Original narration and per-chapter alignment metadata are retained under ignored `assets/elevenlabs/`; the finished files and non-secret verification metadata are under `docs/evidence/video/`.

## Reproduce with the existing project credentials

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-media.txt
.venv/bin/python scripts/generate_jury_audio.py
# Optional automated wording check; consumes provider usage:
.venv/bin/python scripts/generate_jury_audio.py --transcribe-final
.venv/bin/python scripts/finish_jury_audio.py
.venv/bin/python scripts/add_jury_voiceover.py \
  --audio assets/elevenlabs/jury_voiceover_aligned.wav --voice-type ai
```

Speech operations consume the account's included quota/credits and need internet access. API entitlement and billing restrictions are returned as errors rather than silently changing plans or using a different provider. Reusing the resulting audio commercially requires an appropriate provider licence; this handoff is for the non-commercial educational demonstration.

Provider references: [official onboarding](https://elevenlabs.io/docs/eleven-api/quickstart), [text-to-speech and accent prompting](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices), [ElevenLabs](https://elevenlabs.io).
