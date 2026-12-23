# Bernico — website

A rebuild of the Bernico site in the visual language of ferrari.com.

## Where things live

```
bernico-ferrari/
  *.html          ← the 26 built pages. Open index.html directly, or deploy the folder as-is.
  css/ferrari.css ← the whole design system (one file)
  js/ferrari.js   ← the whole engine (one file, no dependencies)
  assets/         ← images, video, fonts
  _originals/     ← full-resolution client photography, not deployed
  _quarantine/    ← images with unresolved rights, referenced nowhere

  src/            ← page bodies only (edit these)
  _partials/      ← shared <head>, header + menu, footer
  build.sh        ← inlines the partials into the built pages
  tools/from-excel.py ← Bernico's spec workbook → models.json
  tools/models.json   ← the model data (GENERATED — do not hand-edit)
  tools/gen.js        ← models.json → the 17 model pages
  tools/gen-lists.js  ← models.json → the hub pages' generated regions
```

The built `*.html` files at the root are plain, standalone HTML — no build step is
required to view or deploy them.

> **Edit `src/`, never the built pages.** `build.sh` overwrites every root `*.html`
> from `src/` + `_partials/`. A hand edit made directly to a root page is destroyed
> the next time anyone builds. (This happened once: the root pages carried corrected
> contact details and a Cloudinary hero video that `src/` did not have. The two are
> back in sync as of 4 November 2026 — keep them that way.)

## The range

From **`Bernico_modellen_en_details_v5.xlsx`**, sent by Bernico on 22 December 2026 and
built by them from Nico's own `Bernico_modellen_website_v8.xlsx`. It supersedes every
earlier list, including the one Nico wrote out in November.

**18 hulls, 18 pages.**

| | Models |
|---|---|
| **Racing (7)** | Leverage 43 · FTX33 *(new)* · VC35 · FTX27 · F1 Xtreme · F2 Xtreme · F3 Xtreme |
| **Leisure — rigid (8)** | Leverage 43 · Leverage 43 Quad · VC35 · FTX27 · F1 Xtreme S · CCX · F2 Xtreme S · F3 Xtreme |
| **Leisure — RIB (9)** | B52 · RXP14 · RXP13 · RXP11 · RX10 · RX9 · RX8 · RX7,6 · RX7 |

The **B52 is not in the workbook**. Bernico left it out of v5, but Nico asked for it on the home page, sent 18 renders of it, and confirmed on 23 December 2026 that it is still a model. It is therefore carried in `OFF_BOOK` in `tools/from-excel.py` rather than read from a sheet, and its page shows **Specifications to follow** (`specsPending`) instead of a table — there are no figures for it that anyone has signed off. When the yard sends them, add a B52 tab to the next workbook and delete the `OFF_BOOK` entry.

Six hulls are sold in **both trims** and have one page with a spec toggle. This is no
longer an inference — the workbook carries a separate racing tab for each:

| Page | Racing trim | Leisure trim |
|---|---|---|
| `leverage-43` | Leverage 43 | Leverage 43 |
| `vc35` | VC35 | VC35 |
| `ftx27` | FTX27 | FTX27 |
| `f1-xtreme` | F1 Xtreme | F1 Xtreme S |
| `f2-xtreme` | F2 Xtreme | F2 Xtreme S |
| `f3-xtreme` | F3 Xtreme | F3 Xtreme |

`trims` in `models.json` carries the two labels; the toggle, the racing listings and the
leisure listings all read from it.

### What changed on 22 December 2026

- **Gone:** GTS, FTX S, FTX B, RX10 X, B52, B60, F1 & F2 Circuit, F1TS. None of them
  appears anywhere in the workbook. Their pages are deleted.
- **Back in the range:** FTX27 and RX7,6, which the November list had implied were
  retired. There is no legacy section any more — nothing in the range is out of
  production.
- **New:** RX9 (missing from every earlier list) and FTX33 (a confirmed new race hull
  with real figures, no longer a blank "coming soon" page).
- **Renamed:** R7 → RX7 (the workbook says they are the same boat), Leverage → Leverage
  43, F1/F2 → F1 Xtreme S / F2 Xtreme S, P1 Racing → Leverage 43 Racing, VC35 R → VC35.
- **Speeds are km/h, not mph.** Every earlier figure on the site was in the wrong unit.
- **The speed record is settled:** 166 km/h, Coniston 2009, **F2 Xtreme**, single
  outboard V-hull class. Nico was right; the earlier F3-at-75.2-mph figure was wrong.

### Open questions for the client

1. **Spelling of `RX7,6`.** Kept verbatim from the workbook. On an English and French
   site `RX7.6` would read better — worth one line of confirmation.
2. **FTX27 options.** The workbook marks its option list "to be confirmed", so the page
   shows no options at all. Every other model has one.
3. **The figures the workbook's own "Open punten" tab flags**, none of which are
   resolved on their side: RX9 top speed missing; racing specs copied from the leisure
   version and not yet re-checked; fuel-tank conflicts on F1 Xtreme Racing (350 vs 250 L),
   F2 Xtreme Racing (160 vs 120 L), VC35 (400 vs 2×250 L) and RX7 (350 vs 250 L);
   F3 Xtreme's 280 L flagged by them as a possible typo since it exceeds the longer F2's
   160 L; VC35 length 11.38 m hull-only vs 10.49 m internally; and the "still holds the
   world title" claim needing a check.
4. **"Five boats racing / five boats elite"** on the home page. Still his wording, still
   unexplained — the racing range is now seven boats.
5. **French.** The workbook carries a full French translation of every field and every
   website paragraph. Nothing on the site uses it yet.

### Renamed and deleted pages

Twenty pages were deleted and eleven created. **There are still no redirects** — the
site is not live, so this is only a problem if any of these URLs has been shared.

## Updating from a new workbook

When Bernico sends the next version of the spreadsheet, the whole range rebuilds in
three commands:

```bash
python tools/from-excel.py "D:/Bernico_modellen_en_details_v6.xlsx"
node tools/gen.js --force && node tools/gen-lists.js && bash build.sh
```

| Script | What it owns |
|---|---|
| `tools/from-excel.py` | reads the workbook → writes `tools/models.json`. Also holds the editorial table: slugs, which photographs each model uses, and the cross-links. |
| `tools/gen.js` | `models.json` → the 17 model pages in `src/` |
| `tools/gen-lists.js` | `models.json` → the generated regions of the hub pages |
| `build.sh` | `src/` + `_partials/` → the built pages at the root |

**`tools/models.json` is generated. Do not hand-edit it** — re-run `from-excel.py`.

### Rules `from-excel.py` enforces

- **Only signed-off fields are published.** A row the workbook marks *Te bevestigen*
  (to be confirmed) or *Ontbreekt* (missing) is dropped rather than printed as fact.
  That currently removes CE category from every model and construction / ballast from
  most of the RIBs. The values are in the workbook and can be switched on the moment
  the yard confirms them.
- **No unit conversion.** Metres, kilograms, litres and km/h exactly as stated.
- **No invented copy.** Each tagline is the first sentence of the client's own website
  text and each intro is the rest of it. One obvious typo (`stabilty`) and one spelling
  inconsistency (`FTX 27` → `FTX27`) are corrected; both are listed explicitly in the
  script.
- **Caveats are carried through.** Where the workbook notes that a racing figure was
  copied from the leisure version, the page prints that under its spec table.

### Generated regions in the hub pages

`gen-lists.js` fills what sits between markers and touches nothing else:

| Marker | Page | Content |
|---|---|---|
| `<!--GEN:idx-racing-->` | `racing.html` | the racing index rows |
| `<!--GEN:idx-rigid-->` | `leisure.html` | the rigid-hull rows |
| `<!--GEN:idx-rib-->` | `leisure.html` | the RIB rows |
| `<!--GEN:idx-all-->` | `models.html` | every boat, with filter attributes |
| `<!--GEN:rail-range-->` | `index.html` | the home-page range rail |
| `<!--GEN:opt-models-->` | `index.html`, `contact.html` | the enquiry form's model list |

Counts, headings and prose around those regions are **not** generated — update them by
hand when the range changes.

## Editing

**Model copy and specs** → the workbook, then the three commands under
"Updating from a new workbook" above. `models.json` is generated output.

Without `--force`, gen.js skips files that already exist, so hand edits are safe.

**Header, menu, footer** → `_partials/`, then `bash build.sh` — all 26 pages update.

**Anything else** → `src/*.html`, then `bash build.sh`. Each src file starts with two
comment lines that become the page title and meta description.

### Model states `gen.js` understands

| Flag | Effect |
|---|---|
| `trims` | the two trim labels; drives the spec toggle and the listings |
| `specNote` | a caveat the yard itself raised, printed under the spec table |
| `options` | the yard's own option list, printed as its own section |
| `isNew` | "New model" badge in the hero |
| `pending` | name known, nothing else — a short page instead of invented copy |
| `comingSoon` | "Coming soon" badge, no spec table, "Register your interest" CTA |
| `render` | the page says the imagery is CGI, not a delivered boat |
| `img.plate` = null | no full-width plate, for a model with a single image |
| `legacy` | "Legacy" badge and a kept-for-owners CTA. Nothing uses it now — no model in the current range is out of production. |
| `gallery` | extra photographs, shown as a drag rail |
| `img.placeholder` | the page says the photography is a stand-in |

## Specifications

Every model now carries real figures from the workbook — length, beam, hull weight,
fuel, engines, seats, top speed and what that speed was achieved with, plus
construction, ballast and all-up weight where the yard has confirmed them. Nothing is
marked provisional any more.

What is **missing** is missing on purpose: see "Rules `from-excel.py` enforces" above.
Six pages print a caveat the workbook itself raised (five race trims carried over from
the leisure version, and RX9's unknown top speed).

## Photography

Client imagery, from the Drive folder "Boat Images" (pulled 23 December 2026):

| Model | Folder | Published frames |
|---|---|---|
| F1 Xtreme | `assets/models/f1-xtreme/` | 16 photographs |
| Leverage 43 | `assets/models/43-leverage/` | 4 photographs |
| RX10 | `assets/models/rx10/` | 18 photographs |
| VC35 | `assets/models/vc35/` | 8 photographs |
| FTX27 | `assets/models/ftx27/` | 9 photographs, details only — no frame shows the whole boat |
| F2 Xtreme | `assets/models/f2-xtreme/` | 6 frames from 4 renders |
| RXP14 | `assets/models/rxp14/` | 1 render |

The two render-only models carry `render: true` and their pages say so. The other ten
models still use a stand-in from the original project, and say that too. Both come from
the *imagery* column of the editorial table in `tools/from-excel.py`.

`tools/prep-photos.py` cuts the newer frames from the originals and is the record of
which original each one came from. The originals sit in `_originals/`, which is
git-ignored and not deployed.

**Not used on purpose:** the RX10 folder also holds a second RIB with orange-striped
engines and no model name on it (`IMG_7001`–`7009`). Ask the yard which model it is.

**Rights:** `assets/models/43-leverage/04.jpg` came from a Facebook export in the
client Drive. A sibling frame from the same shoot carried a visible
**© Raffaello Bastiani** watermark — it is in `_quarantine/` and referenced nowhere.
Clear rights on the racing photography before going live.

## Typography — Söhne Breit (from abyachts.com)

Measured from the live AB Yachts stylesheet, not guessed:

| Role | AB Yachts uses | Here |
|---|---|---|
| `h1–h4` and all display type | `soehneBreit-Dreiviertelfett` — **Söhne Breit**, the *extended* semibold cut | `--font-display`, `font-stretch: 118%`, weight 600 |
| Body copy | `soehne-Buch` — Söhne Buch, normal width | `--font`, `font-stretch: 100%`, weight 400 |

**Söhne is a commercial typeface from Klim Type Foundry and is not bundled here.**
The stacks name it first, so licensing it and adding an `@font-face` for
`Söhne` / `Söhne Breit` is all that is needed — nothing else changes.

Until then the stand-in is **Archivo**, loaded as a variable font with its
`wdth` axis (62–125). `font-stretch: 118%` drives that axis, which is what
reproduces the extended Breit width.

## The rest of the design system

Calibrated against values measured from the live ferrari.com:

| | Value |
|---|---|
| Paper / ink | `#ffffff` / `#181818` |
| Body | 14px, weight 400 |
| Hero `h1` | `clamp(24px, 2.5vw, 34px)`, weight 600, uppercase |
| Nav / buttons | 12px, letter-spacing ~1px |
| Buttons | padding `12px 30px`, border `0.8px`, radius `2px` |
| Red `#ff2800` | Scroll progress bar and the opener rule. Nothing else. |

### Model imagery: black & white, colour on hover

`.card--model` and `.idx--model` render their photo in `grayscale(1)` and transition to
full colour over 0.75s on hover. It is applied **only** to model cards and range rows —
editorial, location and service photography stays in colour. Touch devices
(`@media (hover:none)`) always show colour, since they have no hover state.

### Parallax

`[data-px="0.12"]` on an image inside a `.px-wrap` frame. One rAF loop drives every
element on the page, transform only. The `.px` class oversizes the image to 122% so the
frame never shows an edge.

Speeds in use: cover `0.12` · plates `0.16` · banner media `0.09` · copy `-0.03`
(drifts against its image) · sticky media `0.08` · cards `0.04–0.05`.

## The engine

`js/ferrari.js` is one IIFE. Every module is opt-in — it runs only if its markup is present.

| Module | Hook |
|---|---|
| Opener | `#op` — a ~1.4s logo flash |
| Header hide/reveal | `#hd` |
| Mega menu | `#mnu` + `#brg` |
| Scroll reveals | `[data-r]`, stagger via `--i` |
| Cover carousel | `#cov` |
| Drag rails | `[data-rail]` |
| Parallax | `[data-px]` |
| Spec toggle | `[data-tog]` + `.tog-panel[data-trim]` |
| Filter | `#fbar` + `[data-cat]` |
| Hover-play video | `.vc` |
| Typing placeholder | `[data-typing]` |
| Forms | `form[data-form]` |

Respects `prefers-reduced-motion` throughout — parallax is skipped entirely.

The mega menu's featured image is keyed by `data-f`, an **index into the
`.mnu__f img` list**. There is one image per group (racing, rigid, RIBs, legacy,
pre-owned, services, news, contact) rather than one per model — with 22 models and
19 of them on stand-in photography, per-model images would have been misleading as
well as unmaintainable. If you add an image, every `data-f` after it shifts.

## The record on the home page

The `#record` band is **Nico Bertels' own figures**, as supplied on 3 November 2026:
8× world champion in offshore pleasure navigation (with 8 Belgian and 2 Italian wins),
vice world champion and overall winner at Venice–Rimini in V1 offshore racing, 20+
world titles in waterski racing, 2× British champion in the OCR championship, a speed
record with the F2 Xtreme, and the five-boat racing programme.

This replaced a researched version sourced from powerboating.be, epoxycraft, skirace.net
and itboat.com. Where the two differed, his version was used — he is the source of truth
on his own record. The one unresolved conflict is the speed-record model, noted above.

## Contact details

Per the client, 3 November 2026:

```
BERNICO
BN Constructions
Victordumonlaan 6
2830 Willebroek
BTW BE0425214148
management@bernico.eu
```

**No telephone number appears anywhere on the site**, at his request. There are no
`tel:` links. The email is `.eu`, not `.be`.

> The street spelling is his: "Victordumonlaan". Belgian sources give it as
> *Victor Dumonlaan* or *Victor Dumontlaan*. Worth confirming before launch.

## The loading screen (opener)

A brand flash, not a loader: a fixed ~1.4s that never waits on `window.load`.

It shows **once per visit**, not on every page. An inline script in `<head>`
(see `_partials/head.html`) checks `sessionStorage` and, on later pages, adds
`no-opener` to `<html>`; the stylesheet then hides `.op` before the body paints,
so there is no flash. `js/ferrari.js` also removes the element and never takes
the scroll lock in that case.

- **Once per visit** (default) — returns next time the browser is reopened.
- **Once ever, per browser** — change `sessionStorage` to `localStorage` in that
  one line of `_partials/head.html`, then `bash build.sh`.
- **Preview it any time** — append `?opener=1` or `#opener` to any URL. The hash
  form also works on hosts that strip query strings on clean-URL redirects
  (`npx serve` does this).
- Storage blocked (private mode) falls back to showing it — never breaks.

## Notes

- Forms are front-end only. Wire `form[data-form]` to your endpoint in `forms()`.
- Fonts load from Google Fonts (Archivo); offline it falls back to Helvetica/Arial.
- `assets/preview.mp4` (64 MB) and `assets/usedboats.mp4` (61 MB) should be compressed
  before going live.
- The home page's second slide is meant to be a **B52 start picture**. No B52
  photography exists yet, so it carries a stand-in RIB frame marked with a comment in
  `src/index.html`. Slide 3 is unchanged, as asked.
- The Cloudinary hero video that used to be slide 1 was displaced by the RX10 picture.
  It is still in git history (`cf083e9`) if it should come back somewhere.
- **Retired as Flynt Yachts template contamination:** Centura 32 / 32 S, Speedera 26
  and Revolante 48 were never Bernico boats. They are not in the range and are not
  Legacy candidates.
- The original site is untouched at `D:\final bernico (3)`.
