#!/usr/bin/env python3
"""Ajoute les effets de l'exemple 2 aux pages générées par _build.py.
Usage : python3 _build.py . && python3 _exemple2.py ."""
import glob, os, sys
d = sys.argv[1] if len(sys.argv) > 1 else "."
for f in glob.glob(os.path.join(d, "*.html")):
    h = open(f, encoding="utf-8").read()
    if "exemple2.css" in h: continue
    h = h.replace('<link rel="stylesheet" href="assets/css/style.css">', '<link rel="stylesheet" href="assets/css/style.css">\n<link rel="stylesheet" href="assets/css/exemple2.css">')
    h = h.replace('<script src="assets/js/main.js" defer></script>', '<script src="assets/js/main.js" defer></script>\n<script src="assets/js/exemple2.js" defer></script>')
    open(f, "w", encoding="utf-8").write(h)
