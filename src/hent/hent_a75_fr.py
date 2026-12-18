# -*- coding: utf-8 -*-
"""A75 for sonene der A73-sensus/stikkproeve finnes, men A75 mangler.

Samme domener som A73-hentingene brukte. Maanedsdokumenter.
Token fra ~/.config/khepri/entsoe.env, aldri til stdout/logg/unntak.
"""
import re, time, pathlib, urllib.request, urllib.error

JOBBER = [('FR','10YFR-RTE------C',[2023])]
UT = pathlib.Path.home()/"khepri-data/a75-avvik/a75-soner"
TAKT, MAKS = 2.0, 3

def les_token(sti="~/.config/khepri/entsoe.env"):
    for l in pathlib.Path(sti).expanduser().read_text().splitlines():
        m = re.match(r"\s*(?:export\s+)?ENTSOE_API_TOKEN\s*=\s*(.*?)\s*$", l)
        if m and m.group(1).strip(): return m.group(1).strip().strip('"').strip("'")
    raise SystemExit("token mangler")
TOK = les_token()
def saner(x):
    return re.sub(r"(securityToken=)[^&\s\"'<]+", r"\1<REDAKTERT>", str(x).replace(TOK,"<REDAKTERT>"))

def hent(kode, dom, aar, mnd):
    sti = UT/f"{kode}-{aar}-{mnd:02d}.xml"
    if sti.exists() and sti.stat().st_size > 400: return "cache"
    a=f"{aar}{mnd:02d}010000"
    b=(f"{aar}{mnd+1:02d}010000" if mnd<12 else f"{aar+1}01010000")
    url=("https://web-api.tp.entsoe.eu/api?documentType=A75&processType=A16"
         f"&in_Domain={dom}&periodStart={a}&periodEnd={b}&securityToken={TOK}")
    for f in range(MAKS+1):
        try:
            with urllib.request.urlopen(url, timeout=300) as r: b_=r.read()
            sti.write_bytes(b_); return f"OK {len(b_)}"
        except urllib.error.HTTPError as e:
            kropp = saner(e.read())
            if e.code==429 and f<MAKS: time.sleep(90); continue
            if e.code in (500,502,503,504) and f<MAKS: time.sleep(20); continue
            return f"HTTP{e.code}" + ("/ingen-data" if 'No matching data' in kropp else "")
        except Exception as e:
            if f<MAKS: time.sleep(15); continue
            return f"FEIL {saner(e)[:50]}"
        finally: time.sleep(TAKT)
    return "OPPGITT"

if __name__=="__main__":
    UT.mkdir(parents=True, exist_ok=True)
    for kode,dom,aar_liste in JOBBER:
        for aar in aar_liste:
            mnd = range(1,6) if (kode=='GB' and aar==2021) else range(1,13)
            r=[hent(kode,dom,aar,m) for m in mnd]
            ok=sum(1 for x in r if x.startswith("OK") or x=="cache")
            print(f"{kode:<6} {aar}  {ok}/{len(r)}  {sorted(set(x.split()[0] for x in r))}", flush=True)
    print("FERDIG", flush=True)
