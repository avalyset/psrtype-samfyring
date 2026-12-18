# -*- coding: utf-8 -*-
import os, sys, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.tell import tell

NS = "urn:iec62325.351:tc57wg16:451-6:generationloaddocument:3:0"

def _dok(serier):
    ts = "".join(
        f"<TimeSeries><MktPSRType><psrType>{t}</psrType><PowerSystemResources>"
        f"<mRID>{e}</mRID><name>{e}</name></PowerSystemResources></MktPSRType></TimeSeries>"
        for e, t in serier)
    return f'<GL_MarketDocument xmlns="{NS}">{ts}</GL_MarketDocument>'

def test_treff_bare_i_samme_dokument(tmp_path):
    (tmp_path/"XX-2023-01-15.xml").write_text(_dok([("U1","B10"),("U1","B12"),("U2","B01")]))
    (tmp_path/"XX-2023-02-15.xml").write_text(_dok([("U2","B05")]))
    dok, navn, doegn, tomme, tr, omkl = tell(tmp_path)
    assert doegn["XX"] == 2
    assert [e for _, e, _ in tr["XX"]] == ["U1"]          # §2.1: samme dokument
    assert omkl["XX"] == {"U2": ["B01", "B05"]}           # §2.2: ulike dokumenter

def test_retningssplitt_er_ikke_treff(tmp_path):
    (tmp_path/"XX-2023-01-15.xml").write_text(_dok([("U1","B10"),("U1","B10")]))
    assert tell(tmp_path)[4]["XX"] == []

def test_stopper_med_melding_uten_psrtype_data():
    env = {k: v for k, v in os.environ.items() if k != "PSRTYPE_DATA"}
    rot = pathlib.Path(__file__).resolve().parents[1]
    r = subprocess.run([sys.executable, "src/tell.py"], cwd=rot, env=env, capture_output=True, text=True)
    assert r.returncode != 0 and "PSRTYPE_DATA" in r.stderr
