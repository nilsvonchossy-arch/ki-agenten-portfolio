"""Der Agent: ein Modellaufruf mit strukturierter Ausgabe, danach feste Regeln."""

import os
import time
from datetime import date
from typing import Optional

import anthropic

from . import kosten, prompt, regeln
from .schema import Analyse, Ergebnis

MODELL = os.environ.get("LEAD_MODELL", "claude-opus-5-5")
EFFORT = os.environ.get("LEAD_EFFORT", "medium")

# Lehnt das Modell eine Anfrage aus Sicherheitsgründen ab, wiederholt die API sie
# serverseitig auf einem Ersatzmodell. Für Haiku gibt es das nicht.
_MIT_FALLBACK = {"claude-opus-5-5", "claude-sonnet-5-5"}


def neuer_client() -> anthropic.Anthropic:
    """API-Client. Liest ANTHROPIC_API_KEY, ersatzweise PORTFOLIO_API_KEY.

    Manche Umgebungen (z. B. Claude Code in der Cloud) reichen ANTHROPIC_API_KEY
    nicht durch, dort lässt sich der Schlüssel unter dem zweiten Namen setzen.
    """
    schluessel = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("PORTFOLIO_API_KEY")
    return anthropic.Anthropic(api_key=schluessel)


class AnalyseFehler(Exception):
    """Das Modell hat keine verwertbare Analyse geliefert. Fall geht an einen Menschen."""


def analysiere(
    text: str,
    eingang: Optional[date] = None,
    kanal: str = "kontaktformular",
    client: Optional[anthropic.Anthropic] = None,
    modell: str = MODELL,
    effort: str = EFFORT,
) -> Ergebnis:
    client = client or neuer_client()
    eingang = eingang or date.today()

    extra = {}
    if modell in _MIT_FALLBACK:
        extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}

    start = time.perf_counter()
    antwort = client.beta.messages.parse(
        model=modell,
        max_tokens=16000,
        system=[{"type": "text", "text": prompt.SYSTEM, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": prompt.nutzer_nachricht(text, eingang.isoformat(), kanal)}],
        output_config={"effort": effort},
        output_format=Analyse,
        **extra,
    )
    dauer = time.perf_counter() - start

    if antwort.stop_reason == "refusal":
        raise AnalyseFehler("Das Modell hat die Analyse abgelehnt.")
    if antwort.stop_reason == "max_tokens":
        raise AnalyseFehler("Die Antwort wurde abgeschnitten.")
    analyse = antwort.parsed_output
    if analyse is None:
        raise AnalyseFehler("Die Antwort passte nicht zum Schema.")

    hinweise = regeln.pruefen(analyse, text)
    if antwort.model != modell:
        hinweise.append(f"Antwort kam vom Ersatzmodell {antwort.model}")

    return Ergebnis(
        analyse=analyse,
        im_einzugsgebiet=regeln.im_einzugsgebiet(analyse.plz),
        lead_klasse=regeln.lead_klasse(analyse),
        weiterleitung=regeln.WEITERLEITUNG[analyse.kategorie],
        pruefhinweise=hinweise,
        modell=antwort.model,
        effort=effort,
        eingabe_tokens=antwort.usage.input_tokens
        + (antwort.usage.cache_creation_input_tokens or 0)
        + (antwort.usage.cache_read_input_tokens or 0),
        ausgabe_tokens=antwort.usage.output_tokens,
        kosten_usd=kosten.kosten_usd(antwort.model, antwort.usage),
        dauer_s=round(dauer, 2),
    )
