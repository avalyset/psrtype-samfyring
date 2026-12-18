# -*- coding: utf-8 -*-
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.styrke import bomrate_systematisk, bomrate_tilfeldig, bomrate_andel, UTVALG

def test_tolv_utvalgsdoegn():
    assert len(UTVALG) == 12 and UTVALG[0] == 15

def test_ett_doegn_er_tolv_av_365():
    assert abs(bomrate_systematisk(1) - (1 - 12/365)) < 1e-12

def test_lengste_mellomrom_er_31_doegn():
    assert bomrate_systematisk(31) == 0.0
    assert bomrate_systematisk(30) > 0.0

def test_systematisk_er_aldri_svakere_enn_tilfeldig_her():
    for d in (1, 7, 14, 30):
        assert bomrate_systematisk(d) <= bomrate_tilfeldig(d) + 1e-12

def test_andel_er_som_i_prereg():
    assert abs(bomrate_andel(0.25) - 0.0317) < 0.0001
    assert bomrate_andel(0.50) < 0.0003
