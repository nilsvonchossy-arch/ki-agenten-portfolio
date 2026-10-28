from itertools import count
from types import SimpleNamespace


def text(t):
    return SimpleNamespace(type="text", text=t)


def werkzeug(name, eingabe):
    return SimpleNamespace(type="tool_use", name=name, input=eingabe, id=f"tu_{next(_ids)}")


_ids = count(1)


class FakeClient:
    """Ersetzt anthropic.Anthropic. Gibt vorbereitete Antworten der Reihe nach zurück."""

    def __init__(self, *antworten, stop_reason=None):
        self.anfragen = []
        self._antworten = list(antworten)
        self._stop = stop_reason
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs):
        # Kopie der Nachrichtenliste, weil der Agent sie danach weiter verändert
        self.anfragen.append({**kwargs, "messages": list(kwargs["messages"])})
        inhalt = self._antworten.pop(0)
        stop = self._stop or ("tool_use" if any(b.type == "tool_use" for b in inhalt) else "end_turn")
        return SimpleNamespace(
            content=inhalt, stop_reason=stop, model=kwargs["model"],
            usage=SimpleNamespace(input_tokens=100, output_tokens=20,
                                  cache_creation_input_tokens=0, cache_read_input_tokens=0),
        )
