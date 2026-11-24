# Auftrag: Werkschau am PC gründlich verbessern

Du arbeitest lokal auf meinem Windows-PC. Antworten, Texte und Commits auf Deutsch.
Die Werkschau ist eine bebilderte Vorstellung meiner Projekte:
- Quelle: Repo `ki-agenten-portfolio`, Branch `claude/project-portfolio-prompt-t0cjkw`, Ordner `showcase/`
  (`index.html`, `bilder/`, `werkschau.pdf`, `README.md`)
- Online (privat): https://claude.ai/artifact/SZTJRFPkGLX6PxSduttYWy

Ausgangslage: Mein PC startete am 19.11. nicht mehr. Ich habe ihn wieder zum Laufen gebracht, aber die Daten
aus der Cloud zurückgeholt. Manche Programme, Dateien oder lokale Commits können fehlen. Die Werkschau
entstand am 20.11. in einer Cloud-Sitzung ohne Zugriff auf den PC. Deshalb fehlen dort echte Screenshots von
Big Boy, FAT Man und meinem Obsidian-Gehirn, und viele Projektstände sind veraltet.

Ziele, in dieser Reihenfolge:
1. Bestandsaufnahme: Was ist auf dem PC da, was fehlt, was ist neuer als in der Werkschau?
2. Viele echte Screenshots, vor allem von Big Boy, FAT Man und dem Gehirn.
3. Projektstände und fehlende Infos in der Werkschau aktualisieren.
4. Veröffentlichen und prüfen.

Arbeite in diesen vier Phasen. Nach jeder Phase: kurzer Bericht an mich und auf mein OK warten.

## Phase 1 – Bestandsaufnahme (nur lesen)

Prüfe und berichte als Tabelle (Projekt · Ort · lokal vorhanden? · neuester lokaler Commit · auf GitHub? ·
was ist neu seit dem Stand der Werkschau · was fehlt/kaputt):
- `C:\dev\fat-man`: Gibt es die lokalen Commits `2248cd3` (Zwischenstand Konto 2) und `b5fcc0c`?
  Gibt es `werkzeuge\leitstand.cmd` (Leitstand „Plantafel“, http://127.0.0.1:4747) und die Gemini/agy-Prüferrolle?
  Vergleiche mit `BACKUP-STAND-2026-11-19.md` im Branch `claude/fat-man-big-boy-backup-fkl4j6` auf GitHub.
- `C:\dev\little-boy` (= Big Boy, Tag `little-boy`), `C:\dev\agent-demo`, `C:\dev\agent-demo-lernprobe`.
- WSL/Ubuntu `~/projekte/*` (z. B. `a06-lagebild`, `tp1-kassenbuch`, `fm-gemini`, jeweils mit `-control`).
  Läuft `wsl -d Ubuntu` überhaupt? Wenn nicht, sag es und mach ohne weiter.
- Ausbauplan in `C:\Users\nilsv\OneDrive\Dokumente\KI Infrastruktur\` (neuer Stand als `ausbau-status.json`?).
- Obsidian-Vault: lokal im Dropbox-Ordner `Apps\remotely-save\Mein Gehirn 4` (oder über den Dropbox-Connector).
  Was hat sich seit dem 20.11. geändert (z. B. der Umbau aus `projekte/Gehirn-Umbau-2026-11.md`, Skills, GitHub-Repo)?
- Alle übrigen Projekte: Lagebild, Cortex (`Interface`, neuester Branch), Jobfinder, TT-Automation, tt-clipping
  (`C:\Users\nilsv\Code\tt-clipping`), Webapp (Auslandsuni-Finder), Polymarket-Agenten, KI-Agenten-Portfolio,
  Posteingang-Demo und alles, was auf dem PC liegt, aber noch nicht in der Werkschau steht.
  Lies dazu je Repo `CLAUDE.md`/`AGENTS.md`, `README.md`, `PROJECT_STATE.md` bzw. Status-Dateien und `git log`.
- Werkzeuge: Node, Python, uv, pnpm, WezTerm, herdr, Obsidian, Claude Code CLI, Codex, Gemini CLI, Bun.
  Nur prüfen (Version), nichts installieren.

**Sicherung zuerst:** Liegen lokale Stände, die nicht auf GitHub sind (z. B. der Leitstand), schlag mir vor,
sie auf einen eigenen Branch zu pushen (`sicherung-pc-<datum>`). Erst nach meinem OK pushen. Nie auf `main`
force-pushen, nie Geheimnisse committen (`.env`, Tokens, Telegram-Token, `ttclip.toml`).

## Phase 2 – Screenshots

Mindestens 8 echte Bilder je Hauptsystem (Big Boy, FAT Man, Gehirn), dazu neue Bilder aller Projekte,
deren Stand sich geändert hat. Ablage: `showcase/bilder/eigene/` als PNG, danach für die Seite als JPG
(max. 1600 px breit) in `showcase/bilder/`.

**Big Boy:**
- Teamstart im WezTerm-Fenster mit allen Rollen (Orchestrator | Taskmanager oben, Worker unten), am besten mit einem
  kleinen Demo-Projekt: `werkzeuge\team-start.cmd <demo> -NurAnzeigen` zuerst, dann ein echter, kurzer Start.
- Statusleiste, Hinweis-Blinken („wartet: …“), Rollenfarben, Verbrauchszeile.
- Handshake-Ergebnis, Register (`tasks.json`), ein Nachweis aus `evidence/`, Trainingsergebnis.
- Telegram-Funk: Bitte mich um einen Handy-Screenshot oder fotografiere die Telegram-Desktop-App, falls installiert.
- Wenn ein Team läuft: beende es danach wieder. Keine teuren Langläufe ohne mein OK (Kontingent!).

**FAT Man:**
- Leitstand „Plantafel“ im Browser (Teamübersicht, Assistent „Neue Sitzung“), hell und dunkel, Desktop und schmal.
- Teamstart mit Modell je Worker (`-WorkerModelle opus,sonnet,sonnet`) und, falls vorhanden, Rollen auf zwei Konten.
- Gemini/agy als Prüfer in herdr (Sitzung `fatman`).
- Fehlt etwas davon nach der Wiederherstellung: kein Nachbau als „Screenshot“. Schreib es in den Bericht.

**Obsidian-Gehirn (privat!):**
- Erlaubt: Graph-Ansicht ohne lesbare Beschriftungen (herausgezoomt), Ordnerbaum, Startseite `README.md`,
  Regeldatei `CLAUDE.md`, `system/befehle/`, Vorlagen aus `templates/`, Cortex mit dem echten Vault nur, wenn
  keine privaten Inhalte lesbar sind.
- Verboten im Bild: `me/` und `me/privat/`, Lebenslauf und Bewerbungen, Chat-Protokolle (`chat/`), Tagebuch,
  Noten, Namen anderer Personen, E-Mail-Adressen, Telefonnummern, Tokens.
- Zeig mir jedes Gehirn-Bild, bevor es in die Werkschau kommt. Notfalls Bereiche schwärzen.

**Technik:**
- Webseiten (Leitstand, Cortex, Lagebild, Dashboards) mit Playwright: deviceScaleFactor 2, Fenster 1440×900 und 390×844.
- Fenster von Programmen (WezTerm, Obsidian, herdr, Telegram): mit Computer Use, falls verfügbar, sonst mit
  PowerShell (Fenster per Titel in den Vordergrund holen, dann `System.Drawing` CopyFromScreen auf das Fensterrechteck).
- Vor jedem Bild prüfen: keine Benutzerpfade wie `C:\Users\nilsv`, keine Sitzungs-IDs, Konto-E-Mails oder Tokens
  sichtbar. Sonst schwärzen oder neu aufnehmen.
- Jedes Bild ansehen, bevor es verwendet wird (nicht nur prüfen, ob die Datei existiert).

## Phase 3 – Inhalte aktualisieren

- Ersetze in `index.html` alle Platzhalter-Rahmen (`bilder/eigene/…`) durch echte Bilder mit Bildunterschrift.
  Nachbauten bleiben als „Schema“ markiert; echte Bilder als „Screenshot“.
- Aktualisiere jedes Kapitel auf den Stand aus Phase 1: neue Phasen, Testzahlen, Ergebnisse, Entscheidungen.
  Jede Zahl braucht eine Quelle im Repo (Datei + Datum) und kommt in den Anhang „Quellen“.
- Big Boy und FAT Man bleiben der Hauptakt. Entstehungsgeschichte FAT Man aus Big Boy beibehalten und um den
  Stand nach der Wiederherstellung ergänzen (was ging verloren, was wurde gerettet).
- Gehirn-Kapitel: echte Bilder einbauen, Stand des Umbaus ergänzen.
- Neue Projekte, die auf dem PC liegen, aufnehmen. Gewichtung nach Eindruck: ausführlich nur, wenn es echte
  Ergebnisse und Bilder gibt, sonst kurze Karte.
- Ehrlich bleiben: „teilweise“, „nur lokal“, „verloren“ so benennen. Nichts erfinden.
- Design der Seite beibehalten (dunkel/hell, Inter, Pfirsich-Akzent), Handy-Breite ohne seitliches Scrollen.

## Phase 4 – Veröffentlichen und prüfen

- Seite am Desktop und bei 390 px Breite in hell und dunkel ansehen, Fehler beheben (Überlauf, kaputte Bilder,
  zu große Schrift in Diagrammen).
- PDF neu erzeugen (Playwright, A4 quer, mit Hintergrund).
- Commit und Push auf `claude/project-portfolio-prompt-t0cjkw`.
- Die Seite unter derselben Adresse aktualisieren (Artifact mit `url` https://claude.ai/artifact/SZTJRFPkGLX6PxSduttYWy,
  vorher lesen). Gibt es das Artifact-Werkzeug lokal nicht, sag mir das und gib mir den Pfad zur fertigen Datei.
- Abschlussbericht: welche Bilder neu und echt sind, was aktualisiert wurde, was fehlt und warum.

## Grenzen

- Nichts installieren, anmelden oder kaufen ohne mein OK.
- Keine Dateien im Vault ändern. Die Projekt-Repos nur lesen, außer für die Sicherungs-Branches nach meinem OK.
- Keine laufenden Teams oder Server zurücklassen: alles, was du startest, am Ende beenden (Port und PID nennen).
