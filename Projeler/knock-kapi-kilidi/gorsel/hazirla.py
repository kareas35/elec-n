"""gorsel/index.html icin gerekli dosyalari varliklar/ altina kopyalar.

- sema / PCB / 3B render, PDF, BOM, sketch, diagram, README kopyalanir.
- Gerber + Excellon tek ZIP'e toplanir.
- simulasyon_kalip.html icine knock_kilit.ino gomulur -> varliklar/simulasyon.html

Kaynaklar degistiginde bu betigi yeniden calistir:
    python gorsel/hazirla.py
"""
import json
import os
import shutil
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VARLIKLAR = os.path.join(HERE, "varliklar")


def yol(*parca):
    return os.path.join(ROOT, *parca)


KAYNAKLAR = [
    (yol("kicad", "cikti", "sema.png"), "sema.png"),
    (yol("kicad", "cikti", "sema.pdf"), "sema.pdf"),
    (yol("kicad", "cikti", "pcb.png"), "pcb.png"),
    (yol("kicad", "cikti", "pcb_3d.png"), "3d_ust.png"),
    (yol("kicad", "cikti", "3d_izometrik.png"), "3d_izometrik.png"),
    (yol("kicad", "cikti", "bom.csv"), "bom.csv"),
    (yol("kicad", "cikti", "malzeme_listesi.csv"), "malzeme_listesi.csv"),
    (yol("kicad", "cikti", "gerber", "FAB.txt"), "FAB.txt"),
    (yol("yazilim", "knock_kilit", "knock_kilit.ino"), "sketch.ino"),
    (yol("yazilim", "knock_kilit", "diagram.json"), "diagram.json"),
    (yol("yazilim", "knock_kilit", "seri_dogru.log"), "seri_dogru.log"),
    (yol("yazilim", "knock_kilit", "seri_yanlis.log"), "seri_yanlis.log"),
    (yol("yazilim", "knock_kilit", "seri_ogrenme.log"), "seri_ogrenme.log"),
    (yol("README.md"), "README.md"),
]


def gerber_zip():
    hedef = os.path.join(VARLIKLAR, "GERBER.zip")
    gerber = yol("kicad", "cikti", "gerber")
    drill = yol("kicad", "cikti", "drill")
    with zipfile.ZipFile(hedef, "w", zipfile.ZIP_DEFLATED) as z:
        for klasor in (gerber, drill):
            for ad in sorted(os.listdir(klasor)):
                if ad.lower().endswith(".txt"):
                    continue
                z.write(os.path.join(klasor, ad), ad)
    return hedef


def simulasyon():
    kalip = os.path.join(HERE, "simulasyon_kalip.html")
    sketch = yol("yazilim", "knock_kilit", "knock_kilit.ino")
    hedef = os.path.join(VARLIKLAR, "simulasyon.html")
    with open(kalip, encoding="utf-8") as f:
        html = f.read()
    with open(sketch, encoding="utf-8") as f:
        kod = f.read()
    gomulu = json.dumps(kod, ensure_ascii=False).replace("</", "<\\/")
    if "@SKETCH_JSON@" not in html:
        raise SystemExit("simulasyon_kalip.html icinde @SKETCH_JSON@ yok")
    with open(hedef, "w", encoding="utf-8", newline="\n") as f:
        f.write(html.replace("@SKETCH_JSON@", gomulu))
    return hedef


def main():
    eksik = [src for src, _ in KAYNAKLAR if not os.path.isfile(src)]
    if eksik:
        raise SystemExit("Kaynak dosya(lar) yok, once uretim betiklerini calistir:\n  "
                         + "\n  ".join(os.path.relpath(s, ROOT) for s in eksik))
    os.makedirs(VARLIKLAR, exist_ok=True)
    for src, ad in KAYNAKLAR:
        dst = os.path.join(VARLIKLAR, ad)
        shutil.copyfile(src, dst)
        print("kopyalandi:", os.path.relpath(dst, ROOT))
    print("yazildi:", os.path.relpath(gerber_zip(), ROOT))
    print("yazildi:", os.path.relpath(simulasyon(), ROOT))
    print("gorsel ozeti hazir:", os.path.join(HERE, "index.html"))


if __name__ == "__main__":
    main()
