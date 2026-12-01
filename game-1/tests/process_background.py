"""One-off: convert the generated menu background into a project-ready JPG.

Usage: python tests/process_background.py <src> <dst>
Center-crops to 16:9, downscales to at most 1920 px wide, saves as JPEG q87.
"""
import sys
from PIL import Image

TARGET_RATIO = 16.0 / 9.0
MAX_WIDTH = 1920
QUALITY = 87


def main() -> None:
    src, dst = sys.argv[1], sys.argv[2]
    img = Image.open(src).convert("RGB")
    w, h = img.size
    ratio = w / h
    if ratio > TARGET_RATIO:
        new_w = int(h * TARGET_RATIO)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    elif ratio < TARGET_RATIO:
        new_h = int(w / TARGET_RATIO)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    w, h = img.size
    if w > MAX_WIDTH:
        img = img.resize((MAX_WIDTH, int(h * MAX_WIDTH / w)), Image.LANCZOS)
    img.save(dst, "JPEG", quality=QUALITY, optimize=True)
    print(f"src={w}x{h} -> dst={img.size[0]}x{img.size[1]} saved {dst}")


if __name__ == "__main__":
    main()
