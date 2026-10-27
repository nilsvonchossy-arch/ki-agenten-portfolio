"""Datenmodelle: was das Modell liefert und was der Code daraus macht."""

from typing import Literal, Optional

from pydantic import BaseModel, Field

Kategorie = Literal[
    "neuanfrage", "service", "reklamation", "bewerbung", "lieferant_partner", "spam", "sonstiges"
]
Eigentuemer = Literal["ja", "nein", "unbekannt"]
Objekt = Literal["einfamilienhaus", "mehrfamilienhaus", "gewerbe", "sonstiges", "unbekannt"]
Produkt = Literal["pv_anlage", "batteriespeicher", "wallbox"]
Zeitrahmen = Literal["bis_6_monate", "6_bis_12_monate", "spaeter", "unbekannt"]
Dringlichkeit = Literal["hoch", "normal", "niedrig"]
LeadKlasse = Literal["A", "B", "C"]


class Kontakt(BaseModel):
    name: Optional[str] = Field(description="Name wie in der Anfrage, sonst null")
    email: Optional[str] = Field(description="E-Mail-Adresse, sonst null")
    telefon: Optional[str] = Field(description="Telefonnummer, sonst null")


class Analyse(BaseModel):
    """Ausgabe des Modells. Jedes Feld nur aus dem Anfragetext, nichts erfinden."""

    kategorie: Kategorie
    zusammenfassung: str = Field(description="Ein bis zwei Sätze, nur Fakten aus der Anfrage")
    kontakt: Kontakt
    plz: Optional[str] = Field(description="Postleitzahl des Objekts, fünfstellig, sonst null")
    ort: Optional[str]
    eigentuemer: Eigentuemer
    objekt: Objekt
    produkte: list[Produkt] = Field(description="Produkte, nach denen gefragt wird")
    zeitrahmen: Zeitrahmen
    dringlichkeit: Dringlichkeit
    eskalieren: bool
    eskalationsgrund: Optional[str] = Field(description="Kurz, nur wenn eskalieren wahr ist")
    fehlende_angaben: list[str] = Field(description="Angaben, die der Vertrieb noch braucht")
    belege: list[str] = Field(
        description="Zwei bis vier wörtliche Zitate aus der Anfrage, die Kategorie und Einstufung stützen"
    )
    antwortentwurf: Optional[str] = Field(description="Antwort an den Absender, bei Spam null")


class Ergebnis(BaseModel):
    """Analyse plus die Felder, die der Code nach festen Regeln berechnet."""

    analyse: Analyse
    im_einzugsgebiet: Optional[bool]
    lead_klasse: Optional[LeadKlasse]
    weiterleitung: str
    pruefhinweise: list[str] = Field(description="Ergebnisse der automatischen Prüfungen")
    modell: str
    effort: str
    eingabe_tokens: int
    ausgabe_tokens: int
    kosten_usd: float
    dauer_s: float
