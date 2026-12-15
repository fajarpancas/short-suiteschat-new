#!/usr/bin/env python3
"""Make the intro/outro brand assets from PNG files only (concept of the intro stays the same).

Easiest: put PNGs in a folder and point --brand-dir at it:
  <dir>/logo.png        logo SYMBOL only, transparent PNG (required, ideally >= 600 px high)
  <dir>/wordmark.png    logo TEXT, transparent PNG (optional; without it the intro shows the symbol only)
  <dir>/outro.json      Lottie for the outro (optional; without it the outro is: colour flood + logo lockup)
  <dir>/color.txt       brand colour, hex (optional; without it the colour is detected from logo.png)

  python3 make_brand_assets.py --brand-dir ~/Desktop/brand

Or with explicit flags: --logo X.png [--wordmark Y.png | --name "App"] [--color '#0A84FF'] [--outro-lottie Z.json]
Other flags: --work DIR (default $TUTORIAL_WORK), --no-patch-gen (do not rewrite the colour block of WORK/gen.py).

Writes into WORK/hf/assets (all 287 px high so gen.py layout maths keeps working):
  mark.png      white silhouette of the symbol (shown during the reveal and in the simple outro)
  mark_red.png  symbol in the brand colour (small, top-right for the rest of the video)
  word.png      white wordmark (transparent 2 px image when there is no wordmark)
And: WORK/gen.py colour block patched; WORK/splash.json replaced by --outro-lottie / outro.json, or moved away
(splash.suiteschat.json) so gen.py builds the simple outro.
"""
import argparse, colorsys, os, re, shutil
from PIL import Image, ImageDraw, ImageFont

H = 287


def hex2rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return '#%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in c)


def shade(rgb, dl):
    r, g, b = [v / 255 for v in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, max(0, min(1, l + dl)), s)
    return (r * 255, g * 255, b * 255)


def silhouette(im, rgb):
    im = im.convert('RGBA')
    a = im.getchannel('A')
    out = Image.new('RGBA', im.size, rgb + (0,))
    out.putalpha(a)
    return out


def fit_h(im, h=H):
    bbox = im.getchannel('A').getbbox()
    if bbox:
        im = im.crop(bbox)
    w = max(1, round(im.size[0] * h / im.size[1]))
    return im.resize((w, h), Image.LANCZOS)


def detect_color(im):
    """most prominent saturated colour of the logo; falls back to the mean colour of its opaque pixels"""
    im = im.convert('RGBA')
    im.thumbnail((200, 200))
    buckets, allpx = {}, []
    raw = im.tobytes()
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
        if a < 200:
            continue
        allpx.append((r, g, b))
        h, l, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if sat < 0.35 or l < 0.12 or l > 0.92:
            continue
        key = round(h * 24) % 24
        w, sr, sg, sb = buckets.get(key, (0, 0, 0, 0))
        buckets[key] = (w + 1, sr + r, sg + g, sb + b)
    if buckets:
        w, sr, sg, sb = max(buckets.values())
        return (sr / w, sg / w, sb / w)
    if allpx:
        n = len(allpx)
        m = tuple(sum(p[i] for p in allpx) / n for i in range(3))
        return shade(m, 0.25) if sum(m) / 3 < 90 else m
    return (64, 150, 255)


def text_img(name):
    font = None
    for p in ('/System/Library/Fonts/Helvetica.ttc', '/System/Library/Fonts/SFNS.ttf', '/Library/Fonts/Arial.ttf'):
        if os.path.exists(p):
            font = ImageFont.truetype(p, 220)
            break
    font = font or ImageFont.load_default()
    tmp = Image.new('RGBA', (4000, 400), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((20, 20), name, font=font, fill=(255, 255, 255, 255))
    return tmp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--brand-dir')
    ap.add_argument('--logo')
    ap.add_argument('--color')
    ap.add_argument('--wordmark')
    ap.add_argument('--name')
    ap.add_argument('--outro-lottie')
    ap.add_argument('--work', default=os.environ.get('TUTORIAL_WORK', '/tmp/suiteschat-tutorial'))
    ap.add_argument('--no-patch-gen', action='store_true')
    ap.add_argument('--patch-gen', action='store_true', help='(default, kept for compatibility)')
    a = ap.parse_args()
    if a.brand_dir:
        d = os.path.expanduser(a.brand_dir)
        pick = lambda n: os.path.join(d, n) if os.path.exists(os.path.join(d, n)) else None
        a.logo = a.logo or pick('logo.png')
        a.wordmark = a.wordmark or pick('wordmark.png')
        a.outro_lottie = a.outro_lottie or pick('outro.json')
        if not a.color and pick('color.txt'):
            a.color = open(pick('color.txt')).read().strip()
    if not a.logo:
        raise SystemExit('need logo.png in --brand-dir, or --logo FILE')
    a.logo = os.path.expanduser(a.logo)
    out = f'{a.work}/hf/assets'
    os.makedirs(out, exist_ok=True)
    raw = Image.open(a.logo).convert('RGBA')
    col = hex2rgb(a.color) if a.color else tuple(round(v) for v in detect_color(raw))
    print('brand colour:', rgb2hex(col), '(given)' if a.color else '(detected from logo)')

    sym = fit_h(raw)
    silhouette(sym, (255, 255, 255)).save(f'{out}/mark.png')
    silhouette(sym, col).save(f'{out}/mark_red.png')
    if a.wordmark or a.name:
        wm = Image.open(os.path.expanduser(a.wordmark)).convert('RGBA') if a.wordmark else text_img(a.name)
        silhouette(fit_h(wm), (255, 255, 255)).save(f'{out}/word.png')
    else:  # symbol only: an (almost) empty wordmark keeps the symbol centred
        Image.new('RGBA', (2, H), (255, 255, 255, 0)).save(f'{out}/word.png')
    print(f'symbol {sym.size}, assets written to {out}')

    # outro: custom lottie, or none (gen.py then builds flood + logo lockup)
    sp = f'{a.work}/splash.json'
    if a.outro_lottie:
        shutil.copy(os.path.expanduser(a.outro_lottie), sp)
        print('outro: custom Lottie')
    elif os.path.exists(sp):
        shutil.move(sp, f'{a.work}/splash.suiteschat.json')
        print('outro: simple (colour flood + logo lockup); SuitesChat splash moved to splash.suiteschat.json')

    c_main = col
    vals = dict(
        C_MAIN=rgb2hex(c_main), C_LIGHT=rgb2hex(shade(c_main, +0.07)), C_DARK=rgb2hex(shade(c_main, -0.07)),
        C_SOFT=rgb2hex(shade(c_main, +0.10)), C_KICK=rgb2hex(shade(c_main, +0.22)),
        C_RGB='%d,%d,%d' % col, C_DEEP_RGB='%d,%d,%d' % tuple(round(v) for v in shade(c_main, -0.20)),
    )
    block = (f"C_MAIN, C_LIGHT, C_DARK = '{vals['C_MAIN']}', '{vals['C_LIGHT']}', '{vals['C_DARK']}'"
             f"   # intro stage gradient (light -> main -> dark) and end flood fill\n"
             f"C_SOFT, C_KICK = '{vals['C_SOFT']}', '{vals['C_KICK']}'"
             f"                         # \"/\" tile gradient start, card kicker text\n"
             f"C_RGB, C_DEEP_RGB = '{vals['C_RGB']}', '{vals['C_DEEP_RGB']}'"
             f"                    # glows in the dark video background (main / deep shade)\n")
    print('\nColour block for gen.py:\n' + block)
    if not a.no_patch_gen:
        p = f'{a.work}/gen.py'
        txt = open(p).read()
        new, n = re.subn(r"C_MAIN, C_LIGHT, C_DARK = .*\nC_SOFT, C_KICK = .*\nC_RGB, C_DEEP_RGB = .*\n", lambda m: block, txt)
        if n != 1:
            raise SystemExit('colour block not found in gen.py (edit it by hand)')
        open(p, 'w').write(new)
        print(f'patched {p}')


if __name__ == '__main__':
    main()
