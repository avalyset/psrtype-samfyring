# -*- coding: utf-8 -*-
"""Manifest over raadataene tellingen og akse 4 bygger paa.

Raadataene (ENTSO-E A73 og A75 som XML) foelger ikke med i repoet. Manifestet
sier hvilke dokumenter som ble brukt, slik at de kan hentes paa nytt med
src/hent/ og et eget ENTSO-E-token, og sammenlignes.

En rad per fil: katalog, fil, bytes, sha256, dokumenttype (rotelement),
dokument-mRID, createdDateTime, domene(r) fra TimeSeries, periode (start, slutt),
og hentet = filens endringstid (UTC), som er tidspunktet fila ble skrevet ved henting.
Et dokument hentet paa nytt faar ny mRID og ny createdDateTime; innholdet sammenlignes
paa TimeSeries, ikke paa sha256.

  PSRTYPE_DATA  katalogen med a75-avvik/ og finland/
  PSRTYPE_UT    katalogen manifestet skrives til (standard: data/)
"""
import os, sys, csv, hashlib, pathlib, datetime as dt
import xml.etree.ElementTree as ET

KATALOGER = ["a75-avvik/a73-soner", "finland/anlegg/a73-raw", "a75-avvik/a73-es-sensus",
             "a75-avvik/a73-plnlcz-sensus", "a75-avvik/a73-gb-dkca", "a75-avvik/a73-aatte-prove",
             "a75-avvik/a75-soner", "a75-avvik/a75-plnlcz-2023"]


def lokal(tag): return tag.rsplit('}', 1)[-1]


def rad(p):
    b = p.read_bytes()
    r = dict(fil=p.name, bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
             hentet=dt.datetime.fromtimestamp(p.stat().st_mtime, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
             type='', mrid='', opprettet='', domene='', start='', slutt='')
    try: root = ET.fromstring(b)
    except Exception: r['type'] = 'ULESELIG'; return r
    r['type'] = lokal(root.tag)
    dom = set()
    for el in root:
        n = lokal(el.tag)
        if n == 'mRID' and not r['mrid']: r['mrid'] = (el.text or '').strip()
        elif n == 'createdDateTime': r['opprettet'] = (el.text or '').strip()
        elif n.endswith('time_Period.timeInterval') or n == 'period.timeInterval':
            for x in el:
                if lokal(x.tag) == 'start': r['start'] = (x.text or '').strip()
                if lokal(x.tag) == 'end': r['slutt'] = (x.text or '').strip()
        elif n == 'TimeSeries':
            for x in el:
                if lokal(x.tag).endswith('Domain.mRID'): dom.add((x.text or '').strip())
    r['domene'] = ' '.join(sorted(dom))
    return r


if __name__ == "__main__":
    v = os.environ.get("PSRTYPE_DATA")
    if not v: raise SystemExit("PSRTYPE_DATA er ikke satt (se README, «Data og kjøring»).")
    H = pathlib.Path(v).expanduser()
    UT = pathlib.Path(os.environ.get("PSRTYPE_UT", pathlib.Path(__file__).resolve().parents[1]/"data"))
    UT.mkdir(parents=True, exist_ok=True)
    felt = ['katalog','fil','bytes','sha256','type','mrid','opprettet','domene','start','slutt','hentet']
    n = 0
    with open(UT/"manifest-raadata.csv", "w", newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=felt); w.writeheader()
        for k in KATALOGER:
            d = H/k
            if not d.is_dir(): print(f"mangler: {k}", file=sys.stderr); continue
            filer = sorted(d.glob('*.xml'))
            for p in filer:
                w.writerow(dict(katalog=k, **rad(p))); n += 1
            print(f"{k}: {len(filer)} filer")
    print(f"I alt {n} filer i {UT/'manifest-raadata.csv'}")
