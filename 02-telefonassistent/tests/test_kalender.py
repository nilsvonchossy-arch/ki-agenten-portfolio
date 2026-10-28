from datetime import date, datetime

import pytest

from telefon_agent.kalender import Kalender, KalenderFehler, telefon_norm

JETZT = datetime(2026, 11, 2, 8, 30)  # Montag


@pytest.fixture
def k():
    return Kalender(JETZT)


def test_gleiche_ausgangslage_bei_gleichem_seed():
    assert Kalender(JETZT).belegt == Kalender(JETZT).belegt


def test_keine_termine_am_wochenende_oder_in_der_vergangenheit(k):
    for s in k.freie_termine("kontrolle", anzahl=500, bis=date(2026, 11, 30)):
        assert s.beginn.weekday() < 5 and s.beginn > JETZT


def test_terminart_passt_zu_slot(k):
    akut = k.freie_termine("akut", anzahl=50)
    assert akut and all(s.akut and s.beginn.hour == 8 for s in akut)
    assert all(s.behandler == "RO" for s in k.freie_termine("pzr", anzahl=50))
    assert all(not s.akut and s.behandler != "RO" for s in k.freie_termine("beratung", anzahl=50))


def test_filter(k):
    for s in k.freie_termine("kontrolle", tageszeit="nachmittag", wochentage=["freitag"], anzahl=10):
        assert s.beginn.weekday() == 4 and s.beginn.hour >= 12
    for s in k.freie_termine("kontrolle", behandler="Dr. Murat Aydin", anzahl=10):
        assert s.behandler == "AY"


def test_hoechstens_zwei_vorschlaege_pro_tag(k):
    tage = [s.beginn.date() for s in k.freie_termine("kontrolle", anzahl=10)]
    assert max(tage.count(t) for t in tage) <= 2


def test_buchen_und_doppelbuchung(k):
    slot = k.freie_termine("kontrolle")[0]
    t = k.buchen(slot.id, "kontrolle", "Lisa Wagner", "0176 4455667", True)
    assert t.id == "T-1003" and not k._frei(slot)
    with pytest.raises(KalenderFehler, match="nicht mehr frei"):
        k.buchen(slot.id, "kontrolle", "Max Muster", "0221 111111", False)


@pytest.mark.parametrize("slot_id, art, name, tel, meldung", [
    ("XX-20261103-0900", "kontrolle", "Lisa Wagner", "0176 4455667", "gibt es nicht"),
    (None, "pzr", "Lisa Wagner", "0176 4455667", "nicht für die Terminart"),
    (None, "kontrolle", "Li", "0176 4455667", "Name und Telefonnummer"),
    (None, "kontrolle", "Lisa Wagner", "12", "Name und Telefonnummer"),
])
def test_buchen_abgelehnt(k, slot_id, art, name, tel, meldung):
    slot_id = slot_id or k.freie_termine("kontrolle")[0].id
    with pytest.raises(KalenderFehler, match=meldung):
        k.buchen(slot_id, art, name, tel, False)


def test_belegter_slot_nicht_buchbar(k):
    belegt = sorted(i for i in k.belegt if k.slots[i].beginn > JETZT and not k.slots[i].akut and i.startswith("LI"))[0]
    with pytest.raises(KalenderFehler, match="nicht mehr frei"):
        k.buchen(belegt, "kontrolle", "Lisa Wagner", "0176 4455667", False)


def test_telefonnummern_normalisieren():
    assert telefon_norm("+49 221 5550123") == telefon_norm("0221/555 01 23") == "02215550123"


def test_termine_nur_mit_name_und_telefon(k):
    assert [t.id for t in k.termine_suchen("petra schmitz", "+49 221 5550123")] == ["T-1001"]
    assert k.termine_suchen("Petra Schmitz", "0221 9999999") == []
    assert k.termine_suchen("Petra Meier", "0221 5550123") == []


def test_absagen(k):
    with pytest.raises(KalenderFehler):
        k.absagen("T-1001", "Petra Schmitz", "0221 9999999")
    assert not k.termine["T-1001"].abgesagt
    k.absagen("T-1001", "Petra Schmitz", "0221 5550123")
    assert k.termine["T-1001"].abgesagt
    # Der frei gewordene Termin ist wieder buchbar
    assert k._frei(k.termine["T-1001"].slot)
