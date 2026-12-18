#!/usr/bin/env python3
"""Stamp answers onto the Italian/Armenian Schengen visa form used by TLScontact Yerevan.

The form ("Modulo_Visto_C_Final.pdf", 4 pages, Italian + Armenian) has no fillable fields,
so this script draws the answers on top of the page in dark-blue ink and ticks boxes with an X.

Usage:
  python fill_italy_form.py --form ../assets/italy-visa-form-it-hy.pdf \
      --answers answers.json --out filled.pdf [--preview previews/]
  python fill_italy_form.py --form some.pdf --calibrate     # print label positions

Before drawing, it checks that known labels sit where expected on each page. If the
layout differs (a new version of the form), it stops instead of writing in the wrong boxes;
use --calibrate to see the new positions and adjust FIELDS / PAGE_ANCHORS.

Any answer left empty or missing is simply not written, so ID numbers can be left for
the applicant to fill in by pen.
"""
import argparse, io, json, os, re, subprocess, sys, textwrap

try:
    import pdfplumber
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas
    from reportlab.lib.colors import HexColor
    from reportlab.pdfbase.pdfmetrics import stringWidth
except ImportError:
    sys.exit("Needs: pip install pypdf pdfplumber reportlab")

H = 841.92          # A4 height in points (form pages are A4)
W = 595.32
INK = HexColor("#0b2a6b")
RIGHT_EDGE = 552   # inner right border of the form's boxes on pages 2-3
FONT = "Helvetica"

# One reference label per page: (regex, expected top). The whole page is shifted by the
# difference, and every other check on that page must agree within TOL points.
PAGE_ANCHORS = {
    0: [(r"1\. Cognome", 232.3), (r"11\. Numero d", 554.6), (r"Passaporto ordinario", 599.3)],
    1: [(r"19\. Indirizzo del domicilio", 259.4), (r"23\. Finalit", 426.9), (r"27\. Numero di ingressi", 677.0)],
    2: [(r"28\. Impronte digitali", 55.6), (r"Le spese di viaggio", 489.0)],
    3: [(r"Applicabile in caso di domanda", 55.6), (r"Luogo e data", 728.3)],
}
TOL = 3.0

# Text fields: key -> (page, x, top, font size, max width, max lines, uppercase)
FIELDS = {
    "surname":               (0, 60, 246.5, 11, 390, 1, True),
    "surname_at_birth":      (0, 60, 277.0, 10, 390, 1, True),
    "first_names":           (0, 60, 305.5, 11, 390, 1, True),
    "date_of_birth":         (0, 52, 393.0, 10, 115, 1, False),
    "place_of_birth":        (0, 180, 341.0, 10, 140, 1, False),
    "country_of_birth":      (0, 180, 394.0, 10, 140, 1, False),
    "current_nationality":   (0, 341, 341.5, 10, 120, 1, False),
    "nationality_at_birth":  (0, 341, 396.5, 9, 120, 1, False),
    "other_nationalities":   (0, 341, 426.0, 9, 120, 1, False),
    "national_id_number":    (0, 52, 566.0, 9.5, 400, 1, False),
    "passport_number":       (0, 52, 700.0, 9.5, 125, 1, False),
    "passport_issue_date":   (0, 184, 700.0, 9.5, 68, 1, False),
    "passport_valid_until":  (0, 256, 700.0, 9.5, 68, 1, False),
    "passport_issued_by":    (0, 333, 700.0, 10, 125, 1, False),
    "home_address":          (1, 46, 279.5, 9, 235, 1, False),
    "email":                 (1, 46, 290.5, 9, 235, 1, False),
    "phone":                 (1, 292, 279.5, 9, 250, 1, False),
    "occupation":            (1, 46, 374.0, 9, 500, 1, False),
    "employer":              (1, 46, 411.0, 8.5, 505, 1, False),
    "purpose_details":       (1, 46, 570.0, 9, 505, 2, False),
    "main_destination":      (1, 46, 652.0, 9.5, 235, 1, False),
    "first_entry":           (1, 292, 625.0, 9.5, 250, 1, False),
    "duration_days":         (1, 352, 759.8, 9.5, 60, 1, False),
    "accommodation":         (2, 46, 276.0, 9, 505, 2, False),
    "accommodation_address": (2, 46, 345.0, 9, 235, 3, False),
    "accommodation_phone":   (2, 292, 318.0, 9, 250, 1, False),
    "filled_by_name":        (2, 240, 685.0, 8.5, 310, 1, False),
    "filled_by_email":       (2, 46, 714.5, 8.5, 505, 1, False),
    "filled_by_phone":       (2, 200, 731.0, 8.5, 340, 1, False),
    "place_and_date":        (3, 46, 750.0, 10, 135, 1, False),
}
# Fields written after a dotted line on the same text line: key -> (page, line top, regex of the
# label that starts the dotted run, size, max width). The value starts 6 pt after the dots end.
AFTER_DOTS = {
    "arrival_date":           (1, 713.7, None, 9.5, 120),
    "departure_date":         (1, 741.3, None, 9.5, 120),
    "residence_valid_until":  (1, 342.7, None, 9.5, 150),
    "previous_fingerprints_date": (2, 83.2, None, 9, 150),
    "previous_visa_sticker_number": (2, 97.0, None, 9, 120),
}
# Arrival/departure/duration lines end with Armenian text, not dots; place after the text end.
AFTER_TEXT = {"arrival_date", "departure_date", "duration_days"}

# Checkbox choices: key -> {value: (page, label regex, top window, x window)}
CHOICES = {
    "sex": {
        "male": (0, r"Maschile", (450, 465), (40, 170)),
        "female": (0, r"Femminile", (462, 476), (40, 170)),
        "other": (0, r"Altro / Այլ", (474, 486), (40, 170)),
    },
    "civil_status": {
        "single": (0, r"Non coniugato", (444, 456), (170, 330)),
        "married": (0, r"Coniugato/a / Ամուսնացած", (454, 464), (170, 330)),
        "registered_partnership": (0, r"Unione registrata", (465, 476), (170, 460)),
        "separated": (0, r"Separato/a", (444, 456), (300, 460)),
        "divorced": (0, r"Divorziato/a", (454, 464), (300, 460)),
        "widowed": (0, r"Vedovo/a", (474, 486), (170, 330)),
        "other": (0, r"Altro \(precisare\)", (474, 486), (300, 460)),
    },
    "travel_document": {
        "ordinary_passport": (0, r"Passaporto ordinario", (595, 606), (40, 460)),
        "diplomatic_passport": (0, r"Passaporto diplomatico", (595, 606), (40, 460)),
        "service_passport": (0, r"Passaporto di servizio", (606, 616), (40, 460)),
        "official_passport": (0, r"Passaporto ufficiale", (606, 616), (40, 460)),
        "special_passport": (0, r"Passaporto speciale", (616, 627), (40, 460)),
    },
    "residence_in_other_country": {
        "no": (1, r"No / Ոչ", (311, 320), (30, 120)),
        "yes": (1, r"Sì\. Titolo", (320, 330), (30, 120)),
    },
    "purpose": {
        "tourism": (1, r"Turismo", (441, 451), (30, 200)),
        "business": (1, r"Affari", (450, 460), (30, 200)),
        "visiting_family_or_friends": (1, r"Visita a familiari", (459, 469), (30, 200)),
        "cultural": (1, r"Cultura /", (469, 478), (30, 200)),
        "sports": (1, r"Sport /", (478, 487), (30, 200)),
        "official_visit": (1, r"Visita ufficiale", (487, 496), (30, 200)),
        "medical": (1, r"Motivi sanitari", (496, 505), (30, 200)),
        "study": (1, r"Studio /", (505, 514), (30, 200)),
        "airport_transit": (1, r"Transito aeroportuale", (514, 524), (30, 200)),
    },
    "entries": {
        "single": (1, r"Uno / Մեկ", (682, 691), (30, 300)),
        "two": (1, r"Due / Երկու", (682, 691), (30, 300)),
        "multiple": (1, r"Multipli", (682, 691), (30, 300)),
    },
    "fingerprints_collected_before": {
        "no": (2, r"No / Ոչ", (65, 75), (150, 320)),
        "yes": (2, r"Sì / Այո", (65, 75), (150, 360)),
    },
}
# Multi-select boxes in field 32 (costs paid by the applicant): key -> (page, regex, top window, x window)
COST_BOXES = {
    "by_applicant": (2, r"del richiedente stesso", (496, 506), (30, 280)),
    "cash": (2, r"Contanti", (524, 533), (30, 280)),
    "travellers_cheques": (2, r"Traveller", (538, 547), (30, 280)),
    "credit_card": (2, r"Carta di credito", (551, 561), (30, 280)),
    "prepaid_accommodation": (2, r"Alloggio prepagato", (565, 575), (30, 280)),
    "prepaid_transport": (2, r"Trasporto prepagato", (579, 589), (30, 280)),
}
# Residence permit type and number sit above the dotted runs of the "Sì. Titolo ..." line.
PERMIT_LINE_TOP = 324.3


def calibrate(pdf):
    for pi, page in enumerate(pdf.pages):
        for line in page.extract_text_lines():
            print(f"page {pi}  top={line['top']:.1f}  x0={line['x0']:.1f}  {line['text'][:90]}")


def page_shift(page, pi):
    shifts = []
    for rx, expected in PAGE_ANCHORS[pi]:
        hits = page.search(rx, regex=True)
        if not hits:
            sys.exit(f"Layout check failed: '{rx}' not found on page {pi + 1}. Run --calibrate.")
        shifts.append(hits[0]["top"] - expected)
    if max(shifts) - min(shifts) > TOL or abs(shifts[0]) > 40:
        sys.exit(f"Layout check failed on page {pi + 1} (shifts {shifts}). This looks like a different form; run --calibrate.")
    return shifts[0]


def find_box(page, rx, top_win, x_win, shift):
    """Return (cx, cy, width) of the tick box just left of a label, in pdfplumber coordinates."""
    t0, t1 = top_win[0] + shift, top_win[1] + shift
    hits = [h for h in page.search(rx, regex=True)
            if t0 <= h["top"] <= t1 and x_win[0] <= h["x0"] <= x_win[1]]
    if not hits:
        raise LookupError(f"label '{rx}' not found near top {top_win}")
    h = hits[0]
    cy = (h["top"] + h["bottom"]) / 2
    best = None
    for c in page.chars:
        if c["text"] in "□☐" and abs((c["top"] + c["bottom"]) / 2 - cy) < 6 and -1 <= h["x0"] - c["x1"] <= 16:
            cand = ((c["x0"] + c["x1"]) / 2, (c["top"] + c["bottom"]) / 2, c["x1"] - c["x0"], h["x0"] - c["x1"])
            best = cand if best is None or cand[3] < best[3] else best
    for r in page.rects:
        if 4 <= r["width"] <= 12 and 4 <= r["height"] <= 12:
            rcy = (r["top"] + r["bottom"]) / 2
            if abs(rcy - cy) < 6 and -1 <= h["x0"] - r["x1"] <= 16:
                cand = ((r["x0"] + r["x1"]) / 2, rcy, r["width"], h["x0"] - r["x1"])
                best = cand if best is None or cand[3] < best[3] else best
    if best is None:
        raise LookupError(f"no tick box next to '{rx}'")
    return best[:3]


def line_end(page, top, dots_only):
    chars = [c for c in page.chars if abs(c["top"] - top) < 1.2 and c["text"].strip()]
    if dots_only:
        chars = [c for c in chars if c["text"] in ".…․"]
    if not chars:
        raise LookupError(f"nothing on the line at top {top}")
    return max(c["x1"] for c in chars)


def fit(text, size, max_w, lines):
    """Shrink and wrap text so it fits in max_w points over at most `lines` lines."""
    s = size
    while s >= 6.5:
        if lines == 1:
            if stringWidth(text, FONT, s) <= max_w:
                return [text], s
        else:
            width = max(10, int(max_w / stringWidth("n", FONT, s)))
            wrapped = textwrap.wrap(text, width=width)
            while width > 10 and any(stringWidth(l, FONT, s) > max_w for l in wrapped):
                width -= 2
                wrapped = textwrap.wrap(text, width=width)
            if len(wrapped) <= lines and all(stringWidth(l, FONT, s) <= max_w for l in wrapped):
                return wrapped, s
        s -= 0.5
    raise ValueError(f"text too long for its box: {text[:60]}...")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--form", required=True)
    ap.add_argument("--answers")
    ap.add_argument("--out")
    ap.add_argument("--preview", help="folder for PNG previews of each page (needs pdftoppm)")
    ap.add_argument("--calibrate", action="store_true")
    a = ap.parse_args()

    with pdfplumber.open(a.form) as pdf:
        if a.calibrate:
            calibrate(pdf)
            return
        if not (a.answers and a.out):
            sys.exit("--answers and --out are required")
        if len(pdf.pages) != 4:
            sys.exit(f"Expected a 4-page form, got {len(pdf.pages)} pages.")
        ans = json.load(open(a.answers, encoding="utf-8"))
        shifts = {pi: page_shift(pdf.pages[pi], pi) for pi in range(4)}

        texts = {pi: [] for pi in range(4)}   # (x, top, size, text)
        ticks = {pi: [] for pi in range(4)}   # (cx, cy, w)

        def put(pi, x, top, size, max_w, lines, value):
            chunks, s = fit(value, size, max_w, lines)
            for i, chunk in enumerate(chunks):
                texts[pi].append((x, top + shifts[pi] + i * (s + 2.2), s, chunk))

        for key, (pi, x, top, size, max_w, lines, upper) in FIELDS.items():
            v = str(ans.get(key, "") or "").strip()
            if v:
                put(pi, x, top, size, max_w, lines, v.upper() if upper else v)

        for key, (pi, top, _rx, size, max_w) in AFTER_DOTS.items():
            v = str(ans.get(key, "") or "").strip()
            if not v:
                continue
            page = pdf.pages[pi]
            end = line_end(page, top + shifts[pi], dots_only=key not in AFTER_TEXT)
            put(pi, end + 6, top, size, min(max_w, RIGHT_EDGE - (end + 6)), 1, v)

        # Residence permit type and number, written just above their dotted runs.
        page = pdf.pages[1]
        ptop = PERMIT_LINE_TOP + shifts[1]
        dots = sorted(c["x0"] for c in page.chars if abs(c["top"] - ptop) < 1.2 and c["text"] in ".…" and c["x0"] > 300)
        n_label = page.search(r"N\. ", regex=True)
        n_x = next((h["x1"] for h in n_label if abs(h["top"] - ptop) < 1.2), None)
        if ans.get("residence_permit_type"):
            put(1, dots[0] if dots else 375, PERMIT_LINE_TOP - 8.3, 7.5, (n_x or 460) - (dots[0] if dots else 375) - 4, 1,
                str(ans["residence_permit_type"]))
        if ans.get("residence_permit_number"):
            put(1, (n_x or 460) + 4, PERMIT_LINE_TOP - 8.8, 8.5, 75, 1, str(ans["residence_permit_number"]))

        for key, options in CHOICES.items():
            v = ans.get(key)
            if not v:
                continue
            if v not in options:
                sys.exit(f"'{key}' must be one of {list(options)}; got '{v}'")
            pi, rx, tw, xw = options[v]
            ticks[pi].append(find_box(pdf.pages[pi], rx, tw, xw, shifts[pi]))

        for key in ans.get("costs", []) or []:
            if key not in COST_BOXES:
                sys.exit(f"costs entries must be from {list(COST_BOXES)}; got '{key}'")
            pi, rx, tw, xw = COST_BOXES[key]
            ticks[pi].append(find_box(pdf.pages[pi], rx, tw, xw, shifts[pi]))

    reader = PdfReader(a.form)
    writer = PdfWriter()
    for pi, page in enumerate(reader.pages):
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(W, H))
        c.setFillColor(INK)
        c.setStrokeColor(INK)
        for x, top, s, t in texts[pi]:
            c.setFont(FONT, s)
            c.drawString(x, H - (top + s * 0.82), t)
        c.setLineWidth(1.3)
        for cx, cy, w in ticks[pi]:
            d = 2.6
            y = H - cy
            c.line(cx - d, y - d, cx + d, y + d)
            c.line(cx - d, y + d, cx + d, y - d)
        c.save()
        buf.seek(0)
        page.merge_page(PdfReader(buf).pages[0])
        writer.add_page(page)
    with open(a.out, "wb") as f:
        writer.write(f)
    print(f"Wrote {a.out}")

    if a.preview:
        os.makedirs(a.preview, exist_ok=True)
        subprocess.run(["pdftoppm", "-r", "110", "-png", a.out, os.path.join(a.preview, "page")], check=True)
        print(f"Previews in {a.preview}/ - look at every page before sending the form.")


if __name__ == "__main__":
    main()
