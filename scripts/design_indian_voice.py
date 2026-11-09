#!/usr/bin/env python3
"""Create an original synthetic Indian-English narrator using the authorized project key.
Does not imitate or clone a real person. Only explicitly invoked media production.
"""
import argparse
import base64
import json
from pathlib import Path
from elevenlabs_jury_voice import request, ROOT, OUT

DESCRIPTION = ('A professional Indian English male narrator in his early thirties, with an authentic neutral urban Mumbai Indian English accent. '
 'Warm, confident, clear, natural and approachable, like an experienced Indian technology presenter explaining a student engineering project. '
 'Clean studio sound, moderate pitch, measured conversational pace, natural phrasing and clear consonants. '
 'Indian pronunciation of Mumbai, Marathi and neighborhood names. No theatrical drama, exaggerated accent, music or sound effects. '
 'Create an original synthetic voice; do not imitate any real person.')
TEXT = ('Meet Aqua Sight, built by Team Yorkers for the P. C. C. O. E. International Grand Challenge, twenty twenty-six. '
 'Choose Powai, Bandra or Thane to explore rainfall information. Read it in English, Hindi or Marathi. '
 'Our project brings together clear information, historical research and a coordinated response simulation for Mumbai.')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--save-preview', type=int)
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    manifest=OUT/'voice-design.json'
    if args.save_preview is None:
        data=request('/v1/text-to-voice/design',{'voice_description':DESCRIPTION,'model_id':'eleven_multilingual_ttv_v2','text':TEXT,'auto_generate_text':False})
        entries=[]
        for index,p in enumerate(data.get('previews',[])):
            file=OUT/f'design-preview-{index}.mp3'
            file.write_bytes(base64.b64decode(p['audio_base_64']))
            entries.append({k:p.get(k) for k in ('generated_voice_id','duration_secs','language')})
        manifest.write_text(json.dumps({'description':DESCRIPTION,'text':TEXT,'previews':entries},indent=2))
        print(json.dumps({'previews':entries},indent=2))
    else:
        data=json.loads(manifest.read_text())
        preview=data['previews'][args.save_preview]
        result=request('/v1/text-to-voice',{'voice_name':'AquaSight - Indian English Narrator',
            'voice_description':DESCRIPTION[:500],'generated_voice_id':preview['generated_voice_id'],
            'labels':{'language':'en','accent':'indian','use_case':'narration','gender':'male'}})
        selected={k:result.get(k) for k in ('voice_id','name','category','labels')}
        (OUT/'selected-voice.json').write_text(json.dumps(selected,indent=2))
        print(json.dumps(selected,indent=2))


if __name__=='__main__':
    try:main()
    except RuntimeError as e:print(str(e));raise SystemExit(1)
