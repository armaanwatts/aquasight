#!/usr/bin/env python3
"""Generate or verify the jury narration with the CLI-managed ElevenLabs key.
Writes no secrets. Not imported or called by any public API route.
"""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.narration import get_client,synthesize


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--transcribe-preview',action='store_true')
    parser.add_argument('--transcribe-final',action='store_true')
    parser.add_argument('--transcribe-intro',action='store_true')
    args=parser.parse_args()
    output=ROOT/'assets/elevenlabs/jury_narration_indian.mp3'
    if args.transcribe_preview or args.transcribe_final or args.transcribe_intro:
        file=ROOT/'assets/elevenlabs/intro-corrected.mp3' if args.transcribe_intro else output if args.transcribe_final else ROOT/'assets/elevenlabs/indian_accent_preview.mp3'
        with file.open('rb') as handle:
            result=get_client().speech_to_text.convert(file=handle,model_id='scribe_v2',timestamps_granularity='word')
        data=result.model_dump()
        file.with_suffix('.transcript.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
        print(data.get('text',''))
        return
    text=(ROOT/'assets/jury_narration.txt').read_text().strip()
    spoken=text.replace('Powai','पवई').replace('Bandra','बांद्रा').replace('Thane','ठाणे').replace('Mumbai','मुंबई')
    spoken='\n\n'.join('[Indian English accent] [warm and confident] '+p for p in spoken.split('\n\n'))
    if not output.exists() or output.stat().st_size==0:
        synthesize(spoken,'JBFqnCBsd6RMkjVDRZzb',output,'eleven_v4',
                   {'stability':0.6,'similarity_boost':0.7},language_code='en')
    media=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-of','json',str(output)]))
    metadata={'created_at':datetime.now(timezone.utc).isoformat(),'provider':'ElevenLabs','model':'eleven_v4',
              'voice_id':'JBFqnCBsd6RMkjVDRZzb','voice':'George; Indian-English direction applied',
              'voice_type':'AI-generated','pronunciation_hints':{'AquaSight':'Aqua Sight','Powai':'पवई','Bandra':'बांद्रा','Thane':'ठाणे','Mumbai':'मुंबई'},
              'duration':float(media['format']['duration']),'spoken_text':spoken}
    output.with_suffix('.json').write_text(json.dumps(metadata,indent=2,ensure_ascii=False))
    print(json.dumps({'audio':str(output.relative_to(ROOT)),'duration':metadata['duration'],'voice_type':'AI-generated'}))


if __name__=='__main__':
    try:main()
    except Exception as exc:
        code=getattr(exc,'status_code',None)
        print('Narration operation failed'+(f' (HTTP {code})' if code else '')+'. No credentials were printed.',file=sys.stderr)
        raise SystemExit(1)
