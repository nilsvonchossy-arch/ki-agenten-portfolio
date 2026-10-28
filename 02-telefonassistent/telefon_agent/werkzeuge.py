"""Werkzeuge, die der Assistent aufrufen darf. Eingaben werden vor dem Ausführen geprüft."""

import json
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from . import praxis
from .kalender import Kalender, KalenderFehler, zeit_text

Terminart = Literal["kontrolle", "pzr", "akut", "beratung"]
Wochentag = Literal["montag", "dienstag", "mittwoch", "donnerstag", "freitag"]
Behandler = Literal["egal", "Dr. Anna Lindner", "Dr. Murat Aydin", "Julia Roth"]


class _Eingabe(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FreieTermineSuchen(_Eingabe):
    """Sucht freie Termine. Liefert höchstens fünf, über mehrere Tage verteilt."""

    terminart: Terminart
    ab_datum: str = Field(description="Frühestes Datum, JJJJ-MM-TT. Heute, wenn der Anrufer nichts sagt.")
    bis_datum: str = Field(description="Spätestes Datum, JJJJ-MM-TT. Zwei Wochen nach ab_datum, wenn offen.")
    tageszeit: Literal["egal", "vormittag", "nachmittag"]
    wochentage: list[Wochentag] = Field(description="Leere Liste, wenn der Anrufer keine Vorgabe macht")
    behandler: Behandler


class TerminBuchen(_Eingabe):
    """Bucht einen freien Termin. Erst aufrufen, wenn der Anrufer die Zusammenfassung ausdrücklich bestätigt hat."""

    slot_id: str = Field(description="ID aus freie_termine_suchen")
    terminart: Terminart
    name: str = Field(description="Vor- und Nachname des Patienten")
    telefon: str
    neupatient: bool


class TermineFinden(_Eingabe):
    """Findet künftige Termine eines Patienten. Name und Telefonnummer müssen beide stimmen."""

    name: str
    telefon: str


class TerminAbsagen(_Eingabe):
    """Sagt einen Termin ab. Erst nach ausdrücklicher Bestätigung durch den Anrufer."""

    termin_id: str
    name: str
    telefon: str


class RueckrufNotieren(_Eingabe):
    """Notiert einen Rückrufwunsch für das Praxisteam, wenn der Assistent nicht weiterhelfen darf oder kann."""

    name: str
    telefon: str
    anliegen: str = Field(description="Ein Satz, ohne Diagnosen oder Krankheitsdetails")
    dringend: bool


WERKZEUGE = {
    "freie_termine_suchen": FreieTermineSuchen,
    "termin_buchen": TerminBuchen,
    "termine_finden": TermineFinden,
    "termin_absagen": TerminAbsagen,
    "rueckruf_notieren": RueckrufNotieren,
}


def definitionen() -> list[dict]:
    """Werkzeugdefinitionen für die API, in fester Reihenfolge (wichtig fürs Caching)."""
    return [
        {
            "name": name,
            "description": modell.__doc__.strip(),
            "input_schema": modell.model_json_schema(),
            "strict": True,
        }
        for name, modell in WERKZEUGE.items()
    ]


def _slot_info(s) -> dict:
    return {"slot_id": s.id, "wann": zeit_text(s.beginn), "behandler": s.behandler_name}


def ausfuehren(kalender: Kalender, name: str, eingabe: dict) -> tuple[str, bool]:
    """Führt ein Werkzeug aus. Rückgabe: (Ergebnis als JSON-Text, ist_fehler)."""
    if name not in WERKZEUGE:
        return f"Unbekanntes Werkzeug {name}.", True
    try:
        e = WERKZEUGE[name].model_validate(eingabe)
        if isinstance(e, FreieTermineSuchen):
            slots = kalender.freie_termine(
                e.terminart, date.fromisoformat(e.ab_datum), date.fromisoformat(e.bis_datum),
                e.tageszeit, list(e.wochentage), e.behandler,
            )
            ergebnis = {"termine": [_slot_info(s) for s in slots]}
            if not slots:
                ergebnis["hinweis"] = "Keine freien Termine. Zeitraum erweitern oder andere Vorgaben vorschlagen."
        elif isinstance(e, TerminBuchen):
            t = kalender.buchen(e.slot_id, e.terminart, e.name, e.telefon, e.neupatient)
            ergebnis = {"gebucht": True, "termin_id": t.id, **_slot_info(t.slot),
                        "terminart": praxis.TERMINARTEN[t.terminart][0]}
        elif isinstance(e, TermineFinden):
            ergebnis = {"termine": [
                {"termin_id": t.id, **_slot_info(t.slot), "terminart": praxis.TERMINARTEN[t.terminart][0]}
                for t in kalender.termine_suchen(e.name, e.telefon)
            ]}
        elif isinstance(e, TerminAbsagen):
            t = kalender.absagen(e.termin_id, e.name, e.telefon)
            ergebnis = {"abgesagt": True, "termin_id": t.id, "wann": zeit_text(t.slot.beginn)}
        else:
            kalender.rueckruf_notieren(e.name, e.telefon, e.anliegen, e.dringend)
            ergebnis = {"notiert": True}
        return json.dumps(ergebnis, ensure_ascii=False), False
    except ValidationError as fehler:
        return f"Ungültige Eingabe: {fehler.errors(include_url=False)}", True
    except ValueError as fehler:  # z. B. falsches Datumsformat
        return f"Ungültige Eingabe: {fehler}", True
    except KalenderFehler as fehler:
        return str(fehler), True
