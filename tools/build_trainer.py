#!/usr/bin/env python3
"""Baut dist/Trommel-Trainer.html: die ganze Seite in einer Datei, mit Klängen und VexFlow, für E-Drums per Web MIDI."""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "<script>{\nconst $="


def main():
    page = (ROOT / "web/index.html").read_text()
    vex = (ROOT / "vendor/vexflow-bravura.js").read_text().replace("</script", "<\\/script").split("//# sourceMappingURL")[0]
    drums = base64.b64encode((ROOT / "web/drums.wav").read_bytes()).decode()
    if page.count(MARK) != 1:
        raise SystemExit("Anfang des Hauptskripts in web/index.html nicht gefunden")
    page = page.replace(MARK, f'<script>{vex}</script>\n<script>window.DRUMS="{drums}"</script>\n{MARK}')
    page = page.replace("<title>Trommel-Rhythmen", "<title>Trommel-Trainer").replace("<h1>Trommel-Rhythmen", "<h1>Trommel-Trainer")
    out = ROOT / "dist/Trommel-Trainer.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page)
    print(out.relative_to(ROOT), len(page) // 1000, "KB")


if __name__ == "__main__":
    main()
