#!/usr/bin/env python3
"""YouTube thumbnails in the sybilsolutions.ai style, three variants per video for A/B tests.

Warm near-black paper (#0F0E0C), cream Newsreader headline with ONE red italic word,
tracked JetBrains Mono kicker, red concentric solid/dotted rings, red rule + mono footer.
No faces. Variants pair with the A/B/C titles:
  A  type   headline + rings (the default thumbnail)
  B  strike struck-out old idea (muted) above the new claim
  C  frame  small headline + a real crop from the video (evidence)

  python3 thumbs.py spec.json            # writes <out>/<id>-{A,B,C}.jpg, manifest.json, contact-sheet.jpg

spec.json (see ../examples/thumbs-spec.json):
  {"out": "thumbnails",
   "videos": {"part1": {
     "kick": "Making money with AI agents", "foot": "0xSero · live research",
     "A": {"lines": [[["Find the", false]], [["demand", true], [" first.", false]]]},
     "B": {"struck": "Build an app.", "lines": [[["Find ", false], ["demand.", true]]], "kick": "optional"},
     "C": {"lines": [...], "crop": "frames/c1.png", "kick": "Real research · Poland"}}}}
  A line is a list of [text, red_italic] runs. A may instead be {"stack": [{"lines": [...], "size": 330}, ...]}
  for a huge number over a smaller line. Paths are relative to the spec file.
Requires Pillow. Fonts: ../fonts/Newsreader*.ttf (OFL); mono via fc-match "JetBrains Mono" or MONO_FONT.
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'fonts')
NEWS, NEWS_I = os.path.join(FONTS, 'Newsreader.ttf'), os.path.join(FONTS, 'Newsreader-Italic.ttf')
W, H, SS = 1280, 720, 2
BG = (15, 14, 12); CREAM = (236, 230, 218); MUTED = (138, 130, 117); RED = (226, 66, 52); LINE = (52, 47, 42)


def mono_path():
    if os.environ.get('MONO_FONT'):
        return os.environ['MONO_FONT']
    for fam in ('JetBrains Mono', 'DejaVu Sans Mono', 'monospace'):
        try:
            p = subprocess.check_output(['fc-match', '-f', '%{file}', fam], text=True).strip()
            if p:
                return p
        except Exception:
            pass
    raise SystemExit('no monospace font found; set MONO_FONT')


MONO = mono_path()


def news(px, italic=False, wght=520):
    f = ImageFont.truetype(NEWS_I if italic else NEWS, px * SS)
    try:
        f.set_variation_by_axes([wght, 72])  # axis order is [wght, opsz]; wrong order renders ExtraLight
    except Exception:
        pass
    return f


def mono(px):
    return ImageFont.truetype(MONO, px * SS)


def canvas():
    img = Image.new('RGB', (W * SS, H * SS), BG)
    noise = Image.effect_noise((W * SS, H * SS), 9).convert('L')  # faint paper grain
    return Image.composite(Image.new('RGB', img.size, (22, 20, 17)), img, noise.point(lambda v: 40 if v > 140 else 0))


def rings(img, cx, cy, scale=1.0, alpha=1.0):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    cx, cy = cx * SS, cy * SS
    for r, kind, a in [(62, 'solid', 150), (150, 'dot', 85), (215, 'solid', 70), (300, 'dot', 55), (400, 'solid', 40), (520, 'dot', 30)]:
        r = r * scale * SS; a = int(a * alpha)
        if kind == 'solid':
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED + (a,), width=2 * SS)
        else:
            n = int(2 * math.pi * r / (9 * SS))
            for k in range(n):
                t = 2 * math.pi * k / n; x, y = cx + r * math.cos(t), cy + r * math.sin(t)
                d.ellipse([x - 1.6 * SS, y - 1.6 * SS, x + 1.6 * SS, y + 1.6 * SS], fill=RED + (a,))
    s = 11 * SS * scale
    d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=RED + (int(230 * alpha),))
    img.paste(layer, (0, 0), layer)


def tracked(d, xy, text, f, fill, track):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill); x += f.getlength(ch) + track * SS


def kicker(img, text, x=72, y=64):
    tracked(ImageDraw.Draw(img), (x * SS, y * SS), text.upper(), mono(20), MUTED, 4.2)


def footer(img, text, x=72, y=646):
    d = ImageDraw.Draw(img)
    d.line([(x * SS, (y - 18) * SS), ((x + 60) * SS, (y - 18) * SS)], fill=RED, width=2 * SS)
    tracked(d, (x * SS, y * SS), text.upper(), mono(18), MUTED, 3.6)


def headline(img, lines, x, top, size, max_w):
    """Draw runs with tight tracking; shrink until the widest line fits max_w. Returns (bottom_y, size)."""
    d = ImageDraw.Draw(img)
    lines = [[(t, bool(it)) for t, it in ln] for ln in lines]
    def width(sz):
        return max(sum(news(sz, it).getlength(t) - 0.02 * sz * SS * len(t) for t, it in ln) for ln in lines) / SS
    while width(size) > max_w and size > 40:
        size -= 4
    y = top * SS
    for ln in lines:
        cx = x * SS
        for t, it in ln:
            f = news(size, it, 500 if it else 540)
            for ch in t:
                d.text((cx, y), ch, font=f, fill=RED if it else CREAM)
                cx += f.getlength(ch) - 0.022 * size * SS
        y += size * 1.02 * SS
    return y / SS, size


def strike(img, text, x, y, size):
    d = ImageDraw.Draw(img); f = news(size, False, 460)
    d.text((x * SS, y * SS), text, font=f, fill=MUTED)
    w = f.getlength(text); bb = f.getbbox(text); my = y * SS + (bb[1] + bb[3]) / 2
    d.line([(x * SS - 10 * SS, my + 4 * SS), (x * SS + w + 12 * SS, my - 6 * SS)], fill=RED, width=7 * SS)


def evidence(img, path, x, y, w):
    im = Image.open(path).convert('RGB'); h = int(im.height * w / im.width)
    im = im.resize((w * SS, h * SS), Image.LANCZOS)
    shadow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([(x + 14) * SS, (y + 18) * SS, (x + w + 14) * SS, (y + h + 18) * SS], 16 * SS, fill=(0, 0, 0, 160))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18 * SS)); img.paste(shadow, (0, 0), shadow)
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 12 * SS, fill=255)
    pad = 2 * SS
    ImageDraw.Draw(img).rounded_rectangle([x * SS - pad, y * SS - pad, (x + w) * SS + pad, (y + h) * SS + pad], 13 * SS, outline=LINE, width=pad)
    img.paste(im, (x * SS, y * SS), mask)


def save(img, out, name):
    p = os.path.join(out, name + '.jpg')
    img.resize((W, H), Image.LANCZOS).save(p, quality=93, subsampling=0, optimize=True)
    return p


def build(vid, s, out, base):
    made = []
    # A
    img = canvas(); rings(img, 1060, 360); kicker(img, s['kick'])
    A = s['A']
    if 'stack' in A:
        y = 96
        for i, blk in enumerate(A['stack']):
            y, _ = headline(img, blk['lines'], 66 if i == 0 else 72, y if i == 0 else y - 30, blk.get('size', 150), A.get('max_w', 900))
    else:
        n = len(A['lines']); size = A.get('size', 150)
        headline(img, A['lines'], 72, 360 - n * size * 1.02 / 2, size, A.get('max_w', 860))
    footer(img, s['foot']); made.append(save(img, out, f'{vid}-A'))
    # B
    B = s['B']; img = canvas(); rings(img, 1080, 380, 0.9, 0.85); kicker(img, B.get('kick', s['kick']))
    top = 360 - (100 + len(B['lines']) * 153) / 2
    strike(img, B['struck'], 76, top, 78); headline(img, B['lines'], 72, top + 108, 150, 1040)
    footer(img, s['foot']); made.append(save(img, out, f'{vid}-B'))
    # C
    C = s['C']; img = canvas(); rings(img, 330, 600, 0.75, 0.6); kicker(img, C.get('kick', s['kick']))
    headline(img, C['lines'], 72, 360 - 122, 120, 430)
    evidence(img, os.path.join(base, C['crop']), 540, 120, 690)
    footer(img, s['foot']); made.append(save(img, out, f'{vid}-C'))
    return made


if __name__ == '__main__':
    spec_path = os.path.abspath(sys.argv[1]); base = os.path.dirname(spec_path)
    spec = json.load(open(spec_path))
    out = os.path.join(base, spec.get('out', 'thumbnails')); os.makedirs(out, exist_ok=True)
    made = {vid: build(vid, s, out, base) for vid, s in spec['videos'].items()}
    json.dump(made, open(os.path.join(out, 'manifest.json'), 'w'), indent=1)
    tiles = [Image.open(p).resize((640, 360)) for v in made for p in made[v]]
    rows = (len(tiles) + 2) // 3
    sheet = Image.new('RGB', (3 * 645 + 5, rows * 365 + 5), (60, 60, 60))
    for i, t in enumerate(tiles):
        sheet.paste(t, (5 + (i % 3) * 645, 5 + (i // 3) * 365))
    sheet.save(os.path.join(out, 'contact-sheet.jpg'), quality=88)
    print(json.dumps(made, indent=1))
