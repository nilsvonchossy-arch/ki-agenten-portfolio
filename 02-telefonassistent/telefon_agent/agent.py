"""Ein Telefongespräch: Modell und Werkzeuge im Wechsel, bis der Assistent etwas sagt."""

import os
import time
from dataclasses import dataclass, field
from typing import Optional

import anthropic

from . import kosten, prompt, werkzeuge
from .kalender import Kalender

MODELL = os.environ.get("TELEFON_MODELL", "claude-opus-5-5")
# Am Telefon zählt die Antwortzeit. "low" reicht für Gespräche oft, die Evaluation zeigt es.
EFFORT = os.environ.get("TELEFON_EFFORT", "low")
MAX_WERKZEUGRUNDEN = 6

_MIT_FALLBACK = {"claude-opus-5-5", "claude-sonnet-5-5"}


def neuer_client() -> anthropic.Anthropic:
    """API-Client. Liest ANTHROPIC_API_KEY, ersatzweise PORTFOLIO_API_KEY.

    Manche Umgebungen (z. B. Claude Code in der Cloud) reichen ANTHROPIC_API_KEY
    nicht durch, dort lässt sich der Schlüssel unter dem zweiten Namen setzen.
    """
    schluessel = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("PORTFOLIO_API_KEY")
    return anthropic.Anthropic(api_key=schluessel)


class GespraechFehler(Exception):
    """Der Assistent kann nicht sinnvoll weitermachen. Anruf geht an einen Menschen."""


@dataclass
class Eintrag:
    rolle: str  # "anrufer", "assistent" oder "werkzeug"
    text: str
    werkzeug: Optional[str] = None
    eingabe: Optional[dict] = None
    fehler: bool = False


@dataclass
class Gespraech:
    kalender: Kalender
    client: Optional[anthropic.Anthropic] = None
    modell: str = MODELL
    effort: str = EFFORT
    messages: list = field(default_factory=list)
    protokoll: list[Eintrag] = field(default_factory=list)
    eingabe_tokens: int = 0
    ausgabe_tokens: int = 0
    kosten_usd: float = 0.0
    antwortzeiten: list[float] = field(default_factory=list)

    def __post_init__(self):
        self.client = self.client or neuer_client()
        self._werkzeuge = werkzeuge.definitionen()

    def begruessen(self) -> str:
        self.messages.append({"role": "user", "content": prompt.anruf_beginn(self.kalender.jetzt)})
        return self._antworten()

    def sagen(self, text: str) -> str:
        self.protokoll.append(Eintrag("anrufer", text))
        self.messages.append({"role": "user", "content": text})
        return self._antworten()

    def _anfrage(self):
        extra = {}
        if self.modell in _MIT_FALLBACK:
            extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}
        antwort = self.client.beta.messages.create(
            model=self.modell,
            max_tokens=16000,
            system=prompt.SYSTEM,
            tools=self._werkzeuge,
            messages=self.messages,
            output_config={"effort": self.effort},
            cache_control={"type": "ephemeral"},  # cacht das bisherige Gespräch mit
            **extra,
        )
        u = antwort.usage
        self.eingabe_tokens += u.input_tokens + (u.cache_creation_input_tokens or 0) + (u.cache_read_input_tokens or 0)
        self.ausgabe_tokens += u.output_tokens
        self.kosten_usd += kosten.kosten_usd(antwort.model, u)
        return antwort

    def _antworten(self) -> str:
        start = time.perf_counter()
        for _ in range(MAX_WERKZEUGRUNDEN + 1):
            antwort = self._anfrage()
            if antwort.stop_reason == "refusal":
                raise GespraechFehler("Das Modell hat die Antwort abgelehnt.")
            if antwort.stop_reason == "max_tokens":
                raise GespraechFehler("Die Antwort wurde abgeschnitten.")
            # Vollständigen Inhalt anhängen, auch Denkblöcke: der Verlauf bleibt unverändert.
            self.messages.append({"role": "assistant", "content": antwort.content})

            aufrufe = [b for b in antwort.content if b.type == "tool_use"]
            if not aufrufe:
                text = " ".join(b.text for b in antwort.content if b.type == "text").strip()
                if not text:
                    raise GespraechFehler("Der Assistent hat nichts gesagt.")
                self.antwortzeiten.append(time.perf_counter() - start)
                self.protokoll.append(Eintrag("assistent", text))
                return text

            ergebnisse = []
            for a in aufrufe:
                inhalt, fehler = werkzeuge.ausfuehren(self.kalender, a.name, a.input)
                self.protokoll.append(Eintrag("werkzeug", inhalt, a.name, dict(a.input), fehler))
                ergebnisse.append({"type": "tool_result", "tool_use_id": a.id, "content": inhalt, "is_error": fehler})
            self.messages.append({"role": "user", "content": ergebnisse})
        raise GespraechFehler("Zu viele Werkzeugaufrufe ohne Antwort.")
