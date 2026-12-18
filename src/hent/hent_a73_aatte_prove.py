# -*- coding: utf-8 -*-
"""Publiserer de aatte sonene A73 i NOE aar? Prove 2019, 2021, 2023.

Tre doegn per aar per sone, for aa skille 'slaatt av' fra 'hull den dagen'.
Raadata til disk. Token aldri til stdout.
"""
import re, time, pathlib, datetime as dt, urllib.request, urllib.error

SONER = {
 'DK1':'10YDK-1--------W', 'DK2':'10YDK-2--------M',
 'DK-land':'10Y1001A1001A65H', 'DK-CA':'10Y1001A1001A796',
 'DE-LU':'10Y1001A1001A82H', 'DE-AT-LU':'10Y1001A1001A63L',
 'GB':'10YGB----------A', 'IE_SEM':'10Y1001A1001A59C', 'SE3':'10Y1001A1001A46L',
}
AAR = [2019, 2021, 2023]
DAGER = [(1,15), (6,15), (11,15)]
UT = pathlib.Path.home()/"khepri-data/a75-avvik/a73-aatte-prove"
TAKT, MAKS = 2.5, 2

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
    a=f"{dag:%Y%m%d}0000"; b=f"{dag+dt.timedelta(days=1):%Y%m%d}0000"
    url=("https://web-api.tp.entsoe.eu/api?documentType=A73&processType=A16"
         f"&in_Domain={dom}&periodStart={a}&periodEnd={b}&securityToken={TOK}")
    for f in range(MAKS+1):
        try:
            with urllib.request.urlopen(url, timeout=120) as r: b_=r.read()
            sti.write_bytes(b_); return f"OK {len(b_)}"
        except urllib.error.HTTPError as e:
            kropp = saner(e.read())
            sti.with_suffix(".err.txt").write_text(kropp[:4000])
            if e.code==429 and f<MAKS: time.sleep(90); continue
            if e.code in (500,502,503,504) and f<MAKS: time.sleep(15); continue
            grunn = "ingen-data" if 'No matching data' in kropp else "annet"
            return f"HTTP{e.code}/{grunn}"
        except Exception as e:
            if f<MAKS: time.sleep(10); continue
            return f"FEIL {saner(e)[:60]}"
        finally: time.sleep(TAKT)
    return "OPPGITT"

if __name__=="__main__":
    UT.mkdir(parents=True, exist_ok=True)
    for kode,dom in SONER.items():
        for aar in AAR:
            r=[hent(kode,dom,dt.date(aar,m,d)) for m,d in DAGER]
            print(f"{kode:<9} {aar}  {r}", flush=True)
    print("FERDIG", flush=True)
