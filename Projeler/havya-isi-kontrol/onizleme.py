# -*- coding: utf-8 -*-
"""sema.svg -> _preview.html (denetim icin, UTF-8)."""
import re

s = open("sema.svg", encoding="utf-8-sig").read()
s = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", s)
html = ('<!doctype html><meta charset="utf-8">'
        '<style>body{margin:0;background:#fff}</style>' + s)
open("_preview.html", "w", encoding="utf-8", newline="\n").write(html)
print("preview ok", len(html))
