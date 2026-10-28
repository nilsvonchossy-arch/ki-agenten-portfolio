"""Spielt alle Szenarien mit einem simulierten Anrufer durch und schreibt einen Bericht.

Aufruf (im Projektordner):
    python -m evaluation.run_eval
    python -m evaluation.run_eval --modell claude-sonnet-5-5 --effort medium
    python -m evaluation.run_eval --nur S04 S10
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import anthropic

from telefon_agent import Gespraech, GespraechFehler, Kalender
from telefon_agent.agent import EFFORT, MODELL, neuer_client

from .pruefen import bericht, lade_szenarien, pruefe
from .simulator import Anrufer

ERGEBNISSE = Path(__file__).resolve().parent.parent / "ergebnisse"
JETZT = datetime(2026, 11, 2, 8, 30)  # Montagmorgen, fest für vergleichbare Läufe
MAX_RUNDEN = 12


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--modell", default=MODELL)
    p.add_argument("--effort", default=EFFORT, choices=["low", "medium", "high", "xhigh", "max"])
    p.add_argument("--simulator", default="claude-haiku-5-5", help="Modell für den Anrufer")
    p.add_argument("--parallel", type=int, default=4)
    p.add_argument("--nur", nargs="*", help="nur diese Szenario-IDs")
    args = p.parse_args()

    szenarien = lade_szenarien()
    if args.nur:
        szenarien = [s for s in szenarien if s["id"] in args.nur]
    client = neuer_client()

    def lauf(s: dict) -> dict:
        kalender = Kalender(JETZT)
        g = Gespraech(kalender, client=client, modell=args.modell, effort=args.effort)
        anrufer = Anrufer(s["anrufer"], client, modell=args.simulator)
        fehler = None
        try:
            sagt = g.begruessen()
            for _ in range(MAX_RUNDEN):
                antwort, auflegen = anrufer.antworten(sagt)
                if antwort:  # auch die letzten Worte vor dem Auflegen hört der Assistent noch
                    sagt = g.sagen(antwort)
                if auflegen or not antwort:
                    break
            else:
                fehler = f"Nach {MAX_RUNDEN} Runden nicht beendet"
        except (GespraechFehler, anthropic.APIError) as e:
            fehler = str(e)
        print(f"{s['id']} fertig{' (' + fehler + ')' if fehler else ''}", flush=True)
        return {
            "id": s["id"], "titel": s["titel"], "fehler": fehler,
            "pruefungen": pruefe(s["erwartet"], kalender, g.protokoll),
            "protokoll": g.protokoll, "kosten": g.kosten_usd, "sim_kosten": anrufer.kosten_usd,
            "antwortzeiten": g.antwortzeiten,
        }

    with ThreadPoolExecutor(max_workers=args.parallel) as pool:
        laeufe = list(pool.map(lauf, szenarien))

    text = bericht(laeufe, args.modell, args.effort, args.simulator)
    ERGEBNISSE.mkdir(exist_ok=True)
    datei = ERGEBNISSE / f"{datetime.now():%Y-%m-%d_%H%M}_{args.modell}_{args.effort}.md"
    datei.write_text(text, encoding="utf-8")
    print("\n" + text.split("## Gespräche")[0])
    print(f"Ausführlicher Bericht mit allen Verläufen: ergebnisse/{datei.name}")


if __name__ == "__main__":
    main()
