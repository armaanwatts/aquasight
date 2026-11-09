#!/usr/bin/env python3
"""Mux a supplied, authorized narration into the existing jury video without rerunning the app.
No voice is synthesized by this script. Never label generated speech as human.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / 'docs/evidence/video/AquaSight-jury-presentation.mp4'


def probe(path):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(path)]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audio', required=True, type=Path)
    parser.add_argument('--voice-type', required=True, choices=('human', 'ai'))
    args = parser.parse_args()
    audio = args.audio.resolve()
    if not audio.is_file():
        parser.error('Narration file does not exist')
    picture = probe(VIDEO)
    source = probe(audio)
    if not any(s['codec_type'] == 'audio' for s in source['streams']):
        parser.error('Narration file has no audio stream')
    duration = float(picture['format']['duration'])
    audio_duration = float(source['format']['duration'])
    tempo = audio_duration / duration
    if not 0.92 <= tempo <= 1.08:
        parser.error(f'Narration is {audio_duration:.1f}s; supply approximately {duration:.0f}s to keep speech stretching within ±8%')
    output = VIDEO.with_name('AquaSight-jury-with-voice.mp4')
    cmd = ['ffmpeg', '-y', '-i', str(VIDEO), '-i', str(audio)]
    analysis = subprocess.run(['ffmpeg','-hide_banner','-i',str(audio),'-af',
        'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],
        capture_output=True,text=True,check=True)
    measured,_ = json.JSONDecoder().raw_decode(analysis.stderr[analysis.stderr.rfind('{'):])
    audio_filter = ('loudnorm=I=-16:TP=-1.5:LRA=11:'
        f"measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
        f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
        f"offset={measured['target_offset']}:linear=true,atempo={tempo},apad")
    if args.voice_type == 'ai':
        # Render a text label without requiring ffmpeg's optional drawtext filter.
        from PIL import Image, ImageDraw, ImageFont
        font_path = Path('/System/Library/Fonts/Supplemental/Arial.ttf')
        font = ImageFont.truetype(str(font_path), 20) if font_path.exists() else ImageFont.load_default(size=20)
        label = Image.new('RGBA', (390, 42), (16, 42, 67, 235))
        ImageDraw.Draw(label).text((12, 9), 'AI-generated narration · ElevenLabs', font=font, fill='white')
        label_path = output.with_name('ai-narration-label.png')
        label.save(label_path)
        cmd += ['-loop', '1', '-i', str(label_path)]
        cmd += ['-filter_complex', f"[0:v][2:v]overlay=W-w-24:80:format=auto[v];[1:a]{audio_filter}[a]",
                '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-pix_fmt', 'yuv420p']
    else:
        cmd += ['-map', '0:v:0', '-map', '1:a:0', '-af', audio_filter, '-c:v', 'copy']
    cmd += ['-c:a', 'aac', '-b:a', '192k', '-t', str(duration), '-movflags', '+faststart', str(output)]
    subprocess.run(cmd, check=True)
    final = probe(output)
    if float(final['format']['duration']) > 90:
        raise RuntimeError('Output exceeds 90 seconds')
    output.with_suffix('.json').write_text(json.dumps({'created_at': datetime.now(timezone.utc).isoformat(),
        'voice_type': args.voice_type, 'normalization': 'two-pass loudnorm I=-16, TP=-1.5, LRA=11',
        'tempo_ratio': tempo, 'original_video': VIDEO.name, 'source_audio_duration_seconds': audio_duration,
        'final': final}, indent=2))
    print(output)


if __name__ == '__main__':
    main()
