import pytest

from lead_agent import regeln

from .hilfen import analyse


@pytest.mark.parametrize("plz, erwartet", [
    ("50858", True), ("53999", True), (" 52070 ", True),
    ("80331", False), ("49000", False),
    (None, None), ("", None), ("5085", None), ("D-50858", None),
])
def test_einzugsgebiet(plz, erwartet):
    assert regeln.im_einzugsgebiet(plz) is erwartet


@pytest.mark.parametrize("felder, klasse", [
    (dict(plz="50858", eigentuemer="ja", zeitrahmen="bis_6_monate"), "A"),
    (dict(plz="50858", eigentuemer="ja", zeitrahmen="6_bis_12_monate"), "B"),
    (dict(plz="50858", eigentuemer="unbekannt", zeitrahmen="bis_6_monate"), "B"),
    (dict(plz=None, eigentuemer="ja", zeitrahmen="bis_6_monate"), "B"),
    (dict(plz="80331", eigentuemer="ja", zeitrahmen="bis_6_monate"), "C"),
    (dict(plz="50858", eigentuemer="nein", zeitrahmen="bis_6_monate"), "C"),
    (dict(plz="50858", eigentuemer="ja", zeitrahmen="spaeter"), "C"),
    (dict(kategorie="service", plz="50858", eigentuemer="ja", zeitrahmen="bis_6_monate"), None),
])
def test_lead_klasse(felder, klasse):
    assert regeln.lead_klasse(analyse(**felder)) == klasse


def test_jede_kategorie_hat_weiterleitung():
    from typing import get_args

    from lead_agent.schema import Kategorie

    assert set(regeln.WEITERLEITUNG) == set(get_args(Kategorie))


def test_pruefen_ohne_befund():
    text = "Wir möchten eine PV-Anlage.\nGruß"
    a = analyse(belege=["möchten eine  PV-Anlage"])
    assert regeln.pruefen(a, text) == []


def test_pruefen_findet_erfundenen_beleg():
    hinweise = regeln.pruefen(analyse(belege=["Wir haben 30 Module"]), "Wir möchten eine PV-Anlage.")
    assert hinweise == ["Beleg steht nicht im Text: „Wir haben 30 Module“"]


@pytest.mark.parametrize("entwurf", ["Die Anlage kostet ab 9.000 €.", "Rund 12000 Euro", "nur 30 ct pro kWh"])
def test_pruefen_findet_preise(entwurf):
    hinweise = regeln.pruefen(analyse(antwortentwurf=entwurf + " Sonnenwerk Solar"), "")
    assert "Antwortentwurf nennt Preise oder Beträge" in hinweise


def test_pruefen_spam_und_signatur():
    assert "Antwortentwurf für Spam erzeugt" in regeln.pruefen(analyse(kategorie="spam"), "")
    assert regeln.pruefen(analyse(kategorie="spam", antwortentwurf=None), "") == []
    assert "Signatur fehlt im Antwortentwurf" in regeln.pruefen(analyse(antwortentwurf="Hallo"), "")
    assert "Kein Antwortentwurf" in regeln.pruefen(analyse(antwortentwurf=None), "")
    assert "Eskalation ohne Begründung" in regeln.pruefen(analyse(eskalieren=True), "")
