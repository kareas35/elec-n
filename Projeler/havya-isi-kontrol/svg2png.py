# -*- coding: utf-8 -*-
"""sema.svg -> sema.png (Chrome headless).

SVG'yi HTML icine dogrudan gomer: boylece kodlama (UTF-8) tartismasiz olur,
Turkce karakterler (i, s, g, u) bozulmaz.
"""
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SVG = os.path.join(HERE, "sema.svg")
PNG = os.path.join(HERE, "sema.png")
HTML = os.path.join(HERE, "_sema_tmp.html")
WIDTH, HEIGHT = 1920, 1200


def main():
    with open(SVG, "r", encoding="utf-8-sig") as f:
        svg = f.read()
    svg = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg)          # XML bildirimini at
    svg = svg.replace('width="%d" height="%d"' % (WIDTH, HEIGHT),
                      'width="%d" height="%d" style="display:block"' % (WIDTH, HEIGHT), 1)

    with open(HTML, "w", encoding="utf-8", newline="\n") as f:
        f.write("<!doctype html><html><head><meta charset='utf-8'>"
                "<style>html,body{margin:0;padding:0;background:#fff}</style>"
                "</head><body>" + svg + "</body></html>")

    cmd = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
           "--force-device-scale-factor=1", "--window-size=%d,%d" % (WIDTH, HEIGHT),
           "--screenshot=" + PNG, "file:///" + HTML.replace("\\", "/")]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    os.remove(HTML)
    if not os.path.exists(PNG):
        raise SystemExit("PNG olusmadi. stderr:\n" + r.stderr[-1500:])
    print("yazildi:", PNG, os.path.getsize(PNG))


if __name__ == "__main__":
    main()
