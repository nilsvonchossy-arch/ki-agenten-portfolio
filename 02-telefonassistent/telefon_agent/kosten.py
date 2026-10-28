"""Kosten pro Anfrage aus den Token-Zahlen der API."""

# US-Dollar pro Million Tokens: Eingabe, Ausgabe, Cache-Lesen (Stand Oktober 2026).
# Cache-Schreiben kostet das 1,25-Fache der Eingabe. Den Cache-Lesepreis für
# Haiku habe ich als 0,1-Faches der Eingabe angenommen; vor Gebrauch auf
# https://claude.com/pricing prüfen.
PREISE = {
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 0.20),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
}


def kosten_usd(modell: str, usage) -> float:
    if modell not in PREISE:
        return 0.0
    ein, aus, cache_lesen = PREISE[modell]
    geschrieben = getattr(usage, "cache_creation_input_tokens", None) or 0
    gelesen = getattr(usage, "cache_read_input_tokens", None) or 0
    summe = (
        usage.input_tokens * ein
        + geschrieben * ein * 1.25
        + gelesen * cache_lesen
        + usage.output_tokens * aus
    )
    return summe / 1_000_000
