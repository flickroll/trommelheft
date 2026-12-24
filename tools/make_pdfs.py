#!/usr/bin/env python3
"""Erzeugt druckfertige A4-Notenblätter in dist/.

  python3 tools/make_pdfs.py                      Hefte je Instrument und die Schlagzeug-Übungen
  python3 tools/make_pdfs.py --heft "Vorname"     zusätzlich das persönliche Unterrichtsheft
"""
import argparse
import base64
import re
from html import escape

from browser import ROOT, new_page, session

DIST = ROOT / "dist"


def face(name, weight, file):
    data = base64.b64encode((ROOT / "vendor/fonts" / file).read_bytes()).decode()
    return f"@font-face{{font-family:'{name}';font-weight:{weight};src:url(data:font/woff2;base64,{data})}}"


FONTS = face("Rubik", 400, "rubik-latin-400-normal.woff2") + face("Rubik", 700, "rubik-latin-700-normal.woff2") + face("Dela", 400, "dela-gothic-one-latin-400-normal.woff2")
CSS = FONTS + """@page{size:A4;margin:14mm 15mm 15mm}*{box-sizing:border-box}body{margin:0;font:10.5pt/1.4 Rubik,sans-serif;color:#1c1512}h1{font:400 18pt/1.1 Dela;white-space:nowrap;margin:0}
.top{display:flex;justify-content:space-between;align-items:end;gap:8mm;border-bottom:1.2pt solid;padding-bottom:3mm;margin-bottom:4mm}.nm{font-size:10pt;white-space:nowrap}.nm i{display:inline-block;width:34mm;border-bottom:.6pt solid;margin:0 3mm 0 1mm}
.leg{display:grid;grid-template-columns:1fr 1fr;gap:1.2mm 7mm;font-size:10pt;margin-bottom:5mm}.leg b{display:inline-block;min-width:6mm}
.r{break-inside:avoid;margin-bottom:5mm}.r h2{font-size:13pt;margin:0;display:flex;justify-content:space-between;gap:6mm}.r h2 span{font-weight:400;font-size:10pt}.r p{margin:0}svg{display:block;width:100%;height:auto}.new{break-before:page}
.cl{display:flex;gap:3mm;justify-content:center;margin:2mm 0;text-align:center;font-size:9pt}.cl div{width:31mm}"""
CROP = """()=>{const s=document.querySelector('#score svg').cloneNode(true),o=document.querySelector('#score svg'),b=o.getBBox(),v=o.viewBox.baseVal,y=Math.max(0,b.y-4);s.setAttribute('viewBox',`0 ${y} ${v.width} ${b.y+b.height-y+4}`);s.removeAttribute('width');s.removeAttribute('height');return s.outerHTML}"""


def head(title):
    return f'<div class="top"><h1>{title}</h1><div class="nm">Name<i></i>Datum<i style="width:22mm"></i></div></div>'


def write(browser, name, label, body):
    page = browser.new_page()
    page.set_content(f"<meta charset=utf-8><style>{CSS}</style>{body}")
    page.evaluate("document.fonts.ready.then(()=>1)")
    foot = f'<div style="font:8pt sans-serif;width:100%;text-align:center;color:#555">{escape(label)} · Seite <span class="pageNumber"></span> von <span class="totalPages"></span></div>'
    page.pdf(path=DIST / name, prefer_css_page_size=True, display_header_footer=True, header_template="<i></i>", footer_template=foot)
    page.close()
    print("dist/" + name)


def tempo(g):
    return g.inner_text("#si").split("· ")[1]


def instrument(browser, g, i):
    g.click(f"[data-t={i}]")
    name, kit = g.inner_text(f"[data-t={i}]"), i == "kit"
    g.locator("#list .r button[data-id]").first.click()
    strokes = g.evaluate("[...document.querySelectorAll('#how div')].map(d=>[d.querySelector('button').dataset.s,d.querySelector('button').textContent.replace(' anhören',''),d.querySelector('p').textContent])")
    legend = "".join(f'<div>{"" if kit else f"<b>{a}</b>"}<strong>{escape(t)}:</strong> {escape(d)}</div>' for a, t, d in strokes)
    info = escape(g.inner_text("#sl")) if kit else "Unter den Noten steht oben der Schlag, darunter die Hand (R = rechts, L = links)."
    body = head(f"Rhythmen für {name}") + f'<div class="leg">{legend}</div><p style="margin:-2mm 0 5mm;font-size:10pt">{info}</p>'
    rows = g.locator("#list .r button[data-id]")
    for j in range(rows.count()):
        rows.nth(j).click()
        body += f'<div class="r"><h2>{escape(g.inner_text("#name"))}<span>{escape(g.inner_text("#meta"))} · {tempo(g)}</span></h2><p>{escape(g.inner_text("#desc"))}</p>{g.evaluate(CROP)}</div>'
    # Song: ein langes SVG, auf Seiten verteilt
    g.click("#song")
    g.wait_for_timeout(100)
    body += '<div class="new">' + head("ShuffleFormation") + f'<p style="margin-bottom:3mm">{name} · Komposition: M. A. · {tempo(g)}. Handsatz und Namen der Abschnitte ohne Buchstaben sind Vorschläge.</p>'
    svg = re.sub(r' (width|height)="[\d.]+"', "", g.inner_html("#score"), count=2)
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    count = round((h - 24) / (144 if kit else 178))
    row, first, per = (h - 24) / count, 8 if kit else 6, 8 if kit else 5
    q = 0
    while q < count:
        c = min(per if q else first, count - q)
        part = re.sub(r'viewBox="[^"]+"', f'viewBox="0 {q * row + (2 if q else 0):g} {w:g} {c * row:g}"', svg, count=1)
        body += f'<div{" class=new" if q else ""}>{part}</div>'
        q += c
    write(browser, f"Notenblaetter {name}.pdf", name, body + "</div>")


def exercises(browser, g):
    g.click("#kits button")
    g.wait_for_timeout(150)
    text, parts = "", g.locator("#parts button")
    for k in range(parts.count()):
        parts.nth(k).click()
        text += f'<div><b>{escape(g.inner_text("#name"))}:</b> {escape(g.inner_text("#desc"))}</div>'
    write(browser, "Schlagzeug-Uebungen.pdf", "Schlagzeug-Übungen", head("Schlagzeug-Übungen") + f'<p style="margin:0 0 4mm">{escape(g.inner_text("#sl"))}</p><div class="leg">{text}</div>' + g.evaluate(CROP))


def lessons(browser, g, student):
    g.click("[data-t=cajon]")
    days = g.locator("#days button")
    body = f'<div class="top"><h1>Unterrichtsheft {escape(student)}</h1><div class="nm">Rhythmus, ab {days.first.locator("b").inner_text()}</div></div><p style="margin:0 0 5mm">Unter den Noten: Zählzeit und Hand (R = rechts, L = links). Untere Note = tief, obere Note = hoch, &gt; = betont. In der Rhythmus-Uhr beginnt der Takt oben bei der 1 und läuft im Uhrzeigersinn. Volle Punkte werden gespielt.</p>'
    for d in range(days.count()):
        card = days.nth(d)
        date, theme = card.locator("b").inner_text(), card.locator("span").inner_text()
        card.click()
        g.wait_for_timeout(150)
        clocks = text = ""
        parts = g.locator("#parts button")
        for k in range(parts.count()):
            parts.nth(k).click()
            clocks += g.inner_html("#clock")
            text += f'<b>{escape(g.inner_text("#name"))}:</b> {escape(g.inner_text("#desc"))} '
        body += f'<div class="r" style="margin-bottom:8mm"><h2>{date}<span>{escape(theme)}</span></h2><p>{text}</p><div class="cl">{clocks}</div>{g.evaluate(CROP)}</div>'
    safe = re.sub(r"[^\w -]", "", student)
    write(browser, f"Unterrichtsheft {safe}.pdf", "Unterrichtsheft", body)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--heft", metavar="VORNAME")
    args = ap.parse_args()
    DIST.mkdir(exist_ok=True)
    with session() as (browser, url):
        g = new_page(browser)
        g.goto(url, wait_until="domcontentloaded")
        g.click("#notes")
        g.wait_for_selector("#score svg")
        for i in ("cajon", "djembe", "bongos", "kit"):
            instrument(browser, g, i)
        exercises(browser, g)
        if args.heft:
            lessons(browser, g, args.heft)
        if g.errors:
            raise SystemExit(g.errors)
