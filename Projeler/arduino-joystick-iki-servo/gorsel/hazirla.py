"""gorsel/index.html için gerekli dosyaları sayfanın kendi alt klasörüne kopyalar.

Uygulama içi tarayıcı üst klasöre (..) erişime izin vermediği için
şema/PCB/3B çıktıları ve canlı simülasyon buraya kopyalanır.
Kaynak dosyalar değiştiğinde bu betiği yeniden çalıştır.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VARLIKLAR = os.path.join(HERE, "varliklar")

KAYNAKLAR = [
    (os.path.join(ROOT, "kicad", "cikti", "sema.png"), "sema.png"),
    (os.path.join(ROOT, "kicad", "cikti", "pcb.png"), "pcb.png"),
    (os.path.join(ROOT, "kicad", "cikti", "3d_ust.png"), "3d_ust.png"),
    (os.path.join(ROOT, "kicad", "cikti", "3d_izometrik.png"), "3d_izometrik.png"),
    (os.path.join(ROOT, "sim", "simulasyon.html"), "simulasyon.html"),
    (os.path.join(ROOT, "kicad", "cikti", "sema.pdf"), "sema.pdf"),
    (os.path.join(ROOT, "kicad", "cikti", "bom.csv"), "bom.csv"),
    (os.path.join(ROOT, "kicad", "cikti", "gerber",
                  "arduino_joystick_iki_servo_GERBER.zip"), "GERBER.zip"),
    (os.path.join(ROOT, "kicad", "cikti", "gerber", "FAB.txt"), "FAB.txt"),
    (os.path.join(ROOT, "sim", "sketch.ino"), "sketch.ino"),
    (os.path.join(ROOT, "sim", "diagram.json"), "diagram.json"),
    (os.path.join(ROOT, "README.md"), "README.md"),
]


def main():
    eksik = [src for src, _ in KAYNAKLAR if not os.path.isfile(src)]
    if eksik:
        raise SystemExit(
            "Kaynak dosya(lar) yok, önce üretim betiklerini çalıştır:\n  "
            + "\n  ".join(os.path.relpath(src, ROOT) for src in eksik)
        )
    os.makedirs(VARLIKLAR, exist_ok=True)
    for src, name in KAYNAKLAR:
        dst = os.path.join(VARLIKLAR, name)
        shutil.copyfile(src, dst)
        print("kopyalandı:", os.path.relpath(dst, ROOT))
    print("görsel özeti hazır:", os.path.join(HERE, "index.html"))


if __name__ == "__main__":
    main()
