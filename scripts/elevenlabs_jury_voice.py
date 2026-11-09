#!/usr/bin/env python3
"""Authorized ElevenLabs helper. Key stays in process memory/environment, never on disk.
Interactive mode reads a missing key without echo, lists usable voices, and accepts
JSON commands on stdin. No raw errors, request headers or account details are logged.
"""
import getpass
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv
from backend.narration import synthesize
load_dotenv(ROOT / '.env', override=False)
OUT = ROOT / 'assets/elevenlabs'


def request(path, payload=None, binary=False):
    key = os.environ['ELEVENLABS_API_KEY']
    headers = {'xi-api-key': key, 'Accept': 'audio/mpeg' if binary else 'application/json'}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        headers['Content-Type'] = 'application/json'
    try:
        with urlopen(Request('https://api.elevenlabs.io'+path, data=data, headers=headers), timeout=120) as response:
            body = response.read(25_000_000)
            return body if binary else json.loads(body)
    except HTTPError as exc:
        try:
            detail = json.loads(exc.read(10000)).get('detail', {})
            status = detail.get('status', 'http_error') if isinstance(detail, dict) else 'http_error'
        except Exception:
            status = 'http_error'
        # Only a validated machine error code, never provider free text.
        status = status if re.fullmatch(r'[A-Za-z0-9_\-]{1,80}', str(status)) else 'http_error'
        raise RuntimeError(f'ElevenLabs HTTP {exc.code}: {status}') from None
    except (URLError, TimeoutError, ValueError):
        raise RuntimeError('ElevenLabs connection or response error') from None


def brief(v):
    return {k: v.get(k) for k in ('voice_id','name','category','labels','description','preview_url')}


def inspect():
    try:
        sub = request('/v1/user/subscription')
        print(json.dumps({'quota': {'tier': sub.get('tier'), 'remaining': (sub.get('character_limit',0)-sub.get('character_count',0))}}), flush=True)
    except RuntimeError as exc:
        print(str(exc), flush=True)
    voices = request('/v2/voices?page_size=100')
    catalog = voices.get('voices',[])
    indian = [v for v in catalog if any(t in json.dumps(v.get('labels',{})).lower() for t in ('indian','india','hindi'))]
    print(json.dumps({'indian_voices':[brief(v) for v in indian], 'other_voices':[brief(v) for v in catalog[:3]] if not indian else []}), flush=True)
    models = request('/v1/models')
    print(json.dumps({'models':[{'id':m['model_id'],'name':m.get('name'),'tts':m.get('can_do_text_to_speech')} for m in models]}), flush=True)


def main():
    if not os.environ.get('ELEVENLABS_API_KEY'):
        os.environ['ELEVENLABS_API_KEY'] = getpass.getpass('ElevenLabs API key (hidden): ')
    try:
        inspect()
    except RuntimeError as exc:
        print(str(exc), flush=True)
        return 1
    print('COMMAND> ', end='', flush=True)
    for line in sys.stdin:
        try:
            cmd = json.loads(line)
            action = cmd.get('action')
            if action == 'stop':
                return 0
            if action == 'shared':
                from urllib.parse import urlencode
                p = {'language':'en','accent':'indian','page_size':20,'include_custom_rates':'false'}
                p.update(cmd.get('filters',{}))
                data = request('/v1/shared-voices?'+urlencode(p))
                print(json.dumps({'shared':[{k:v.get(k) for k in ('voice_id','public_owner_id','name','accent','language','locale','free_users_allowed','category','description')} for v in data.get('voices',[])]}),flush=True)
            elif action == 'tts':
                voice = cmd['voice_id']
                if not re.fullmatch(r'[A-Za-z0-9]{10,80}',voice):
                    raise ValueError('Invalid voice ID')
                name = cmd.get('name','jury_voiceover')
                if not re.fullmatch(r'[A-Za-z0-9_\-]+',name):
                    raise ValueError('Invalid output name')
                payload = {'text':cmd['text'],'model_id':cmd.get('model_id','eleven_multilingual_v2'),
                           'voice_settings':cmd.get('voice_settings',{'stability':0.55,'similarity_boost':0.8,'style':0.15,'use_speaker_boost':True})}
                for field in ('language_code','previous_text','next_text','pronunciation_dictionary_locators'):
                    if field in cmd:payload[field]=cmd[field]
                OUT.mkdir(parents=True,exist_ok=True)
                file = OUT/(name+'.mp3')
                kwargs = {k:payload[k] for k in ('language_code','previous_text','next_text','pronunciation_dictionary_locators') if k in payload}
                try:
                    synthesize(payload['text'], voice, file, payload['model_id'], payload['voice_settings'], **kwargs)
                except Exception as exc:
                    code = getattr(exc,'status_code',None)
                    detail = getattr(exc,'body',{})
                    status = detail.get('detail',{}).get('status','speech_error') if isinstance(detail,dict) and isinstance(detail.get('detail',{}),dict) else 'speech_error'
                    status = status if re.fullmatch(r'[A-Za-z0-9_\-]{1,80}',str(status)) else 'speech_error'
                    raise RuntimeError(f'ElevenLabs speech HTTP {code}: {status}') from None
                print(json.dumps({'created':str(file.relative_to(ROOT)),'bytes':file.stat().st_size,'voice_id':voice,'model_id':payload['model_id']}),flush=True)
            else:
                print('Unsupported command',flush=True)
        except RuntimeError as exc:
            print(str(exc),flush=True)
        except Exception:
            print('Invalid command or local file error',flush=True)
        print('COMMAND> ',end='',flush=True)
    return 0


if __name__=='__main__':
    try:
        raise SystemExit(main())
    finally:
        os.environ.pop('ELEVENLABS_API_KEY',None)
