# -*- coding: utf-8 -*-
"""Bomrate for det systematiske utvalget i PREREG-v1 §3: den 15. i hver maaned 2023.

PREREG-v1 §3 regnet bomraten som om de tolv doegnene var trukket tilfeldig og
uavhengig: (1 - d/365) ** 12 (src/kriterier.py, bomrate). Utvalget er i stedet
systematisk. Her regnes det for utvalget slik det faktisk ble trukket.

Antakelser, oppgitt:
  - Et fenomen paa d sammenhengende doegn starter paa et tilfeldig doegn i aaret,
    likt fordelt, og aaret regnes som sirkulaert (31.12. etterfoelges av 1.1.).
  - Fenomenet bommer bare hvis ingen av de tolv utvalgsdoegnene ligger i det.
  - For «andel doegn med dobbeltfoering» er doegnene spredt uavhengig av hverandre;
    da er bomraten den samme for systematisk og tilfeldig utvalg, (1 - p) ** 12.
"""
import datetime as dt

AAR = 2023
UTVALG = [dt.date(AAR, m, 15).timetuple().tm_yday for m in range(1, 13)]
N = 365


def bomrate_systematisk(d, utvalg=UTVALG, n=N):
    """Andel startdoegn der et fenomen paa d sammenhengende doegn ikke dekker noe utvalgsdoegn."""
    s = set(utvalg)
    bom = sum(1 for start in range(n) if not any(((start + k) % n) + 1 in s for k in range(d)))
    return bom / n


def bomrate_tilfeldig(d, k=12, n=N):
    return (1 - d / n) ** k


def bomrate_andel(p, k=12):
    return (1 - p) ** k


if __name__ == "__main__":
    print("STYRKE — systematisk utvalg (den 15. i hver måned 2023) mot tilfeldige døgn (PREREG-v1 §3)\n")
    print(f"{'varighet':>9}{'tilfeldig (§3)':>16}{'systematisk':>14}")
    for d in (1, 7, 14, 28, 30, 31):
        print(f"{str(d)+' døgn':>9}{bomrate_tilfeldig(d):>15.1%}{bomrate_systematisk(d):>14.1%}")
    print("\nAndel døgn med dobbeltføring, spredt uavhengig (lik for begge utvalg):")
    for p in (0.25, 0.50, 0.80):
        print(f"{p:>9.0%}{bomrate_andel(p):>15.3%}")
    print(f"\nUtvalgsdøgn (dag i året): {UTVALG}")
    print("Antakelse: sammenhengende fenomen med likt fordelt startdøgn, sirkulært år.")
