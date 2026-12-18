#!/usr/bin/env python3
"""Google Maps links for a trip page: search pins and multi-stop directions. No API key needed.

Import:
    from maplinks import pin, route
    pin("Ballarò market", "Mercato di Ballarò, Palermo")
    route("Walking route", "Garbatella, Rome",
          waypoints=["Pantheon, Rome", "Mercato di Testaccio, Rome"],
          origin="Trevi Fountain, Rome", mode="walking")

CLI:
    python maplinks.py pin "Mercato di Ballarò, Palermo"
    python maplinks.py route "Catania, Italy" --origin "Piazza Boiardo, Palermo" \
        --via "Villa Romana del Casale, Piazza Armerina" --mode driving

Use a specific query (place name plus town) so the pin lands on the right place, and keep the
link text short. Google Maps directions allow up to 9 waypoints in a link.
"""
import argparse
from html import escape
from urllib.parse import quote, quote_plus


def search_url(query):
    return "https://www.google.com/maps/search/?api=1&query=" + quote_plus(query)


def directions_url(destination, waypoints=(), origin=None, mode="driving"):
    url = "https://www.google.com/maps/dir/?api=1"
    if origin:
        url += "&origin=" + quote_plus(origin)
    url += "&destination=" + quote_plus(destination)
    if waypoints:
        url += "&waypoints=" + quote("|".join(waypoints), safe="")
    return url + "&travelmode=" + mode


def pin(label, query, cls="pin"):
    """An <a> tag for a map pin; label is shown, query is what Google Maps searches."""
    return (f'<a class="{cls}" href="{escape(search_url(query))}" target="_blank" '
            f'rel="noopener">{escape(label)}</a>')


def route(label, destination, waypoints=(), origin=None, mode="driving", cls="route"):
    """An <a> tag for directions through waypoints (mode: driving, walking, transit, bicycling)."""
    url = directions_url(destination, waypoints, origin, mode)
    return f'<a class="{cls}" href="{escape(url)}" target="_blank" rel="noopener">{escape(label)}</a>'


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pin"); p.add_argument("query")
    r = sub.add_parser("route"); r.add_argument("destination")
    r.add_argument("--origin"); r.add_argument("--via", action="append", default=[])
    r.add_argument("--mode", default="driving")
    a = ap.parse_args()
    print(search_url(a.query) if a.cmd == "pin" else directions_url(a.destination, a.via, a.origin, a.mode))
