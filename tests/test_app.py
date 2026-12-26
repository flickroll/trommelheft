#!/usr/bin/env python3
"""Browser-Tests für die Seite und den Trainer. Aufruf: python3 tests/test_app.py"""
import io
import subprocess
import sys
import zipfile
from pathlib import Path

import mido

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from browser import new_page, session  # noqa: E402

INSTRUMENTS = ("cajon", "djembe", "bongos", "kit")
# Simuliertes TD-27: spielt die erwarteten Schläge mit einstellbarer Verspätung (bias, in ms)
FAKE_KIT = """(()=>{const inp={id:'a',name:'TD-27',state:'connected'};navigator.requestMIDIAccess=async()=>({inputs:new Map([['a',inp]])});window.bias=0;
const N={K:36,S:38,G:38,H:42,O:46,T:48,F:43,X:37,R:51};
window.onExpect=(t,k,c,ac)=>{const o=ac.getOutputTimestamp();for(const s of c==='.'?[]:c){const due=o.performanceTime+(t-o.contextTime)*1000+bias;setTimeout(()=>inp.onmidimessage?.({data:[153,N[s],90],timeStamp:due}),Math.max(0,due-performance.now()))}}})()"""
FAKE_SAVE = "window.claude={use:async()=>({save:async q=>{window.got=[q.filename,[...q.data]];return{status:'saved'}}})}"


def fits(page):
    return page.evaluate("document.documentElement.scrollWidth<=innerWidth")


def score_ok(page):
    return page.evaluate("(()=>{const s=document.querySelector('#score svg');if(!s)return false;const v=s.viewBox.baseVal,b=s.getBBox();return b.width>50&&b.x>=-3&&b.y>=-3&&b.x+b.width<=v.width+3&&b.y+b.height<=v.height+3})()")


def test_all_rhythms(browser, url):
    for width in (375, 1100):
        g = new_page(browser, width)
        g.goto(url, wait_until="domcontentloaded")
        g.click("#notes")
        g.wait_for_selector("#score svg")
        for i in INSTRUMENTS:
            g.click(f"[data-t={i}]")
            for sel in ("#list .r button[data-id]", "#days button", "#song"):
                for j in range(g.locator(sel).count()):
                    g.locator(sel).nth(j).click()
                    assert score_ok(g), (width, i, sel, j, g.inner_text("#name"))
            assert fits(g), (width, i)
        g.click("#kits button")
        for j in range(g.locator("#parts button").count()):
            g.locator("#parts button").nth(j).click()
            assert score_ok(g), (width, "kits", j)
        assert not g.errors, g.errors
        g.close()


def test_playback(browser, url):
    g = new_page(browser)
    g.goto(url, wait_until="domcontentloaded")
    g.click("#o-count")
    for i in INSTRUMENTS:
        g.click(f"[data-t={i}]")
        g.click("#play")
        g.wait_for_selector("#grid .now", timeout=8000)
        assert g.is_hidden("#warn")
        g.click("#play")
    assert not g.errors, g.errors


def test_midi_export(browser, url):
    g = new_page(browser, init=FAKE_SAVE)
    g.goto(url, wait_until="domcontentloaded")
    g.wait_for_selector("#mall")
    g.click("#mall")
    g.wait_for_function("window.got")
    z = zipfile.ZipFile(io.BytesIO(bytes(g.evaluate("got")[1])))
    assert z.testzip() is None and len(z.namelist()) > 50
    for n in z.namelist():
        t = mido.MidiFile(file=io.BytesIO(z.read(n))).tracks[0]
        on, off = (sum(m.type == k for m in t) for k in ("note_on", "note_off"))
        assert on and on == off and sum(m.time for m in t) % 480 == 0, n


def test_trainer(browser, url):
    subprocess.run([sys.executable, ROOT / "tools/build_trainer.py"], check=True)
    g = new_page(browser, init=FAKE_KIT)
    g.goto((ROOT / "dist/Trommelheft-Trainer.html").as_uri() + "#kit", wait_until="domcontentloaded")
    g.click("#mc")
    g.wait_for_selector("#tb")
    g.click("#o-count")
    for bias, lo, hi in ((0, 90, 100), (40, 60, 90)):
        g.evaluate(f"bias={bias}")
        g.click("#play")
        g.wait_for_timeout(8800)
        pc = int(g.inner_text("#tp").split()[0])
        g.click("#play")
        assert lo <= pc <= hi, (bias, pc, g.inner_text("#tt"))
    assert not g.errors, g.errors


def test_trainer_hidden_in_frame(browser, url):
    g = new_page(browser)
    g.goto(url, wait_until="domcontentloaded")
    g.set_content(f'<iframe src="{url}" width=900 height=900></iframe>')
    g.frame_locator("iframe").locator("#name").wait_for()
    assert not g.frames[1].is_visible("#tr")


if __name__ == "__main__":
    with session() as (b, u):
        for name, fn in [(n, f) for n, f in globals().items() if n.startswith("test_")]:
            fn(b, u)
            print("ok ", name)
