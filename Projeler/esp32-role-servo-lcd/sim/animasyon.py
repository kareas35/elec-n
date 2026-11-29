"""simulasyon.html#auto dosyasını Chrome headless ile örnekleyip GIF/PNG kayıtları üretir."""
import os
import shutil
import subprocess

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIM = os.path.join(ROOT, "sim", "simulasyon.html")
GORS = os.path.join(ROOT, "gorsel")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
URL = "file:///" + SIM.replace("\\", "/") + "#auto"
FRAMES = os.path.join(GORS, "_kareler")


def main():
    os.makedirs(FRAMES, exist_ok=True)
    times = list(range(250, 3000, 125))
    paths = []
    for t in times:
        out = os.path.join(FRAMES, f"{t:04d}.png")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--window-size=1200,820", f"--virtual-time-budget={t}",
                        f"--screenshot={out}", URL],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        paths.append(out)
    ims = [Image.open(p).convert("RGB") for p in paths]
    ims[0].save(os.path.join(GORS, "simulasyon.gif"), save_all=True,
                append_images=ims[1:], duration=140, loop=0, optimize=True)
    for i in (2, 8, 14, 20):
        if i < len(ims):
            ims[i].save(os.path.join(GORS, f"sim_durum_{i}.png"))
    shutil.rmtree(FRAMES, ignore_errors=True)
    print("GIF yazıldı:", len(ims), "kare")


if __name__ == "__main__":
    main()
