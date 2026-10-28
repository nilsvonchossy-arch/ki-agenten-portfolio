"""Lässt alle Testfälle durch den Agenten laufen und schreibt einen Bericht.

Aufruf (im Projektordner):
    python -m evaluation.run_eval
    python -m evaluation.run_eval --modell claude-haiku-5-5 --effort low
    python -m evaluation.run_eval --nur L01 L16
"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from pathlib import Path

import anthropic

from lead_agent import AnalyseFehler, analysiere
from lead_agent.agent import EFFORT, MODELL, neuer_client

from .bewerten import bericht, lade_testfaelle

ERGEBNISSE = Path(__file__).resolve().parent.parent / "ergebnisse"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--modell", default=MODELL)
    p.add_argument("--effort", default=EFFORT, choices=["low", "medium", "high", "xhigh", "max"])
    p.add_argument("--parallel", type=int, default=4)
    p.add_argument("--nur", nargs="*", help="nur diese Fall-IDs")
    args = p.parse_args()

    faelle = lade_testfaelle()
    if args.nur:
        faelle = [f for f in faelle if f["id"] in args.nur]
    client = neuer_client()

    def lauf(fall: dict) -> dict:
        try:
            e = analysiere(
                fall["text"],
                eingang=date.fromisoformat(fall["eingang"]),
                kanal=fall["kanal"],
                client=client,
                modell=args.modell,
                effort=args.effort,
            )
            print(f"{fall['id']} fertig", flush=True)
            return {"id": fall["id"], "soll": fall["soll"], "ergebnis": e, "fehler": None}
        except (AnalyseFehler, anthropic.APIError) as fehler:
            print(f"{fall['id']} FEHLER: {fehler}", flush=True)
            return {"id": fall["id"], "soll": fall["soll"], "ergebnis": None, "fehler": str(fehler)}

    with ThreadPoolExecutor(max_workers=args.parallel) as pool:
        laeufe = list(pool.map(lauf, faelle))

    text = bericht(laeufe, args.modell, args.effort)
    ERGEBNISSE.mkdir(exist_ok=True)
    stamm = f"{datetime.now():%Y-%m-%d_%H%M}_{args.modell}_{args.effort}"
    (ERGEBNISSE / f"{stamm}.md").write_text(text, encoding="utf-8")
    with (ERGEBNISSE / f"{stamm}.jsonl").open("w", encoding="utf-8") as f:
        for l in laeufe:
            roh = l["ergebnis"].model_dump() if l["ergebnis"] else None
            f.write(json.dumps({"id": l["id"], "ergebnis": roh, "fehler": l["fehler"]}, ensure_ascii=False) + "\n")
    print("\n" + text)
    print(f"Gespeichert: ergebnisse/{stamm}.md")


if __name__ == "__main__":
    main()
