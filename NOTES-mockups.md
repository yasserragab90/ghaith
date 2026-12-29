# Mock-ups: the large mark on the five pieces

Yasser picked the **large** chest mark (thumbs up relayed 12:56 AM). Settings:
`mock.place(..., strength=0.89, thread=0.15)`, ink (52,52,54), `lockup-stacked` (aspect 2.098).

## Done and approved
- `mock3.py` - three sizes on the white/black set. Large picked.
- `mock5.py` - the cream set (`1000222897-...jpg`): remove King chest `(364,391,448,448)`
  and thigh `(939,478,1016,535)` with `polarity='light', seed_tol=9, grow=5`; place chest
  `(398,419,96,skew .7)`, thigh `(972,505,76,skew .6)`. Output `shots/mk5-cream.png`.
  Parent approved it 1:05 AM ("clear of the fold, clear of the leg edge, no ghost").

## Tile-scale check (done, `shots/tile-check.png`)
Real 900x1125 cover tile from the approved photograph: the lockup reads at 900
(~100px wide). On a phone tile (~370 css px) it is ~40px - survives as a mark, letters
at the edge of legibility. Parent's call: keep grid tiles full garment, add a chest
detail as the PDP's second image instead.

## The other four: blocked on the photographs
Grey `...892`, black `...893`, maroon `...894`, rack `...895` are shop-interior shots,
each piece a fifth to a quarter of the frame (white/black set: half the frame).
Measured garment widths: grey hoodie ~215 / joggers ~330; black hoodie ~350 / joggers
~250; maroon jacket 342 / joggers 334; rack ~85 per hoodie. All far under the 700px
bar the parent set for a cropped tile.

The real blocker is not the upscale (maroon 1.2x, black 1.5x - both look fine). It is
that every one of the four has a **white FANASTIC hang tag** in frame, about 170x185px
on the tile, sitting across the joggers' waistband with folds and elastic behind it.
`mock.remove` leaves a grey smeared band with visible blocks. A dark printed crown and
FANASTIC script also sits on the black hoodie and maroon joggers; a light-polarity
removal box missed part of it.

Tile-space coordinates found this run (900x1125): maroon tag `(632,485,802,670)`,
maroon jacket crest `(348,362,384,402)`, maroon jogger print `(742,300,796,336)`,
black crown/script `(608,742,668,786)` - the last one is off, the print extends right
of it. Crops of the originals are in `crop/*-orig.png`.

Reported to the parent 1:09 AM: these four cannot be made to look like the white/black
set without his originals or a reshoot on a plain wall. Grid stays at seven.
