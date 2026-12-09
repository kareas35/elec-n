"""KiCad PNG render'larini web icin WebP'ye cevirir.

Kullanim:
  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" make_webp.py <assets-dizini>
"""
import glob
import os
import sys

from PIL import Image


def convert(folder, quality):
    total_in = total_out = 0
    for src in sorted(glob.glob(os.path.join(folder, "*.png"))):
        dst = src[:-4] + ".webp"
        im = Image.open(src).convert("RGB")
        im.save(dst, "WEBP", quality=quality, method=6)
        total_in += os.path.getsize(src)
        total_out += os.path.getsize(dst)
        os.remove(src)
    return total_in, total_out


def main():
    if len(sys.argv) < 2:
        raise SystemExit("assets dizini gerekli")
    assets = sys.argv[1]
    for folder, quality in (("render", 90), ("turntable", 82)):
        a, b = convert(os.path.join(assets, folder), quality)
        print(f"{folder}: {a/1024:.0f} KB PNG -> {b/1024:.0f} KB WebP")


if __name__ == "__main__":
    main()
