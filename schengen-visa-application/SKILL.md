---
name: schengen-visa-application
description: Plan and prepare a Schengen short-stay (tourist) visa application end to end - picking the right consulate by main destination, the document checklist, proof of money, a bookings plan, travel insurance, filling the harmonised application form, a cover letter, a day-by-day trip plan, the appointment itself and what to do after submitting. Use it whenever someone mentions a Schengen visa, TLScontact, VFS, a visa appointment, the visa application form, travel insurance or hotel and flight bookings for a visa, a cover letter for an embassy, or a Europe trip that needs a visa, even if they only ask one small part. It carries a fully worked case for Italy through TLScontact Yerevan for a third-country resident of Armenia (an Iranian citizen with Armenian permanent residence).
---

# Schengen visa application

This skill walks someone from "I want to visit Europe" to a submitted application and a trip they can actually take. It grew out of a real application (Italy via TLScontact Yerevan, December 2026, approved for submission in under 30 minutes) and keeps what worked, what was checked, and what the applicant saw on the day.

The person usually wants two things at once: a visa that gets approved and a trip that is fun. Keep both in view. The trip plan is what makes the application coherent, and the application rules are what shape the trip plan.

## Ground rules

**Facts here go stale; check before you rely on them.** Fees, checklists, application windows and opening hours change every few months. The reference files say when each fact was last verified and where it came from. Before telling the person a requirement, fetch the current official checklist for their visa centre and embassy, and say which one you used. When the two disagree, follow the stricter one. The person this skill was built for asked for "real data and experiences, no guessing", and that is the right bar: say what a source says, separate it from first-hand experience, and say plainly when you couldn't confirm something.

**Everything in the file must be true.** The application form ends with a declaration that false statements can void the visa or lead to prosecution, and consulates do check bookings and statements. A refusal stays on record in the Visa Information System and makes the next application harder, which defeats the purpose. In practice:
- The declared itinerary may be simpler than the real one (fewer hotels), but the dates, the countries and the main destination must match the trip the person will really take.
- Never invent reasons (fake business meetings to justify multiple entries, a made-up source for a deposit). Offer an honest sentence instead, or nothing.
- No "dummy ticket" websites. Their bookings often expire within a day or two, so a consulate check finds nothing. Use real reservations: refundable hotels, cheap real flights the person will use, or a reservation held by a travel agency.
- Only explain things that are actually visible in the documents. If the statement doesn't show a large deposit, the cover letter shouldn't mention one.

**Personal data.** The form needs passport, national ID and residence card numbers. Offer to leave those boxes for the person to fill in by pen; if they send the numbers, use them only in the form and don't repeat them back or save them anywhere else.

**Who the applicant is.** Sometimes the person chatting is helping a friend or relative. Check whose name goes on the form and fill it with that person's details.

## Workflow

Work out where the person is and pick up from there. Most people arrive with an appointment already booked and a deadline, so be quick and lead with what's urgent.

### 1. Intake

Ask only what you can't infer, ideally in one message:
- Nationality, country of residence and residence permit expiry (they must apply where they legally live).
- Travel dates or a window, and how flexible they are.
- Countries and places they want to see, and their travel style.
- Job type: employee, self-employed or business owner, student, retired. This decides the proof of income.
- Who pays, who travels with them, earlier Schengen visas or refusals.
- Whether they already have an appointment, and its date.

### 2. Pick the consulate: main destination

The country with the most nights is the main destination and handles the application. If nights are equal, it's the country of first entry. Build a night-by-night ledger (night 1, night 2, ... with the country of each) and show it to the person: it settles the question and is reused in the trip plan and the form. If they prefer a country (cheaper flights, an easier centre), shape the nights so that country genuinely has the most. Read `references/schengen-rules.md` for the rules and the cascade.

### 3. Work backwards from the appointment

If they haven't registered yet: the TLScontact registration asks for flight dates but only records the dates, so they shouldn't buy anything until the appointment date is known. The queue can take months, and the flights they finally book can differ from what they entered.

Lay out what has to happen before the appointment and in what order. Translations take longest, so they go first, then bank statements, then bookings and insurance, then the form and letter, then printing. Check the centre's application window (TLScontact Yerevan: no more than 180 days before departure, at least 20 working days recommended) and warn about holiday delays to passport returns.

### 4. Document checklist

Make the checklist a document the person keeps and ticks off (in Claude, a Docs-type artifact with `- [ ]` tasks). Sections that worked well:
1. Translations (first, because they take longest)
2. From the bank
3. Form, passport and personal documents
4. Trip bookings (with a table of legs and a table of hotels by night)
5. Extras (suggestions, not required)
6. On the day

Update it every time a date or booking changes; the person relies on it the night before. For Italy via TLScontact Yerevan, `references/italy-tls-yerevan.md` has the full verified list, the means-of-subsistence table, the bank statement rules, insurers that are accepted, and first-hand notes from the appointment.

### 5. Money

- Work out the minimum the destination requires. For Italy run `scripts/subsistence_italy.py --days N --people P`. Flights and hotels don't count towards it, and border police can ask for proof on arrival.
- Bank statement: in the applicant's own name, showing transactions (a reference letter alone is not accepted), in an accepted language. A bank-stamped statement isn't required by the Italian checklists, but it is safer than an online export, and the applicant's statement wasn't questioned when it wasn't stamped.
- Large or unusual deposits: explain them only if they appear on the statement, in one true sentence.

### 6. Bookings

Aim for the fewest bookings that still truthfully cover every night and every border. Read `references/bookings-and-itinerary.md` before advising. The short version:
- Round-trip flight to and from the Schengen area.
- Transport between Schengen countries (the Italian embassy asks for these); transport inside one country (a night train, a domestic ferry) doesn't need a booking.
- A hotel for every night, with prices, all with free cancellation. Book places the person will really use, on the longer "file" dates, then shorten them after the decision instead of rebooking.
- Keep every booking until the decision arrives, and carry the real bookings when travelling.
- When a cross-border flight must be bought, compare direct routes from the departure city (airline route pages show days of operation and sample fares) and let the person check the exact price for their date; you usually can't fetch live fares.

### 7. Travel insurance

At least €30,000 medical cover including emergency treatment, hospital stays and repatriation, valid in all Schengen states for the whole stay, with the applicant's name and passport number and an English version. Ask the insurer to print "valid for Schengen visa". A country's state health insurance (for example Armenia's ArMed coverage) doesn't count: it covers care at home, not abroad.

### 8. Application form

Collect answers with a copy-and-paste template so the person can reply in one message (see `scripts/answers_template.json` for the fields). Defaults that are usually right for a tourist trip: purpose tourism, main destination and first entry as worked out in step 2, number of days counted inclusively.

- **Italy, the Italian and Armenian form used by TLScontact Yerevan**: it has no fillable fields, so stamp the answers onto it with `scripts/fill_italy_form.py` (blank form in `assets/`). Render the result and look at every page before sending it. TLScontact accepted the typed form and the applicant signed it at the counter.
- **Any other form**: if it has fillable fields, fill them with pypdf; if not, either adapt the script (its `--calibrate` mode prints label positions) or give the person the exact text for each box.
- **Number of entries**: asking for multiple entries costs nothing and the consulate decides. First-time applicants usually get a visa matching the trip; the cascade in `references/schengen-rules.md` is what earns longer visas. Don't add invented justifications.
- Marriage certificates, birth certificates and sponsor letters are needed only when someone else travels with or pays for the applicant, or for minors.

### 9. Cover letter

One page: who they are and where they live, what they do, the itinerary with dates and the main destination, who pays, why they will return (home, work, family), and an enclosure list. Draft it as a document the person can edit, then produce a clean PDF with `scripts/cover_letter.py` (no title or byline, contact details at the top, a signature line). Keep every sentence true and checkable against the enclosed documents.

### 10. Trip plan (optional, but it makes everything consistent)

A day-by-day plan the person can open on their phone, built as a published page. Read `references/trip-plan.md`. It covers checking opening days and transport days of the week, map pins and route links (`scripts/maplinks.py`), the night ledger, and options like bus vs rental car.

### 11. Appointment day

From the real visit (details in the Italy reference): arrive about 30 minutes early if anything still needs printing, keep digital copies online, hand documents over sorted in checklist order, put the phone in airplane mode when the guard asks, sign the form at the counter, give fingerprints, pay the visa fee there by card. Staff check that booking dates and flights match each other, so step 6's consistency matters more than stamps or formatting.

### 12. After submitting

Read `references/after-submission.md`: tracking, collecting the passport, checking the visa sticker, switching from the "file" bookings to the real trip, what to carry at the border, keeping proof of lawful use for the next application, changing plans, and what to do after a refusal.

## Choosing the output

- A checklist or letter the person keeps and edits: a document (Docs artifact), exported to PDF for printing.
- The filled form and the printable letter: PDF files sent to the person.
- The trip plan: a published HTML page.
- A quick question ("is a stamp mandatory?"): answer in chat, quoting the checklist, and update the checklist document if the answer changes something on it.

## Files

- `references/schengen-rules.md`: main destination, application window, decision times, entries and cascade, insurance, 90/180, EES, extensions, refusals.
- `references/italy-tls-yerevan.md`: verified checklist for Italy via TLScontact Yerevan, fees paid in December 2026, means of subsistence, insurers, first-hand appointment notes.
- `references/bookings-and-itinerary.md`: minimal honest bookings, cross-border legs, choosing flights, car rental pitfalls.
- `references/trip-plan.md`: building the day-by-day page.
- `references/after-submission.md`: from submission to the border and the next application.
- `scripts/fill_italy_form.py`: stamps answers onto the Italian form; checks the layout first and refuses to run on a different version.
- `scripts/answers_template.json`: every field the filler understands, with dummy values.
- `scripts/cover_letter.py`: one-page PDF letter from a small JSON file.
- `scripts/subsistence_italy.py`: Italy's minimum funds for a trip length and group size.
- `scripts/maplinks.py`: Google Maps search and directions links for the trip page.
- `assets/italy-visa-form-it-hy.pdf`: the blank Italian and Armenian form from TLScontact Yerevan (December 2026). Prefer a newer copy from TLScontact if one exists.

The scripts need `pypdf`, `pdfplumber` and `reportlab` (`pip install pypdf pdfplumber reportlab`), and `pdftoppm` for previews.
