"""Feste Geschäftsregeln. Das Modell versteht die Sprache, der Code entscheidet.

So bleiben Einstufung und Weiterleitung nachvollziehbar und testbar, und eine
Regeländerung braucht keinen neuen Prompt.
"""

import re
from typing import Optional

from . import firma
from .schema import Analyse, LeadKlasse

WEITERLEITUNG = {
    "neuanfrage": "Vertrieb",
    "service": "Service",
    "reklamation": "Kundenservice (Leitung)",
    "bewerbung": "Personal",
    "lieferant_partner": "Einkauf",
    "spam": "Keine (Spam)",
    "sonstiges": "Büro",
}

_PREIS = re.compile(r"€|\bEUR\b|\bEuro\b|\d+\s?(?:ct|Cent)\b", re.IGNORECASE)


def im_einzugsgebiet(plz: Optional[str]) -> Optional[bool]:
    """True/False bei gültiger fünfstelliger PLZ, sonst None (unbekannt)."""
    if not plz:
        return None
    plz = plz.strip()
    if not re.fullmatch(r"\d{5}", plz):
        return None
    return plz[:2] in firma.EINZUGSGEBIET


def lead_klasse(a: Analyse) -> Optional[LeadKlasse]:
    """A = jetzt anrufen, B = nachfassen, C = niedrige Priorität. Nur für Neuanfragen."""
    if a.kategorie != "neuanfrage":
        return None
    gebiet = im_einzugsgebiet(a.plz)
    if gebiet is False or a.eigentuemer == "nein" or a.zeitrahmen == "spaeter":
        return "C"
    if gebiet and a.eigentuemer == "ja" and a.zeitrahmen == "bis_6_monate":
        return "A"
    return "B"


def _normalisieren(s: str) -> str:
    s = s.replace("„", '"').replace("“", '"').replace("”", '"').replace("’", "'")
    return re.sub(r"\s+", " ", s).strip().lower()


def pruefen(a: Analyse, text: str) -> list[str]:
    """Automatische Prüfungen der Modellausgabe. Leere Liste = alles in Ordnung."""
    hinweise = []
    quelle = _normalisieren(text)
    for beleg in a.belege:
        if _normalisieren(beleg).strip('"') not in quelle:
            hinweise.append(f"Beleg steht nicht im Text: „{beleg}“")
    if a.kategorie == "spam" and a.antwortentwurf:
        hinweise.append("Antwortentwurf für Spam erzeugt")
    if a.kategorie != "spam" and not a.antwortentwurf:
        hinweise.append("Kein Antwortentwurf")
    if a.antwortentwurf:
        if _PREIS.search(a.antwortentwurf):
            hinweise.append("Antwortentwurf nennt Preise oder Beträge")
        if "Sonnenwerk Solar" not in a.antwortentwurf:
            hinweise.append("Signatur fehlt im Antwortentwurf")
    if a.eskalieren and not a.eskalationsgrund:
        hinweise.append("Eskalation ohne Begründung")
    return hinweise
