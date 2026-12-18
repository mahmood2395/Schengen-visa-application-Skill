# Schengen Visa Application Skill

A skill for Claude that walks you through a Schengen short-stay (tourist) visa application from start to finish:

- picking the right country to apply to, from where you spend the most nights
- a document checklist you can tick off, with translations first
- proof of money, including Italy's official minimum-funds calculator
- the fewest honest bookings that still cover every night and every border
- travel insurance that meets the Schengen rules
- filling in the visa application form
- a one-page cover letter
- a day-by-day trip plan with map links
- what happens at the appointment, and what to do after you submit

It grew out of a real application: an Iranian citizen with Armenian permanent residence applying for Italy through **TLScontact Yerevan** in December 2026. That case is covered in full, including first-hand notes from the appointment. The general steps work for any Schengen country and any visa centre.

> **Not legal advice.** Visa rules, fees and checklists change. Everything in this skill says when it was last checked and links to its source, and the skill tells Claude to re-check the official checklist before relying on it.

## What's inside

```
schengen-visa-application/
├── SKILL.md                         # the instructions Claude follows
├── references/
│   ├── schengen-rules.md            # main destination, timing, entries and the "cascade", insurance, 90/180, EES, refusals
│   ├── italy-tls-yerevan.md         # verified checklist, fees paid, minimum funds, insurers, first-hand appointment notes
│   ├── bookings-and-itinerary.md    # minimal honest bookings, cross-border legs, choosing flights, car rental pitfalls
│   ├── trip-plan.md                 # building the day-by-day trip page
│   └── after-submission.md          # visa sticker check, border pack, proof for next time, refusals
├── scripts/
│   ├── fill_italy_form.py           # types your answers onto the Italian form (it has no fillable fields)
│   ├── answers_template.json        # every field the form filler understands, with dummy values
│   ├── cover_letter.py              # one-page A4 cover letter PDF
│   ├── subsistence_italy.py         # Italy's minimum funds for a trip length and group size
│   └── maplinks.py                  # Google Maps pins and route links for the trip plan
└── assets/
    └── italy-visa-form-it-hy.pdf    # blank Italian–Armenian form used by TLScontact Yerevan (Dec 2026)
dist/
└── schengen-visa-application.skill  # the same skill, packaged for upload to Claude
```

## Installation

### Claude apps (web, desktop)

1. Download [`dist/schengen-visa-application.skill`](dist/schengen-visa-application.skill).
2. In Claude, open the settings page where you manage skills and upload the file.
3. Make sure **code execution** is on, so the scripts can run, and **web search** is on, so Claude can re-check current rules.

If your account belongs to a Team or Enterprise organization, an admin may need to allow custom skills first.

### Claude Code

Copy the skill folder into your skills directory.

For all your projects:

```bash
git clone https://github.com/mahmood2395/Schengen-visa-application-Skill.git
mkdir -p ~/.claude/skills
cp -r Schengen-visa-application-Skill/schengen-visa-application ~/.claude/skills/
```

For one project only, copy it into that project's `.claude/skills/` folder instead.

Claude Code picks the skill up automatically. Check that it's listed by asking Claude which skills it has.

### Requirements for the scripts

Claude installs these by itself when they're missing. To run the scripts yourself:

```bash
pip install pypdf pdfplumber reportlab
# for page previews of the filled form:
sudo apt install poppler-utils      # Linux
brew install poppler                # macOS
```

## Using it

Just talk to Claude about your visa. The skill loads on its own when you mention a Schengen visa, TLScontact or VFS, a visa appointment, the application form, or a cover letter. For example:

- "I'm an Iranian living in Armenia with permanent residence. I want to visit Italy and Spain for two weeks in April. Make me a step-by-step plan."
- "My TLS appointment is on Friday. Give me a checklist of all documents, translations first."
- "Which country should I apply to if I spend 6 nights in Spain and 7 in Italy?"
- "Fill in the Italian visa application form with my details."
- "Write a short cover letter for my application."
- "How much money do I need in my account for 14 days in Italy?"

### Running the scripts directly

```bash
cd schengen-visa-application/scripts

# Minimum funds for Italy
python subsistence_italy.py --days 14 --people 1

# Fill the Italian form: copy the template, replace the dummy values, then:
cp answers_template.json my_answers.json
python fill_italy_form.py --form ../assets/italy-visa-form-it-hy.pdf \
    --answers my_answers.json --out filled_form.pdf --preview previews/

# Cover letter (see the docstring in cover_letter.py for the JSON format)
python cover_letter.py letter.json cover_letter.pdf
```

The form filler checks that the form's layout matches before writing anything. If TLScontact publishes a new version of the form, it stops instead of writing in the wrong boxes. Run it with `--calibrate` to see the new label positions.

Leave any field empty in your answers file to leave its box blank, for example ID numbers you'd rather write in by pen.

## Ground rules the skill follows

- **Everything in the application must be true.** The declared itinerary can use fewer hotels than the real trip, but the dates, the countries and the main destination must match.
- **No invented reasons and no "dummy ticket" websites.** Those bookings often expire within a day or two, and a refusal stays on record.
- **ID numbers are only used to fill in the form.** They're never stored anywhere else.

## Tips from a real appointment (TLScontact Yerevan, December 2026)

- When you register on the TLScontact website, it asks for flight dates but only records the dates. Don't buy flights until you have an appointment date, because the queue can take months. The flights you finally book can be on different dates.
- The visit took under 30 minutes. Arrive about 30 minutes early if anything still needs printing: there is a computer and a printer in the hall, and printing was free.
- If you forgot a copy, staff make it for free. Put your phone in airplane mode when the guard asks.
- Staff checked that every booking date and flight matched the others. The only question was what the applicant's company does.
- A typed application form was accepted and signed at the counter.
- Hand documents over sorted in checklist order.

More in [`references/italy-tls-yerevan.md`](schengen-visa-application/references/italy-tls-yerevan.md).

## Contributing

First-hand experience from other visa centres and countries is the most useful addition. Open an issue or a pull request, and include the date of your appointment and links to the official checklists you used.
