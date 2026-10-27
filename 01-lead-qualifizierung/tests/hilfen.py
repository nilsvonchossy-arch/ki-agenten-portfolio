from types import SimpleNamespace

from lead_agent.schema import Analyse, Ergebnis, Kontakt


def analyse(**felder) -> Analyse:
    basis = dict(
        kategorie="neuanfrage",
        zusammenfassung="Test",
        kontakt=Kontakt(name=None, email=None, telefon=None),
        plz=None,
        ort=None,
        eigentuemer="unbekannt",
        objekt="unbekannt",
        produkte=[],
        zeitrahmen="unbekannt",
        dringlichkeit="normal",
        eskalieren=False,
        eskalationsgrund=None,
        fehlende_angaben=[],
        belege=[],
        antwortentwurf="Danke. Ihr Team von Sonnenwerk Solar",
    )
    return Analyse(**{**basis, **felder})


def ergebnis(a: Analyse, lead_klasse=None, kosten=0.001, dauer=1.0) -> Ergebnis:
    return Ergebnis(
        analyse=a, im_einzugsgebiet=None, lead_klasse=lead_klasse, weiterleitung="Vertrieb",
        pruefhinweise=[], modell="claude-opus-5-5", effort="medium",
        eingabe_tokens=100, ausgabe_tokens=50, kosten_usd=kosten, dauer_s=dauer,
    )


class FakeClient:
    """Ersetzt anthropic.Anthropic in Tests und merkt sich die Anfrage."""

    def __init__(self, parsed, stop_reason="end_turn", model=None):
        self.anfragen = []
        self._antwort = dict(parsed=parsed, stop_reason=stop_reason, model=model)
        self.beta = SimpleNamespace(messages=SimpleNamespace(parse=self._parse))

    def _parse(self, **kwargs):
        self.anfragen.append(kwargs)
        return SimpleNamespace(
            parsed_output=self._antwort["parsed"],
            stop_reason=self._antwort["stop_reason"],
            model=self._antwort["model"] or kwargs["model"],
            usage=SimpleNamespace(
                input_tokens=1000, output_tokens=500,
                cache_creation_input_tokens=0, cache_read_input_tokens=2000,
            ),
        )
