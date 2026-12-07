# Design rules

The look of the cards is yours to invent for each user: palette, type, shapes, mood, following the taste they described. What follows is the small set of constraints that keeps any design exportable and readable, each with its reason.

## Fixed constraints

**One HTML file, self-contained.** `cards/cards.html`, with CSS inline in a `<style>` tag. No external images, scripts or web fonts: the export runs offline and nothing should be fetched from the network. Use system font stacks (for example `"Avenir Next", "Segoe UI", system-ui, sans-serif` or a serif or mono stack) and draw shapes with CSS or inline SVG.

**One `<section class="card">` per card, exactly 1080x1920 px.** That is the vertical format of stories and of a LinkedIn document carousel. The export script finds cards by this selector and isolates them one at a time.

```html
<section class="card" style="...">
  <div class="blob" data-decor></div>   <!-- decoration -->
  <p class="kicker">ON REPEAT</p>
  <h1>...</h1>
  ...
</section>
```

Give the card `position: relative; overflow: hidden; box-sizing: border-box; flex: none` and a fixed width and height, so it never shrinks when several cards sit side by side in the page.

**Mark decorations with `data-decor`.** Shapes, blobs, background figures and big faded numerals used as texture. The check ignores them as text and warns when real text lands on top of one.

**Safe margin of 48 px, comfortable padding of 80 to 100 px.** Platforms crop and overlay the edges. The check fails text inside the outer 48 px.

**Text sizes.** Nothing under 22 px (unreadable on a phone); footnotes around 24 to 26 px; body 36 px and up; the hero number 200 px and up. One hero element per card.

**Text lengths.** Card title up to about 40 characters; ranking rows up to about 28 characters; footnotes one line. Long project or command names break layouts: shorten or wrap them on purpose instead of letting them overflow.

**Numbers as people read them.** Use the thousands separator of the card language (3.930 in Italian, 3,930 in English), round big totals ("65 thousand", "65mila").

**Footnotes are generic or absent.** A footnote may say what a number counts ("Sessions per theme, from titles. A session can sit in more than one theme"). It never carries dates of data coverage or warnings about partial data: those go to the user in chat. A card should not need an apology.

**Contrast.** Text on its background must be clearly readable; check light text on light shapes and dark on dark in the screenshots, because the automatic check cannot judge colour.

**Fixed labels come from the copy file.** Kickers, units and footnotes are in `copy.<lang>.md`. Titles of theme cards, rankings and the profile are written for this user.

## What makes cards feel like a Wrapped

- A different background colour from card to card, within one small palette (four to six colours).
- Heavy display type for numbers and titles, a quieter face for labels.
- A short uppercase kicker at the top of each card.
- Rankings as numbered rows, with a bar or a number on the right.
- One large simple shape per card, placed so that it does not sit behind small text.
- A signature at the bottom left (for example "Wrapped 2026") and an optional generic footnote at the bottom right.

Vary the layouts: not every card a number with a caption.

Use the whole height. A card with everything in the top half and an empty bottom half looks unfinished: spread the content, enlarge the hero, or anchor a second block low on the card.

Signature and footnote share the bottom line. If the footnote is too long to sit beside the signature, put it on its own line above, or shorten it; do not let the two collide.

## The check loop

```bash
python3 scripts/export_cards.py cards/cards.html --check
```

Reports, per card: wrong card size, text cut by the edge, text inside the safe margin, text under 22 px, two texts overlapping, and warnings for text over a decoration. Fix problems in the HTML and run again until the list is empty. Warnings need your eyes: open the PNG of that card after export.

```bash
python3 scripts/export_cards.py cards/cards.html --out-dir cards --name wrapped-2026
```

Writes `cards/png/card-01.png` and following, `cards/contact-sheet.png` (all cards on one image, for your review) and `cards/wrapped-2026.pdf` (one card per page). Look at the contact sheet yourself before telling the user the cards are ready.

## Without a Chromium browser

If the script reports that no browser was found:

1. Tell the user and offer the choice: install Chrome, Edge, Brave or Chromium and export again, or use the manual route.
2. Manual route: add to the HTML a print rule `@page { size: 1080px 1920px; margin: 0 }` with `section.card { page-break-after: always }`, ask the user to open `cards.html` in their browser and print to PDF. For single images, they can screenshot each card.
3. Say plainly that without the automatic check you could not verify the layout, and ask them to tell you about any card where text is cut or cramped.
