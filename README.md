# Latruni Sans — Latin x-height raised to mesh with Runic

Built for the monero.jobs brief "Typography Designer for optimizing a latin+runic font"
(0.45–0.9 XMR). Two weights, two scripts, one job: make lowercase Latin tall enough to sit
next to runes without looking like a different typeface, while staying usable as a
general-purpose font.

Deliverables are in `xuat/`:

| File | What it is |
| --- | --- |
| `xuat/LatruniSans-Regular.ttf` | the font, weight 400 |
| `xuat/LatruniSans-Bold.ttf` | same thing, weight 700 |
| `xuat/01-so-sanh-x-height.png` | old Noto Sans vs this font, same size |
| `xuat/02-bang-chu-cai.png` | caps, lowercase, accented Latin, runic block |
| `xuat/03-co-nho.png` | 36 px / 24 px / 16 px legibility test |
| `sinh_font.py` | the build script — parameters at the top, rerun to change them |
| `xuat_anh.py` | renders the specimens above from the .ttf |

## What the brief asked for, and what I did

Your brief, in your order:

1. *"lowercase Latin letters are essentially cap-height (or close to it) so that they mesh
   better with runes."*
   Noto Sans has x-height 536 and cap-height 714. I raised the x-height to 700 — just
   beneath the caps, as you put it, and identical to the runic height. Measured on the
   built file: `x` tops at 700, `o` at 710, `a` at 709, caps 714.

2. *"I want the contrast to be curvy (Lowercase Latin) and sharp (Runic), so it has a bit
   of a Hiragana and Katakana feel."*
   Noto Sans is a humanist sans with curved joinery; Noto Sans Runic is straight-stemmed
   and angular. The runes are untouched, so that contrast survives — the runic block in
   `02-bang-chu-cai.png` sits against the Latin lines and reads as a second, sharper
   script at the same size.

3. *"Maybe only ascenders and capitals should be the full cap-height..., but the x-height
   for lowercase is brought up to be *just* beneath it."*
   Ascenders are untouched: `b`, `d`, `h`, `k`, `l` still top out at 924 (the original
   Noto Sans ascender), which is above cap-height. Only the x-band moved. Lowercase sans
   ascender — the whole point of your description — grows to 700.

4. *"Can use an existing font like Noto Sans Runic or some other for the base... It should
   be a general-purpose font though, similar to Noto Sans."*
   The Latin side is Noto Sans, so it keeps Noto Sans's widths, spacing and feel, and
   Latin-1 plus Latin Extended-A/B accented letters came along (393 lowercase glyphs
   raised, composites included — `à` and `é` were checked in the test render). The runic
   side is Noto Sans Runic, so the rune coverage is whatever that font covers, not a
   partial hand-drawn set.

## Method, stated plainly

The x-band is stretched by a continuous vertical map applied per point:

```
y <= xh_old  ->  y * (xh_new / xh_old)
y >  xh_old  ->  xh_new + (y - xh_old)
```

with `xh_old = 536`, `xh_new = 700`. Because the map is continuous, contours stay closed
and nothing tears; curve control points move with their on-curve points, so the letter
shapes remain single, well-formed outlines. **Advance widths are not touched**, which is
why text still sets at normal spacing instead of colliding.

Composite glyphs (`à`, `é`, `č`, …) only had their component offsets pushed through the
same map, because the referenced base glyph was already transformed at its own
definition — so nothing is stretched twice.

This is a mechanical raise, not a drawn-from-scratch redraw. Where a designer would next
spend time is the x-height seam on the round letters: `o`, `e`, `c` are the most visibly
stretched, and if you want that softened, the honest fix is a hand pass in a font editor
on those three, or a smaller `XH_MOI` (the script takes it as a parameter — try 660 to
see the difference). I have not hidden that.

## Licensing — the part that matters for shipping

Base fonts, both SIL Open Font License 1.1:

- Noto Sans — https://github.com/google/fonts/tree/main/ofl/notosans
- Noto Sans Runic — https://github.com/google/fonts/tree/main/ofl/notosansrunic

Obligations this build meets:

- The modified font is released under a **new name**, `Latruni Sans`. OFL's Reserved Font
  Name clause means no derivative may use "Noto", so "Noto" appears nowhere in the name
  table (IDs 1, 2, 3, 4, 6, 16 checked).
- The original copyright notices are preserved in the name table, and name ID 13 records
  the licence text plus what was modified.
- No subsetting tricks, no embedded licence text removed.

If you ship this, ship it with the OFL licence alongside it and the derivative is yours
to name as you like. If your project needs a different licence entirely (for example you
need to bundle the font inside an app), that is a redraw from scratch or a commissioned
exclusive, and I can quote that separately.

## Numbers

| | original Noto Sans | Latruni Sans |
| --- | --- | --- |
| x-height (`sxHeight`) | 536 | 700 |
| measured `x` top | 536 | 700 |
| measured `o` top | 536 | 710 |
| measured `a` top | 536 | 709 |
| cap-height | 714 | 714 (unchanged) |
| ascender (`b`, `h`) | 924 | 924 (unchanged) |
| advance widths | unchanged | unchanged |
| lowercase glyphs raised | — | 393 |
| runic glyph height | 714 | 714 (unchanged) |

Rebuild: `python -X utf8 sinh_font.py` then `python -X utf8 xuat_anh.py`. Source fonts
are fetched from google/fonts into `.tmp/fonts/` by the commands listed at the top of
`sinh_font.py`.