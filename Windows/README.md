# Jahreskalender (Windows)

Desktop-App für Windows 10/11: erzeugt einen Jahreskalender als PDF (A4 quer, eine Seite)
mit den gesetzlichen Feiertagen des gewählten Bundeslandes. Gleiche Feiertagsregeln und
gleiches PDF-Layout wie die iOS-App in `../Jahreskalender`.

## Variante A: fertige EXE (ohne Python)
1. Auf GitHub im Repository den Reiter **Actions** öffnen → Workflow **„Windows-App bauen“**.
2. Den neuesten erfolgreichen Lauf öffnen, unten unter *Artifacts* **Jahreskalender-Windows** herunterladen.
3. ZIP entpacken und `Jahreskalender.exe` starten.
   Die EXE ist nicht signiert: Windows SmartScreen zeigt beim ersten Start eine Warnung →
   „Weitere Informationen“ → „Trotzdem ausführen“.

Ein neuer Build startet bei jedem Push mit Änderungen in `Windows/` oder manuell über „Run workflow“.

## Variante B: mit Python starten
1. Python 3.10 oder neuer von python.org installieren (tkinter ist dort enthalten).
2. In diesem Ordner:
   ```
   py -m pip install -r requirements.txt
   py jahreskalender_starten.py
   ```

## Bedienung
Jahr (1995–2100) eingeben, Bundesland wählen, **PDF erstellen …** klicken und Speicherort wählen.
Die Feiertage des gewählten Jahres werden im Fenster aufgelistet.

## Tests
```
py -m unittest discover -s tests -t .
```
