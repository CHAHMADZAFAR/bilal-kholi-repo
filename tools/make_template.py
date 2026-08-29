#!/usr/bin/env python3
"""Generate template.html from index.html.

    python3 tools/make_template.py

template.html is the same page with the person-specific values swapped for
{{PLACEHOLDERS}}, so another card is made by copying it and substituting.
Generating it rather than maintaining it by hand means the two files cannot
drift apart: fix a layout bug in index.html, re-run this, done.

NOT USABLE YET. index.html is still the unfilled scaffold, so there is
nothing to strip out of it. Once index.html carries Bilal's real values,
fill in the SUBS table below with those exact strings and run this.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "index.html")
OUT = os.path.join(ROOT, "template.html")

SHORT_BIO = (
    'Bilal Khouli is Managing Partner of Bell Curve Consultancy, working on leadership intelligence and executive advisory for boards and CEOs across the Gulf. He is also JVs and Corporate Affairs Advisor at Global Suhaimi Group, advising a portfolio of joint ventures on labour regulation, HR enablement and organizational effectiveness. Across more than twenty years in organizational effectiveness he advises boards on leadership compensation and on retention strategies that align executive incentives with long-term stability. Based in Dhahran, Saudi Arabia.'
)
FIRST_SENTENCE = (
    'Bilal Khouli is Managing Partner of Bell Curve Consultancy, working on leadership intelligence and executive advisory for boards and CEOs across the Gulf.'
)
DESCRIPTOR = 'Executive search, leadership assessment and corporate governance. Saudi Arabia, Bahrain and the Gulf.'

# Order matters: the longer strings have to go first, otherwise a shorter
# replacement eats a substring of a longer one (SHORT_BIO opens with
# FIRST_SENTENCE, and the <title> contains both FULL_NAME and TITLE_1).
#
# Titles are split at the comma because the markup splits them: each half is
# an inline-block so the line can only wrap between role and organisation.
SUBS = [
    (SHORT_BIO, "{{SHORT_BIO}}"),
    (FIRST_SENTENCE, "{{META_DESCRIPTION}}"),
    (DESCRIPTOR, "{{DESCRIPTOR}}"),
    ("<span>JVs &amp; Corporate Affairs Advisor,</span> <span>Global Suhaimi Group</span>",
     "<span>{{TITLE_2_ROLE}},</span> <span>{{TITLE_2_ORG}}</span>"),
    ("<span>Managing Partner,</span> <span>Bell Curve Consultancy</span>",
     "<span>{{TITLE_1_ROLE}},</span> <span>{{TITLE_1_ORG}}</span>"),
    ("Bilal Khouli \u2014 Managing Partner, Bell Curve Consultancy",
     "{{FULL_NAME}} \u2014 {{TITLE_1}}"),
    ('<p class="wordmark">Bell Curve Consultancy</p>', '<p class="wordmark">{{ORG}}</p>'),
    ('<meta property="og:site_name" content="Bell Curve Consultancy">',
     '<meta property="og:site_name" content="{{ORG}}">'),
    ("https://bilal-kholi-repo.vercel.app", "{{SITE_URL}}"),
    ("https://wa.me/97336061662", "https://wa.me/{{WHATSAPP_DIGITS}}"),
    ("tel:+97336061662", "tel:{{PHONE}}"),
    ("https://www.linkedin.com/in/bilal-khouli-ab697a63", "{{LINKEDIN}}"),
    ("mailto:bilal@globalsuhaimi.net", "mailto:{{EMAIL}}"),
    ('src="assets/photo.jpg?v=2"', 'src="{{PHOTO}}"'),
    ('href="bilal.vcf"', 'href="{{VCF}}"'),
    ('download="Bilal-Khouli.vcf"', 'download="{{VCF}}"'),
    ("Bilal Khouli", "{{FULL_NAME}}"),
]

HEADER = """<!--
  ===========================================================================
  TEMPLATE. Generated from index.html by tools/make_template.py -- do not
  edit this file by hand, edit index.html and regenerate.

  To make a card for someone else:
    1. cp template.html <person>/index.html
    2. Replace every placeholder below:

       {{FULL_NAME}}         Ada Lovelace
       {{ORG}}               the firm shown in the hero wordmark
       {{TITLE_1}}           full first title, for <title> and og tags
       {{TITLE_1_ROLE}}      the part before the comma ("Head of Engineering")
       {{TITLE_1_ORG}}       the part after it ("ReVora")
       {{TITLE_2_ROLE}}      second role, or delete the whole line
       {{TITLE_2_ORG}}       its organisation
       {{DESCRIPTOR}}        one muted line under the titles
       {{SHORT_BIO}}         one paragraph, plain text
       {{META_DESCRIPTION}}  first sentence of SHORT_BIO
       {{EMAIL}}             address only, no "mailto:"
       {{PHONE}}             E.164, no spaces: +4915112345678 (used by the
                             dialler only, never shown on the page)
       {{WHATSAPP_DIGITS}}   digits only, no "+", no spaces: 4915112345678
       {{LINKEDIN}}          https://www.linkedin.com/in/...
       {{PHOTO}}             assets/photo.jpg
       {{VCF}}               the .vcf filename (href and download filename)
       {{SITE_URL}}          the card's own domain, no trailing slash

    3. Rewrite the three work blocks, the bio and the closing line by hand --
       they are prose, not fields.
    4. An Impressum is required only for a German business page. This card is
       Gulf-based and has none; add one back if that changes.
    5. Generate the .vcf: edit the CONTACT block in tools/make_vcf.py, run it.
    6. This card has one action button because there was no booking link.
       The .actions block carries a commented-out second button and the
       .btn-ghost rule it needs; uncomment both if this person has one.
  ===========================================================================
-->
"""


def main():
    src = open(SRC, encoding="utf-8").read()

    # A "-->" anywhere inside the header comment closes it early and dumps the
    # rest of the comment onto the rendered page as visible text. That shipped
    # once, from a shell snippet whose sed range used "-->" as its delimiter.
    # The invariant: the first comment terminator in the file is the line that
    # closes the header, and it stands alone on that line.
    first = src.find("--" + ">")
    if first == -1:
        sys.exit("error: index.html has no closing header comment.")
    line_start = src.rfind("\n", 0, first) + 1
    line_end = src.find("\n", first)
    line = src[line_start:line_end if line_end != -1 else len(src)]
    if line.strip() != "--" + ">":
        sys.exit("error: the header comment closes early, on this line:\n"
                 f"    {line.strip()[:78]}\n"
                 "  Everything after it renders as visible text on the page. "
                 "Remove the stray comment terminator.")

    # index.html may still carry {{SITE_URL}}, {{CALENDLY}}, {{PHONE}} and
    # {{WHATSAPP_DIGITS}} -- they are unknown for this card and are already in
    # template form, so they pass straight through.

    out = src
    for old, new in SUBS:
        if old not in out:
            sys.exit(f"error: expected string not found in index.html: {old[:60]!r}")
        out = out.replace(old, new)

    # Drop index.html's own header comment; this file has its own above.
    before = out
    out = re.sub(r"<!--\n  =+\n  \{\{FULL_NAME\}\}.*?-->\n", "", out, flags=re.S)
    if out == before:
        sys.exit("error: could not strip the index.html header comment.")
    out = out.replace("<!doctype html>\n", "<!doctype html>\n" + HEADER)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(out)

    found = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", out)))
    print(f"wrote template.html  ({os.path.getsize(OUT)/1024:.1f} KB)")
    print("  placeholders:", ", ".join(found))

    # The work blocks and the closing line stay as prose for the next person to
    # rewrite, so company names legitimately survive here. What must NOT is
    # anything that identifies Bilal himself.
    leftover = [t for t in ("Bilal", "Khouli", "globalsuhaimi", "bilal-khouli",
                            "Managing Partner", "bilal.vcf",
                            "97336061662", "3606", "vercel.app",
                            "bilal-kholi-repo") if t in out]
    if leftover:
        print("  !! person-specific strings still present:", leftover)
        sys.exit(1)


if __name__ == "__main__":
    main()
