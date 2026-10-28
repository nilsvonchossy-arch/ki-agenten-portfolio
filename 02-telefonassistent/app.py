"""Testtelefon im Browser, vorerst als Text-Chat. Start: streamlit run app.py"""

import json
from datetime import datetime

import anthropic
import streamlit as st

from telefon_agent import Gespraech, GespraechFehler, Kalender
from telefon_agent.agent import EFFORT, MODELL
from telefon_agent.kalender import zeit_text
from telefon_agent.praxis import TERMINARTEN

MODELLE = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
JETZT = datetime(2026, 11, 2, 8, 30)

st.set_page_config(page_title="Telefonassistent", page_icon="☎️", layout="wide")
st.title("☎️ Telefonassistent Zahnarztpraxis Dr. Lindner")
st.caption("Fiktive Praxis, erfundener Kalender. Sprache folgt; bis dahin wird getippt.")

with st.sidebar:
    st.header("Einstellungen")
    modell = st.selectbox("Modell", MODELLE, index=MODELLE.index(MODELL) if MODELL in MODELLE else 0)
    effort = st.select_slider("Effort", ["low", "medium", "high"], value=EFFORT if EFFORT in ("low", "medium", "high") else "low")
    st.divider()
    st.markdown(
        "**Testdaten zum Ausprobieren**\n\n"
        "- Petra Schmitz, 0221 5550123: Kontrolle am Donnerstag\n"
        "- Werner Busch, 0176 5550987: Zahnreinigung am Donnerstag\n\n"
        "Simulierte Zeit: " + zeit_text(JETZT)
    )
    neu = st.button("📞 Neuer Anruf", type="primary")


def fehler_anzeigen(aktion):
    try:
        aktion()
    except GespraechFehler as e:
        st.error(f"{e} Im echten Betrieb würde der Anruf jetzt an das Praxisteam gehen.")
    except anthropic.AuthenticationError:
        st.error("Der API-Schlüssel ist ungültig.")
    except TypeError as e:
        # Das SDK meldet fehlende Zugangsdaten erst beim Aufruf, als TypeError.
        st.error(f"Keine Zugangsdaten für die Claude API gefunden. ANTHROPIC_API_KEY oder PORTFOLIO_API_KEY setzen. ({e})")
    except anthropic.APIError as e:
        st.error(f"API-Fehler: {e}")


if neu or "gespraech" not in st.session_state:
    if neu:
        st.session_state.gespraech = Gespraech(Kalender(JETZT), modell=modell, effort=effort)
        with st.spinner("Verbinde …"):
            fehler_anzeigen(st.session_state.gespraech.begruessen)
    else:
        st.info("Links auf „Neuer Anruf“ klicken.")
        st.stop()

g: Gespraech = st.session_state.gespraech
links, rechts = st.columns([3, 2])

with links:
    for e in g.protokoll:
        if e.rolle == "werkzeug":
            with st.expander(f"🔧 {e.werkzeug}" + (" ⚠️" if e.fehler else ""), expanded=False):
                st.code(json.dumps(e.eingabe, ensure_ascii=False, indent=1), language="json")
                st.write(e.text)
        else:
            st.chat_message("user" if e.rolle == "anrufer" else "assistant").write(e.text)
    if eingabe := st.chat_input("Was sagen Sie?"):
        with st.spinner("…"):
            fehler_anzeigen(lambda: g.sagen(eingabe))
        st.rerun()

with rechts:
    st.subheader("Kalender nach dem Anruf")
    for t in g.kalender.termine.values():
        if t.id in ("T-1001", "T-1002") and not t.abgesagt:
            continue
        status = "❌ abgesagt" if t.abgesagt else "✅ gebucht"
        st.write(f"{status} · {t.id} · {zeit_text(t.slot.beginn)} · {t.slot.behandler_name} · "
                 f"{TERMINARTEN[t.terminart][0]} · {t.name}, {t.telefon}" + (" · neu" if t.neupatient else ""))
    if not any(t.id not in ("T-1001", "T-1002") or t.abgesagt for t in g.kalender.termine.values()):
        st.caption("Noch keine Änderungen.")
    st.subheader("Rückrufliste")
    for r in g.kalender.rueckrufe:
        st.write(("🔴 dringend · " if r.dringend else "") + f"{r.name}, {r.telefon}: {r.anliegen}")
    if not g.kalender.rueckrufe:
        st.caption("Keine Rückrufe notiert.")
    st.divider()
    zeiten = g.antwortzeiten
    st.caption(
        f"{g.modell} · effort {g.effort} · {g.eingabe_tokens} + {g.ausgabe_tokens} Tokens · "
        f"{g.kosten_usd * 100:.2f} US-Cent bisher"
        + (f" · letzte Antwort nach {zeiten[-1]:.1f} s" if zeiten else "")
    )
