#!/usr/bin/env python3
"""Word-timestamped transcript on Linux/CPU with faster-whisper large-v3-turbo (int8).

  uv run --with faster-whisper --with numpy python3 transcribe.py <source.mp4> <workdir> [--chunks 4] [--threads 3]

Writes <workdir>/transcripts/transcript.json: [{start, end, text, words: [{s, e, w}]}] in SOURCE time.
Audio is extracted to 16 kHz mono WAV and fed as a numpy array: on some PyAV builds faster-whisper's
own decoder dies with "TypeError ... metadata_errors", and reading the WAV with `wave` sidesteps it.
Long streams are split into overlapping chunks run in parallel; words are kept only in their chunk's
core range so the overlaps never duplicate. A 90-minute stream takes ~15-20 min on 12 cores.
"""
import concurrent.futures, json, os, subprocess, sys, wave
from pathlib import Path

OVERLAP = 5.0


def duration(src):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], text=True))


def worker(args):
    idx, src, work, a, b, total, threads = args
    os.environ.update(OMP_NUM_THREADS=str(threads), OPENBLAS_NUM_THREADS=str(threads))
    import numpy as np
    from faster_whisper import WhisperModel
    s0, s1 = max(0.0, a - OVERLAP), min(total, b + OVERLAP)
    wav = work / f'chunk-{idx}.wav'
    if not wav.exists():
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', str(s0), '-to', str(s1), '-i', src,
                        '-vn', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', str(wav)], check=True)
    with wave.open(str(wav)) as w:
        audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
    model = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=threads, num_workers=1)
    it, _ = model.transcribe(audio, language='en', beam_size=1, vad_filter=True, vad_parameters={'min_silence_duration_ms': 500},
                             word_timestamps=True, condition_on_previous_text=False)
    rows = []
    for seg in it:
        words = []
        for x in seg.words or []:
            ws, we = x.start + s0, x.end + s0; mid = (ws + we) / 2
            if a <= mid < b or (b >= total and mid <= b):
                words.append({'s': round(ws, 3), 'e': round(we, 3), 'w': x.word})
        if words:
            rows.append({'start': words[0]['s'], 'end': words[-1]['e'], 'text': ''.join(w['w'] for w in words).strip(), 'words': words})
    print(f'chunk {idx} done: {len(rows)} segments', flush=True)
    return idx, rows


def main():
    src, wd = sys.argv[1], Path(sys.argv[2]); args = sys.argv[3:]
    n = int(args[args.index('--chunks') + 1]) if '--chunks' in args else 4
    threads = int(args[args.index('--threads') + 1]) if '--threads' in args else max(1, (os.cpu_count() or 4) // n)
    work = wd / 'analysis' / 'chunks'; out = wd / 'transcripts'; work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
    total = duration(src); step = total / n
    jobs = [(i, src, work, i * step, total if i == n - 1 else (i + 1) * step, total, threads) for i in range(n)]
    with concurrent.futures.ProcessPoolExecutor(n) as ex:
        res = dict(ex.map(worker, jobs))
    rows = [r for i in sorted(res) for r in res[i]]
    (out / 'transcript.json').write_text(json.dumps(rows, ensure_ascii=False))
    (out / 'transcript.txt').write_text('\n'.join(f"[{int(r['start']//60)}:{int(r['start']%60):02d}] {r['text']}" for r in rows) + '\n')
    print(f'{len(rows)} segments, {sum(len(r["words"]) for r in rows)} words -> {out}/transcript.json')


if __name__ == '__main__':
    main()
