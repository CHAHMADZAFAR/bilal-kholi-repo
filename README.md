# Bilal Khouli — digital business card

A single static page. Someone scans the QR code on the printed card, lands
here, and can book a meeting or save the contact in one tap.

Same pattern as the Besan Dahboor Engel card
([CHAHMADZAFAR/Besan-Digital-Signature-](https://github.com/CHAHMADZAFAR/Besan-Digital-Signature-)):
no framework, no build step, no npm install, no CDN, no third-party scripts.
One `index.html` with an inline `<style>` and `<script>`, plus a few assets.
The page makes **zero** requests to any domain other than its own — verified
in a headless browser, not assumed.

What changed from the Besan card is the brand and the person. The layout,
the CSS and the generator scripts came across as-is.

---

## State

The card is served from **https://bilal-kholi-repo.vercel.app/**.

Nothing blocks launch. The portrait, phone number, vCard and social preview
are all in place and committed, and there are no placeholders left in
`index.html`:

```bash
grep -n '{''{' index.html   # only the header comment may match
```

### On the missing booking link

There was no Calendly URL, so the **"Book a meeting" button was removed**
rather than left pointing at a placeholder that would 404 on the live site.
"Save contact" is now the single action and takes the primary (solid)
treatment.

Putting the pair back is a markup change only — the `.btn-ghost` rule and
the narrow-screen stacking behaviour are both still in the stylesheet, and
`template.html` carries them forward for the next partner:

```bash
grep -n -A6 'class="actions"' index.html
```

Uncomment the "Book a meeting" line, drop the real URL in, and change
"Save contact" back to `btn-ghost`.

### On the portrait

`assets/photo.jpg` is the real portrait, 640×640, supplied separately and
committed. It arrived in the repository root as `BILAL KHOULI.jpg` and was
moved to where the page and both generators expect it.

If you ever replace it, **re-run both generators** — the vCard embeds its own
re-encoded copy and the social preview composites it:

```bash
pip install Pillow
python3 tools/make_vcf.py
python3 tools/make_assets.py
```

To work on the layout without a photo, there is a labelled stand-in behind
two explicit flags, so it cannot clobber the real file by accident:

```bash
python3 tools/make_assets.py --placeholder-photo --force
```

### On the logo

`assets/logo.svg` does not exist either. The Besan card carries the ReVora
wordmark, which is the wrong brand here — Bilal's card is Bell Curve
Consultancy. No Bell Curve wordmark asset was found in any of the linked
repositories, and inventing a logo for a real firm is worse than not
shipping one, so the hero currently sets the firm name in the page's own
type instead:

```bash
grep -n 'TODO(LOGO)' index.html
```

When the real wordmark arrives, save it as `assets/logo.svg` and swap the
`<p class="wordmark">` back for the `<img class="logo">` the layout was
originally built around.

`assets/favicon.svg` is likewise a placeholder — a plain normal-distribution
curve, the figure the firm is named after, in Signature Navy. It does not
claim to be the brand mark.

### On the Impressum

Deliberately absent. The Besan card carries a `TODO(IMPRESSUM_URL)` because
German law (DDG, formerly TMG §5) requires an Impressum on a business page.
Bell Curve Consultancy is Bahrain-registered and Bilal is based in Dhahran,
Saudi Arabia, so the requirement does not apply and the block was removed
rather than carried over as dead weight. If this card is ever served from a
German entity's domain, put it back.

---

## Brand

Colour follows the **Bell Curve Consultancy Brand Guidelines (July 2026)**,
the same source the Bell Curve CRM uses.

| Role | Colour |
|---|---|
| Hero ground, headings on white | Signature Navy `#1F2C4C` |
| Star field base, portrait backing | Deep Navy `#061A2F` |
| Titles on navy | Silver Grey `#B8C7D6` |
| Descriptor on navy | `#A6B8CB` |
| The one accent — hairline rule, wordmark | Champagne Silver `#C8B98E` |
| Body on white | `#44506A` |

**Bell Curve Blue `#0077B6` is deliberately unused.** It measures 2.8:1 on
Signature Navy, under the 3:1 bar for non-text UI, and the only non-text
element on this page is a hairline rule — precisely the case the guidelines
warn about. Champagne Silver carries it instead, at 7.1:1.

Every text pair on the page was measured against WCAG 2.1 and clears AA:

```
white on navy 13.8:1   silver on navy 8.0:1   dim silver on navy 6.8:1
champagne on navy 7.1:1
navy on white 13.8:1   slate on white 8.1:1   muted on white 5.0:1
```

---

## Files

```
index.html          the page. Inline CSS and JS, no dependencies.
bilal.vcf           vCard 3.0, generated, 27 KB. Never hand-edit it.
vercel.json         headers only: the vCard content type, caching, CSP.
template.html       the same page with {{PLACEHOLDERS}}, for the next partner.
assets/photo.jpg    portrait, 640x640
assets/bg.jpg       star field behind the hero
assets/og.jpg       1200x630 social preview, generated
assets/favicon.svg  placeholder mark, navy normal-distribution curve
tools/make_vcf.py       regenerates bilal.vcf
tools/make_assets.py    regenerates bg.jpg and og.jpg
tools/make_template.py  regenerates template.html from index.html
```

The tools are development-time only. Nothing in `tools/` is deployed or runs
at request time; the site is plain static files.

### Adding the next partner

`template.html` is generated from `index.html`, so the two cannot drift: fix
a layout bug in `index.html`, run `python3 tools/make_template.py`, done. The
header comment inside `template.html` lists every placeholder and what goes
in it.

One thing the Besan template did not have: titles are split at the comma.

```html
<p class="title"><span>{{TITLE_1_ROLE}},</span> <span>{{TITLE_1_ORG}}</span></p>
```

Each half is an `inline-block`, so when the line wraps it can only break
between the role and the organisation. Without it the browser breaks
mid-role — "JVs & Corporate Affairs / Advisor, Global Suhaimi Group" — which
splits the job title away from the employer it belongs to.

---

## Email signature

`signature.html` is the signature, and nothing else — open it in a browser,
select all, copy, and paste into your mail client's signature box.

```
https://bilal-kholi-repo.vercel.app/signature.html
```

It is 392 x 76 px: portrait, a champagne hairline, name and title, and a QR
code for the card. Gmail → Settings → Signature; Outlook → File → Options →
Mail → Signatures; Apple Mail → Settings → Signatures (untick "Always match
my default message font" first).

**The images are hosted, not embedded, and that is deliberate.** Gmail and
Outlook both refuse `data:` URI images in a mail body, so a signature's
images have to be absolute URLs on a public host. They point at this site,
which means **the signature breaks if this site goes down or moves**. If the
card ever moves to a custom domain, update the three absolute URLs in
`signature.html` and regenerate the QR.

### The QR code

Encodes `https://bilal-kholi-repo.vercel.app/`. Version 3, error correction
M, navy on white.

It renders at **76 px, and that size is not arbitrary**. Decoding was tested
at descending sizes: it reads reliably down to 68 px and fails at 56 px. 76
leaves margin for a phone camera at an angle, which is harder than a clean
software decode. **Do not shrink it below 68 px** — it stops being a QR code
and becomes decoration.

Both images are also wrapped in links, so a recipient who cannot scan can
just click.

### Regenerating

```bash
pip install Pillow segno
python3 tools/make_signature_assets.py
```

Writes `assets/qr.png` and `assets/sig-photo.jpg`. The portrait is a
head-and-shoulders crop of `assets/photo.jpg`, not a centre crop — at 64 px
a centre crop of that photo is mostly suit. The crop window is three
constants at the top of the script; re-check them if the portrait changes.

---

## Local preview

```bash
python3 -m http.server 8000
open http://localhost:8000/
```

`python3 -m http.server` does not send the vCard content type — only Vercel
does, via `vercel.json`. Test the "Save contact" behaviour against a real
deployment, not against this.

---

## Deploy to Vercel

The repository root is the site root. There is no build.

If the project is not linked yet:

1. New Project → import this repository.
2. Framework Preset: **Other**. Build Command: empty. Output Directory: `./`.
3. Set the Production Branch to `claude/build-bilal-partner-page-ubaygm`
   (or merge that branch first and use the default branch).
4. Deploy.

Once linked, every push to the production branch redeploys; pushes to other
branches get preview URLs.

### Verify after every deploy — do not assume

The vCard content type is the single most important header on the site.
Without it iOS opens the file as plain text instead of offering to add the
contact.

```bash
curl -sI https://bilal-kholi-repo.vercel.app/bilal.vcf | grep -i content-type
# expected: content-type: text/vcard; charset=utf-8
```

Then, on real devices:

- **iPhone (Safari)** — tap *Save contact*. The native Add Contact sheet
  should show the photo, "Managing Partner" and "Bell Curve Consultancy". If
  iOS instead saves the file to Files without offering to add the contact,
  remove the `download` attribute from the *Save contact* link in
  `index.html`; some iOS versions prefer the inline path for `text/vcard`.
- **Android (Chrome)** — the file downloads, and tapping the notification
  opens Contacts with the fields populated.
- Open DevTools → Network, reload, and confirm every request is to this
  site's own domain. The `Content-Security-Policy` in `vercel.json` enforces
  this in the browser too.

---

## Regenerating the .vcf when a number changes

Never hand-edit `bilal.vcf`. The `PHOTO` property is folded base64 and a
single stray character makes some Android contact apps fail the import
silently, with no error shown to the person scanning the card.

```bash
pip install Pillow
$EDITOR tools/make_vcf.py     # the CONTACT block at the top
python3 tools/make_vcf.py
```

The script refuses to write a vCard while any required field is still
`TODO`, so it cannot produce a card with a placeholder phone number in it.

---

## Source of the profile data

Name, titles, employers, summary, location, email and LinkedIn URL were taken
from Bilal's LinkedIn profile export (`Profile_50.pdf`). The bio and the three
work blocks are rewritten prose, not copied text. Everything the export did
not contain is listed under **Blocking before launch** above.

**One value worth checking by hand: the LinkedIn URL.** The PDF wraps it
across two lines, and its text layer reads `bilal-khouliab697a63` while the
rendered page shows a hyphen at the line break. LinkedIn vanity URLs are
`firstname-lastname-<id>`, so the page uses:

    https://www.linkedin.com/in/bilal-khouli-ab697a63

That is the convention-correct reading, but it was reconstructed across a
line break rather than read cleanly. Open it once before the card is printed.

Titles use the two current roles from the export — Managing Partner at Bell
Curve Consultancy (Feb 2022–present) and JVs & Corporate Affairs Advisor at
Global Suhaimi Group (May 2022–present). The export's own headline
("Executive Search || Leadership Assessment || Corporate Governance") became
the descriptor line under them, rewritten as a sentence.
