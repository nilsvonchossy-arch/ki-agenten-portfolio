"""Posteingang mit Freigabe. Start: streamlit run app.py"""

import json
from datetime import date, datetime
from pathlib import Path

import anthropic
import streamlit as st

from evaluation.bewerten import lade_testfaelle
from lead_agent import AnalyseFehler, analysiere
from lead_agent.agent import EFFORT, MODELL

FREIGABEN = Path(__file__).parent / "ergebnisse" / "freigaben.jsonl"
MODELLE = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
KLASSE = {"A": "A: sofort anrufen", "B": "B: nachfassen", "C": "C: niedrige Priorität"}

st.set_page_config(page_title="Lead-Qualifizierung", page_icon="📨", layout="wide")
st.title("📨 Posteingang Sonnenwerk Solar")
st.caption("Fiktiver Betrieb, erfundene Anfragen. Nichts wird automatisch verschickt.")

beispiele = {f"{f['id']}: {f['text'][:60]}…": f for f in lade_testfaelle()}

with st.sidebar:
    st.header("Einstellungen")
    modell = st.selectbox("Modell", MODELLE, index=MODELLE.index(MODELL) if MODELL in MODELLE else 0)
    effort = st.select_slider("Effort", ["low", "medium", "high"], value=EFFORT if EFFORT in ("low", "medium", "high") else "medium")
    st.divider()
    wahl = st.selectbox("Beispielanfrage laden", ["(eigene Anfrage)"] + list(beispiele))

fall = beispiele.get(wahl)
links, rechts = st.columns([2, 3])

with links:
    text = st.text_area("Anfrage", value=fall["text"] if fall else "", height=320)
    c1, c2 = st.columns(2)
    eingang = c1.date_input("Eingang", value=date.fromisoformat(fall["eingang"]) if fall else date.today())
    kanal = c2.selectbox("Kanal", ["kontaktformular", "email"], index=1 if fall and fall["kanal"] == "email" else 0)
    if st.button("Analysieren", type="primary", disabled=not text.strip()):
        with st.spinner("Analysiere …"):
            try:
                st.session_state.ergebnis = analysiere(text, eingang, kanal, modell=modell, effort=effort)
                st.session_state.text = text
            except AnalyseFehler as e:
                st.session_state.ergebnis = None
                st.error(f"{e} Bitte manuell bearbeiten.")
            except anthropic.AuthenticationError:
                st.error("Der API-Schlüssel ist ungültig.")
            except TypeError as e:
                # Das SDK meldet fehlende Zugangsdaten erst beim Aufruf, als TypeError.
                st.error(f"Keine Zugangsdaten für die Claude API gefunden. ANTHROPIC_API_KEY oder PORTFOLIO_API_KEY setzen. ({e})")
            except anthropic.APIError as e:
                st.error(f"API-Fehler: {e}")

with rechts:
    e = st.session_state.get("ergebnis")
    if e and st.session_state.get("text") == text:
        a = e.analyse
        if a.eskalieren:
            st.error(f"**Eskalation:** {a.eskalationsgrund or 'ohne Begründung'}")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Kategorie", a.kategorie)
        k2.metric("Weiterleitung", e.weiterleitung)
        k3.metric("Dringlichkeit", a.dringlichkeit)
        k4.metric("Lead-Klasse", e.lead_klasse or "–")
        if e.lead_klasse:
            st.caption(KLASSE[e.lead_klasse] + " · Regel im Code, nicht vom Modell")
        st.write(a.zusammenfassung)

        with st.expander("Erkannte Angaben", expanded=a.kategorie == "neuanfrage"):
            gebiet = {True: "ja", False: "nein", None: "unbekannt"}[e.im_einzugsgebiet]
            st.table({
                "Name": a.kontakt.name, "E-Mail": a.kontakt.email, "Telefon": a.kontakt.telefon,
                "PLZ / Ort": f"{a.plz or '–'} {a.ort or ''}", "Im Einzugsgebiet": gebiet,
                "Eigentümer": a.eigentuemer, "Objekt": a.objekt,
                "Produkte": ", ".join(a.produkte) or "–", "Zeitrahmen": a.zeitrahmen,
            })
            if a.fehlende_angaben:
                st.write("**Fehlt noch:** " + ", ".join(a.fehlende_angaben))
        with st.expander("Belege aus der Anfrage"):
            for b in a.belege:
                st.markdown(f"> {b}")
        for h in e.pruefhinweise:
            st.warning(h)

        if a.antwortentwurf:
            entwurf = st.text_area("Antwortentwurf (bearbeitbar)", value=a.antwortentwurf, height=220)
            f1, f2 = st.columns(2)
            if f1.button("✅ Freigeben"):
                FREIGABEN.parent.mkdir(exist_ok=True)
                with FREIGABEN.open("a", encoding="utf-8") as f:
                    f.write(json.dumps({
                        "zeit": datetime.now().isoformat(timespec="seconds"),
                        "kategorie": a.kategorie, "weiterleitung": e.weiterleitung,
                        "geaendert": entwurf != a.antwortentwurf, "antwort": entwurf,
                    }, ensure_ascii=False) + "\n")
                st.success("Freigegeben. (Versand ist in der Demo nur simuliert.)")
            if f2.button("🗑️ Verwerfen"):
                st.session_state.ergebnis = None
                st.rerun()

        st.caption(
            f"{e.modell} · effort {e.effort} · {e.eingabe_tokens} + {e.ausgabe_tokens} Tokens · "
            f"{e.kosten_usd * 100:.3f} US-Cent · {e.dauer_s:.1f} s"
        )
        if fall and fall["text"] == text:
            with st.expander("Soll-Werte aus dem Testdatensatz"):
                st.json(fall["soll"])
    else:
        st.info("Anfrage links eingeben oder ein Beispiel laden, dann „Analysieren“.")
