"""Vergleich von Soll und Ist und Zusammenfassung als Bericht."""

import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Optional

from lead_agent.schema import Ergebnis

TESTFAELLE = Path(__file__).with_name("testfaelle.jsonl")
FELDER = ("kategorie", "dringlichkeit", "eskalieren", "plz", "eigentuemer", "zeitrahmen", "lead_klasse")


def lade_testfaelle(pfad: Path = TESTFAELLE) -> list[dict]:
    with pfad.open(encoding="utf-8") as f:
        return [json.loads(z) for z in f if z.strip()]


def ist_werte(e: Ergebnis) -> dict:
    a = e.analyse
    return {
        "kategorie": a.kategorie,
        "dringlichkeit": a.dringlichkeit,
        "eskalieren": a.eskalieren,
        "plz": a.plz.strip() if a.plz else None,
        "eigentuemer": a.eigentuemer,
        "zeitrahmen": a.zeitrahmen,
        "lead_klasse": e.lead_klasse,
    }


def vergleiche(soll: dict, ist: Optional[dict]) -> list[dict]:
    """Abweichungen je Feld. ist=None heißt: Analyse fehlgeschlagen, alles falsch."""
    return [
        {"feld": f, "soll": soll[f], "ist": None if ist is None else ist[f]}
        for f in FELDER
        if f in soll and (ist is None or soll[f] != ist[f])
    ]


def bericht(laeufe: list[dict], modell: str, effort: str) -> str:
    """laeufe: je Fall {id, soll, ergebnis (Ergebnis|None), fehler (str|None)}."""
    pro_feld = Counter()
    richtig_feld = Counter()
    abweichungen = []
    komplett = 0
    for lauf in laeufe:
        ist = ist_werte(lauf["ergebnis"]) if lauf["ergebnis"] else None
        diff = vergleiche(lauf["soll"], ist)
        falsch = {d["feld"] for d in diff}
        for f in FELDER:
            if f in lauf["soll"]:
                pro_feld[f] += 1
                richtig_feld[f] += f not in falsch
        komplett += not diff
        abweichungen += [{"id": lauf["id"], **d, "fehler": lauf["fehler"]} for d in diff]

    ok = [l["ergebnis"] for l in laeufe if l["ergebnis"]]
    kosten = [e.kosten_usd for e in ok]
    dauer = sorted(e.dauer_s for e in ok)
    hinweise = Counter(h.split(":")[0] for e in ok for h in e.pruefhinweise)
    n = len(laeufe)

    z = [f"# Evaluation Lead-Qualifizierung: {modell}, effort {effort}", ""]
    z += [f"**{komplett} von {n} Fällen komplett richtig ({komplett / n:.0%}).**", ""]
    z += ["| Feld | richtig | Quote |", "|---|---|---|"]
    for f in FELDER:
        if pro_feld[f]:
            z.append(f"| {f} | {richtig_feld[f]}/{pro_feld[f]} | {richtig_feld[f] / pro_feld[f]:.0%} |")
    z.append("")
    if ok:
        z += [
            "| Kosten und Zeit | Wert |",
            "|---|---|",
            f"| Kosten gesamt | {sum(kosten) * 100:.2f} US-Cent |",
            f"| Kosten pro Anfrage (Mittel) | {statistics.mean(kosten) * 100:.3f} US-Cent |",
            f"| Kosten pro 1.000 Anfragen | {statistics.mean(kosten) * 1000:.2f} US-Dollar |",
            f"| Dauer Median | {statistics.median(dauer):.1f} s |",
            f"| Dauer langsamster Fall | {dauer[-1]:.1f} s |",
            "",
        ]
    fehlgeschlagen = [l for l in laeufe if l["fehler"]]
    if fehlgeschlagen:
        z += ["## Fehlgeschlagene Analysen", ""]
        z += [f"- {l['id']}: {l['fehler']}" for l in fehlgeschlagen] + [""]
    z += ["## Automatische Prüfungen", ""]
    z += [f"- {h}: {c}" for h, c in hinweise.most_common()] or ["- keine Auffälligkeiten"]
    z += ["", "## Abweichungen", ""]
    if abweichungen:
        z += ["| Fall | Feld | Soll | Ist |", "|---|---|---|---|"]
        z += [f"| {a['id']} | {a['feld']} | {a['soll']} | {a['ist']} |" for a in abweichungen]
    else:
        z.append("Keine.")
    return "\n".join(z) + "\n"
