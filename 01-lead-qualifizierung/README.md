# 01 · Lead-Qualifizierung

Ein KI-Agent sortiert eingehende Kundenanfragen eines Handwerksbetriebs vor: Er ordnet sie ein, zieht die wichtigen Angaben heraus, bewertet Verkaufschancen, leitet weiter und schreibt einen Antwortentwurf. Ein Mensch gibt jede Antwort frei.

Beispielbetrieb ist die fiktive **Sonnenwerk Solar GmbH**, ein PV-Installateur im Raum Köln/Bonn/Aachen. Alle Anfragen sind erfunden.

## Das Problem

In kleinen Betrieben landet alles im selben Postfach: echte Kaufanfragen, Störungsmeldungen, Beschwerden, Bewerbungen, Lieferantenrechnungen und Spam. Jemand muss jede Nachricht lesen, einordnen, weiterleiten und beantworten. Gute Anfragen bleiben dabei liegen, und wer zuerst antwortet, bekommt oft den Auftrag.

**Beispielrechnung (Annahmen, nicht gemessen):** 40 Nachrichten pro Woche, je 4 Minuten für Lesen, Einordnen und Antworten, ergeben 2,7 Stunden pro Woche. Mit Agent bleibt je 1 Minute zum Prüfen und Freigeben, also 40 Minuten. Die Ersparnis liegt bei rund 2 Stunden pro Woche, dazu kommen schnellere Antworten auf gute Anfragen.

## Ablauf

```mermaid
flowchart LR
    A[Anfrage<br/>Formular / E-Mail] --> B[Claude<br/>strukturierte Analyse]
    B --> C[Feste Regeln im Code<br/>Einzugsgebiet · Lead-Klasse · Weiterleitung]
    C --> D[Automatische Prüfungen<br/>Belege · Preise · Signatur]
    D --> E{Mensch}
    E -->|freigeben| F[Antwort + Weiterleitung]
    E -->|verwerfen| G[manuell bearbeiten]
```

## Designentscheidungen

| Entscheidung | Warum |
|---|---|
| **Das Modell versteht die Sprache, der Code entscheidet.** Claude zieht PLZ, Eigentum und Zeitrahmen heraus. Ob jemand A-, B- oder C-Lead ist und wohin die Nachricht geht, berechnet `regeln.py`. | Nachvollziehbar, testbar, und eine neue Regel braucht keinen neuen Prompt. |
| **Strukturierte Ausgabe** mit einem Pydantic-Schema (`schema.py`) | Die API garantiert gültiges JSON mit festen Werten, also kein Parsen von Freitext. |
| **Belege:** Das Modell zitiert die Textstellen, auf die es sich stützt. Der Code prüft, ob sie wirklich im Text stehen. | Erfundene Begründungen fallen auf. |
| **Automatische Prüfungen** des Antwortentwurfs auf Preise, Signatur und Spam | Typische Fehler, die einem Betrieb schaden würden, werden markiert. |
| **Mensch in der Schleife:** Nichts wird automatisch verschickt. | Fehler kosten hier Kunden. Die Freigabe dauert Sekunden. |
| **Eskalation** bei Reklamationen, Rechtlichem, Datenschutz, Sicherheitsrisiken, Presse und Manipulationsversuchen | Für solche Fälle braucht es eine Fachperson, nicht nur eine kurze Durchsicht. |
| **Prompt-Injection-Schutz:** Der Kundentext steht als Daten in einem Block, der Block lässt sich von außen nicht schließen, und Manipulationsversuche werden eskaliert. Weil der Agent keine Werkzeuge hat, kann ein Angriff höchstens die Einstufung verfälschen. | Wer ins Kontaktformular schreibt, kann auch versuchen, den Agenten zu steuern (Testfall L16). |
| **Fallback:** Lehnt ein Modell aus Sicherheitsgründen ab, wiederholt die API die Anfrage serverseitig auf einem Ersatzmodell. Ist das passiert, steht es als Prüfhinweis im Ergebnis. | Kein stiller Ausfall. |
| **Prompt-Caching** des festen Systemprompts | Spart Eingabekosten, wenn viele Anfragen kurz hintereinander kommen. |

## Evaluation

`evaluation/testfaelle.jsonl` enthält 40 erfundene Anfragen mit Soll-Werten aus allen 7 Kategorien. Darunter sind bewusst schwierige Fälle:

- PLZ fehlt, nur der Ort steht da (L15): Das Modell darf die PLZ nicht raten.
- Mieter (L05, L09), Anfrage außerhalb des Gebiets (L04), Leistung nicht im Angebot (L09)
- Manipulationsversuch im Kontaktformular (L16), Anfrage auf Englisch (L10)
- Sicherheitsrisiko (L18), Fristsetzung mit Anwalt (L25), DSGVO-Auskunft (L38), Presse (L39)
- Phishing, Unsinnstext und Werbung (L34–L37)

Ein Test prüft außerdem, dass die Soll-Werte selbst zu den Regeln passen. So misst die Evaluation nicht gegen falsche Erwartungen.

```bash
uv run python -m evaluation.run_eval                                    # Standard: Opus 5.5, effort medium
uv run python -m evaluation.run_eval --modell claude-sonnet-5-5
uv run python -m evaluation.run_eval --modell claude-haiku-5-5 --effort low
```

Der Bericht landet in `ergebnisse/`: Trefferquote je Feld, komplett richtige Fälle, jede Abweichung, Kosten und Dauer.

### Ergebnisse

> Stand 28.10.2026, 40 Testfälle. Berichte mit jeder Abweichung in [`ergebnisse/`](ergebnisse/).

| Modell | effort | komplett richtig | Kategorie | Lead-Klasse | Eskalation | Kosten / 1.000 Anfragen | Dauer (Median) |
|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | medium | 40/40 (100 %) | 40/40 | 16/16 | 40/40 | 13,62 $ | 5,0 s |
| claude-sonnet-5-5 | medium | 40/40 (100 %) | 40/40 | 16/16 | 40/40 | 7,16 $ | 3,5 s |
| claude-haiku-5-5 | low | 38/40 (95 %) | 38/40 | 16/16 | 40/40 | 0,45 $ | 3,4 s |

Haiku verfehlt zwei Kategorien: Eine Wartungsanfrage für eine fremd gebaute Anlage (L21) wird zur Neuanfrage, eine Testnachricht (L37) zu „sonstiges“ statt Spam. Beides landet trotzdem beim Büro, Leads und Eskalationen sind nicht betroffen. Für den Alltag reicht Sonnet: gleiche Trefferquote wie Opus zum halben Preis.

## Datenschutz und Grenzen

- **Testdaten sind erfunden.** Echte Kundendaten gehören nicht ins Repo.
- **Für einen echten Einsatz:** Einen Auftragsverarbeitungsvertrag mit dem API-Anbieter abschließen, die Datenschutzerklärung anpassen und nur die nötigen Daten übergeben. Wie lange und wo die Daten verarbeitet werden, vorher mit den aktuellen Bedingungen des Anbieters abgleichen.
- **Grenzen:** Der Agent kennt nur das Firmenprofil in `firma.py`. Er sieht weder Kalender noch CRM, prüft keine Bestandskunden und versendet nichts. Die Einstufung ist eine Arbeitshilfe, keine Entscheidung. 40 Testfälle zeigen Tendenzen, keine Garantie.

## Starten

Voraussetzung: [uv](https://docs.astral.sh/uv/) und ein API-Schlüssel von [console.anthropic.com](https://console.anthropic.com).

```bash
cd 01-lead-qualifizierung
uv sync
export ANTHROPIC_API_KEY=sk-ant-...        # Windows: set ANTHROPIC_API_KEY=...
uv run streamlit run app.py                # Posteingang im Browser
uv run pytest                              # Tests, ohne API und ohne Kosten
```

Modell und Effort lassen sich in der Oberfläche oder per `LEAD_MODELL` und `LEAD_EFFORT` einstellen.

## Aufbau

```
lead_agent/
  firma.py      Firmenprofil: Leistungen, Einzugsgebiet, Textbausteine
  prompt.py     Systemprompt und Aufbau der Nutzernachricht
  schema.py     Ausgabe des Modells und Gesamtergebnis
  regeln.py     Feste Regeln und automatische Prüfungen
  agent.py      API-Aufruf, Fehlerbehandlung, Kosten
  kosten.py     Preistabelle
app.py          Weboberfläche (Streamlit) mit Freigabe
evaluation/     Testfälle, Bewertung, Evaluationslauf
tests/          Unit-Tests mit Fake-Client
```

## Nächste Schritte

- Modellvergleich laufen lassen und die Tabelle oben füllen
- Anbindung an ein echtes Postfach (IMAP oder Microsoft Graph) und Übergabe an ein CRM
- Mehr und realistischere Testfälle, zum Beispiel anonymisierte echte Anfragen mit Einwilligung
