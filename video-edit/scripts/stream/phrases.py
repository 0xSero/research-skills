#!/usr/bin/env python3
"""Turn keep ranges written as words into word-accurate source times.

  python3 phrases.py <workdir>/transcripts/transcript.json plan-spec.json edit-plan.json

plan-spec.json: {"parts": [{"part": 1, "title": "...", "slug": "...", "chapters": [[source_time_or_"m:ss", "Name"], ...],
                            "overlays": [{"source_time": 4569.8, "duration": 10, "label": "CORRECTION", "text": "..."}],
                            "mutes": [[2586.24, 2586.66]],
                            "ranges": [["first words of the range", "last words of the range", "near start m:ss", "near end m:ss"], ...]}]}
Each phrase is matched (case/punctuation-insensitive) closest to its "near" time within 2 minutes.
Cuts snap to word edges with 0.10 s lead-in / 0.22 s tail but never swallow the neighbouring word,
so a range can never start or end mid-word. Prints every range's actual text: READ IT.
If a phrase is not found, Whisper heard it differently - shorten the phrase or copy it from transcript.txt.
"""
import json, re, sys
from pathlib import Path

W = [w for s in json.loads(Path(sys.argv[1]).read_text()) for w in s['words']]
norm = lambda t: re.sub(r"[^a-z0-9' ]", '', t.lower()).split()
TOK = [(norm(w['w']) or [''])[0] for w in W]


def sec(x):
    t = 0
    for v in str(x).split(':'):
        t = t * 60 + float(v)
    return t


def find(phrase, near, window=120):
    p = norm(phrase); best = None
    for i in range(len(W) - len(p)):
        if abs(W[i]['s'] - near) > window:
            continue
        if TOK[i:i + len(p)] == p:
            d = abs(W[i]['s'] - near)
            if best is None or d < best[0]:
                best = (d, i)
    if best is None:
        raise SystemExit(f'not found: {phrase!r} near {near:.0f}s')
    return best[1], best[1] + len(p) - 1


def resolve(start_phrase, end_phrase, near_s, near_e, pad_s=0.10, pad_e=0.22):
    i, _ = find(start_phrase, sec(near_s)); _, j = find(end_phrase, sec(near_e))
    a = W[i]['s'] - pad_s; b = W[j]['e'] + pad_e
    if i > 0:
        a = max(a, W[i - 1]['e'] + 0.02)
    if j + 1 < len(W):
        b = min(b, W[j + 1]['s'] - 0.02)
    return [round(a, 3), round(b, 3)], ''.join(w['w'] for w in W[i:j + 1]).strip()


if __name__ == '__main__':
    spec = json.loads(Path(sys.argv[2]).read_text()); out = {'parts': []}
    for p in spec['parts']:
        segs = []; tot = 0
        print('=====', p['part'], p['title'])
        for r in p['ranges']:
            (a, b), text = resolve(*r); segs.append([a, b]); tot += b - a
            print(f'[{a:8.2f}-{b:8.2f}] {text[:90]} … {text[-70:]}')
        print('TOTAL %.2f min%s' % (tot / 60, '' if tot >= 600 else '   <-- under 10 min'))
        q = dict(p); q['segments'] = segs; q['ranges_spec'] = q.pop('ranges'); out['parts'].append(q)
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1, ensure_ascii=False))
