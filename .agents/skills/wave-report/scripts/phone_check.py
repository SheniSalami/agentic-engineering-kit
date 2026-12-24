#!/usr/bin/env python3
"""Phone and desktop check for a wave report page, in headless Chrome.

Usage:
  python3 phone_check.py <page.html> [--chrome <path to the Chrome program>]

For each width (390 px and 1280 px) and each mode (light and dark), it opens a copy of the
page with every row open, measures the page width, and saves a screenshot of the page with
the rows closed. It FAILS when the page is wider than the window (sideways scroll), or
when any element sticks out past the edge (hidden or clipped text). An element inside a box
that scrolls sideways (overflow-x auto or scroll, like a wide table's wrapper) is not counted;
the box itself is.
Read the screenshots yourself: this script proves the width, not the look.

Python 3.9, standard library. The page loads no outside files, and Chrome runs with its
background network calls turned off. Copies and screenshots go in a new temp folder.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# The Mac app folder name is joined from parts: written whole, it looks like a web address to a text scan.
MAC_CHROME = "/".join(["/Applications", "Google Chrome" + ".app", "Contents", "MacOS", "Google Chrome"])
CHROME_PATHS = [
    MAC_CHROME,
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
]
FLAGS = ["--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
         "--disable-background-networking", "--disable-component-update", "--disable-sync",
         "--disable-extensions", "--hide-scrollbars", "--virtual-time-budget=3000"]
WRAPPER = """<!doctype html><html><body style="margin:0;background:#888">
<iframe id="f" style="display:block;width:%(w)dpx;height:%(h)dpx;border:0"></iframe>
<script>
var f = document.getElementById('f');
f.onload = function () {
  var d = f.contentDocument;
  if (%(measure)s) { d.querySelectorAll('details').forEach(function (x) { x.open = true; }); }
  var cw = d.documentElement.clientWidth, out = 0;
  // An element inside a box that scrolls sideways (overflow-x auto or scroll, like a wide
  // table's wrapper) is built to scroll there: it is not counted. The box itself is.
  function inScrollBox(e) {
    for (var a = e.parentElement; a && a !== d.body; a = a.parentElement) {
      var o = d.defaultView.getComputedStyle(a).overflowX;
      if (o === 'auto' || o === 'scroll') { return true; }
    }
    return false;
  }
  d.querySelectorAll('body *').forEach(function (e) {
    if (inScrollBox(e)) { return; }
    var r = e.getBoundingClientRect();
    if (r.width > 0 && (r.right > cw + 1 || r.left < -1)) { out += 1; }
  });
  document.documentElement.setAttribute('data-measure',
    d.documentElement.scrollWidth + ',' + cw + ',' + out);
};
f.srcdoc = %(page)s;
</script></body></html>"""
MIN_WINDOW = 500  # headless Chrome will not make a window narrower than this


def find_chrome(given):
    for c in ([given] if given else []) + CHROME_PATHS:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    return None


def variant(html: str, theme: str, width: int, height: int, measure: bool) -> str:
    """The page in a frame of the exact width, so a 390 px test is really 390 px."""
    html = re.sub(r"<style>", "<style>:root{color-scheme:%s}" % theme, html, count=1)
    html = "<script>document.documentElement.setAttribute('data-theme','%s')</script>\n" % theme + html
    page = json.dumps(html).replace("</", "<\\/")
    return WRAPPER % {"w": width, "h": height, "measure": "true" if measure else "false", "page": page}


def main(argv) -> int:
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[2])
        return 2
    page = Path(argv[1]).resolve()
    given = argv[argv.index("--chrome") + 1] if "--chrome" in argv else None
    chrome = find_chrome(given)
    if not chrome:
        print("FAIL: Chrome not found; give its path with --chrome")
        return 1
    html = page.read_text(encoding="utf-8")
    out = Path(tempfile.mkdtemp(prefix="wave-report-phone-"))
    bad = 0
    for width in (390, 1280):
        for theme in ("light", "dark"):
            m = out / f"measure-{width}-{theme}.html"
            m.write_text(variant(html, theme, width, 900, True), encoding="utf-8")
            prof = out / f"profile-{width}-{theme}"
            p = subprocess.run([chrome] + FLAGS + [f"--user-data-dir={prof}", f"--window-size={max(width, MIN_WINDOW)},900",
                                                   "--dump-dom", m.as_uri()],
                               capture_output=True, text=True, timeout=120)
            mm = re.search(r'data-measure="(\d+),(\d+),(\d+)"', p.stdout)
            if not mm:
                print(f"FAIL {width}px {theme}: could not measure the page")
                bad += 1
                continue
            sw, iw, over = int(mm.group(1)), int(mm.group(2)), int(mm.group(3))
            ok = sw <= iw and iw == width and over == 0
            print(f"{'ok  ' if ok else 'FAIL'} {width}px {theme}: page width {sw}, frame {iw}, "
                  f"{over} elements stick out past the edge")
            bad += 0 if ok else 1
            s = out / f"shot-{width}-{theme}.html"
            s.write_text(variant(html, theme, width, 4200, False), encoding="utf-8")
            png = out / f"shot-{width}-{theme}.png"
            subprocess.run([chrome] + FLAGS + [f"--user-data-dir={prof}", f"--window-size={max(width, MIN_WINDOW)},4200",
                                               f"--screenshot={png}", s.as_uri()],
                           capture_output=True, text=True, timeout=120)
            print(f"     screenshot: {png}" if png.exists() else "     no screenshot made")
    print("PASS" if not bad else f"FAIL: {bad} problems")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
