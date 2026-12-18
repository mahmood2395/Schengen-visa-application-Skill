#!/usr/bin/env python3
"""Make a clean one-page A4 cover letter PDF for a visa application.

Usage:
  python cover_letter.py letter.json out.pdf

letter.json:
{
  "sender": ["Full Name", "Street, City Postcode, Country", "+000 000000 · name@example.com"],
  "place_date": "Yerevan, 18 December 2026",
  "to": "Embassy of Italy in Yerevan, Visa Section",
  "subject": "Schengen short-stay visa for tourism, 6 to 19 April 2027",
  "salutation": "Dear Sir or Madam,",
  "paragraphs": ["Who I am and where I live.", "What I do.", "Itinerary and main destination.",
                 "Who pays.", "Why I will return.", "Enclosed: ..."],
  "closing": "Yours sincerely,",
  "name": "Full Name"
}

Keep every sentence true and checkable against the enclosed documents.
"""
import json, sys
from xml.sax.saxutils import escape

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
except ImportError:
    sys.exit("Needs: pip install reportlab")


def main(src, out):
    d = json.load(open(src, encoding="utf-8"))
    body = ParagraphStyle("b", fontName="Helvetica", fontSize=11, leading=15.5, spaceAfter=9)
    tight = ParagraphStyle("t", parent=body, spaceAfter=0)
    bold = ParagraphStyle("h", parent=body, fontName="Helvetica-Bold")
    P = lambda t, s=body: Paragraph(escape(t), s)

    story = [P(line, tight) for line in d.get("sender", [])]
    story += [Spacer(1, 12), P(d["place_date"]), Spacer(1, 4)]
    if d.get("to"):
        story.append(P("To: " + d["to"]))
    if d.get("subject"):
        story.append(P("Subject: " + d["subject"], bold))
    story += [Spacer(1, 4), P(d.get("salutation", "Dear Sir or Madam,"))]
    story += [P(p) for p in d["paragraphs"]]
    story += [Spacer(1, 6), P(d.get("closing", "Yours sincerely,")), Spacer(1, 34),
              P("______________________________", tight), P(d["name"], tight)]

    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=25 * mm, rightMargin=25 * mm,
                            topMargin=25 * mm, bottomMargin=22 * mm,
                            title=f"Cover letter - {d['name']}", author=d["name"])
    doc.build(story)
    print(f"Wrote {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
