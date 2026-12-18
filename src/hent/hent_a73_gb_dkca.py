# -*- coding: utf-8 -*-
"""GB jan-mai 2021 (siste vindu med A73) og DK-CA sensus 2023."""
import re, time, pathlib, datetime as dt, urllib.request, urllib.error
UT = pathlib.Path.home()/"khepri-data/a75-avvik/a73-gb-dkca"
TAKT, MAKS = 1.8, 3
def les_token(sti="~/.config/khepri/entsoe.env"):
    for l in pathlib.Path(sti).expanduser().read_text().splitlines():
        m = re.match(r"\s*(?:export\s+)?ENTSOE_API_TOKEN\s*=\s*(.*?)\s*$", l)
        if m and m.group(1).strip(): return m.group(1).strip().strip('"').strip("'")
    raise SystemExit("token mangler")
TOK=les_token()
def saner(x): return re.sub(r"(securityToken=)[^&\s\"'<]+", r"\1<REDAKTERT>", str(x).replace(TOK,"<REDAKTERT>"))
def hent(kode, dom, dag):
    sti=UT/f"{kode}-{dag:%Y-%m-%d}.xml"
    if sti.exists() and sti.stat().st_size>400: return "cache"
    a=f"{dag:%Y%m%d}0000"; b=f"{dag+dt.timedelta(days=1):%Y%m%d}0000"
    url=("https://web-api.tp.entsoe.eu/api?documentType=A73&processType=A16"
         f"&in_Domain={dom}&periodStart={a}&periodEnd={b}&securityToken={TOK}")
    for f in range(MAKS+1):
        try:
            with urllib.request.urlopen(url,timeout=300) as r: b_=r.read()
            sti.write_bytes(b_); return f"OK {len(b_)}"
        except urllib.error.HTTPError as e:
            k=saner(e.read())
            if e.code==429 and f<MAKS: time.sleep(90); continue
            if e.code in (500,502,503,504) and f<MAKS: time.sleep(20); continue
            return f"HTTP{e.code}"
        except Exception as e:
            if f<MAKS: time.sleep(15); continue
            return f"FEIL {saner(e)[:50]}"
        finally: time.sleep(TAKT)
    return "OPPGITT"
if __name__=="__main__":
    UT.mkdir(parents=True, exist_ok=True)
    jobber=[('GB','10YGB----------A',[dt.date(2021,1,1)+dt.timedelta(days=i) for i in range(151)]),
            ('DK-CA','10Y1001A1001A796',[dt.date(2023,1,1)+dt.timedelta(days=i) for i in range(365)])]
    for kode,dom,dager in jobber:
        r=[]
        for i,d in enumerate(dager,1):
            r.append(hent(kode,dom,d))
            if i%50==0: print(f"  {kode} {i}/{len(dager)}", flush=True)
        ok=sum(1 for x in r if x.startswith("OK") or x=="cache")
        print(f"{kode}  {ok}/{len(dager)}  {sorted(set(x.split()[0] for x in r))}", flush=True)
    print("FERDIG", flush=True)
