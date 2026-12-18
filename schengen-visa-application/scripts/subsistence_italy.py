#!/usr/bin/env python3
"""Minimum means of subsistence for a tourist trip to Italy.

Source: Italian Interior Ministry Directive of 1 March 2000, Table A (tourism), as published
by the Italian Foreign Ministry (checked December 2026):
https://www.esteri.it/en/servizi-opportunita/ingressosoggiornoinitalia/mezzi_finanziari/tabella_mezzi_sussistenza/

Flights and hotels don't count towards this. Border police can ask for proof.

Usage: python subsistence_italy.py --days 14 [--people 1]
"""
import argparse

# (one participant, each of two or more participants)
FLAT_1_5 = (269.60, 212.81)        # total for 1-5 days
DAILY_6_10 = (44.93, 26.33)        # per day
FIXED_11_20 = (51.64, 25.82)
DAILY_11_20 = (36.67, 22.21)
FIXED_OVER_20 = (206.58, 118.79)
DAILY_OVER_20 = (27.89, 17.04)


def official(days, people):
    k = 0 if people == 1 else 1
    if days <= 5:
        each = FLAT_1_5[k]
    elif days <= 10:
        each = DAILY_6_10[k] * days
    elif days <= 20:
        each = FIXED_11_20[k] + DAILY_11_20[k] * days
    else:
        each = FIXED_OVER_20[k] + DAILY_OVER_20[k] * days
    return each, each * people


def cumulative_one_person(days):
    """The higher figure some VFS tables show: brackets added on top of each other (one person)."""
    total = FLAT_1_5[0]
    if days > 5:
        total += DAILY_6_10[0] * (min(days, 10) - 5)
    if days > 10:
        total += FIXED_11_20[0] + DAILY_11_20[0] * (min(days, 20) - 10)
    if days > 20:
        total += FIXED_OVER_20[0] + DAILY_OVER_20[0] * (days - 20)
    return total


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, required=True, help="days in Italy/Schengen, counted inclusively")
    ap.add_argument("--people", type=int, default=1)
    a = ap.parse_args()
    each, total = official(a.days, a.people)
    print(f"{a.days} days, {a.people} person(s): EUR {each:,.2f} each, EUR {total:,.2f} in total (official table)")
    if a.people == 1:
        print(f"Cumulative reading used by some VFS tables: EUR {cumulative_one_person(a.days):,.2f} (showing this much is the safe side)")
