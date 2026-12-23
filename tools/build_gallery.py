#!/usr/bin/env python3
"""Build design/gallery.html: one self-contained page with every part and recipe.

Usage:
  python3 tools/build_gallery.py [design folder] [--modules <node_modules folder>]

Needs the packages in design/package.json, installed once with "npm install" in the design
folder (or anywhere: pass that node_modules folder with --modules). It runs esbuild from
there to bundle gallery/gallery.tsx, then writes gallery.html with all the CSS and the
script inside it, so the page opens from a file with no network.

A colour change needs no rebuild: tools/design_export.py rewrites the token block in
gallery.html (between "tokens:start" and "tokens:end").

The build FAILS when the notice (design/THIRD-PARTY.md) does not cover the bundle: every
package esbuild put in the page needs its own row with the same version and licence, and
every copyright line found anywhere in that package (its licence, its source, its built
files, so a copied-in fork such as Radix's aria-hidden is found) must be named in the row.
The list is read from esbuild's metafile, so it can not drift from what really ships.

Python 3.9, standard library only. This tool makes no network calls; esbuild runs offline.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_export  # noqa: E402

TITLE = "Design kit gallery"


def css_files(design_dir):
    parts = sorted((design_dir / "parts").glob("*/*.css"))
    return parts + [design_dir / "recipes" / "recipes.css", design_dir / "gallery" / "gallery.css"]


PKG_RE = re.compile(r"node_modules/((?:@[^/]+/)?[^/]+)")
COPYRIGHT_RE = re.compile(r"Copyright\s*(?:\(c\)|\u00a9)\s*([^\n]*)", re.I)
TEXT_SUFFIXES = {"", ".md", ".txt", ".js", ".mjs", ".cjs", ".ts", ".tsx"}


def bundled_packages(metafile, base):
    """{package name: package folder} for every input esbuild bundled from node_modules."""
    found = {}
    for path in json.loads(metafile)["inputs"]:
        names = PKG_RE.findall(path)
        if names:
            name = names[-1]
            cut = path.rfind("node_modules/" + name) + len("node_modules/" + name)
            found[name] = (Path(base) / path[:cut]).resolve()
    return found


def holder(line):
    h = re.sub(r"<[^>]*>", "", line)
    h = re.sub(r"^[\d\s,\-\u2013]*(?:present)?[\s,]*", "", h)
    return h.strip(" .*/")


def package_facts(folder):
    """Version, licence and every copyright holder named anywhere in the package."""
    meta = json.loads((folder / "package.json").read_text(encoding="utf-8"))
    holders = set()
    for f in folder.rglob("*"):
        if not f.is_file() or f.suffix not in TEXT_SUFFIXES or "node_modules" in f.relative_to(folder).parts:
            continue
        for line in COPYRIGHT_RE.findall(f.read_text(encoding="utf-8", errors="ignore")):
            h = holder(line)
            if h:
                holders.add(h)
    return {"version": meta.get("version", ""), "license": str(meta.get("license", "")), "holders": holders}


def notice_rows(text):
    """{package: row} from the THIRD-PARTY.md table with columns Package, Version, Licence, Copyright."""
    rows = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or not line.strip().startswith("|") or cells[0].lower() == "package" or set(cells[0]) <= set("-: "):
            continue
        rows[cells[0].strip("`")] = {"version": cells[1], "license": cells[2], "copyright": cells[3]}
    return rows


def notice_problems(facts, rows):
    """What the notice lacks for the bundled packages (empty when it covers them)."""
    probs = []
    for name in sorted(facts):
        f, row = facts[name], rows.get(name)
        if row is None:
            probs.append("%s %s (%s) is in the bundle but has no row in THIRD-PARTY.md" % (name, f["version"], f["license"]))
            continue
        if row["version"] != f["version"]:
            probs.append("%s: THIRD-PARTY.md says version %s, the bundle has %s" % (name, row["version"], f["version"]))
        if row["license"] != f["license"]:
            probs.append("%s: THIRD-PARTY.md says licence %s, the package says %s" % (name, row["license"], f["license"]))
        for h in sorted(f["holders"]):
            if h not in row["copyright"]:
                probs.append("%s: the package names the copyright holder %r, which its THIRD-PARTY.md row does not" % (name, h))
    return probs


def bundle(design_dir, modules):
    esbuild = modules / ".bin" / ("esbuild.cmd" if os.name == "nt" else "esbuild")
    if not esbuild.exists():
        raise SystemExit("FAIL: esbuild not found in %s; run npm install in the design folder, or pass --modules" % modules)
    env = dict(os.environ, NODE_PATH=str(modules))
    with tempfile.TemporaryDirectory(prefix="gallery-build-") as tmp:
        out, meta = Path(tmp) / "gallery.js", Path(tmp) / "meta.json"
        cmd = [str(esbuild), str(design_dir / "gallery" / "gallery.tsx"), "--bundle", "--minify", "--format=iife",
               "--jsx=automatic", "--target=es2020", "--legal-comments=eof", "--log-level=warning",
               "--define:process.env.NODE_ENV=\"production\"", "--outfile=%s" % out, "--metafile=%s" % meta]
        p = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=str(design_dir))
        if p.returncode != 0:
            raise SystemExit("FAIL: esbuild could not bundle the gallery:\n" + p.stderr)
        script, metafile = out.read_text(encoding="utf-8"), meta.read_text(encoding="utf-8")
    facts = {n: package_facts(d) for n, d in bundled_packages(metafile, design_dir).items()}
    probs = notice_problems(facts, notice_rows((design_dir / "THIRD-PARTY.md").read_text(encoding="utf-8")))
    if probs:
        raise SystemExit("FAIL: THIRD-PARTY.md does not cover the bundle:\n  " + "\n  ".join(probs))
    print("notice covers all %d bundled packages" % len(facts))
    return script


def page(design_dir, script):
    tokens = design_export.outputs(design_dir)[design_dir / "tokens.css"]
    css = "\n".join("/* %s */\n%s" % (f.relative_to(design_dir).as_posix(), f.read_text(encoding="utf-8")) for f in css_files(design_dir))
    script = script.replace("</script", "<\\/script")
    notice = (design_dir / "THIRD-PARTY.md").read_text(encoding="utf-8").replace("--", "- -")
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            "<title>%s</title>\n<style>\n/* tokens:start */\n%s/* tokens:end */\n%s\n</style>\n</head>\n"
            "<body>\n<div id=\"root\"></div>\n<script>\n%s</script>\n</body>\n</html>\n<!--\n%s-->\n") % (TITLE, tokens, css, script, notice)


def main(argv):
    args = [a for a in argv[1:]]
    modules = None
    if "--modules" in args:
        i = args.index("--modules")
        modules = Path(args[i + 1]).resolve()
        del args[i:i + 2]
    design_dir = Path(args[0] if args else "design").resolve()
    modules = modules or design_dir / "node_modules"
    html = page(design_dir, bundle(design_dir, modules))
    (design_dir / "gallery.html").write_text(html, encoding="utf-8")
    print("wrote gallery.html (%d KB)" % (len(html.encode("utf-8")) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
