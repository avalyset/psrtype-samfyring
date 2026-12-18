# -*- coding: utf-8 -*-
"""A73 for flere soner, STIKKPRØVE: den 15. i hver måned 2023.

Token fra ~/.config/khepri/entsoe.env, aldri til stdout/logg/unntak.
A73 har hard P1D-grense. Raadata til disk som XML foer parsing.
Dette er et UTVALG, ikke et sensus — 12 av 365 doegn per sone.
"""
import os, re, sys, time, pathlib, datetime as dt, urllib.request, urllib.error

SONER = {
 'FR':'10YFR-RTE------C', 'NL':'10YNL----------L', 'PL':'10YPL-AREA-----S',
 'GB':'10YGB----------A', 'DE-LU':'10Y1001A1001A82H', 'DE-AT-LU':'10Y1001A1001A63L',
 'CZ':'10YCZ-CEPS-----N', 'AT':'10YAT-APG------L', 'SE3':'10Y1001A1001A46L',
 'DK1':'10YDK-1--------W', 'ES':'10YES-REE------0', 'IT':'10YIT-GRTN-----B',
 'BE':'10YBE----------2', 'PT':'10YPT-REN------W', 'IE_SEM':'10Y1001A1001A59C',
}
UT = pathlib.Path.home()/"khepri-data/a75-avvik/a73-soner"
TAKT, MAKS = 2.0, 3

def les_token(sti="~/.config/khepri/entsoe.env"):
    p = pathlib.Path(sti).expanduser()
    for l in p.read_text().splitlines():
        m = re.match(r"\s*(?:export\s+)?ENTSOE_API_TOKEN\s*=\s*(.*?)\s*$", l)
        if m and m.group(1).strip(): return m.group(1).strip().strip('"').strip("'")
    raise SystemExit("token mangler")

TOK = les_token()
def saner(x):
    s = str(x).replace(TOK, "<REDAKTERT>")
    return re.sub(r"(securityToken=)[^&\s\"'<]+", r"\1<REDAKTERT>", s)

def hent(kode, dom, dag):
    sti = UT/f"{kode}-{dag:%Y-%m-%d}.xml"
    if sti.exists() and sti.stat().st_size > 400: return "cache"
    a=f"{dag:%Y%m%d}0000"; b=f"{dag+dt.timedelta(days=1):%Y%m%d}0000"
    url=("https://web-api.tp.entsoe.eu/api?documentType=A73&processType=A16"
         f"&in_Domain={dom}&periodStart={a}&periodEnd={b}&securityToken={TOK}")
    for f in range(MAKS+1):
        try:
            with urllib.request.urlopen(url, timeout=120) as r: b_=r.read()
            sti.write_bytes(b_); return f"OK {len(b_)}"
        except urllib.error.HTTPError as e:
            kropp = saner(e.read()[:200])
            if e.code==429 and f<MAKS: time.sleep(90); continue
            if e.code in (500,502,503,504) and f<MAKS: time.sleep(15); continue
            return f"HTTP {e.code}" + (" ingen data" if 'No matching data' in kropp else "")
        except Exception as e:
            if f<MAKS: time.sleep(10); continue
            return f"FEIL {saner(e)[:80]}"
        finally: time.sleep(TAKT)
    return "OPPGITT"

if __name__=="__main__":
    UT.mkdir(parents=True, exist_ok=True)
    dager=[dt.date(2023,m,15) for m in range(1,13)]
    for kode,dom in SONER.items():
        res=[hent(kode,dom,d) for d in dager]
        ok=sum(1 for r in res if r.startswith("OK") or r=="cache")
        print(f"{kode:<9} {ok}/12 ok   {sorted(set(r.split()[0] for r in res))}", flush=True)
    print("FERDIG", flush=True)
