# -*- coding: utf-8 -*-
"""A75 (Actual Generation per Production Type) 2023 for PL, NL, CZ — maanedsvis.

Token fra ~/.config/khepri/entsoe.env, aldri til stdout/logg/unntak.
Raadata til disk som XML foer parsing.
"""
import re, time, pathlib, calendar, urllib.request, urllib.error

SONER = {'PL':'10YPL-AREA-----S', 'NL':'10YNL----------L', 'CZ':'10YCZ-CEPS-----N'}
UT = pathlib.Path.home()/"khepri-data/a75-avvik/a75-plnlcz-2023"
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

def hent(kode, dom, aar, mnd):
    sti = UT/f"{kode}-{aar}-{mnd:02d}.xml"
    if sti.exists() and sti.stat().st_size > 400: return "cache"
    sd = calendar.monthrange(aar, mnd)[1]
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
            sti.with_suffix(".err.txt").write_text(kropp[:4000])
            if e.code==429 and f<MAKS: time.sleep(90); continue
            if e.code in (500,502,503,504) and f<MAKS: time.sleep(20); continue
            return f"HTTP{e.code}"
        except Exception as e:
            if f<MAKS: time.sleep(15); continue
            return f"FEIL {saner(e)[:60]}"
        finally: time.sleep(TAKT)
    return "OPPGITT"

if __name__=="__main__":
    UT.mkdir(parents=True, exist_ok=True)
    for kode,dom in SONER.items():
        r=[hent(kode,dom,2023,m) for m in range(1,13)]
        ok=sum(1 for x in r if x.startswith("OK") or x=="cache")
        print(f"{kode:<4} {ok}/12   {sorted(set(x.split()[0] for x in r))}", flush=True)
    print("FERDIG", flush=True)
