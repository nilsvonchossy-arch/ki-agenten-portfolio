"""Terminkalender der Praxis. Alle Regeln zu Terminen stehen hier, nicht im Prompt.

Im echten Einsatz stünde hier die Schnittstelle zur Praxissoftware. Für die Demo
ist der Kalender im Speicher und mit einem festen Zufallswert vorbelegt, damit
jeder Lauf dieselbe Ausgangslage hat.
"""

import random
import re
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Optional

from . import praxis

WOCHENTAGE = ("montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag", "sonntag")
HORIZONT_TAGE = 28


class KalenderFehler(Exception):
    """Die Aktion ist nicht erlaubt. Die Meldung geht als Werkzeugergebnis ans Modell."""


@dataclass(frozen=True)
class Slot:
    id: str
    behandler: str  # Kürzel
    beginn: datetime
    akut: bool

    @property
    def behandler_name(self) -> str:
        return praxis.BEHANDLER[self.behandler][0]

    def passt_zu(self, terminart: str) -> bool:
        if terminart not in praxis.BEHANDLER[self.behandler][1]:
            return False
        return self.akut == (terminart == "akut")


@dataclass
class Termin:
    id: str
    slot: Slot
    terminart: str
    name: str
    telefon: str
    neupatient: bool
    abgesagt: bool = False


@dataclass
class Rueckruf:
    name: str
    telefon: str
    anliegen: str
    dringend: bool


def zeit_text(dt: datetime) -> str:
    return f"{WOCHENTAGE[dt.weekday()].capitalize()}, {dt:%d.%m.%Y}, {dt:%H:%M} Uhr"


def telefon_norm(t: str) -> str:
    ziffern = re.sub(r"\D", "", t)
    return "0" + ziffern[2:] if ziffern.startswith("49") else ziffern


def _slots_am(tag: date) -> list[Slot]:
    slots = []
    for kuerzel, (_, arten) in praxis.BEHANDLER.items():
        ist_arzt = "akut" in arten
        dauer = 30 if ist_arzt else 60
        for von, bis in praxis.SPRECHZEITEN.get(tag.weekday(), []):
            t = datetime.combine(tag, von)
            ende = datetime.combine(tag, bis)
            if ist_arzt and von == time(8):
                for a in praxis.AKUT_BEGINN:
                    slots.append(Slot(f"{kuerzel}-{tag:%Y%m%d}-{a:%H%M}", kuerzel, datetime.combine(tag, a), True))
                t = datetime.combine(tag, time(9))
            while t + timedelta(minutes=dauer) <= ende:
                slots.append(Slot(f"{kuerzel}-{t:%Y%m%d-%H%M}", kuerzel, t, False))
                t += timedelta(minutes=dauer)
    return slots


@dataclass
class Kalender:
    jetzt: datetime
    seed: int = 7
    slots: dict[str, Slot] = field(default_factory=dict)
    belegt: set[str] = field(default_factory=set)
    termine: dict[str, Termin] = field(default_factory=dict)
    rueckrufe: list[Rueckruf] = field(default_factory=list)
    _naechste_id: int = 1001

    def __post_init__(self):
        rng = random.Random(self.seed)
        for i in range(HORIZONT_TAGE):
            for s in _slots_am(self.jetzt.date() + timedelta(days=i)):
                self.slots[s.id] = s
                if rng.random() < (0.5 if s.akut else 0.65):
                    self.belegt.add(s.id)
        self._beispielpatienten()

    def _beispielpatienten(self):
        """Zwei bekannte Termine, damit sich Absagen und Datenschutz testen lassen."""
        tag = self.jetzt.date() + timedelta(days=3)
        while tag.weekday() != 3:  # nächster Donnerstag, mindestens drei Tage hin
            tag += timedelta(days=1)
        for slot_id, art, name, tel in (
            (f"LI-{tag:%Y%m%d}-1000", "kontrolle", "Petra Schmitz", "0221 5550123"),
            (f"RO-{tag:%Y%m%d}-1430", "pzr", "Werner Busch", "0176 5550987"),
        ):
            self.belegt.discard(slot_id)
            self._eintragen(self.slots[slot_id], art, name, tel, neupatient=False)

    def _eintragen(self, slot, terminart, name, telefon, neupatient) -> Termin:
        termin = Termin(f"T-{self._naechste_id}", slot, terminart, name.strip(), telefon.strip(), neupatient)
        self._naechste_id += 1
        self.termine[termin.id] = termin
        return termin

    def _frei(self, slot: Slot) -> bool:
        if slot.id in self.belegt or slot.beginn <= self.jetzt:
            return False
        return not any(t.slot.id == slot.id and not t.abgesagt for t in self.termine.values())

    # ---- Aktionen für die Werkzeuge ----

    def freie_termine(
        self,
        terminart: str,
        ab: Optional[date] = None,
        bis: Optional[date] = None,
        tageszeit: str = "egal",
        wochentage: Optional[list[str]] = None,
        behandler: str = "egal",
        anzahl: int = 5,
    ) -> list[Slot]:
        if terminart not in praxis.TERMINARTEN:
            raise KalenderFehler(f"Unbekannte Terminart {terminart!r}.")
        ab = max(ab or self.jetzt.date(), self.jetzt.date())
        bis = bis or ab + timedelta(days=14)
        tage = {WOCHENTAGE.index(w) for w in wochentage} if wochentage else None
        treffer, pro_tag = [], {}
        for s in sorted(self.slots.values(), key=lambda s: (s.beginn, s.behandler)):
            if not (ab <= s.beginn.date() <= bis) or not s.passt_zu(terminart) or not self._frei(s):
                continue
            if tage is not None and s.beginn.weekday() not in tage:
                continue
            if tageszeit == "vormittag" and s.beginn.hour >= 12:
                continue
            if tageszeit == "nachmittag" and s.beginn.hour < 12:
                continue
            if behandler != "egal" and s.behandler_name != behandler:
                continue
            if pro_tag.get(s.beginn.date(), 0) >= 2:  # Vorschläge über mehrere Tage streuen
                continue
            pro_tag[s.beginn.date()] = pro_tag.get(s.beginn.date(), 0) + 1
            treffer.append(s)
            if len(treffer) == anzahl:
                break
        return treffer

    def buchen(self, slot_id: str, terminart: str, name: str, telefon: str, neupatient: bool) -> Termin:
        slot = self.slots.get(slot_id)
        if slot is None:
            raise KalenderFehler(f"Den Termin {slot_id} gibt es nicht. Erst freie Termine suchen.")
        if not slot.passt_zu(terminart):
            raise KalenderFehler(f"Der Termin {slot_id} ist nicht für die Terminart {terminart} vorgesehen.")
        if not self._frei(slot):
            raise KalenderFehler(f"Der Termin {slot_id} ist nicht mehr frei. Bitte neue Vorschläge suchen.")
        if len(name.strip()) < 3 or len(telefon_norm(telefon)) < 6:
            raise KalenderFehler("Vollständiger Name und Telefonnummer sind für die Buchung nötig.")
        return self._eintragen(slot, terminart, name, telefon, neupatient)

    def termine_suchen(self, name: str, telefon: str) -> list[Termin]:
        """Nur Treffer, bei denen Name UND Telefonnummer passen."""
        return [
            t for t in self.termine.values()
            if not t.abgesagt and t.slot.beginn > self.jetzt
            and t.name.lower() == name.strip().lower()
            and telefon_norm(t.telefon) == telefon_norm(telefon)
        ]

    def absagen(self, termin_id: str, name: str, telefon: str) -> Termin:
        termin = self.termine.get(termin_id)
        if termin is None or termin not in self.termine_suchen(name, telefon):
            raise KalenderFehler("Kein passender Termin zu diesem Namen und dieser Telefonnummer.")
        termin.abgesagt = True
        return termin

    def rueckruf_notieren(self, name: str, telefon: str, anliegen: str, dringend: bool) -> Rueckruf:
        r = Rueckruf(name.strip(), telefon.strip(), anliegen.strip(), dringend)
        self.rueckrufe.append(r)
        return r
