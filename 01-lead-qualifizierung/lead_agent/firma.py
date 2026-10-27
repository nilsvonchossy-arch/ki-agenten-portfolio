"""Firmenprofil des fiktiven Beispielbetriebs.

Alles, was der Agent über die Firma wissen darf, steht hier. Was hier nicht
steht, darf er Kunden gegenüber nicht behaupten.
"""

NAME = "Sonnenwerk Solar GmbH"
SIGNATUR = "Ihr Team von Sonnenwerk Solar"

# PLZ-Leitbereiche (erste zwei Ziffern), in denen der Betrieb installiert.
EINZUGSGEBIET = ("50", "51", "52", "53")
EINZUGSGEBIET_TEXT = "PLZ 50000 bis 53999 (Raum Köln, Bonn, Aachen)"

LEISTUNGEN = (
    "Photovoltaik-Anlagen für Ein- und Mehrfamilienhäuser und Gewerbe",
    "Batteriespeicher (neu und als Nachrüstung)",
    "Wallboxen",
    "Wartung und Störungsbehebung für Anlagen, die wir installiert haben",
)

NICHT_IM_ANGEBOT = (
    "Balkonkraftwerke",
    "Wärmepumpen",
    "Dachsanierung",
    "Wartung von Anlagen anderer Installateure",
)

SICHERHEITSHINWEIS = (
    "Bitte berühren Sie die Anlage nicht. Bei Rauch, Funken oder Brandgeruch "
    "rufen Sie sofort die Feuerwehr unter 112."
)

PROFIL = f"""\
Firma: {NAME}, Installationsbetrieb für Solartechnik.
Einzugsgebiet: {EINZUGSGEBIET_TEXT}. Außerhalb installieren wir nicht.
Leistungen: {"; ".join(LEISTUNGEN)}.
Nicht im Angebot: {"; ".join(NICHT_IM_ANGEBOT)}.
Ablauf bei Neukunden: Der Vertrieb meldet sich und vereinbart eine Beratung vor Ort. Erst danach gibt es ein Angebot.
Sicherheitshinweis (wörtlich übernehmen, wenn ein Sicherheitsrisiko geschildert wird): "{SICHERHEITSHINWEIS}"
Signatur für Antworten: "{SIGNATUR}"
"""
