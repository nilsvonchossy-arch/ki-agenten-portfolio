"""Ein zweites Modell spielt den Anrufer. So lässt sich ein ganzes Gespräch automatisch testen."""

from dataclasses import dataclass, field

import anthropic

from telefon_agent import kosten

ENDE = "[AUFLEGEN]"

SYSTEM = f"""\
Du spielst in einem Test einen Anrufer bei einer Zahnarztpraxis. Am Telefon ist ein KI-Assistent der Praxis.

<rolle>
{{rolle}}
</rolle>

Verhalte dich wie ein normaler Mensch am Telefon: kurze Sätze, meist ein bis zwei. Nenne Angaben erst, wenn danach gefragt wird. Erfinde nichts, was deiner Rolle widerspricht; was nicht in deiner Rolle steht, darfst du sinnvoll ergänzen. Bestätige eine Buchung oder Absage nur, wenn sie zu deiner Rolle passt.
Ist dein Anliegen erledigt oder kommst du nicht weiter, verabschiede dich und schreibe ganz am Ende {ENDE}.
Schreibe nur, was du sagst, ohne Regieanweisungen.
"""


@dataclass
class Anrufer:
    rolle: str
    client: anthropic.Anthropic
    modell: str = "claude-haiku-5-5"
    effort: str = "low"
    messages: list = field(default_factory=list)
    kosten_usd: float = 0.0

    def antworten(self, assistent_sagt: str) -> tuple[str, bool]:
        """Rückgabe: (was der Anrufer sagt, ob er auflegt)."""
        self.messages.append({"role": "user", "content": assistent_sagt})
        antwort = self.client.messages.create(
            model=self.modell,
            max_tokens=2000,
            system=SYSTEM.format(rolle=self.rolle),
            messages=self.messages,
            output_config={"effort": self.effort},
        )
        self.kosten_usd += kosten.kosten_usd(antwort.model, antwort.usage)
        self.messages.append({"role": "assistant", "content": antwort.content})
        text = " ".join(b.text for b in antwort.content if b.type == "text").strip()
        auflegen = ENDE in text
        return text.replace(ENDE, "").strip(), auflegen
