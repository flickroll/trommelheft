# Trommelheft

Interaktive Rhythmus-Sammlung für Cajon, Djembe, Bongos und Schlagzeug: anhören, mitlesen, ändern, als Notenblatt oder MIDI ausgeben und mit E-Drums üben.

- **Öffnen:** https://flickroll.github.io/trommelheft/
- **Lokal starten:** `python3 -m http.server -d docs 8000`, dann http://localhost:8000 öffnen.
- **E-Drums:** Am Computer in Chrome, Edge oder Firefox wertet die Seite dein Spiel per USB-MIDI aus (voreingestellt: Roland TD-27).
- **Trainer als einzelne Datei:** `python3 tools/build_trainer.py`
- **Notenblätter als PDF:** `python3 tools/make_pdfs.py`

Aufbau, Datenformat und Regeln stehen in [CLAUDE.md](CLAUDE.md).

## Quellen

- Klänge (CC0): [VCSL](https://github.com/sgossner/VCSL) (Cajon), [World Percussion](https://github.com/freepats/world-percussion) (Bongos, Darbuka und Conga für die Djembe), [Virtuosity Drums](https://github.com/sfzinstruments/virtuosity_drums) (Schlagzeug)
- Notensatz: [VexFlow](https://www.vexflow.com) 4.2.5, Schriften Rubik und Dela Gothic One, Lizenzen in `vendor/`
- „ShuffleFormation“ ist ein Stück von M. A. und wird hier mit Erlaubnis veröffentlicht. Die Rechte daran bleiben bei M. A.
- Sieben Schlagzeug-Beats sind vereinfacht nach einer [Übersicht von Native Instruments](https://www.native-instruments.com/blogs/blog/drum-patterns).
