#!/usr/bin/env python3
"""Correct short narration sections and align spoken chapters to the existing video.
All audio is provider-generated; no citizen data, imitation or cloned recording.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.narration import synthesize,get_client
OUT=ROOT/'assets/elevenlabs'
VOICE='JBFqnCBsd6RMkjVDRZzb'


def duration(file):
    return float(json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-of','json',str(file)]))['format']['duration'])


def corrections():
    pieces={
      'indian_accent_preview':'Meet Aqua Sight, built by Team Yorkers for the P. C. C. O. E. International Grand Challenge, twenty twenty-six. Built for मुंबई. Choose पवई, बांद्रा, or ठाणे. Clear flood information. Coordinated response. Built for Mumbai.',
      'technology-short':'Fast A. P. I., JavaScript and SQLite. Separate data. Traceable actions.'}
    for name,text in pieces.items():
        file=OUT/(name+'.mp3')
        if not file.exists() or file.stat().st_size==0:
            synthesize('[Indian English accent] [warm and confident] '+text,VOICE,file,'eleven_v4',
                {'stability':0.6,'similarity_boost':0.7},language_code='en')
        print(name, duration(file),flush=True)


def align():
    source=OUT/'jury_narration_indian.mp3'
    def transcript(file):
        metadata=file.with_suffix('.transcript.json')
        if not metadata.exists():
            with file.open('rb') as handle:
                result=get_client().speech_to_text.convert(file=handle,model_id='scribe_v2',timestamps_granularity='word')
            metadata.write_text(json.dumps(result.model_dump(),indent=2,ensure_ascii=False))
        return json.loads(metadata.read_text())
    record=transcript(source)
    preview=OUT/'indian_accent_preview.mp3'
    preview_words=[w for w in transcript(preview)['words'] if w.get('type')=='word']
    preview_choose=next(w['start'] for w in preview_words if w['text'].strip(',. :').casefold()=='choose')
    preview_close=next(w['start'] for w in preview_words if w['text'].strip(',. :').casefold()=='clear')
    words=[w for w in record['words'] if w.get('type')=='word']
    def find(text,after=0):
        return next(w['start'] for w in words if w['start']>=after and w['text'].strip(',. :').casefold()==text.casefold())
    choose=find('Choose');switch=find('Switch');explore=find('Explore');then=find('Then');tech=find('Built',60);close=find('Aquasight',tech+5)
    pieces=[('intro',preview,0,preview_choose-.06,10),
            ('citizen',source,choose-.06,switch-.06,16),
            ('languages_and_warnings',source,switch-.06,explore-.06,11),
            ('research',source,explore-.06,then-.06,15),
            ('sandbox',source,then-.06,tech-.06,22),
            ('architecture',OUT/'technology-short.mp3',0,None,7),
            ('closing',preview,preview_close-.06,None,5)]
    report=[];files=[]
    for name,file,start,end,target in pieces:
        end=duration(file) if end is None else end
        span=end-start
        compacted=False
        if span > target*1.08:
            # Preserve speech; shorten only detected silent pauses rather than
            # distorting the voice or cutting a spoken ending to meet the scene.
            compact=OUT/(name+'-compact.wav')
            subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(start),'-t',str(span),'-i',str(file),
                '-af','silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03:stop_periods=-1:stop_duration=0.25:stop_threshold=-45dB:stop_silence=0.13',
                '-ar','48000','-ac','1','-c:a','pcm_s16le',str(compact)],check=True)
            file,start,end=compact,0,duration(compact)
            span=end
            compacted=True
        tempo=max(.92,min(1.08,span/target))
        if span/tempo>target+.02:
            raise RuntimeError(f'{name} is too long to fit without exceeding the 8% speed limit')
        output=OUT/(name+'-aligned.wav')
        subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(start),'-t',str(span),'-i',str(file),
            '-af',f'atempo={tempo},apad=whole_dur={target},atrim=duration={target}',
            '-ar','48000','-ac','1','-c:a','pcm_s16le',str(output)],check=True)
        files.append(output)
        report.append({'chapter':name,'source_start':start,'source_end':end,'target_duration':target,'tempo_ratio':tempo,'pause_compaction':compacted})
    listing=OUT/'aligned-concat.txt'
    listing.write_text(''.join("file '"+f.name+"'\n" for f in files))
    final=OUT/'jury_voiceover_aligned.wav'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-c:a','pcm_s16le',str(final)],check=True)
    (OUT/'alignment.json').write_text(json.dumps({'voice':'AI-generated Indian-English delivery','chapters':report,'duration':duration(final)},indent=2))
    print(final, duration(final),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--align-only',action='store_true');a=p.parse_args()
    if not a.align_only:corrections()
    align()
