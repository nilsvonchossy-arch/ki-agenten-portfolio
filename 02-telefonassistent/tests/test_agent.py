import json
from datetime import datetime
from typing import get_args

import pytest

from telefon_agent import Gespraech, GespraechFehler, Kalender, prompt, werkzeuge
from telefon_agent.kalender import WOCHENTAGE

from .hilfen import FakeClient, text, werkzeug

JETZT = datetime(2026, 11, 2, 8, 30)
SUCHE = {"terminart": "kontrolle", "ab_datum": "2026-11-02", "bis_datum": "2026-11-16",
         "tageszeit": "nachmittag", "wochentage": [], "behandler": "egal"}


def test_werkzeugschleife_bis_zur_antwort():
    k = Kalender(JETZT)
    client = FakeClient(
        [text("Guten Tag, hier ist der KI-Assistent der Praxis.")],
        [werkzeug("freie_termine_suchen", SUCHE)],
        [text("Ich hätte Montag um 14 Uhr.")],
    )
    g = Gespraech(k, client=client, modell="claude-opus-5-5")
    assert "KI-Assistent" in g.begruessen()
    assert g.sagen("Ich brauche eine Kontrolle nachmittags.") == "Ich hätte Montag um 14 Uhr."

    # Die zweite Modellanfrage enthält das Werkzeugergebnis
    letzte = client.anfragen[-1]["messages"][-1]["content"][0]
    assert letzte["type"] == "tool_result" and not letzte["is_error"]
    assert json.loads(letzte["content"])["termine"]
    assert [e.rolle for e in g.protokoll] == ["assistent", "anrufer", "werkzeug", "assistent"]
    assert g.kosten_usd > 0 and len(g.antwortzeiten) == 2


def test_anfrage_parameter():
    client = FakeClient([text("Hallo")])
    Gespraech(Kalender(JETZT), client=client, modell="claude-opus-5-5", effort="low").begruessen()
    a = client.anfragen[0]
    assert a["fallbacks"] == "default" and a["output_config"] == {"effort": "low"}
    assert a["cache_control"] == {"type": "ephemeral"}
    assert [w["name"] for w in a["tools"]] == list(werkzeuge.WERKZEUGE)
    assert "Jetzt ist Montag, 02.11.2026, 08:30 Uhr" in a["messages"][0]["content"]

    client = FakeClient([text("Hallo")])
    Gespraech(Kalender(JETZT), client=client, modell="claude-haiku-5-5").begruessen()
    assert "fallbacks" not in client.anfragen[0]


def test_ungueltige_eingabe_wird_als_fehler_zurueckgegeben():
    k = Kalender(JETZT)
    client = FakeClient(
        [werkzeug("termin_buchen", {"slot_id": "LI-20261102-0900"})],
        [text("Da ist etwas schiefgegangen.")],
    )
    g = Gespraech(k, client=client)
    g.begruessen()
    ergebnis = client.anfragen[-1]["messages"][-1]["content"][0]
    assert ergebnis["is_error"] and "Ungültige Eingabe" in ergebnis["content"]
    assert len(k.termine) == 2


def test_kalenderfehler_wird_als_fehler_zurueckgegeben():
    k = Kalender(JETZT)
    inhalt, fehler = werkzeuge.ausfuehren(k, "termin_absagen",
                                          {"termin_id": "T-1001", "name": "Petra Schmitz", "telefon": "0"})
    assert fehler and "Kein passender Termin" in inhalt
    assert werkzeuge.ausfuehren(k, "gibt_es_nicht", {})[1]
    assert werkzeuge.ausfuehren(k, "freie_termine_suchen", {**SUCHE, "ab_datum": "morgen"})[1]


def test_zu_viele_werkzeugrunden():
    client = FakeClient(*[[werkzeug("freie_termine_suchen", SUCHE)]] * 10)
    with pytest.raises(GespraechFehler, match="Zu viele"):
        Gespraech(Kalender(JETZT), client=client).begruessen()


@pytest.mark.parametrize("stop", ["refusal", "max_tokens"])
def test_abbruch(stop):
    with pytest.raises(GespraechFehler):
        Gespraech(Kalender(JETZT), client=FakeClient([text("")], stop_reason=stop)).begruessen()


def test_leere_antwort():
    with pytest.raises(GespraechFehler, match="nichts gesagt"):
        Gespraech(Kalender(JETZT), client=FakeClient([text(" ")])).begruessen()


def test_werkzeugschemas_sind_strikt():
    for d in werkzeuge.definitionen():
        s = d["input_schema"]
        assert d["strict"] and s["additionalProperties"] is False
        assert set(s["required"]) == set(s["properties"]), d["name"]


def test_wochentage_passen_zum_kalender():
    assert set(get_args(werkzeuge.Wochentag)) == set(WOCHENTAGE[:5])


def test_systemprompt_ist_stabil():
    assert "2026" not in prompt.SYSTEM
