"""gorsel/index.html içindeki tüm yerel kaynakların varlığını doğrular."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(HERE, "index.html"), encoding="utf-8").read()
refs = re.findall(r'(?:src|href)="([^"]+)"', html)
missing = [r for r in refs if not os.path.isfile(os.path.join(HERE, r))]
print("referans:", len(refs), "eksik:", missing)
