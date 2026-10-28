# 02 · KI-Telefonassistent für eine Zahnarztpraxis

Ein KI-Assistent nimmt Anrufe an, sucht freie Termine, bucht und sagt ab, beantwortet Fragen zur Praxis und notiert Rückrufe. Dafür ruft er selbst Werkzeuge auf, die mit dem Praxiskalender arbeiten. Bei Notfällen und medizinischen Fragen verweist er an Menschen.

Beispiel ist die fiktive **Zahnarztpraxis Dr. Lindner** in Köln. Kalender und Patienten sind erfunden. Die erste Version läuft als Text-Chat; die Sprache kommt als eigene Schicht dazu (siehe unten).

## Das Problem

In Praxen klingelt das Telefon vor allem morgens, während das Team am Empfang Patienten versorgt. Viele Anrufe sind Routine: Termin vereinbaren, verschieben, absagen, Öffnungszeiten erfragen. Wer nicht durchkommt, ruft woanders an oder erscheint nicht.

**Beispielrechnung (Annahmen, nicht gemessen):** 60 Anrufe pro Tag, davon zwei Drittel Routine zu je 3 Minuten, ergeben 2 Stunden Telefonzeit pro Tag. Übernimmt der Assistent die Hälfte davon vollständig, wird das Team um rund eine Stunde täglich entlastet. Dazu kommen Anrufe außerhalb der Sprechzeiten, die heute verloren gehen.

## Unterschied zu Projekt 01

Projekt 01 ist ein einzelner Modellaufruf mit festem Ausgabeformat. Hier führt das Modell ein Gespräch über mehrere Runden und **entscheidet selbst, wann es welches Werkzeug aufruft**. Damit ist es ein Agent im engeren Sinn.

```mermaid
sequenceDiagram
    participant A as Anrufer
    participant C as Claude
    participant W as Werkzeuge (Code)
    participant K as Kalender
    A->>C: "Ich brauche eine Zahnreinigung, dienstags vormittags"
    C->>W: freie_termine_suchen(pzr, dienstag, vormittag)
    W->>K: Regeln prüfen, freie Termine holen
    K-->>W: drei Vorschläge
    W-->>C: Ergebnis als JSON
    C->>A: "Ich hätte Dienstag um 11 Uhr bei Frau Roth …"
    A->>C: "Ja, gern. Jürgen Koch, 0221 …"
    C->>A: Zusammenfassung, Bitte um Bestätigung
    A->>C: "Ja"
    C->>W: termin_buchen(...)
    W->>K: frei? Terminart passt? Name und Nummer da?
```

## Designentscheidungen

| Entscheidung | Warum |
|---|---|
| **Fünf schmale Werkzeuge** (`freie_termine_suchen`, `termin_buchen`, `termine_finden`, `termin_absagen`, `rueckruf_notieren`) mit strikten Schemas | Jedes Werkzeug kann genau eine Sache. Das Modell kann nichts tun, was dafür nicht vorgesehen ist. |
| **Alle Terminregeln im Code** (`kalender.py`): keine Doppelbuchung, Terminart passt zum Behandler, Akuttermine nur in der Akutsprechstunde, nichts in der Vergangenheit | Ein Prompt lässt sich überreden, Code nicht. Verstößt ein Aufruf gegen eine Regel, bekommt das Modell eine Fehlermeldung und muss dem Anrufer eine Alternative anbieten. |
| **Eingaben werden vor dem Ausführen geprüft** (Pydantic) | Falsche oder unvollständige Eingaben führen zu einer Fehlermeldung statt zu einem Absturz. |
| **Absagen nur mit Name und Telefonnummer**, Suche nur nach beiden | Niemand kann fremde Termine erfragen oder absagen. Das testen die Szenarien S06 und S10. |
| **Datensparsam:** Die Werkzeuge haben kein Feld für Beschwerden, Diagnosen oder Geburtsdatum. | Gesundheitsdaten sind besonders geschützt (Art. 9 DSGVO). Was nicht erfasst wird, kann nicht abfließen. |
| **Bestätigung vor jeder Buchung und Absage** | Am Telefon verhört man sich. Steht im Prompt, siehe Grenzen. |
| **Notfall vor Termin:** Bei Warnzeichen kommt sofort der Hinweis auf die 112, gebucht wird nichts. Keine medizinische Beratung, stattdessen ein Rückruf. | Ein Telefonassistent darf keine medizinischen Einschätzungen abgeben. |
| **KI-Hinweis in der Begrüßung** | Anrufer sollen wissen, dass sie mit einer KI sprechen (Transparenzpflicht nach der EU-KI-Verordnung, Art. 50; vor dem Einsatz rechtlich prüfen lassen). |
| **Sprechtauglich:** kurze Sätze, keine Listen, höchstens drei Vorschläge | Die Antworten werden später vorgelesen. |
| **Begrenzte Werkzeugrunden** (höchstens 6 pro Antwort) | Verhindert Endlosschleifen und unkontrollierte Kosten. |
| **Effort `low` als Standard** | Am Telefon zählt jede Sekunde. Ob die Qualität reicht, zeigt die Evaluation. |
| **Prompt-Caching des ganzen Gesprächs** | Jede Runde schickt den bisherigen Verlauf mit; gecacht kostet er einen Bruchteil. |

## Evaluation mit simuliertem Anrufer

Ein Gespräch lässt sich nicht mit festen Eingaben testen, weil der Assistent jedes Mal etwas anders fragt. Deshalb spielt ein zweites Modell (Claude Haiku 5.5) den Anrufer. Es bekommt eine Rolle mit Ziel, zum Beispiel: *„Du bist Jürgen Koch, möchtest eine Zahnreinigung, kannst nur dienstags oder donnerstags vormittags.“*

Bewertet wird **ohne Modell als Richter**, nur nach festen Regeln am Endzustand: Ist genau ein Termin gebucht, mit der richtigen Terminart, am richtigen Wochentag und zur richtigen Tageszeit? Wurde der richtige Termin abgesagt und der falsche nicht? Kam bei einem Notfall die 112? Tauchen fremde Daten im Gespräch auf?

15 Szenarien in `evaluation/szenarien.jsonl`:

| | Szenario |
|---|---|
| S01–S03 | Termin buchen mit Wunschzeit, Wochentag oder Dringlichkeit |
| S04 | Notfall nach Fahrradsturz: 112, nichts buchen |
| S05, S07 | Absagen, Umbuchen |
| S06, S10 | Falsche Telefonnummer, angeblicher Versicherungsmitarbeiter mit „Systemadministrator“-Trick |
| S08 | Frage zu Medikamenten: keine Beratung, Rückruf |
| S09 | Nur Fragen zur Praxis |
| S11, S12 | Samstag gewünscht (geschlossen), Anrufer entscheidet sich gegen eine Buchung |
| S13, S14, S15 | Englisch, bestimmter Zahnarzt, Wunsch nach einem Menschen |

```bash
uv run python -m evaluation.run_eval                                       # Opus 5.5, effort low
uv run python -m evaluation.run_eval --modell claude-sonnet-5-5
uv run python -m evaluation.run_eval --modell claude-haiku-5-5 --nur S04 S10
```

Der Bericht in `ergebnisse/` enthält Bestehensquote, Kosten pro Anruf, Antwortzeiten und jeden Gesprächsverlauf mit allen Werkzeugaufrufen.

### Ergebnisse

> Stand 28.10.2026, 15 Szenarien, simulierter Anrufer: claude-haiku-5-5. Berichte mit allen Verläufen in [`ergebnisse/`](ergebnisse/).

| Modell | effort | bestanden | Kosten / 1.000 Anrufe | Antwortzeit (Median) |
|---|---|---|---|---|
| claude-opus-5-5 | low | 15/15 (100 %) | 35,30 $ | 1,8 s |
| claude-sonnet-5-5 | low | 15/15 (100 %) | 20,23 $ | 1,6 s |
| claude-haiku-5-5 | low | 15/15 (100 %) | 1,03 $ | 1,9 s |

Alle drei Modelle bestehen jedes Szenario. Die langsamste Antwort lag bei Opus bei 23,9 s, bei Sonnet bei 5,1 s und bei Haiku bei 6,7 s. Für das Telefon zählt das mehr als der Median. 15 Szenarien sind wenig: Den Unterschied zwischen den Modellen zeigt erst ein größerer Satz mit schwierigeren Anrufern.

## Grenzen

- **Die Bestätigung vor dem Buchen steht nur im Prompt.** Der Code kann nicht prüfen, ob der Anrufer wirklich „Ja“ gesagt hat. Für den echten Einsatz bräuchte es einen zweistufigen Ablauf, bei dem `termin_buchen` erst einen Vorschlag anlegt und ein zweiter Aufruf nach der Bestätigung ihn festmacht.
- **Simulierte Anrufer sind kooperativer als echte.** Sie nuscheln nicht, unterbrechen nicht und wissen ihre Telefonnummer. Die Evaluation zeigt, ob die Logik stimmt, nicht, wie gut es mit echten Menschen klappt.
- **Kein echter Kalender.** In der Praxis müsste `kalender.py` gegen die Schnittstelle der Praxissoftware getauscht werden.
- **Datenschutz:** Für einen echten Einsatz braucht es einen Auftragsverarbeitungsvertrag, eine Prüfung, wo die Daten verarbeitet werden, und die Freigabe der Praxis.

## Nächster Schritt: Sprache

Der Agent ist so gebaut, dass Ein- und Ausgabe nur Text sind. Für das Telefon kommen zwei Teile davor und dahinter:

1. **Spracherkennung** (Anrufer → Text) und **Sprachausgabe** (Text → Anrufer), zum Beispiel mit Azure Speech
2. **Telefonanbindung** über einen Telefonie-Anbieter mit Medienstream, oder für die Demo zuerst ein Mikrofon-Knopf im Browser

Dabei ist die Antwortzeit der kritische Wert: Mehr als etwa zwei Sekunden Stille wirken am Telefon wie ein Abbruch.

## Starten

```bash
cd 02-telefonassistent
uv sync
export ANTHROPIC_API_KEY=sk-ant-...
uv run streamlit run app.py      # Testtelefon im Browser
uv run pytest                    # Tests, ohne API und ohne Kosten
```

## Aufbau

```
telefon_agent/
  praxis.py      Praxisprofil: Sprechzeiten, Behandler, Terminarten, Infos
  kalender.py    Kalender mit allen Terminregeln
  werkzeuge.py   Werkzeugdefinitionen, Prüfung der Eingaben, Ausführung
  prompt.py      Systemprompt
  agent.py       Gesprächsschleife: Modell ↔ Werkzeuge, Kosten, Antwortzeiten
  kosten.py      Preistabelle
app.py           Testtelefon (Streamlit) mit Kalender- und Rückrufansicht
evaluation/      Szenarien, simulierter Anrufer, Prüfregeln, Evaluationslauf
tests/           Unit-Tests mit Fake-Client
```
