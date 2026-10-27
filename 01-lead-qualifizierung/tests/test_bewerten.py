from evaluation.bewerten import bericht, ist_werte, vergleiche

from .hilfen import analyse, ergebnis

SOLL = {"kategorie": "neuanfrage", "dringlichkeit": "normal", "eskalieren": False,
        "plz": "50858", "eigentuemer": "ja", "zeitrahmen": "bis_6_monate", "lead_klasse": "A"}


def test_vergleich_richtig_und_falsch():
    gut = ergebnis(analyse(plz=" 50858", eigentuemer="ja", zeitrahmen="bis_6_monate"), lead_klasse="A")
    assert vergleiche(SOLL, ist_werte(gut)) == []

    schlecht = ergebnis(analyse(plz="50858", eigentuemer="unbekannt", zeitrahmen="bis_6_monate"), lead_klasse="B")
    felder = {d["feld"] for d in vergleiche(SOLL, ist_werte(schlecht))}
    assert felder == {"eigentuemer", "lead_klasse"}


def test_fehlgeschlagene_analyse_zaehlt_als_falsch():
    assert len(vergleiche(SOLL, None)) == len(SOLL)


def test_bericht():
    gut = ergebnis(analyse(plz="50858", eigentuemer="ja", zeitrahmen="bis_6_monate"), lead_klasse="A")
    laeufe = [
        {"id": "X1", "soll": SOLL, "ergebnis": gut, "fehler": None},
        {"id": "X2", "soll": SOLL, "ergebnis": None, "fehler": "Abgelehnt"},
    ]
    text = bericht(laeufe, "claude-opus-5-5", "medium")
    assert "1 von 2 Fällen komplett richtig (50%)" in text
    assert "| kategorie | 1/2 | 50% |" in text
    assert "- X2: Abgelehnt" in text
    assert "| X2 | plz | 50858 | None |" in text
