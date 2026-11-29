"""sketch.ino dosyasını doğrular ve simülasyon HTML'sine tam kaynak olarak gömer.

Ayrıca Arduino CLI için klasör adıyla aynı isimli kopyayı (derleme/sim/sim.ino) hazırlar.
"""
import json
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SKETCH = os.path.join(HERE, "sketch.ino")
HTML = os.path.join(HERE, "simulasyon.html")
DIAGRAM = os.path.join(HERE, "diagram.json")
BUILD_SRC = os.path.join(HERE, "derleme", "sim", "sim.ino")


def main():
    with open(SKETCH, encoding="utf-8") as f:
        sketch = f.read()
    for gerekli in ("Wire.begin(SDA_PIN, SCL_PIN)", "LED_PIN", "STEPS[] = {0, 15, 30, 60, 90, 180}"):
        if gerekli not in sketch:
            raise SystemExit("sketch.ino eksik/düzeltilmemiş: " + gerekli)

    with open(DIAGRAM, encoding="utf-8") as f:
        diagram = json.load(f)
    pinler = {"esp:D19", "esp:D23", "esp:D18", "esp:D2", "esp:D21", "esp:D22"}
    bag = {"|".join(c[:2]) for c in diagram.get("connections", [])}
    for pin in pinler:
        if not any(pin in b for b in bag):
            raise SystemExit("diagram.json bağlantısı eksik: " + pin)

    js = sketch.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
    with open(HTML, encoding="utf-8") as f:
        html = f.read()
    html, n = re.subn(r"const SKETCH = `[\s\S]*?`;", "const SKETCH = `" + js + "`;", html, count=1)
    if n != 1:
        raise SystemExit("HTML'de SKETCH bloğu bulunamadı")
    with open(HTML, "w", encoding="utf-8") as f:
        f.write(html)

    os.makedirs(os.path.dirname(BUILD_SRC), exist_ok=True)
    shutil.copyfile(SKETCH, BUILD_SRC)
    print("simülasyon hazır:", HTML, "| diagram:", len(diagram["parts"]), "parça /",
          len(diagram["connections"]), "bağlantı")


if __name__ == "__main__":
    main()
