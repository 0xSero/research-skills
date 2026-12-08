#!/usr/bin/env python3
"""Gate caption tracks before upload: same cue count as the source track, nothing past the video end,
no profanity in ANY language (machine translation can turn a bleeped "s***" into a real swear word),
bleeps kept intact, brand names present, no hallucinated Wikipedia junk.

  python3 caption_qa.py <captions_dir> [--duration SECONDS] [--brands Taalas,JetKVM,n8n] [--source en]

<captions_dir> holds <lang>.srt files (en.srt, es.srt, ...). Exits 1 on any failure.
Fix brand/bleep damage with a regex repair pass (log every change), then re-run this.
"""
import re, sys
from pathlib import Path

PROFANITY = re.compile(
    r"\b(fuck\w*|shit\w*|bitch\w*|cunt\w*|asshole\w*)\b|mierda|joder|gilipollas|merde|putain|"
    r"schei(ß|ss)e|\bfick\w*|porra|caralho|\bmerda\b|kurwa|pierdol\w*|\bchuj\w*|"
    r"\bхер\b|\bбля(ть)?\b|\bсука\b|хуй|пизд|лайно|クソ|くそ|狗屎|他妈|妈的|"
    r"बकवास|कमबख्त|चूतिया", re.I)
JUNK = re.compile(r'原始内容存档于|Archived from the original|\(archived', re.I)
BROKEN_BLEEP = re.compile(r's\s+\*|\*\s+\*')


def cues(text):
    return re.findall(r'(\d+:\d+:\d+[,.]\d+) --> (\d+:\d+:\d+[,.]\d+)\n(.*?)(?:\n\n|\Z)', text, re.S)


def secs(t):
    h, m, s = t.replace(',', '.').split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)


def main():
    d = Path(sys.argv[1]); args = sys.argv[2:]
    get = lambda k, dflt=None: args[args.index(k) + 1] if k in args else dflt
    dur = float(get('--duration', 'inf')); src = get('--source', 'en')
    brands = [b for b in get('--brands', '').split(',') if b]
    tracks = {p.stem: p.read_text(encoding='utf-8') for p in sorted(d.glob('*.srt'))}
    if src not in tracks:
        sys.exit(f'no {src}.srt in {d}')
    base = cues(tracks[src]); fails = []
    for lang, txt in tracks.items():
        c = cues(txt)
        if len(c) != len(base):
            fails.append(f'{lang}: {len(c)} cues vs {len(base)} in {src}')
        if c and secs(c[-1][1]) > dur + 0.5:
            fails.append(f'{lang}: last cue ends {secs(c[-1][1]):.1f}s after the video ({dur:.1f}s)')
        for m in PROFANITY.finditer(txt):
            fails.append(f'{lang}: profanity "{m.group(0)}"')
        if JUNK.search(txt):
            fails.append(f'{lang}: hallucinated archive note')
        if BROKEN_BLEEP.search(txt):
            fails.append(f'{lang}: bleep split apart (s * * *); normalise to s***')
        if lang != src:
            for b in brands:
                if b in tracks[src] and tracks[src].count(b) > txt.count(b):
                    fails.append(f'{lang}: brand "{b}" {txt.count(b)}x vs {tracks[src].count(b)}x in {src} (mangled?)')
    for f in fails:
        print('FAIL', f)
    print(f'{len(tracks)} tracks, {len(base)} cues each: {"OK" if not fails else str(len(fails)) + " problems"}')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
