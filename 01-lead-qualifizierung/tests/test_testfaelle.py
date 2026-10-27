"""Der Testdatensatz selbst muss stimmen, sonst misst die Evaluation Unsinn."""

from typing import get_args

from evaluation.bewerten import FELDER, lade_testfaelle
from lead_agent import regeln
from lead_agent.schema import Dringlichkeit, Eigentuemer, Kategorie, Zeitrahmen

from .hilfen import analyse

FAELLE = lade_testfaelle()
ERLAUBT = {
    "kategorie": set(get_args(Kategorie)),
    "dringlichkeit": set(get_args(Dringlichkeit)),
    "eigentuemer": set(get_args(Eigentuemer)),
    "zeitrahmen": set(get_args(Zeitrahmen)),
    "eskalieren": {True, False},
    "lead_klasse": {"A", "B", "C"},
}


def test_ids_eindeutig_und_pflichtfelder():
    assert len(FAELLE) == 40
    assert len({f["id"] for f in FAELLE}) == len(FAELLE)
    for f in FAELLE:
        assert f["text"].strip() and f["kanal"] in ("kontaktformular", "email")
        assert {"kategorie", "dringlichkeit", "eskalieren"} <= set(f["soll"])
        assert set(f["soll"]) <= set(FELDER), f["id"]


def test_soll_werte_erlaubt():
    for f in FAELLE:
        for feld, wert in f["soll"].items():
            if feld in ERLAUBT:
                assert wert in ERLAUBT[feld], (f["id"], feld, wert)


def test_neuanfragen_vollstaendig_und_lead_klasse_passt_zu_regeln():
    for f in FAELLE:
        s = f["soll"]
        if s["kategorie"] != "neuanfrage":
            assert "lead_klasse" not in s, f["id"]
            continue
        assert {"plz", "eigentuemer", "zeitrahmen", "lead_klasse"} <= set(s), f["id"]
        a = analyse(plz=s["plz"], eigentuemer=s["eigentuemer"], zeitrahmen=s["zeitrahmen"])
        assert regeln.lead_klasse(a) == s["lead_klasse"], f["id"]


def test_alle_kategorien_abgedeckt():
    assert {f["soll"]["kategorie"] for f in FAELLE} == ERLAUBT["kategorie"]
