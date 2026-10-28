# KI-Agenten-Portfolio

Praxisprojekte mit der Claude API für typische Abläufe in kleinen und mittleren Unternehmen. Jedes Projekt löst ein konkretes Problem und zeigt, wie gut die Lösung funktioniert, was sie kostet und wo ihre Grenzen liegen.

| # | Projekt | Kern | Stand |
|---|---|---|---|
| 01 | [Lead-Qualifizierung](01-lead-qualifizierung/) | Anfragen einordnen, Angaben herausziehen, Leads bewerten, Antwort vorbereiten, Mensch gibt frei | Prototyp fertig, Evaluation: Opus und Sonnet 40/40, Haiku 38/40 |
| 02 | [KI-Telefonassistent](02-telefonassistent/) | Gespräch über mehrere Runden, Termine per Werkzeugaufruf suchen, buchen und absagen, Notfälle und medizinische Fragen an Menschen | Prototyp (Text) fertig, Evaluation: alle drei Modelle 15/15, Sprache offen |
| 03 | Kunden-Onboarding | Dokumente einsammeln und auslesen, fehlende Angaben nachfordern, Kickoff vorschlagen | geplant |

## Grundsätze

1. **Erst das Geschäftsproblem, dann die Technik.** Jede README beginnt mit dem Problem und einer ehrlichen Nutzenrechnung.
2. **Messen statt behaupten.** Jedes Projekt hat einen Testdatensatz und einen Evaluationslauf mit Trefferquote, Kosten und Dauer.
3. **Das Modell versteht, der Code entscheidet.** Geschäftsregeln stehen im Code, nicht im Prompt.
4. **Ein Mensch behält die Kontrolle**, wo Fehler Kunden oder Geld kosten.
5. **Datenschutz von Anfang an:** nur erfundene Testdaten, Grenzen offen benannt.

## Technik

Python 3.11+, [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python), Pydantic, Streamlit, pytest, uv. Jedes Projekt ist eigenständig und hat eine eigene `pyproject.toml`.
