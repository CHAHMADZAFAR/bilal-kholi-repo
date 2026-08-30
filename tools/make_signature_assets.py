#!/usr/bin/env python3
"""Generate the two hosted images the email signature needs.

    python3 tools/make_signature_assets.py

Produces:
    assets/qr.png         QR code for the card, navy on white
    assets/sig-photo.jpg  small square portrait for the signature

Why these are separate files rather than reusing assets/photo.jpg: an email
signature renders the portrait at ~60 CSS px, and shipping the full 640x640
means every recipient downloads 44 KB to display a thumbnail. These are sized
for the signature and nothing else.

Why they are hosted rather than embedded: Gmail and Outlook both refuse
data: URI images in mail bodies, so a signature's images have to be absolute
URLs on a public host. That host is this site.

Requires Pillow and segno (pip install Pillow segno).
"""

import os
import sys

import segno
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

CARD_URL = "https://bilal-kholi-repo.vercel.app/"

NAVY = (31, 44, 76)          # #1F2C4C Signature Navy
WHITE = (255, 255, 255)

# Rendered at ~68 px in the signature. 4x that so it stays sharp on retina and
# survives a recipient zooming in to scan from screen.
QR_PX = 272
# Rendered at ~64 px. 2x for retina.
PHOTO_PX = 128
# Crop window on assets/photo.jpg, as fractions of the source.
CROP_SIDE = 0.66        # square side, relative to the shorter edge
CROP_CENTRE_X = 0.50    # horizontal centre of the crop
CROP_CENTRE_Y = 0.34    # sits high, so the frame is face and shoulders


def make_qr():
    # Ask for L: higher levels add modules, and more modules at a fixed pixel
    # size means smaller ones, which is what actually breaks a scan at
    # signature size. segno then boosts the level for free wherever that does
    # not push the symbol to a bigger version, so this lands on version 3 at
    # EC M -- the robustness of M at the module size of L.
    qr = segno.make(CARD_URL, error="l")
    scale = max(1, QR_PX // (qr.symbol_size(border=2)[0]))
    out = os.path.join(ASSETS, "qr.png")
    qr.save(out, scale=scale, border=2,
            dark="#%02X%02X%02X" % NAVY, light="#FFFFFF")
    w, _ = Image.open(out).size
    print(f"  assets/qr.png        {w}x{w}px, version {qr.version}, "
          f"EC {qr.error.upper()}, {os.path.getsize(out)/1024:.1f} KB")
    print(f"                       encodes {CARD_URL}")
    return out


def make_photo():
    src = os.path.join(ASSETS, "photo.jpg")
    if not os.path.exists(src):
        sys.exit(f"error: {src} not found. The portrait is required.")
    img = Image.open(src).convert("RGB")
    w, h = img.size

    # Head-and-shoulders, not the plain centre crop. At 64 px a centre crop of
    # this photo spends most of the frame on suit, leaving the face too small
    # to recognise. These fractions are tuned to this particular portrait --
    # re-check them if it is ever replaced.
    side = int(min(w, h) * CROP_SIDE)
    left = int(w * CROP_CENTRE_X) - side // 2
    top = int(h * CROP_CENTRE_Y) - side // 2
    left = max(0, min(left, w - side))
    top = max(0, min(top, h - side))
    img = img.crop((left, top, left + side, top + side))
    img = img.resize((PHOTO_PX, PHOTO_PX), Image.LANCZOS)
    out = os.path.join(ASSETS, "sig-photo.jpg")
    img.save(out, "JPEG", quality=86, optimize=True, progressive=False)
    print(f"  assets/sig-photo.jpg {PHOTO_PX}x{PHOTO_PX}px "
          f"(crop {CROP_SIDE:.0%} @ y={CROP_CENTRE_Y:.0%}), "
          f"{os.path.getsize(out)/1024:.1f} KB")
    return out


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    print("Generating signature assets:")
    make_qr()
    make_photo()
