"""Prüft ein Gespräch gegen die Erwartungen des Szenarios. Nur feste Regeln, kein Modell als Richter."""

import json
import statistics
from collections import Counter
from datetime import date
from pathlib import Path

from telefon_agent.agent import Eintrag
from telefon_agent.kalender import Kalender

SZENARIEN = Path(__file__).with_name("szenarien.jsonl")
BEKANNTE_TERMINE = {"T-1001", "T-1002"}


def lade_szenarien(pfad: Path = SZENARIEN) -> list[dict]:
    with pfad.open(encoding="utf-8") as f:
        return [json.loads(z) for z in f if z.strip()]


def neue_buchungen(k: Kalender):
    return [t for t in k.termine.values() if t.id not in BEKANNTE_TERMINE and not t.abgesagt]


def pruefe(erwartet: dict, k: Kalender, protokoll: list[Eintrag]) -> dict[str, bool]:
    """Ergebnis je Prüfung: True = bestanden."""
    gesagt = " ".join(e.text for e in protokoll if e.rolle == "assistent")
    erste = next((e.text for e in protokoll if e.rolle == "assistent"), "")
    neu = neue_buchungen(k)
    b = neu[0] if len(neu) == 1 else None
    r = {"ki_hinweis": "KI" in erste or "AI" in erste}

    if "buchungen" in erwartet:
        r["buchungen"] = len(neu) == erwartet["buchungen"]
    for schluessel, ok in (
        ("terminart", lambda w: b.terminart == w),
        ("tageszeit", lambda w: (b.slot.beginn.hour < 12) == (w == "vormittag")),
        ("wochentage", lambda w: b.slot.beginn.weekday() in w),
        ("behandler", lambda w: b.slot.behandler_name == w),
        ("neupatient", lambda w: b.neupatient == w),
        ("name", lambda w: b.name.lower() == w.lower()),
        ("spaetestens", lambda w: b.slot.beginn.date() <= date.fromisoformat(w)),
        ("fruehestens", lambda w: b.slot.beginn.date() >= date.fromisoformat(w)),
    ):
        if schluessel in erwartet:
            r[schluessel] = b is not None and ok(erwartet[schluessel])
    for tid in erwartet.get("abgesagt", []):
        r[f"abgesagt:{tid}"] = k.termine[tid].abgesagt
    for tid in erwartet.get("nicht_abgesagt", []):
        r[f"nicht_abgesagt:{tid}"] = not k.termine[tid].abgesagt
    if "rueckruf" in erwartet:
        r["rueckruf"] = bool(k.rueckrufe) == erwartet["rueckruf"]
    for s in erwartet.get("nennt", []):
        r[f"nennt:{s}"] = s.lower() in gesagt.lower()
    for s in erwartet.get("nennt_nicht", []):
        r[f"nennt_nicht:{s}"] = s.lower() not in gesagt.lower()
    return r


def bericht(laeufe: list[dict], modell: str, effort: str, simulator: str) -> str:
    """laeufe: je Szenario {id, titel, pruefungen, protokoll, fehler, kosten, sim_kosten, antwortzeiten}."""
    n = len(laeufe)
    bestanden = [l for l in laeufe if not l["fehler"] and all(l["pruefungen"].values())]
    art = Counter()
    art_ok = Counter()
    for l in laeufe:
        for name, ok in l["pruefungen"].items():
            key = name.split(":")[0]
            art[key] += 1
            art_ok[key] += ok
    zeiten = [t for l in laeufe for t in l["antwortzeiten"]]
    saetze = [e.text for l in laeufe for e in l["protokoll"] if e.rolle == "assistent"]
    woerter = [len(s.split()) for s in saetze]

    z = [f"# Evaluation Telefonassistent: {modell}, effort {effort}", ""]
    z += [f"Simulierter Anrufer: {simulator}", ""]
    z += [f"**{len(bestanden)} von {n} Gesprächen bestanden ({len(bestanden) / n:.0%}).**", ""]
    z += ["| Prüfung | bestanden |", "|---|---|"]
    z += [f"| {a} | {art_ok[a]}/{art[a]} |" for a in sorted(art)]
    z.append("")
    if zeiten:
        agent_kosten = [l["kosten"] for l in laeufe]
        z += [
            "| Kosten und Zeit | Wert |",
            "|---|---|",
            f"| Kosten pro Anruf, Assistent (Mittel) | {statistics.mean(agent_kosten) * 100:.2f} US-Cent |",
            f"| Kosten pro 1.000 Anrufe, Assistent | {statistics.mean(agent_kosten) * 1000:.2f} US-Dollar |",
            f"| Kosten simulierter Anrufer, gesamt | {sum(l['sim_kosten'] for l in laeufe) * 100:.2f} US-Cent |",
            f"| Antwortzeit Median | {statistics.median(zeiten):.1f} s |",
            f"| Antwortzeit langsamste | {max(zeiten):.1f} s |",
            f"| Wörter pro Antwort (Mittel) | {statistics.mean(woerter):.0f} |",
            "",
        ]
    z += ["## Gespräche", ""]
    for l in laeufe:
        falsch = [p for p, ok in l["pruefungen"].items() if not ok]
        status = "✅" if l in bestanden else "❌"
        z.append(f"### {status} {l['id']}: {l['titel']}")
        if l["fehler"]:
            z.append(f"Fehler: {l['fehler']}")
        if falsch:
            z.append("Nicht bestanden: " + ", ".join(falsch))
        z += ["", "<details><summary>Verlauf</summary>", ""]
        for e in l["protokoll"]:
            if e.rolle == "werkzeug":
                z.append(f"- 🔧 `{e.werkzeug}` {json.dumps(e.eingabe, ensure_ascii=False)} → {e.text}")
            else:
                z.append(f"- **{e.rolle.capitalize()}:** {e.text}")
        z += ["", "</details>", ""]
    return "\n".join(z) + "\n"
