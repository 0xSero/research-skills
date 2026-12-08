#!/usr/bin/env python3
"""Build YouTube copy for a series of videos cut from one source, with hard limit checks.

  python3 metadata.py meta.json [--ids youtube-ids.json]

meta.json (see ../examples/meta.json):
  {"out": "deliverables", "links": "LINKS\\n...", "foot": "Recorded live on ...",
   "series_heading": "MORE FROM THIS STREAM",
   "videos": {"part1": {"short": "Making money with AI agents",
                        "titles": ["A", "B", "C"],             # A/B/C pairs with thumbnails <id>-A/B/C.jpg
                        "intro": "...", "chapters": ["0:00 ...", ...] | "chapters_file": "part1-chapters.txt",
                        "resources": "MENTIONED\\n...", "tags": [...], "hashtags": "#A #B"}}}
--ids maps video key -> YouTube id. Once ids exist, every description gets a series block linking
the OTHER videos, so re-run after the last upload and paste the new descriptions into Studio.
Writes <out>/<key>-metadata.json and <key>-youtube-copy.txt. Exits 1 on any limit violation.
"""
import json, re, sys
from pathlib import Path


def secs(t):
    s = 0
    for x in t.split(':'):
        s = s * 60 + int(x)
    return s


def tag_chars(tags):
    # YouTube's 500 counts commas and wraps multi-word tags in quotes
    return sum(len(t) + (2 if ' ' in t else 0) for t in tags) + max(0, len(tags) - 1)


def main():
    meta_path = Path(sys.argv[1]).resolve(); base = meta_path.parent
    M = json.loads(meta_path.read_text())
    ids = {}
    if '--ids' in sys.argv:
        p = Path(sys.argv[sys.argv.index('--ids') + 1])
        ids = json.loads(p.read_text()) if p.exists() else {}
    out = base / M.get('out', 'deliverables'); out.mkdir(parents=True, exist_ok=True)
    keys = list(M['videos']); errors = []
    for k in keys:
        v = M['videos'][k]
        ch = v.get('chapters') or (base / v['chapters_file']).read_text().strip().splitlines()
        ts = [secs(c.split(' ')[0]) for c in ch]
        if not (ts and ts[0] == 0 and len(ts) >= 3 and all(b - a >= 10 for a, b in zip(ts, ts[1:]))):
            errors.append(f'{k}: chapters need 0:00 first, >=3 entries, >=10 s apart')
        others = [f"{M['videos'][o]['short']}: https://youtu.be/{ids[o]}" for o in keys if o != k and o in ids]
        series = f"{M.get('series_heading', 'MORE FROM THIS SERIES')}\n" + '\n'.join(others) + '\n\n' if others else ''
        parts = [v['intro'], 'CHAPTERS\n' + '\n'.join(ch), v.get('resources', ''), series.rstrip(), M.get('links', ''), M.get('foot', ''), v.get('hashtags', '')]
        desc = '\n\n'.join(p for p in parts if p)
        titles = v['titles']
        for t in titles:
            if len(t) > 100:
                errors.append(f'{k}: title over 100 chars: {t}')
        if len(desc) > 5000:
            errors.append(f'{k}: description {len(desc)} > 5000')
        if re.search(r'[<>]', desc + ''.join(titles)):
            errors.append(f'{k}: YouTube rejects < or > in titles/descriptions')
        if tag_chars(v['tags']) > 500:
            errors.append(f'{k}: tags {tag_chars(v["tags"])} > 500')
        data = {'key': k, 'title': titles[0], 'ab_titles': titles, 'description': desc, 'chapters': ch, 'tags': v['tags'],
                'youtube_id': ids.get(k), 'series_links': others,
                'ab_pairs': [{'title': t, 'thumbnail': f'{k}-{c}.jpg'} for t, c in zip(titles, 'ABC')]}
        (out / f'{k}-metadata.json').write_text(json.dumps(data, ensure_ascii=False, indent=2))
        (out / f'{k}-youtube-copy.txt').write_text(
            f"TITLE\n{titles[0]}\n\nA/B TITLES\n" + '\n'.join(titles) + f"\n\nDESCRIPTION\n{desc}\n\nTAGS\n{', '.join(v['tags'])}\n")
        print(f'{k}: title {len(titles[0])}  description {len(desc)}  tags {tag_chars(v["tags"])}  series links {len(others)}')
    for e in errors:
        print('ERROR', e)
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
