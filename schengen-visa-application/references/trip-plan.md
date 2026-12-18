# Building the day-by-day trip plan

A trip plan makes the application consistent (the night ledger, the bookings and the cover letter all come from it) and gives the person something they will actually use. In the original case it was a published web page the person opened on their phone and revised several times as dates changed.

## Ask about style first

Ask how they like to travel. The original traveller wanted to avoid tourist areas, explore, find hidden gems, meet locals and get lost in the city, but was happy to see a famous sight if it fitted the timeline. That led to:
- Each stop's plan built around neighbourhoods, markets, local food and walks rather than queues.
- One clearly marked "worth the crowd" sight per stop.
- A short "more if you have time" list per stop.

## Structure of the page

1. A hero line with dates and the night split ("7 nights in Italy, 6 in Spain").
2. A simple route map (inline SVG is enough).
3. A night ledger: one cell per night, grouped by country, so the main destination is visible at a glance.
4. Day by day, grouped by stop. Each day has a date and weekday, a few sentences, map pins for every named place, and a route link where there's a walk or drive.
5. Transport legs between stops (train, bus, ferry, flight) with day, duration and what to check.
6. Options shown as a toggle when the person hasn't decided (for example bus or rental car through Sicily), each with its own days and costs.
7. A short season section: holidays, sunset times, weather, what's open or closed that time of year.
8. Booking notes that mirror the visa checklist.

Use `scripts/maplinks.py` for pins (Google Maps search links) and routes (Google Maps directions links with waypoints). Links need no API key and open the app on a phone.

## Check every day against reality

Most mistakes are about days of the week. Compute weekdays with code, then check each item that depends on them:
- Markets and attractions closed on certain days (for example: a fish market closed on Sundays, a central market closed Sunday, ancient sites closed Mondays, a hippy market only on Wednesdays or Saturdays).
- Transport that doesn't run daily (ferries in low season, some direct flights only twice a week).
- Rental-desk opening hours for pick-up days.
- Seasonal openings (sites switching to summer hours, island clubs and hotels reopening).
- Sunset times for sunset plans (calculate them; they shift by 15 minutes or more over two weeks).
- Public holidays in each country.

When the dates change, regenerate the day section from a script rather than editing by hand, then search the page for any leftover old dates or weekdays.

## Publishing

Publish the page so the person can open it on any device, and republish the same page when it changes instead of making a new one. Before publishing, look at a rendered screenshot of the main sections on a phone-sized viewport.
