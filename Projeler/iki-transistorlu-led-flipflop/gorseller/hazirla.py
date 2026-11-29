"""Proje sayfasının kullandığı üretim görsellerini kendi klasörüne kopyalar.

Kaynak: kicad/cikti/ altındaki KiCad çıktıları. Betik, görseller değiştiğinde
yeniden çalıştırılır; sayfa yalnızca gorseller/uretim/ klasörünü okur.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CIKTI = os.path.join(ROOT, "kicad", "cikti")
HEDEF = os.path.join(HERE, "uretim")

DOSYALAR = [
    "sema.png",
    "pcb.png",
    "3d_ust.png",
    "3d_izometrik.png",
]


def main():
    os.makedirs(HEDEF, exist_ok=True)
    for name in DOSYALAR:
        src = os.path.join(CIKTI, name)
        if not os.path.isfile(src):
            raise SystemExit("Kaynak dosya yok: " + src)
        shutil.copyfile(src, os.path.join(HEDEF, name))
        print("kopyalandı:", os.path.join("gorseller", "uretim", name))


if __name__ == "__main__":
    main()
