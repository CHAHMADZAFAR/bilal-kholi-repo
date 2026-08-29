#!/usr/bin/env python3
"""Generate bilal.vcf -- a vCard 3.0 with an embedded portrait.

    python3 tools/make_vcf.py

Edit the CONTACT block below when a number, title or address changes, then
re-run. Never hand-edit bilal.vcf: the PHOTO property is folded base64 and a
stray character silently breaks the import on Android with no error shown.

Why 3.0 and not 4.0: 3.0 has the broadest iOS + Android support. iOS reads
4.0, plenty of Android contact apps still do not.

Why the photo is kept small: over roughly 50 KB some Android contact apps
fail the import silently. The script refuses to write a file that crosses
the budget.

Requires Pillow (pip install Pillow).
"""

import base64
import io
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --------------------------------------------------------------------------
# CONTACT -- the only block you need to touch
# --------------------------------------------------------------------------
# From Bilal's LinkedIn profile export. TEL is the one field still missing:
# the profile does not carry a number, so the script refuses to run until a
# real one is put in.
FAMILY_NAME = "Khouli"
GIVEN_NAME = "Bilal"
FULL_NAME = "Bilal Khouli"
ORG = "Bell Curve Consultancy"
TITLE = "Managing Partner"
TEL_CELL = "TODO"          # display form, e.g. "+966 5X XXX XXXX"
EMAIL = "bilal@globalsuhaimi.net"
URL = "https://bellcurveconsultancy.com"

# ADR;TYPE=WORK -- street, city, region, postal code, country.
# Used only inside the vCard; it is deliberately not shown on the page.
# Only the city and country are known from the profile; the rest stay blank
# rather than guessed, which is valid in a vCard.
ADR_STREET = ""
ADR_CITY = "Dhahran"
ADR_REGION = "Eastern Province"
ADR_POSTAL = ""
ADR_COUNTRY = "Saudi Arabia"

PHOTO_SRC = os.path.join(ROOT, "assets", "photo.jpg")
OUT = os.path.join(ROOT, "bilal.vcf")

PHOTO_PX = 400            # square, plenty for every contact app
PHOTO_MAX_BYTES = 34 * 1024   # binary; base64 inflates this by 4/3
ENCODED_MAX_BYTES = 48 * 1024  # hard ceiling on the base64 payload
# --------------------------------------------------------------------------


def escape(value):
    """RFC 2426 text escaping."""
    return (value.replace("\\", "\\\\")
                 .replace(";", "\\;")
                 .replace(",", "\\,")
                 .replace("\n", "\\n"))


def encode_photo(path):
    """Center-crop to square, downscale, and compress until under budget."""
    if not os.path.exists(path):
        sys.exit(f"error: {path} not found. The portrait is required.")
    img = Image.open(path).convert("RGB")
    w, h = img.size
    side = min(w, h)
    img = img.crop(((w - side) // 2, (h - side) // 2,
                    (w - side) // 2 + side, (h - side) // 2 + side))

    px = PHOTO_PX
    while True:
        resized = img.resize((px, px), Image.LANCZOS)
        for q in range(82, 39, -4):
            buf = io.BytesIO()
            resized.save(buf, "JPEG", quality=q, optimize=True,
                         progressive=False)  # baseline: widest decoder support
            data = buf.getvalue()
            if len(data) <= PHOTO_MAX_BYTES:
                return data, px, q
        px -= 40
        if px < 200:
            sys.exit("error: could not compress the portrait under the budget.")


def fold(line):
    """Fold to 75 octets per line, continuation lines start with one space.

    Splits on codepoint boundaries so a multi-byte character is never cut.
    """
    lines = []
    limit = 75
    current = ""
    for ch in line:
        candidate = current + ch
        if len(candidate.encode("utf-8")) > limit:
            lines.append(current)
            current = " " + ch
            limit = 75  # the leading space counts toward the 75
        else:
            current = candidate
    lines.append(current)
    return lines


def build(photo_b64):
    props = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{escape(FAMILY_NAME)};{escape(GIVEN_NAME)};;;",
        f"FN:{escape(FULL_NAME)}",
        f"ORG:{escape(ORG)}",
        f"TITLE:{escape(TITLE)}",
        f"TEL;TYPE=CELL:{TEL_CELL}",
        f"EMAIL;TYPE=INTERNET:{EMAIL}",
        f"URL:{URL}",
        "ADR;TYPE=WORK:;;{};{};{};{};{}".format(
            escape(ADR_STREET), escape(ADR_CITY), escape(ADR_REGION),
            escape(ADR_POSTAL), escape(ADR_COUNTRY)),
        f"PHOTO;ENCODING=b;TYPE=JPEG:{photo_b64}",
        "END:VCARD",
    ]
    out = []
    for p in props:
        out.extend(fold(p))
    return "\r\n".join(out) + "\r\n"


if __name__ == "__main__":
    todo = [n for n, v in (("FAMILY_NAME", FAMILY_NAME), ("FULL_NAME", FULL_NAME),
                           ("ORG", ORG), ("TITLE", TITLE), ("TEL_CELL", TEL_CELL),
                           ("EMAIL", EMAIL), ("URL", URL))
            if v == "TODO" or not v]
    if todo:
        sys.exit("error: fill in the CONTACT block first; still TODO: "
                 + ", ".join(todo))

    data, px, q = encode_photo(PHOTO_SRC)
    b64 = base64.b64encode(data).decode("ascii")
    if len(b64) > ENCODED_MAX_BYTES:
        sys.exit("error: base64 payload over budget.")

    text = build(b64)
    with open(OUT, "wb") as f:
        f.write(text.encode("utf-8"))

    longest = max(len(l.encode("utf-8")) for l in text.split("\r\n"))
    print(f"wrote {os.path.relpath(OUT, ROOT)}")
    print(f"  portrait   {px}x{px} JPEG quality {q}, "
          f"{len(data)/1024:.1f} KB binary / {len(b64)/1024:.1f} KB base64")
    print(f"  vcard      {os.path.getsize(OUT)/1024:.1f} KB, "
          f"longest line {longest} octets, CRLF")
