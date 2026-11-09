"""Optional standalone media-production integration (requires ElevenLabs network access). No public speech-generation route.
The CLI-managed .env stays ignored; the SDK reads ELEVENLABS_API_KEY from the environment.
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from elevenlabs import ElevenLabs, VoiceSettings

ROOT = Path(__file__).resolve().parents[1]


def get_client():
    load_dotenv(ROOT / '.env', override=False)
    return ElevenLabs(api_key=os.environ['ELEVENLABS_API_KEY'])


def synthesize(text, voice_id, output, model_id='eleven_v4', settings=None, **kwargs):
    """Generate authorized narration into a local media file, never an application warning."""
    client = get_client()
    selected = settings or {'stability': 0.6, 'similarity_boost': 0.75}
    if model_id.startswith('eleven_v4'):
        selected = {k: v for k, v in selected.items() if k in ('stability', 'similarity_boost')}
    chunks = client.text_to_speech.convert(text=text, voice_id=voice_id, model_id=model_id,
        output_format='mp3_44100_128', voice_settings=VoiceSettings(**selected), **kwargs)
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('wb') as handle:
        for chunk in chunks:
            handle.write(chunk)
    return destination
