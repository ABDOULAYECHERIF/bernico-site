# -*- coding: utf-8 -*-
"""Build tools/models.json from Bernico's own spec workbook.

    python tools/from-excel.py "D:\\Bernico_modellen_en_details_v5.xlsx"
    node tools/gen.js --force && bash build.sh

The workbook is the client's source of truth for specifications, options and
website copy (English and French). This script owns the mapping from their
sheet to our page data; the EDITORIAL table below holds the few things the
sheet cannot give us — slugs, which photographs to use, and which boats to
cross-link.

Rules this enforces:
  * Only fields the yard has signed off are published. A row whose Status is
    "Te bevestigen" (to be confirmed) or "Ontbreekt" (missing) is dropped
    rather than printed as fact.
  * Speeds are km/h, lengths metres, weights kg, fuel litres, exactly as the
    sheet states them. Nothing is converted.
  * Taglines and intros are the client's own website text, split at the first
    sentence. No copy is invented here.
"""
import json, re, sys, io, os

try:
    import openpyxl
except ImportError:
    sys.exit("pip install openpyxl")

BOOK = sys.argv[1] if len(sys.argv) > 1 else r"D:\Bernico_modellen_en_details_v5.xlsx"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models.json")

# ---------------------------------------------------------------- editorial
# slug: (display name, leisure tab, racing tab, families, images, imagery, gallery, related, trims)
#   images   hero, sticky feature, plate. A None plate leaves that section out.
#   imagery  True = stand-in, not this boat; "render" = CGI of this boat; False = real photographs.
#            tools/prep-photos.py records which client original each frame came from.
A = "assets/"
EDITORIAL = [
    ("leverage-43", "Leverage 43", "Leverage 43", "Leverage 43 Racing", ["racing", "rigid"],
     ("models/43-leverage/04.jpg", "models/43-leverage/01.jpg", "models/43-leverage/02.jpg"), False,
     ["models/43-leverage/01.jpg", "models/43-leverage/02.jpg", "models/43-leverage/03.jpg"],
     ["leverage-43-quad", "vc35", "ftx27"], {"racing": "Racing", "leisure": "Leisure"}),

    ("leverage-43-quad", "Leverage 43 Quad", "Leverage 43 Quad", None, ["rigid"],
     ("models/43-leverage/02.jpg", "models/43-leverage/03.jpg", "b4.jpg"), True, [],
     ["leverage-43", "rxp14", "vc35"], None),

    ("rxp14", "RXP14", "RXP14", None, ["rib"],
     ("models/rxp14/01.jpg", "models/rxp14/01.jpg", None), "render", [],
     ["rxp13", "rxp11", "rx10"], None),

    ("rxp13", "RXP13", "RXP13", None, ["rib"],
     ("b1.jpg", "models/rx10/11.jpg", "models/rx10/14.jpg"), True, [],
     ["rxp14", "rxp11", "rx10"], None),

    ("rxp11", "RXP11", "RXP11", None, ["rib"],
     ("models/rx10/15.jpg", "b2.jpg", "preview.jpg"), True, [],
     ["rxp13", "rx10", "rx9"], None),

    ("rx10", "RX10", "RX10", None, ["rib"],
     ("models/rx10/13.jpg", "models/rx10/17.jpg", "models/rx10/14.jpg"), False,
     ["models/rx10/15.jpg", "models/rx10/16.jpg", "models/rx10/17.jpg", "models/rx10/18.jpg",
      "models/rx10/01.jpg", "models/rx10/07.jpg", "models/rx10/10.jpg", "models/rx10/08.jpg",
      "models/rx10/05.jpg", "models/rx10/03.jpg"],
     ["rx9", "rxp11", "rx8"], None),

    ("rx9", "RX9", "RX9", None, ["rib"],
     ("models/rx10/13.jpg", "adv-2.jpg", "b1.jpg"), True, [],
     ["rx10", "rx8", "rxp11"], None),

    ("rx8", "RX8", "RX8", None, ["rib"],
     ("adv-3.jpg", "b2.jpg", "models/rx10/18.jpg"), True, [],
     ["rx9", "rx7", "rx7-6"], None),

    ("rx7-6", "RX7,6", "RX7,6", None, ["rib"],
     ("models/rx10/16.jpg", "models/rx10/03.jpg", "preview.jpg"), True, [],
     ["rx7", "rx8", "rx9"], None),

    ("rx7", "RX7", "RX7", None, ["rib"],
     ("r7-hero.jpg", "r7-topview.png", "models/rx10/14.jpg"), True, [],
     ["rx7-6", "rx8", "rx9"], None),

    ("vc35", "VC35", "VC35", "VC35 Racing", ["racing", "rigid"],
     ("models/vc35/06.jpg", "models/vc35/02.jpg", "models/vc35/03.jpg"), False,
     ["models/vc35/04.jpg", "models/vc35/05.jpg", "models/vc35/01.jpg",
      "models/vc35/07.jpg", "models/vc35/08.jpg"],
     ["leverage-43", "ftx27", "f1-xtreme"], {"racing": "Racing", "leisure": "Leisure"}),

    ("ftx27", "FTX27", "FTX27", "FTX27 Racing", ["racing", "rigid"],
     ("models/ftx27/01.jpg", "models/ftx27/02.jpg", "models/ftx27/03.jpg"), False,
     ["models/ftx27/04.jpg", "models/ftx27/05.jpg", "models/ftx27/06.jpg",
      "models/ftx27/07.jpg", "models/ftx27/08.jpg", "models/ftx27/09.jpg"],
     ["ftx33", "f1-xtreme", "vc35"], {"racing": "Racing", "leisure": "Leisure"}),

    ("ftx33", "FTX33", None, "FTX33 Racing", ["racing"],
     ("b7.png", "models/vc35/06.jpg", "b5.jpg"), True, [],
     ["ftx27", "f1-xtreme", "vc35"], None),

    ("f1-xtreme", "F1 Xtreme", "F1 Xtreme S", "F1 Xtreme Racing", ["racing", "rigid"],
     ("models/f1-xtreme/13.jpg", "models/f1-xtreme/01.jpg", "models/f1-xtreme/06.jpg"), False,
     ["models/f1-xtreme/02.jpg", "models/f1-xtreme/04.jpg", "models/f1-xtreme/07.jpg",
      "models/f1-xtreme/09.jpg", "models/f1-xtreme/11.jpg", "models/f1-xtreme/14.jpg",
      "models/f1-xtreme/16.jpg"],
     ["ccx", "f2-xtreme", "ftx27"], {"racing": "F1 Xtreme", "leisure": "F1 Xtreme S"}),

    ("ccx", "CCX", "CCX", None, ["rigid"],
     ("models/f1-xtreme/14.jpg", "models/f1-xtreme/06.jpg", "models/f1-xtreme/13.jpg"), True, [],
     ["f1-xtreme", "rx8", "f2-xtreme"], None),

    ("f2-xtreme", "F2 Xtreme", "F2 Xtreme S", "F2 Xtreme Racing", ["racing", "rigid"],
     ("models/f2-xtreme/01.jpg", "models/f2-xtreme/02.jpg", "models/f2-xtreme/03.jpg"), "render",
     ["models/f2-xtreme/04.jpg", "models/f2-xtreme/05.jpg", "models/f2-xtreme/06.jpg"],
     ["f3-xtreme", "f1-xtreme", "ftx27"], {"racing": "F2 Xtreme", "leisure": "F2 Xtreme S"}),

    ("f3-xtreme", "F3 Xtreme", "F3 Xtreme", "F3 Xtreme Racing", ["racing", "rigid"],
     ("b3.jpg", "models/f2-xtreme/02.jpg", "b8.jpg"), True, [],
     ["f2-xtreme", "f1-xtreme", "ccx"], {"racing": "Racing", "leisure": "Leisure"}),
]

# Models that are in the range but NOT in the workbook. The B52 is the only
# one: Bernico left it out of v5, yet Nico asked for it on the home page and
# sent 18 renders of it, and confirmed on 23 Dec 2026 that it is still a model.
# Nothing here is a figure — the page says the specification is being
# confirmed, and the B52 joins the spec pipeline as soon as the yard sends it.
OFF_BOOK = [
    {
        # Largest of the RIBs, so it heads that part of every list.
        "_before": "rxp14",
        "slug": "b52",
        "name": "B52",
        "families": ["rib"],
        "kicker": "Leisure \u00b7 RIB",
        "category": "Leisure RIB",
        "tagline": "The largest of the B-series.",
        "intro": [
            "The B52 is built the way every Bernico is built: laid up in composite by "
            "hand at Willebroek, on a running surface drawn from the boats the yard races.",
        ],
        "facts": [],
        "features": [],
        "options": [],
        "specs": {},
        "specsPending": True,
        "provisional": False,
        "render": True,
        "img": {
            "hero": A + "models/b52/02.jpg",
            "stick": A + "models/b52/03.jpg",
            "plate": A + "models/b52/04.jpg",
            "placeholder": False,
        },
        "gallery": [A + "models/b52/" + n for n in
                    ("05.jpg", "06.jpg", "01.jpg", "07.jpg", "09.jpg", "10.jpg")],
        "related": ["rxp14", "rxp13", "rx10"],
    },
]

# Films, cut by tools/prep-video.py. Played muted on hover, so no audio.
VIDEOS = {
    "vc35": {"poster": A + "models/vc35/film.jpg", "src": A + "models/vc35/film.mp4"},
}

# ------------------------------------------------------------------ mapping
UNITS = {"Lengte": " m", "Breedte": " m", "Gewicht romp": " kg",
         "Totaal gewicht": " kg", "Brandstoftank": " L", "Snelheid": " km/h"}

# Spec table, in print order: (sheet field, printed label)
SPEC_ORDER = [
    ("Lengte", "Length"),
    ("Breedte", "Beam"),
    ("Gewicht romp", "Hull weight"),
    ("Totaal gewicht", "All-up weight"),
    ("Brandstoftank", "Fuel"),
    ("Motoren", "Engines"),
    ("Zitplaatsen", "Seats"),
    ("Snelheid", "Top speed"),
    ("Snelheid gemeten met", "Achieved with"),
    ("Bouw", "Construction"),
    ("Ballast / watertank", "Ballast / water"),
    ("Cockpit Style", "Cockpit"),
    ("CE-categorie", "CE category"),
]

# Shown as the sticky scroll — only fields with something distinctive to say.
HIGHLIGHTS = [("Palmares", "Palmares"), ("Versies", "Versions"),
              ("Ontwikkeling", "Developed with"), ("Romp", "Hull")]

UNCONFIRMED = {"te bevestigen", "ontbreekt"}


def read_book(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    tabs = {}
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        # The header row is not always the second one: some tabs carry a blank
        # row under the title. Find it rather than assume a position.
        head = next((i for i, r in enumerate(rows)
                     if r and str(r[0] or "").strip() == "Veld (NL)"), None)
        if head is None:
            continue
        fields = {}
        for r in rows[head + 1:]:
            c = ["" if v is None else str(v).strip() for v in r]
            if not any(c):
                continue
            fields[c[0]] = {
                "en": c[3] if len(c) > 3 else "",
                "fr": c[4] if len(c) > 4 else "",
                "status": (c[5] if len(c) > 5 else "").lower(),
                "note": c[6] if len(c) > 6 else "",
            }
        tabs[ws.title] = fields
    return tabs


def confirmed(f):
    """A field we may print: has a value, and the yard has not flagged it."""
    return bool(f) and bool(f["en"]) and f["status"] not in UNCONFIRMED


def value(key, f, tab, qualify=True):
    """The printed value for one sheet field, with its unit."""
    v = f["en"]
    unit = UNITS.get(key, "")
    if unit and re.fullmatch(r"[\d.,]+", v):
        v = v.rstrip("0").rstrip(".") if "." in v else v
        v += unit
    if key == "Lengte" and qualify:
        m = tab.get("Lengte gemeten als")
        if confirmed(m):
            v += " (" + m["en"][0].lower() + m["en"][1:] + ")"
    v = re.sub(r"(\d)\s*l\b", r"\1 L", v)
    if qualify and key in ("Gewicht romp", "Totaal gewicht", "Brandstoftank") and f["note"]:
        n = f["note"].split("Uit v8")[0].strip()
        n = re.sub(r"^.*raceversie\s*", "", n).strip()
        if n and len(n) < 40:
            v += " (" + n[0].lower() + n[1:] + ")"
    return v


def specs_for(tab):
    rows = []
    for key, label in SPEC_ORDER:
        f = tab.get(key)
        if not confirmed(f):
            continue
        rows.append({"k": label, "v": value(key, f, tab)})
    return rows


# Plain typing errors in the client's own copy, corrected on the way through.
# Keep this list short and obvious — it is not a place to rewrite their voice.
TYPOS = {"stabilty": "stability"}

# The workbook names the boats FTX27 and FTX33 but writes "FTX 27" in the prose
# of one tab. One boat, one spelling.
SPELLING = {r"FTX\s+27": "FTX27", r"FTX\s+33": "FTX33"}


def split_copy(text):
    """First sentence becomes the tagline, the rest the opening paragraph."""
    text = re.sub(r"\s+", " ", text).strip()
    for wrong, right in TYPOS.items():
        text = re.sub(r"\b" + wrong + r"\b", right, text)
    for pat, right in SPELLING.items():
        text = re.sub(pat, right, text)
    parts = re.split(r"(?<=\.)\s+(?=[A-Z])", text, maxsplit=1)
    head = parts[0]
    rest = parts[1].strip() if len(parts) > 1 else ""
    # One long sentence makes a poor headline. Break it at its own comma so the
    # page still gets a short line plus a paragraph, in the client's words.
    if not rest and len(head) > 90:
        m = re.search(r",\s+", head[25:])
        if m:
            cut = 25 + m.start()
            head, rest = head[:cut] + ".", head[cut + m.end() - m.start():].strip()
            rest = rest[0].upper() + rest[1:]
    return head, rest


def kicker(families):
    if "racing" in families and len(families) > 1:
        return "Racing \u00b7 Leisure"
    if families == ["racing"]:
        return "Racing"
    if "rib" in families:
        return "Leisure \u00b7 RIB"
    return "Leisure \u00b7 Rigid hull"


def build():
    tabs = read_book(BOOK)
    models = []
    for (slug, name, lt, rt, families, imgs, imagery, gallery, related, trims) in EDITORIAL:
        leisure = tabs.get(lt) if lt else None
        racing = tabs.get(rt) if rt else None
        if leisure is None and racing is None:
            sys.exit("no sheet for " + slug)
        lead = racing if racing is not None else leisure

        # --- copy: the client's own website text ------------------------
        paras = []
        src_lead = lead.get("Websitetekst", {}).get("en", "")
        tagline, rest = split_copy(src_lead)
        if rest:
            paras.append(rest)
        if racing is not None and leisure is not None:
            other = re.sub(r"\s+", " ", leisure.get("Websitetekst", {}).get("en", "")).strip()
            if other:
                paras.append(other)

        # --- specifications ---------------------------------------------
        if racing is not None and leisure is not None:
            specs = {"racing": specs_for(racing), "leisure": specs_for(leisure)}
        elif racing is not None:
            specs = {"single": specs_for(racing)}
        else:
            specs = {"single": specs_for(leisure)}

        # --- the three figures under the hero ---------------------------
        facts_src = leisure if leisure is not None else racing
        facts = []
        for key, label in (("Lengte", "Length"), ("Snelheid", "Top speed"),
                           ("Gewicht romp", "Hull weight"), ("Zitplaatsen", "Seats")):
            f = facts_src.get(key)
            if not confirmed(f):
                continue
            if key == "Snelheid" and not re.fullmatch(r"[\d.,]+", f["en"]):
                continue
            if key == "Gewicht romp" and any(x["k"] == "Top speed" for x in facts):
                continue
            facts.append({"k": label, "v": value(key, f, facts_src, qualify=False)})
        facts = facts[:3]

        # --- sticky scroll, from sourced fields only ---------------------
        highlights = []
        for src in (racing, leisure):
            if src is None:
                continue
            for key, label in HIGHLIGHTS:
                f = src.get(key)
                if confirmed(f) and not any(h["t"] == label for h in highlights):
                    highlights.append({"t": label, "p": f["en"]})
        bouw = (leisure or racing).get("Bouw")
        if confirmed(bouw) and len(highlights) < 2:
            highlights.append({"t": "Construction", "p": bouw["en"]})

        # --- options ------------------------------------------------------
        options = []
        opt = (leisure or racing).get("Opties")
        if confirmed(opt):
            options = [o.strip()[0].upper() + o.strip()[1:]
                       for o in opt["en"].split(";") if o.strip()]

        # --- caveats the sheet itself raises -------------------------------
        notes = []
        if racing is not None and leisure is not None and any(
                "overgenomen van de leisureversie" in (f["note"] or "") for f in racing.values()):
            notes.append("Race-trim figures are carried over from the leisure version "
                         "and are still being checked by the yard.")
        if not confirmed(facts_src.get("Snelheid")):
            notes.append("Top speed to be confirmed by the yard.")

        cat = (lead.get("Categorie") or {}).get("en", "")
        is_new = "NEW MODEL" in cat.upper()
        cat = re.split(r"\s*[\u2013\u2014-]\s*NEW MODEL", cat, flags=re.I)[0].strip()

        m = {
            "slug": slug,
            "name": name,
            "families": families,
            "kicker": kicker(families),
            "category": cat,
            "tagline": tagline,
            "intro": paras,
            "facts": facts,
            "features": highlights,
            "options": options,
            "specs": specs,
            "provisional": False,
            "img": {
                "hero": A + imgs[0],
                "stick": A + imgs[1],
                "plate": A + imgs[2] if imgs[2] else None,
                "placeholder": imagery is True,
            },
            "related": related,
        }
        if trims:
            m["trims"] = trims
        if notes:
            m["specNote"] = " ".join(notes)
        if is_new:
            m["isNew"] = True
        if imagery == "render":
            m["render"] = True
        if slug in VIDEOS:
            m["video"] = VIDEOS[slug]
        if gallery:
            m["gallery"] = [A + g for g in gallery]
        models.append(m)

    for extra in OFF_BOOK:
        extra = dict(extra)
        before = extra.pop("_before", None)
        at = next((i for i, m in enumerate(models) if m["slug"] == before), len(models))
        models.insert(at, extra)

    doc = {
        "_note": "GENERATED by tools/from-excel.py from Bernico's own workbook. "
                 "Do not hand-edit: re-run the script, then node tools/gen.js --force && bash build.sh",
        "_source": os.path.basename(BOOK) + " (Bernico, 22 Dec 2026), built by them from "
                   "Bernico_modellen_website_v8.xlsx (Nico Bertels).",
        "_range": "18 hulls. Racing: Leverage 43, VC35, FTX27, FTX33, F1 Xtreme, F2 Xtreme, "
                  "F3 Xtreme. Leisure rigid: Leverage 43, Leverage 43 Quad, VC35, FTX27, "
                  "F1 Xtreme S, CCX, F2 Xtreme S, F3 Xtreme. RIB: RXP14, RXP13, RXP11, RX10, "
                  "RX9, RX8, RX7,6, RX7, B52. The B52 is not in the workbook: see OFF_BOOK.",
        "_dual": "Six hulls are sold in both trims and get one page with a spec toggle: "
                 "Leverage 43, VC35, FTX27, F1 Xtreme / F1 Xtreme S, F2 Xtreme / F2 Xtreme S, "
                 "F3 Xtreme. Confirmed by the workbook, which carries a separate racing sheet "
                 "for each.",
        "_omitted": "Fields the workbook marks 'Te bevestigen' or 'Ontbreekt' are left off the "
                    "pages rather than published as fact. That is mainly CE category (all models), "
                    "and construction / ballast on the RIBs. The values exist in the workbook and "
                    "can be switched on once the yard signs them off.",
        "_units": "Metres, kilograms, litres and km/h, exactly as the workbook states them. "
                  "Nothing is converted.",
        "_copy": "Taglines and intros are the client's own website text from the workbook, "
                 "split at the first sentence. A French translation of every field exists in "
                 "the workbook and is not used yet.",
        "_photos": "img.placeholder:true means the photography is a stand-in from the original "
                   "project, not this boat. render:true means CGI of this boat, and the page says so. "
                   "Client photographs exist for F1 Xtreme, Leverage 43, RX10, VC35 and FTX27; "
                   "renders for F2 Xtreme and RXP14. tools/prep-photos.py lists the originals.",
        "_rights": "assets/models/43-leverage/04.jpg came from a Facebook export in the client "
                   "Drive; a sibling frame from the same shoot carried a visible (c) Raffaello "
                   "Bastiani watermark and was quarantined. Clear rights before publishing.",
        "models": models,
    }
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(
        json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    print("wrote tools/models.json \u2014 %d models" % len(models))
    for m in models:
        n = sum(len(v) for v in m["specs"].values())
        print("  %-16s %-18s %2d spec rows, %d facts, %d options, %d highlights%s"
              % (m["slug"], "/".join(m["families"]), n, len(m["facts"]),
                 len(m["options"]), len(m["features"]),
                 "  [" + m["specNote"][:40] + "...]" if m.get("specNote") else ""))


if __name__ == "__main__":
    build()
