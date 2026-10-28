"""Praxisprofil der fiktiven Beispielpraxis. Was hier nicht steht, weiß der Assistent nicht."""

from datetime import time

NAME = "Zahnarztpraxis Dr. Lindner"
ADRESSE = "Venloer Straße 210, 50823 Köln"

# Wochentag (0 = Montag) -> Sprechzeiten als (von, bis)-Blöcke
SPRECHZEITEN = {
    0: [(time(8), time(12, 30)), (time(13, 30), time(18))],
    1: [(time(8), time(12, 30)), (time(13, 30), time(18))],
    2: [(time(8), time(13))],
    3: [(time(8), time(12, 30)), (time(13, 30), time(18))],
    4: [(time(8), time(14))],
}
SPRECHZEITEN_TEXT = (
    "Montag, Dienstag und Donnerstag 8 bis 12:30 und 13:30 bis 18 Uhr, "
    "Mittwoch 8 bis 13 Uhr, Freitag 8 bis 14 Uhr. Am Wochenende geschlossen."
)

# Kürzel -> (Name, was diese Person behandelt)
BEHANDLER = {
    "LI": ("Dr. Anna Lindner", {"kontrolle", "akut", "beratung"}),
    "AY": ("Dr. Murat Aydin", {"kontrolle", "akut", "beratung"}),
    "RO": ("Julia Roth", {"pzr"}),
}

# Terminart -> (Bezeichnung, Dauer in Minuten)
TERMINARTEN = {
    "kontrolle": ("Kontrolluntersuchung", 30),
    "pzr": ("Professionelle Zahnreinigung", 60),
    "akut": ("Akuttermin bei Schmerzen", 20),
    "beratung": ("Beratung zu Zahnersatz oder Implantat", 30),
}

# Akuttermine gibt es nur in der Akutsprechstunde.
AKUT_BEGINN = (time(8), time(8, 20), time(8, 40))

INFOS = f"""\
Praxis: {NAME}, {ADRESSE}. Haltestelle Venloer Straße/Gürtel (Linie 3 und 4), Parkhaus in der Nebenstraße, keine eigenen Parkplätze.
Sprechzeiten: {SPRECHZEITEN_TEXT}
Akutsprechstunde bei Schmerzen: täglich zu Beginn der Sprechzeit, 8 bis 9 Uhr.
Behandler: Dr. Anna Lindner und Dr. Murat Aydin (Zahnärzte), Julia Roth (Prophylaxe, nur Zahnreinigung).
Am Telefon buchbar: Kontrolluntersuchung (30 Minuten), Professionelle Zahnreinigung (60 Minuten), Akuttermin bei Schmerzen (20 Minuten), Beratung zu Zahnersatz oder Implantat (30 Minuten). Weitere Behandlungen vereinbart die Praxis nach der Untersuchung.
Versicherung: gesetzlich und privat versichert, alle Kassen. Die Zahnreinigung zahlen viele Kassen nur anteilig, Details klärt die Praxis vor Ort.
Mitbringen: Versichertenkarte, Bonusheft, bei Neupatienten Liste der Medikamente.
Außerhalb der Sprechzeiten nennt die Ansage des Anrufbeantworters den zahnärztlichen Notdienst.
"""
