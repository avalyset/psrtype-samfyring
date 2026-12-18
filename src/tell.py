# -*- coding: utf-8 -*-
"""Teller psrType per produksjonsenhet, per sone, over de hentede doegnene.

TREFF telles etter PREREG-v1 §2.1 med src/kriterier.py: to TimeSeries i SAMME
dokument, samme mRID, ulik psrType. Ulik type i ulike dokumenter er
omklassifisering (§2.2) og telles for seg, ikke som treff.

Tomme svar (Acknowledgement_MarketDocument, kode 999) telles for seg og ikke som doegn.

Miljoevariabler:
  PSRTYPE_DATA  katalogen med a75-avvik/ og finland/ (se README, «Data og kjoering»).
                Paakrevd; skriptet stopper med en melding hvis den mangler.
  PSRTYPE_UT    katalogen utdata skrives til. Standard: data/ i repoet.
"""
import os, sys, pathlib, collections, json
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.kriterier import treff, omklassifisering

NS={'g':'urn:iec62325.351:tc57wg16:451-6:generationloaddocument:3:0'}
PSR={'B01':'Biomass','B02':'Lignite','B03':'Coal-derived gas','B04':'Fossil Gas',
     'B05':'Fossil Hard coal','B06':'Fossil Oil','B07':'Oil shale','B08':'Fossil Peat',
     'B09':'Geothermal','B10':'Hydro Pumped','B11':'Hydro RoR','B12':'Hydro Reservoir',
     'B13':'Marine','B14':'Nuclear','B15':'Other renewable','B16':'Solar','B17':'Waste',
     'B18':'Wind Offshore','B19':'Wind Onshore','B20':'Other','B25':'Energy storage'}

STIKKPROEVE = ("a75-avvik/a73-soner",)
FI_SENSUS = "finland/anlegg/a73-raw"
SENSUS = ("a75-avvik/a73-es-sensus", "a75-avvik/a73-plnlcz-sensus", "a75-avvik/a73-gb-dkca")


def tell(katalog, prefiks=None):
    """Returnerer per sone: enheter, navn, doegn, tomme, treff (§2.1) og omklassifiseringer (§2.2)."""
    dok_per_enhet=collections.defaultdict(lambda: collections.defaultdict(list))  # sone->eic->[[psr i dok]]
    navn=collections.defaultdict(dict); doegn=collections.Counter(); tomme=collections.Counter()
    treffliste=collections.defaultdict(list)  # sone->[(fil, eic, typer)]
    for p in sorted(pathlib.Path(katalog).glob('*.xml')):
        sone = p.stem.rsplit('-',3)[0] if prefiks is None else prefiks
        try: root=ET.parse(p).getroot()
        except Exception: continue
        if 'Acknowledgement' in root.tag:
            tomme[sone]+=1; continue
        doegn[sone]+=1
        i_dok=collections.defaultdict(list)
        for ts in root.findall('g:TimeSeries',NS):
            m=ts.find('g:MktPSRType',NS)
            if m is None: continue
            typ=m.findtext('g:psrType','',NS)
            pr=m.find('g:PowerSystemResources',NS)
            eic=pr.findtext('g:mRID','',NS) if pr is not None else ''
            nm =pr.findtext('g:name','',NS) if pr is not None else ''
            if not eic: continue
            i_dok[eic].append(typ); navn[sone][eic]=nm
        treffliste[sone]
        for eic,typer in i_dok.items():
            dok_per_enhet[sone][eic].append(typer)
            if treff(typer): treffliste[sone].append((p.name, eic, sorted(set(typer))))
    omkl={s:{e:sorted({t for d in v for t in d}) for e,v in d.items() if omklassifisering(v)}
          for s,d in dok_per_enhet.items()}
    return dok_per_enhet, navn, doegn, tomme, treffliste, omkl


def skriv(res, tittel):
    dok, navn, doegn, tomme, tr, omkl = res
    print(tittel)
    print(f"{'sone':<10}{'døgn':>6}{'tomme':>7}{'enheter':>9}{'TREFF':>7}{'omklass.':>10}   psrTyper i sonen")
    tot_e=tot_t=tot_o=0
    for s in sorted(set(dok)|set(tomme)):
        e=len(dok.get(s,{})); t=len(tr.get(s,[])); o=len(omkl.get(s,{}))
        tot_e+=e; tot_t+=t; tot_o+=o
        typer=sorted({x for v in dok.get(s,{}).values() for d in v for x in d})
        print(f"{s:<10}{doegn[s]:>6}{tomme[s]:>7}{e:>9}{t:>7}{o:>10}   "
              f"{', '.join(PSR.get(x,x) for x in typer)[:66]}")
        for fil,eic,v in tr.get(s,[]):
            print(f"      TREFF {fil}: {navn[s].get(eic,'')} ({eic}): {[PSR.get(x,x) for x in v]}")
        for eic,v in sorted(omkl.get(s,{}).items()):
            print(f"      omklassifisering: {navn[s].get(eic,'')} ({eic}): {[PSR.get(x,x) for x in v]}")
    print(f"\n{'SUM':<10}{'':>6}{'':>7}{tot_e:>9}{tot_t:>7}{tot_o:>10}")
    return tot_e, tot_t


def slaa_sammen(*res):
    ut=[collections.defaultdict(lambda: collections.defaultdict(list)), collections.defaultdict(dict),
        collections.Counter(), collections.Counter(), collections.defaultdict(list), {}]
    for r in res:
        for i in (0,1,4,5): ut[i].update(r[i])
        ut[2].update(r[2]); ut[3].update(r[3])
    return ut


def datarot():
    v=os.environ.get("PSRTYPE_DATA")
    if not v:
        raise SystemExit("PSRTYPE_DATA er ikke satt. Sett den til katalogen som inneholder a75-avvik/ "
                         "og finland/ (se README, «Data og kjøring»). Rådata følger ikke med i repoet; "
                         "de hentes med src/hent/ og et eget ENTSO-E-token.")
    H=pathlib.Path(v).expanduser()
    mangler=[k for k in STIKKPROEVE+(FI_SENSUS,) if not (H/k).is_dir()]
    if mangler:
        raise SystemExit(f"PSRTYPE_DATA={H} mangler {', '.join(mangler)}. Se README, «Data og kjøring».")
    return H


if __name__=="__main__":
    H=datarot()
    UT=pathlib.Path(os.environ.get("PSRTYPE_UT", pathlib.Path(__file__).resolve().parents[1]/"data"))
    UT.mkdir(parents=True, exist_ok=True)

    stikk=slaa_sammen(*(tell(H/k) for k in STIKKPROEVE), tell(H/FI_SENSUS, prefiks='FI'))
    skriv(stikk, "STIKKPRØVE — tolv døgn 2023 per sone, FI som sensus 2021–2024\n"
                 "TREFF etter PREREG-v1 §2.1 (samme dokument); omklassifisering etter §2.2\n")

    sens=[tell(H/k) for k in SENSUS if (H/k).is_dir()]
    if sens:
        print("\n")
        skriv(slaa_sammen(*sens),
              "SENSUS — alle døgn. ES 2023 · PL/NL/CZ 2023 · GB 1.1.–31.5.2021 · DK kontrollområde 2023\n")
    mangler=[k for k in SENSUS if not (H/k).is_dir()]
    if mangler: print(f"\nIkke funnet, ikke telt: {', '.join(mangler)}")

    json.dump({s:{e:sorted({t for d in v for t in d}) for e,v in d.items()} for s,d in stikk[0].items()},
              open(UT/"psrtype-per-enhet.json","w"), indent=0)
