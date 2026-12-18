# -*- coding: utf-8 -*-
"""A73 (16.1.A, Actual Generation per Generation Unit) for FI, doegn for doegn.

Token fra ~/.config/khepri/entsoe.env. Naar ALDRI stdout, logg eller unntak:
saner() maskerer den i alt som skrives ut. ENTSO-E legger securityToken i
feilmeldinger, saa svarkroppen saneres foer den logges.
A73 har hard P1D-grense. Raadata til disk foer parsing.
"""
import os, re, sys, time, pathlib, datetime as dt, urllib.request, urllib.error

DOMENE = "10YFI-1--------U"
UT = pathlib.Path.home() / "khepri-data/finland/anlegg/a73-raw"
TAKT = 2.0
MAKS = 4

def les_token(sti="~/.config/khepri/entsoe.env"):
    p = pathlib.Path(sti).expanduser()
    for l in p.read_text().splitlines():
        m = re.match(r"\s*(?:export\s+)?ENTSOE_API_TOKEN\s*=\s*(.*?)\s*$", l)
        if m and m.group(1).strip():
            return m.group(1).strip().strip('"').strip("'")
    raise SystemExit("ENTSOE_API_TOKEN mangler")

TOK = les_token()
def saner(x):
    s = str(x).replace(TOK, "<REDAKTERT>")
    return re.sub(r"(securityToken=)[^&\s\"'<]+", r"\1<REDAKTERT>", s)

def hent(dag):
    sti = UT / f"FI-{dag:%Y-%m-%d}.xml"
    if sti.exists() and sti.stat().st_size > 400:
        return "cache"
    a = f"{dag:%Y%m%d}0000"; b = f"{dag + dt.timedelta(days=1):%Y%m%d}0000"
    url = ("https://web-api.tp.entsoe.eu/api?documentType=A73&processType=A16"
           f"&in_Domain={DOMENE}&periodStart={a}&periodEnd={b}&securityToken={TOK}")
    for forsok in range(MAKS + 1):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                b_ = r.read()
            sti.write_bytes(b_)
            return f"OK {len(b_)}"
        except urllib.error.HTTPError as e:
            kropp = saner(e.read()[:300])
            if e.code == 429 and forsok < MAKS:
                time.sleep(90); continue
            if e.code in (500, 502, 503, 504) and forsok < MAKS:
                time.sleep(20); continue
            return f"HTTP {e.code} {kropp[:120]}"
        except Exception as e:
            if forsok < MAKS:
                time.sleep(15); continue
            return f"FEIL {saner(e)[:120]}"
        finally:
            time.sleep(TAKT)
    return "OPPGITT"

if __name__ == "__main__":
    UT.mkdir(parents=True, exist_ok=True)
    d = dt.date(2021, 1, 1); slutt = dt.date(2025, 1, 1)
    n = ok = 0
    while d < slutt:
        r = hent(d); n += 1
        if r.startswith("OK") or r == "cache": ok += 1
        else: print(f"{d}  {r}", flush=True)
        if n % 100 == 0: print(f"… {n} doegn, {ok} ok", flush=True)
        d += dt.timedelta(days=1)
    print(f"FERDIG: {n} doegn, {ok} ok, {n-ok} feil", flush=True)
