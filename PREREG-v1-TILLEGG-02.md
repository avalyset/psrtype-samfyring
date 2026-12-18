# Tillegg 02 til PREREG-v1

**Datert 2026-12-18.** [PREREG-v1.md](PREREG-v1.md) er uendret,
`sha256 e722a60e3edf2dd843d6c3149f4d8a02f734b0905b5ed4f45e13b208e52e95db`, og det samme er
[PREREG-v1-TILLEGG-01.md](PREREG-v1-TILLEGG-01.md),
`sha256 0b9ae870d26a6e8f7fc07bb46489295d2d3988945a23010cd060e46de54ca9bf`. Dette tillegget endrer
ingen definisjon. Det fører rettelser til opplysninger i de to låste filene, etter en fullesing av
deponeringen og artikkelen 2026-12-17.

---

## T2.1 — den låste fila inneholder data lest før låsingen

PREREG-v1.md er omtalt som kriterier låst før måling. Den inneholder likevel opplysninger som
bare kan komme fra data som allerede var lest:

- §2.2 oppgir MUELA 1G–7G og SALLENT 1G–4G med `psrType` per måned i 2023.
- §3 oppgir resultatet av ES-sensusen over 365 døgn: de samme elleve enhetene som tolv døgn fant,
  og null treff.
- §5.1 oppgir API-svaret for åtte soner, `Acknowledgement_MarketDocument` kode 999.

Det som er belagt, er at kriteriene ble låst før funnet ble frosset. PREREG-v1.md ble committet
2026-09-12 kl. 13:25:41 UTC (8720f97), 2 min 29 s før commiten som frøs funnet (ab23309).
Commit-tidene setter forfatteren selv. Det første eksterne tidsstempelet er Zenodo v1.0.0,
2026-09-12 kl. 13:40:25 UTC, og den posten har plan og funn sammen.

## T2.2 — §5.1 og §5.2 er feil

**§5.1** sier at åtte soner ikke publiserer A73: DE-LU, DE-AT-LU, DK1, DK2, DK, GB, IE_SEM og SE3.
Det er feil for DK, som publiserer under kontrollområdet `10Y1001A1001A796` i 2019, 2021 og 2023,
og for GB, som publiserte til og med 31. mai 2021. Fire soner står igjen, DE-LU, DE-AT-LU, IE_SEM
og SE3, i tillegg til de tre danske budsone-domenene.

**§5.2** sier at Drax er utenfor rekkevidde fordi GB ikke publiserer A73. Det er feil. Drax ligger
i A73 for 2019 og januar–mai 2021, med seks enheter og tre produksjonstyper.

Begge er rettet i README fra v1.1.0, men var til nå ikke merket i de låste filene.

## T2.3 — bomraten i §3 gjelder et annet utvalg

§3 regner bomraten som om de tolv døgnene var trukket tilfeldig: (1 − d/365)^12. Utvalget er
systematisk, den 15. i hver måned. For et sammenhengende fenomen med likt fordelt startdøgn gir
utvalget slik det ble trukket (`src/styrke.py`, `data/styrke-systematisk.txt`):

| Fenomenets varighet | §3, tolv tilfeldige døgn | den 15. i hver måned 2023 |
|---|---:|---:|
| 1 døgn | 96,8 % | 96,7 % |
| 7 døgn | 79,3 % | 77,0 % |
| 30 døgn | 35,7 % | 1,9 % |
| 31 døgn | 34,5 % | 0,0 % |

Tabellen over andel døgn med dobbeltføring er den samme for begge utvalg når døgnene er spredt
uavhengig av hverandre.

## T2.4 — TILLEGG-01 T1.2 sier for mye om styrken

T1.2 kaller samsvaret mellom stikkprøve og sensus for PL og NL «den tredje bekreftelsen av at
stikkprøvens styrke er som forhåndsregnet». Den setningen gjelder ikke.

Kontrollene viser at enhetstallene og null står seg når tolv døgn utvides til 365, og at ES-
sensusen finner de samme elleve omklassifiserte enhetene. De sier ingenting om styrken mot samtidig
dobbeltføring, som aldri er observert. Enhetene finnes hver dag, og den spanske omklassifiseringen
varte i over ti måneder, altså den typen hendelse utvalget uansett fanger.

## T2.5 — tellingen følger nå §2.1

Fram til v1.3.2 flagget `src/tell.py` enheter med mer enn én `psrType` over alle dokumentene i en
sone. Det er et videre kriterium enn TREFF i §2.1. Null i det videre settet gir null i
delmengden, så resultatet sto, men ingen deponert kode sjekket at de elleve spanske enhetene ikke
bærer begge typer i samme dokument.

Fra v1.4.0 teller `src/tell.py` TREFF per dokument med `src/kriterier.py` og fører
omklassifiseringer (§2.2) for seg. Kjøringen 2026-12-18 (`data/resultat-2026-12-18.txt`) gir
0 TREFF, også i ES-sensusen over 365 døgn.

## T2.6 — kriteriene for akse 4 er ikke preregistrert

T1.4 fører Amer 9 som observasjon utenfor §2.1. De tre kriteriene for konsistenstesten mellom A73
og A75 står ikke i TILLEGG-01 eller i noen annen datert fil fra før dommen. De ble fastsatt og
justert på de samme dataene som dommen bygger på: kravet om entydighet kom etter
Bełchatów-tilfellet, kravet om at gapet skal finnes fra før kom etter Solina-tilfellet, og
terskelen for vedvarenhet flyttet seg fra 57,0 til 54,7 % med A03-rettelsen i v1.3. Bare terskelen
er utledet av støy. Faktoren 1,02, båndet 90–110 % og grensen på 2 % er valgt.
