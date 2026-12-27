# Trommelheft

Webseite mit Rhythmen, Notenblättern und Übungen für Cajon, Djembe, Bongos und Schlagzeug. Oberfläche, Kommentare und Commits auf Deutsch, Anrede „du“.

## Aufbau

- `docs/index.html`: die ganze Seite (HTML, CSS, JavaScript ohne Framework und ohne Build). `docs/drums.wav`: alle Klänge hintereinander, `SP` in der Seite nennt Start und Länge.
- `tools/build_trainer.py`: baut `dist/Trommelheft-Trainer.html`, eine einzelne Datei mit E-Drum-Training über Web MIDI.
- `tools/make_pdfs.py`: A4-Notenblätter nach `dist/`. `--heft "Vorname"` erzeugt das persönliche Unterrichtsheft.
- `tools/fetch_samples.sh`, `tools/make_samples.py`: nur, wenn Klänge neu gemischt werden.
- `tests/test_app.py`: Browser-Tests, dauern einige Minuten.

## Befehle

    pip install -r requirements.txt && playwright install chromium
    python3 -m http.server -d docs 8000
    python3 tests/test_app.py
    python3 tools/build_trainer.py
    python3 tools/make_pdfs.py

## Daten in docs/index.html

- `R`: Rhythmen `[Instrument, Name, Stil, Stufe 1-3, Schritte je Schlag, BPM, Muster, Text, Handsatz, solo, feste Hände]`.
  Handtrommeln: ein Zeichen je Schritt, `.` = Pause. Schlagzeug: `kit({H:'x.x.', K:'x...'})`, alle Stimmen gleich lang.
- Schritte je Schlag: 2 = Achtel, 4 = Sechzehntel, 3 = Triolen (12/8), 6 = Sechzehntel im 12/8.
- Schläge: Cajon `S T B`, Djembe `S T B`, Bongos `S M F D H`, Schlagzeug `R H O T F S X G K` (Ride, Hi-Hat, offen, Tom, Stand-Tom, Snare, Rim, Ghost, Kick).
- `DAYS`: Unterricht nach Schultagen, `T` = tief, `H` = hoch, optional Handsatz und Akzente (`>`). Neuen Tag am Ende anhängen, Datum `TT.MM.JJJJ`.
- `KITSHEETS`: Übungen nach handgeschriebenen Schlagzeug-Blättern ohne Datum.
- `SONG`: ShuffleFormation von M. A. mit Abschnitten und Ablauf (`order`: Abschnitt, Wiederholungen, Name).
- IDs entstehen aus Instrument und Name. Gespeicherte Änderungen der Nutzer hängen daran, also bestehende Namen nicht ohne Grund ändern. Schlüssel im localStorage: `ht-state`, `ht-own`, `ht-pads`.

Handsatzregel aus dem Unterricht: Achtel rechts, Sechzehntel im Wechsel R L.

## Regeln

- **Keine Schülernamen ins Repo oder auf die Seite.** Repo und Seite sind öffentlich, das gilt auch für Commit-Texte und Issues. Namen gehören nur in das lokal erzeugte Heft (`dist/` ist ignoriert).
- Notenfotos nicht einchecken. Unklare Stellen beim Übertragen nachfragen, statt zu raten.
- Beschreibungen selbst formulieren, keine Texte aus Quellen kopieren.
- Nur Klänge mit freier Lizenz verwenden und in README und Seitenfuß nennen.
- Nach Änderungen an `docs/` die Tests laufen lassen und das Notenblatt bei 375 px und 1100 px ansehen.

## Veröffentlichung

Zwei Orte, beide aus `docs/`:

1. **GitHub Pages**, https://trommelheft.cm-maas.de/, Quelle: Branch `main`, Ordner `/docs`. Die Domain steht in `docs/CNAME`, diese Datei nicht löschen. Jeder Push auf `main` geht sofort live, darum vorher testen. Hier laufen auch E-Drum-Training und `.mid`-Download.
2. **Claude-Artefakt** „Trommelheft“ (früher „Trommel-Rhythmen“): https://claude.ai/artifact/VkvCFxZSzt8Leq7s9Fs9L4

Dieses Artefakt aktualisieren, kein neues anlegen, denn der Link ist verteilt. Dateien: `index.html` und `drums.wav` aus `docs/`. Vorher prüfen, ob die veröffentlichte Fassung dem letzten Stand im Repo entspricht. Das Artefakt nur auf Wunsch aktualisieren.

Im Artefakt gilt eine Content Security Policy: Skripte nur inline oder von erlaubten CDNs, kein Web MIDI, Downloads nur über `claude.use("downloads")` und nicht als `.mid`. Darum blendet die Seite das E-Drum-Training dort aus (`local`), und MIDI kommt als ZIP.

## Offen

- Lizenz für den Code festlegen (Vorschlag MIT, ShuffleFormation ausgenommen)
- Swing-Regler (Funk, Hip-Hop, House und Drum ’n’ Bass sind im Original leicht verschoben)
- ShuffleFormation: Takte ab F aus einem unscharfen Foto gelesen, mit dem Blatt vergleichen. Seite 2 fehlt möglicherweise.
- E-Drum-Training mit echtem TD-27 prüfen, bisher nur simuliert
- Echte Djembe-Aufnahmen, bisher Darbuka und Conga auf Djembe-Tonhöhe
