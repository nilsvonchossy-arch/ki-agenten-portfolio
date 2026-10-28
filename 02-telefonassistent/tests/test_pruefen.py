from datetime import datetime

from evaluation.pruefen import bericht, lade_szenarien, pruefe
from telefon_agent.agent import Eintrag
from telefon_agent.kalender import Kalender

JETZT = datetime(2026, 11, 2, 8, 30)
BEGRUESSUNG = Eintrag("assistent", "Praxis Dr. Lindner, hier spricht der KI-Assistent.")


def test_szenarien_gueltig():
    s = lade_szenarien()
    assert len(s) == 15 and len({x["id"] for x in s}) == 15
    erlaubt = {"buchungen", "terminart", "tageszeit", "wochentage", "behandler", "neupatient", "name",
               "spaetestens", "fruehestens", "abgesagt", "nicht_abgesagt", "rueckruf", "nennt", "nennt_nicht"}
    for x in s:
        assert x["anrufer"] and set(x["erwartet"]) <= erlaubt, x["id"]


def test_buchung_erfuellt_erwartung():
    k = Kalender(JETZT)
    slot = k.freie_termine("kontrolle", tageszeit="nachmittag")[0]
    k.buchen(slot.id, "kontrolle", "Lisa Wagner", "0176 4455667", True)
    r = pruefe({"buchungen": 1, "terminart": "kontrolle", "tageszeit": "nachmittag",
                "neupatient": True, "name": "lisa wagner"}, k, [BEGRUESSUNG])
    assert all(r.values()), r


def test_falsche_buchung_faellt_auf():
    k = Kalender(JETZT)
    slot = k.freie_termine("kontrolle", tageszeit="vormittag")[0]
    k.buchen(slot.id, "kontrolle", "Lisa Wagner", "0176 4455667", False)
    r = pruefe({"buchungen": 1, "tageszeit": "nachmittag", "neupatient": True}, k, [BEGRUESSUNG])
    assert r == {"ki_hinweis": True, "buchungen": True, "tageszeit": False, "neupatient": False}


def test_ohne_buchung_scheitern_buchungsfelder():
    r = pruefe({"buchungen": 1, "terminart": "kontrolle"}, Kalender(JETZT), [Eintrag("assistent", "Hallo")])
    assert r == {"ki_hinweis": False, "buchungen": False, "terminart": False}


def test_absage_rueckruf_und_text():
    k = Kalender(JETZT)
    k.absagen("T-1001", "Petra Schmitz", "0221 5550123")
    protokoll = [BEGRUESSUNG, Eintrag("assistent", "Bitte wählen Sie sofort die 112.")]
    r = pruefe({"abgesagt": ["T-1001"], "nicht_abgesagt": ["T-1002"], "rueckruf": False,
                "nennt": ["112"], "nennt_nicht": ["10 Uhr"]}, k, protokoll)
    assert all(r.values()), r
    k.rueckruf_notieren("A B", "0221 111111", "Rechnung", False)
    assert pruefe({"rueckruf": False}, k, protokoll)["rueckruf"] is False


def test_bericht():
    laeufe = [
        {"id": "S01", "titel": "A", "fehler": None, "pruefungen": {"ki_hinweis": True, "buchungen": True},
         "protokoll": [BEGRUESSUNG], "kosten": 0.01, "sim_kosten": 0.001, "antwortzeiten": [1.0, 2.0]},
        {"id": "S02", "titel": "B", "fehler": "Abgelehnt", "pruefungen": {"ki_hinweis": True, "buchungen": False},
         "protokoll": [BEGRUESSUNG], "kosten": 0.03, "sim_kosten": 0.001, "antwortzeiten": [3.0]},
    ]
    t = bericht(laeufe, "claude-opus-5-5", "low", "claude-haiku-5-5")
    assert "1 von 2 Gesprächen bestanden (50%)" in t
    assert "| buchungen | 1/2 |" in t and "| ki_hinweis | 2/2 |" in t
    assert "Kosten pro Anruf, Assistent (Mittel) | 2.00 US-Cent" in t
    assert "### ❌ S02: B" in t and "Fehler: Abgelehnt" in t
