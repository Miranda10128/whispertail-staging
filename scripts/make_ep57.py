#!/usr/bin/env python3
"""WhisperTail ep57 Cicada 3301 render (new-format test batch, final episode).
Fresh script: PIL evidence cards + Pexels verticals, zoompan, ASS subtitles."""
import json, os, shutil, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser('~/workspace/whispertail-replit')
IMG = os.path.join(ROOT, 'ep57-images')
EP = os.path.expanduser('~/workspace/goals/youtube/hidden_files/ep57')
AUDIO = os.path.join(EP, 'Cicada3301_Charon_full_2026-12-29.mp3')
OUT = os.path.join(EP, 'final_video_test.mp4')
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
W, H = 1080, 1920

PEXELS = {  # final name -> (pexels id, candidate file)
    '02-cicada-tree.jpg': '18056647',
    '03-phone-booth-night.jpg': '19747965',
    '05-street-lamps-night.jpg': '14800805',
    '06-old-library.jpg': '33079685',
    '07-candle-old-book.jpg': '19946916',
}
ORDER = ['01-evidence-message.jpg', '02-cicada-tree.jpg', '03-phone-booth-night.jpg',
         '04-evidence-primes-cities.jpg', '05-street-lamps-night.jpg',
         '06-old-library.jpg', '07-candle-old-book.jpg']

CUES = [
    'One black image. Fourteen cities. Posters nobody admitted posting.',
    'On January 4th, 2012, a message appeared on 4chan: We are looking for highly intelligent individuals.',
    'Hidden inside the image was a cipher.',
    'It led to a phone number, three prime numbers, and GPS coordinates.',
    'At those coordinates, in cities from Warsaw to Seoul to Sydney, paper posters waited on poles: a cicada, and a QR code.',
    'The trail ended on Tor, then returned in 2013 and 2014, leaving a 58-page book of runes, most still unread.',
    'Was it a spy agency recruiting, or a private group building something stranger?',
]
TITLE = '14 CITIES. ONE POSTER.'

def font(path, size):
    return ImageFont.truetype(path, size)

def center(d, y, text, f, fill='white'):
    box = d.textbbox((0, 0), text, font=f)
    d.text(((W - (box[2] - box[0])) / 2, y), text, font=f, fill=fill)

def card_message():
    im = Image.new('RGB', (W, H), (5, 5, 8)); d = ImageDraw.Draw(im)
    center(d, 340, 'Hello.', font(BOLD, 92))
    center(d, 510, 'We are looking for', font(REG, 64))
    center(d, 600, 'highly intelligent', font(REG, 64))
    center(d, 690, 'individuals.', font(REG, 64))
    d.line([(340, 845), (740, 845)], fill=(120, 120, 120), width=3)
    center(d, 885, '3301', font(BOLD, 150), fill=(240, 200, 90))
    center(d, 1600, 'JAN 4, 2012', font(BOLD, 44), fill=(170, 170, 170))
    im.save(os.path.join(IMG, '01-evidence-message.jpg'), quality=92)

def card_primes():
    im = Image.new('RGB', (W, H), (8, 10, 18)); d = ImageDraw.Draw(im)
    center(d, 380, 'THREE PRIME NUMBERS', font(BOLD, 52), fill=(170, 180, 200))
    center(d, 500, '3301 · 509 · 503', font(BOLD, 96), fill=(240, 200, 90))
    center(d, 760, 'GPS COORDINATES', font(BOLD, 52), fill=(170, 180, 200))
    center(d, 880, '14 CITIES', font(BOLD, 120))
    center(d, 1080, 'WARSAW — SEOUL — SYDNEY', font(BOLD, 46))
    center(d, 1180, '+ 11 MORE', font(REG, 46), fill=(170, 170, 170))
    center(d, 1520, 'POSTERS ON POLES', font(BOLD, 52), fill=(240, 200, 90))
    im.save(os.path.join(IMG, '04-evidence-primes-cities.jpg'), quality=92)

def prep_images():
    for name, pid in PEXELS.items():
        src = os.path.join(IMG, f'cand-{pid}.jpg')
        dst = os.path.join(IMG, name)
        if os.path.exists(src):
            shutil.copyfile(src, dst)
        im = Image.open(dst)
        assert im.size[1] > im.size[0], f'{name} not vertical {im.size}'
        print(name, pid, im.size)
    card_message(); card_primes()
    for f in os.listdir(IMG):
        if f.startswith('cand-'):
            os.remove(os.path.join(IMG, f))

def ts(sec):
    h = int(sec // 3600); m = int(sec % 3600 // 60); s = sec % 60
    return f'{h}:{m:02d}:{s:05.2f}'

def make_ass(duration):
    weights = [len(c.split()) for c in CUES]
    total = sum(weights); t = 0.0; events = []
    events.append(f'Dialogue: 0,{ts(0)},{ts(2)},Title,,0,0,0,,{{\\pos(540,215)}}{TITLE}')
    for cue, wgt in zip(CUES, weights):
        dur = duration * wgt / total
        wrapped = '\\N'.join(textwrap.wrap(cue, 32))
        events.append(f'Dialogue: 0,{ts(t)},{ts(min(t + dur, duration))},Sub,,0,0,0,,{{\\pos(540,1210)}}{wrapped}')
        t += dur
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,DejaVu Sans,63,&H0000FFFF,&H0000FFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,4,2,5,60,60,0,1
Style: Title,DejaVu Sans,57,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,2,0,1,3,2,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(events) + '\n'
    path = os.path.join(EP, 'ep57.ass')
    open(path, 'w').write(ass)
    return path

def main():
    prep_images()
    probe = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
        'format=duration', '-of', 'json', AUDIO])
    duration = float(json.loads(probe)['format']['duration'])
    print('audio duration', duration)
    ass = make_ass(duration)
    seg = duration / len(ORDER); frames = int(seg * 30)
    inputs, filters = [], []
    for i, name in enumerate(ORDER):
        inputs += ['-i', os.path.join(IMG, name)]
        filters.append(
            f'[{i}:v]scale=1620:2880:force_original_aspect_ratio=increase,'
            f'crop=1620:2880,zoompan=z=\'min(1+0.10*on/{frames},1.10)\':'
            f'x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d={frames}:s={W}x{H}:fps=30,'
            f'setsar=1[v{i}]')
    concat = ''.join(f'[v{i}]' for i in range(len(ORDER))) + \
        f'concat=n={len(ORDER)}:v=1:a=0,ass={ass}[vout]'
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inputs + ['-i', AUDIO,
           '-filter_complex', ';'.join(filters + [concat]),
           '-map', '[vout]', '-map', f'{len(ORDER)}:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '160k', '-t', f'{duration:.3f}', '-movflags', '+faststart', OUT]
    subprocess.run(cmd, check=True)
    print('wrote', OUT, os.path.getsize(OUT))

if __name__ == '__main__':
    main()
