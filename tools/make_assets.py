#!/usr/bin/env python3
"""Generate the raster assets for the digital business card.

Run from the repository root:

    python3 tools/make_assets.py

Produces:
    assets/bg.jpg     space background for the hero  (target < 120 KB)
    assets/og.jpg     1200x630 social preview
The real portrait is already in assets/photo.jpg, and this script leaves it
alone: bg.jpg and og.jpg are regenerated, and og.jpg composites the portrait
into the social preview. The placeholder generator is still here for working
on the layout without a photo, behind --placeholder-photo --force.

Requires Pillow (pip install Pillow). Nothing here runs at request time; the
deployed site is static and makes no external calls.
"""

import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

NAVY = (31, 44, 76)         # #1F2C4C  Signature Navy, the hero field
NAVY_DEEP = (6, 26, 47)      # #061A2F  Deep Navy, the star field base
SKY = (200, 185, 142)       # #C8B98E  Champagne Silver, the accent
SKY_DIM = (166, 184, 203)   # #A6B8CB  muted silver grey
WHITE = (255, 255, 255)     # #FFFFFF  text on navy

# Back-compat aliases for the drawing helpers below.
BG_DARK = NAVY
PANEL = NAVY_DEEP
CREAM = SKY
MUTED = SKY_DIM

# --------------------------------------------------------------------------
# OG CARD TEXT -- the only block you need to touch for a new person.
# These are drawn onto assets/og.jpg (the 1200x630 social preview) in caps.
# make_og() refuses to run while any of them is still "TODO".
# --------------------------------------------------------------------------
OG_NAME = "BILAL KHOULI"
OG_ROLE_1 = "MANAGING PARTNER, BELL CURVE CONSULTANCY"
OG_ROLE_2 = "JVS & CORPORATE AFFAIRS ADVISOR, GLOBAL SUHAIMI GROUP"
OG_DESCRIPTOR = "Executive search, leadership assessment and corporate governance."
# --------------------------------------------------------------------------

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]


def font(name, size):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def tracked(draw, xy, text, fnt, fill, tracking=0, anchor_center=False, width=None):
    """Draw text with manual letter-spacing. Returns the drawn width."""
    total = 0
    for ch in text:
        total += draw.textlength(ch, font=fnt) + tracking
    total -= tracking if text else 0
    x, y = xy
    if anchor_center and width:
        x = (width - total) / 2
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return total


def starfield(w, h, seed=7, density=0.00028):
    """A dark, restrained star field. Deliberately low-luminance so that white
    and cream text keeps its WCAG AA contrast wherever it lands."""
    rnd = random.Random(seed)
    img = Image.new("RGB", (w, h), PANEL)

    # Faint large-scale tonal variation, kept very subtle (max +6 levels).
    haze = Image.new("L", (w // 24 or 1, h // 24 or 1))
    hz = haze.load()
    for y in range(haze.height):
        for x in range(haze.width):
            hz[x, y] = rnd.randint(0, 26)
    haze = haze.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(28))
    img = Image.composite(Image.new("RGB", (w, h), BG_DARK), img, haze.point(lambda v: v * 6))

    glow = Image.new("RGB", (w, h), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    core = Image.new("RGB", (w, h), (0, 0, 0))
    cd = ImageDraw.Draw(core)

    count = int(w * h * density)
    for _ in range(count):
        x = rnd.uniform(0, w)
        y = rnd.uniform(0, h)
        mag = rnd.random()
        if mag > 0.985:                     # a handful of bright stars
            r, lum = rnd.uniform(1.6, 2.3), rnd.uniform(0.80, 1.0)
        elif mag > 0.90:
            r, lum = rnd.uniform(1.0, 1.6), rnd.uniform(0.45, 0.70)
        else:                               # the vast majority: faint dust
            r, lum = rnd.uniform(0.5, 1.0), rnd.uniform(0.12, 0.34)
        tinted = rnd.random() < 0.35
        base = SKY if tinted else WHITE
        col = tuple(int(c * lum) for c in base)
        cd.ellipse([x - r, y - r, x + r, y + r], fill=col)
        if lum > 0.45:
            gr = r * 3.4
            gd.ellipse([x - gr, y - gr, x + gr, y + gr],
                       fill=tuple(int(c * lum * 0.30) for c in base))

    glow = glow.filter(ImageFilter.GaussianBlur(3.2))
    img = Image.blend(img, Image.new("RGB", (w, h), (0, 0, 0)), 0.0)
    img = _screen(img, glow)
    img = _screen(img, core)
    return img


def _screen(a, b):
    """Screen blend, so stars add light without washing the base out."""
    pa, pb = a.load(), b.load()
    out = Image.new("RGB", a.size)
    po = out.load()
    for y in range(a.size[1]):
        for x in range(a.size[0]):
            r1, g1, b1 = pa[x, y]
            r2, g2, b2 = pb[x, y]
            po[x, y] = (255 - (255 - r1) * (255 - r2) // 255,
                        255 - (255 - g1) * (255 - g2) // 255,
                        255 - (255 - b1) * (255 - b2) // 255)
    return out


def save_under(img, path, limit_kb, start_q=76, floor_q=40):
    """Save progressive JPEG, stepping quality down until under the budget."""
    q = start_q
    while True:
        img.save(path, "JPEG", quality=q, optimize=True, progressive=True)
        kb = os.path.getsize(path) / 1024
        if kb <= limit_kb or q <= floor_q:
            print(f"  {os.path.relpath(path, ROOT):<20} {kb:6.1f} KB  (quality {q})")
            if kb > limit_kb:
                print(f"  !! over the {limit_kb} KB budget", file=sys.stderr)
            return
        q -= 4


def make_bg():
    # 2x the 460px card column, tall enough to cover the hero on any phone.
    img = starfield(920, 1240, seed=11)
    save_under(img, os.path.join(ASSETS, "bg.jpg"), 120, start_q=72)


def make_photo():
    """Placeholder portrait, kept only so the layout can be worked on without
    a real photo. The real portrait is in place, so this is opt-in via
    --placeholder-photo and still refuses to clobber an existing file
    without --force."""
    s = 600
    img = Image.new("RGB", (s, s), PANEL)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, s - 1, s - 1], outline=(38, 31, 26), width=2)

    mono = font("DejaVuSans.ttf", 132)
    tracked(d, (0, 214), "BK", mono, (58, 54, 49), tracking=16,
            anchor_center=True, width=s)

    # One cream hairline, matching the page.
    d.line([(s / 2 - 27, 388), (s / 2 + 27, 388)], fill=(74, 70, 64), width=2)

    small = font("DejaVuSans.ttf", 19)
    tracked(d, (0, 416), "PLACEHOLDER", small, MUTED, tracking=5,
            anchor_center=True, width=s)
    tiny = font("DejaVuSans.ttf", 15)
    tracked(d, (0, 448), "replace assets/photo.jpg", tiny, (86, 80, 74),
            tracking=1, anchor_center=True, width=s)

    save_under(img, os.path.join(ASSETS, "photo.jpg"), 60, start_q=82)


def rounded(img, radius):
    """Return img with rounded corners as an alpha mask."""
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1],
                                           radius=radius, fill=255)
    return mask


def make_og():
    """1200x630 social preview. Composition is centred rather than split
    left/right because WhatsApp and some Slack layouts crop the image towards
    a square, and a centred subject survives that crop."""
    w, h = 1200, 630
    img = starfield(w, h, seed=23, density=0.00022)

    # Portrait, if one exists. Downscaled only -- never enlarged past source.
    src = os.path.join(ASSETS, "photo.jpg")
    if os.path.exists(src):
        portrait = Image.open(src).convert("RGB")
        pw, ph = portrait.size
        side = min(pw, ph)
        portrait = portrait.crop(((pw - side) // 2, (ph - side) // 2,
                                  (pw - side) // 2 + side, (ph - side) // 2 + side))
        target = min(190, side)
        portrait = portrait.resize((target, target), Image.LANCZOS)
        img.paste(portrait, ((w - target) // 2, 62), rounded(portrait, 18))

    d = ImageDraw.Draw(img)
    name = font("DejaVuSans-Bold.ttf", 58)
    role = font("DejaVuSans.ttf", 25)
    role_long = font("DejaVuSans.ttf", 22)
    desc = font("DejaVuSans.ttf", 23)

    tracked(d, (0, 296), OG_NAME, name, WHITE, tracking=7,
            anchor_center=True, width=w)
    d.line([(w / 2 - 34, 392), (w / 2 + 34, 392)], fill=SKY, width=2)
    tracked(d, (0, 424), OG_ROLE_1, role, SKY, tracking=6,
            anchor_center=True, width=w)
    if OG_ROLE_2:
        tracked(d, (0, 466), OG_ROLE_2,
                role_long, SKY, tracking=5, anchor_center=True, width=w)
    tracked(d, (0, 520), OG_DESCRIPTOR,
            desc, SKY_DIM, tracking=0, anchor_center=True, width=w)

    save_under(img, os.path.join(ASSETS, "og.jpg"), 160, start_q=80)


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    print("Generating assets:")
    make_bg()
    if "TODO" in (OG_NAME, OG_ROLE_1, OG_ROLE_2, OG_DESCRIPTOR):
        print("  assets/og.jpg        skipped (fill in the OG CARD TEXT block)")
    elif not os.path.exists(os.path.join(ASSETS, "photo.jpg")):
        print("  assets/og.jpg        skipped (needs the real assets/photo.jpg)")
    else:
        make_og()

    # The real portrait is in place. Regenerating the placeholder over it
    # would be destructive and silent, so it takes two explicit flags.
    if "--placeholder-photo" in sys.argv:
        dest = os.path.join(ASSETS, "photo.jpg")
        if os.path.exists(dest) and "--force" not in sys.argv:
            sys.exit(f"refusing to overwrite {os.path.relpath(dest, ROOT)} "
                     f"without --force")
        make_photo()
    elif os.path.exists(os.path.join(ASSETS, "photo.jpg")):
        print("  assets/photo.jpg     left alone (real portrait)")
    else:
        print("  assets/photo.jpg     MISSING -- drop the real portrait in, or")
        print("                       run with --placeholder-photo to lay out")
