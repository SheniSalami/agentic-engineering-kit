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

Python 3.9, standard library only. This tool makes no network calls; esbuild runs offline.
"""

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_export  # noqa: E402

TITLE = "Design kit gallery"


def css_files(design_dir):
    parts = sorted((design_dir / "parts").glob("*/*.css"))
    return parts + [design_dir / "recipes" / "recipes.css", design_dir / "gallery" / "gallery.css"]


def bundle(design_dir, modules):
    esbuild = modules / ".bin" / ("esbuild.cmd" if os.name == "nt" else "esbuild")
    if not esbuild.exists():
        raise SystemExit("FAIL: esbuild not found in %s; run npm install in the design folder, or pass --modules" % modules)
    env = dict(os.environ, NODE_PATH=str(modules))
    cmd = [str(esbuild), str(design_dir / "gallery" / "gallery.tsx"), "--bundle", "--minify", "--format=iife",
           "--jsx=automatic", "--target=es2020", "--legal-comments=eof", "--log-level=warning",
           "--define:process.env.NODE_ENV=\"production\""]
    p = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=str(design_dir))
    if p.returncode != 0:
        raise SystemExit("FAIL: esbuild could not bundle the gallery:\n" + p.stderr)
    return p.stdout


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
