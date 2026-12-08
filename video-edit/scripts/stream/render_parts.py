#!/usr/bin/env python3
"""Render one part of edit-plan.json from a long recording at native resolution (Linux).

  python3 render_parts.py edit-plan.json <source.mp4> <out_dir> <part> [--encoder qsv|x264|nvenc|videotoolbox] [--font F.ttf] [--dry-run]

- Each segment is its own accurately seeked input (-ss/-to before -i), so no keyframe drift.
- Segments are concatenated, with a 30 ms fade in and 40 ms fade out at every cut so cuts never click.
- Overlays (source time) become correction cards in the top-left, sized to the measured text width.
  Use them for factual corrections that say what was misspoken.
- Mutes (source time) silence exact words, e.g. a swear word, so the video stays ad-friendly.
  Caption that word as s***.
- Loudness: highpass 60 Hz, loudnorm I=-14 LUFS TP=-2.2 (TP -1.5 measured -0.7 after AAC).
- QC: <out_dir>/qc/part<N>-{ffprobe.json,loudness.log,render.log,filter.txt}.
ffmpeg 8 removed -filter_complex_script; this uses `-/filter_complex <file>`.
The ffmpeg-8 QSV path is h264_qsv with global_quality 18 and look-ahead; x264 is the portable fallback.
"""
import json, subprocess, sys
from pathlib import Path


def out_time(t, segs):
    o = 0.0
    for s, e in segs:
        if s <= t < e:
            return o + t - s
        o += e - s
    return None


def esc(text):
    return text.replace('\\', '\\\\').replace(':', '\\:').replace("'", '’').replace('%', '\\%').replace(',', '\\,')


ENC = {
    'qsv': (['-init_hw_device', 'qsv=hw', '-filter_hw_device', 'hw'],
            ['-c:v', 'h264_qsv', '-preset', 'veryslow', '-global_quality', '18', '-look_ahead_depth', '40', '-profile:v', 'high']),
    'x264': ([], ['-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high']),
    'nvenc': ([], ['-c:v', 'h264_nvenc', '-preset', 'p6', '-cq', '19', '-profile:v', 'high']),
    'videotoolbox': ([], ['-c:v', 'h264_videotoolbox', '-q:v', '65', '-profile:v', 'high']),
}


def main():
    plan, source, out_dir, part = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), int(sys.argv[4])
    args = sys.argv[5:]
    enc = args[args.index('--encoder') + 1] if '--encoder' in args else 'qsv'
    font = args[args.index('--font') + 1] if '--font' in args else subprocess.check_output(['fc-match', '-f', '%{file}', 'Inter'], text=True).strip()
    qc = out_dir / 'qc'; qc.mkdir(parents=True, exist_ok=True)
    p = next(x for x in json.loads(plan.read_text())['parts'] if x['part'] == part)
    segs = p['segments']; total = sum(e - s for s, e in segs); f = []
    for i, (s, e) in enumerate(segs):
        f.append(f'[{i}:v]setpts=PTS-STARTPTS,fps=30[v{i}]')
        f.append(f'[{i}:a:0]asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={e - s - 0.04:.3f}:d=0.04[a{i}]')
    n = len(segs)
    f.append(''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[vcat]')
    f.append(''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1[acat]')
    v = f'[vcat]fade=t=in:st=0:d=0.3,fade=t=out:st={total - 0.4:.3f}:d=0.4'
    from PIL import ImageFont
    for ov in p.get('overlays', []):
        t0 = out_time(ov['source_time'], segs)
        if t0 is None:
            raise SystemExit(f'overlay outside the edit: {ov}')
        t1 = t0 + ov.get('duration', 9); en = f'between(t\\,{t0:.2f}\\,{t1:.2f})'
        w = int(ImageFont.truetype(font, 42).getlength(ov['text'])) + 100
        v += (f",drawbox=x=72:y=72:w={w}:h=150:color=0xF4F0E7@0.96:t=fill:enable='{en}'"
              f",drawbox=x=72:y=72:w=12:h=150:color=0xC42F2B:t=fill:enable='{en}'"
              f",drawtext=fontfile={font}:text='{esc(ov.get('label', 'CORRECTION'))}':x=112:y=96:fontsize=30:fontcolor=0xC42F2B:enable='{en}'"
              f",drawtext=fontfile={font}:text='{esc(ov['text'])}':x=112:y=142:fontsize=42:fontcolor=0x131312:enable='{en}'")
    f.append(v + ',format=nv12[vout]')
    mute = ''.join(f"volume=0:enable='between(t\\,{out_time(a, segs):.3f}\\,{out_time(b, segs):.3f})'," for a, b in p.get('mutes', []))
    f.append(f'[acat]{mute}highpass=f=60,loudnorm=I=-14:TP=-2.2:LRA=11,aresample=48000,'
             f'afade=t=in:d=0.08,afade=t=out:st={total - 0.4:.3f}:d=0.4[aout]')
    gp = qc / f'part{part}-filter.txt'; gp.write_text(';\n'.join(f))
    output = out_dir / f"part{part}-{p['slug']}.mp4"
    pre, venc = ENC[enc]
    cmd = ['ffmpeg', '-hide_banner', '-nostdin', '-y', *pre]
    for s, e in segs:
        cmd += ['-ss', f'{s:.3f}', '-to', f'{e:.3f}', '-i', source]
    cmd += ['-/filter_complex', str(gp), '-map', '[vout]', '-map', '[aout]', *venc, '-g', '60', '-bf', '2',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
            '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart',
            '-metadata', f"title={p['title']}", '-t', f'{total:.3f}', str(output)]
    if '--dry-run' in args:
        print(' '.join(cmd)); return
    print('Rendering', output, f'{total:.2f}s', flush=True)
    with (qc / f'part{part}-render.log').open('w') as log:
        if subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode:
            raise SystemExit(f'ffmpeg failed, see {qc}/part{part}-render.log')
    (qc / f'part{part}-ffprobe.json').write_text(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate',
         '-of', 'json', str(output)], text=True))
    with (qc / f'part{part}-loudness.log').open('w') as log:
        subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(output), '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    print('Finished', output, flush=True)


if __name__ == '__main__':
    main()
