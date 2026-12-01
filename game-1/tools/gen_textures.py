#!/usr/bin/env python3
"""Generate Korean street textures for the Oido hero area.

Everything here is generated from scratch (no external image assets), so the
output is ours to use freely. Each texture is written as a set:
    <name>_diff.png     base colour
    <name>_nor.png      tangent-space normal map (derived from a height field)
    <name>_rough.png    roughness map (derived from the same height field)
    <name>_arm.png      AO + roughness + metallic packed for glTF ORM

Run:  python3 tools/gen_textures.py [--out assets/textures/generated]

Requires Pillow + numpy. Hangul rendering needs a CJK font; Noto Sans CJK KR
is used if present, otherwise the sign textures fall back to shapes only.
"""
import argparse
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# --------------------------------------------------------------------------
# Font handling
# --------------------------------------------------------------------------

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJKkr-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJKkr-Regular.otf",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
]


def find_font(size: int) -> ImageFont.FreeTypeFont | None:
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    # last resort: let Pillow search
    try:
        return ImageFont.truetype("NotoSansCJK-Regular.ttc", size)
    except OSError:
        return None


# --------------------------------------------------------------------------
# Height-field -> normal / roughness / AO
# --------------------------------------------------------------------------

def height_to_normal(height: np.ndarray, strength: float = 2.0) -> Image.Image:
    """Sobel-ish gradient of a height field, encoded as a tangent-space normal."""
    h = height.astype(np.float32) / 255.0
    # wrap-sample so the result tiles
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx = -dx * strength
    ny = -dy * strength
    nz = np.ones_like(nx)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    r = ((nx / length) * 0.5 + 0.5) * 255.0
    g = ((ny / length) * 0.5 + 0.5) * 255.0
    b = ((nz / length) * 0.5 + 0.5) * 255.0
    out = np.stack([r, g, b], axis=-1).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")


def height_to_rough(height: np.ndarray, base: float = 0.72, spread: float = 0.22) -> Image.Image:
    """Raised detail reads slightly rougher; recesses read slightly smoother."""
    h = height.astype(np.float32) / 255.0
    rough = base + (h - 0.5) * spread
    out = (rough.clip(0.05, 0.98) * 255.0).astype(np.uint8)
    return Image.fromarray(out, "L").convert("RGB")


def height_to_ao(height: np.ndarray, radius: int = 6, strength: float = 1.0) -> Image.Image:
    """Cheap AO: blur the height field, then darken where it is below the blur."""
    h = height.astype(np.float32) / 255.0
    img = Image.fromarray((h * 255).astype(np.uint8), "L")
    blurred = img.filter(ImageFilter.GaussianBlur(radius))
    b = np.asarray(blurred, dtype=np.float32) / 255.0
    ao = 1.0 - np.clip((b - h) * strength, 0.0, 1.0)
    return Image.fromarray((ao * 255).astype(np.uint8), "L")


# --------------------------------------------------------------------------
# Noise helpers
# --------------------------------------------------------------------------

def value_noise(w: int, h: int, cells: int, rng: np.random.Generator) -> np.ndarray:
    """Tileable smooth value noise in [0,1]."""
    g = rng.random((cells, cells)).astype(np.float32)
    # bilinear upsample, wrapping so it tiles
    ys = np.linspace(0, cells, h, endpoint=False)
    xs = np.linspace(0, cells, w, endpoint=False)
    y0 = np.floor(ys).astype(int) % cells
    x0 = np.floor(xs).astype(int) % cells
    y1 = (y0 + 1) % cells
    x1 = (x0 + 1) % cells
    fy = (ys - np.floor(ys))[:, None]
    fx = (xs - np.floor(xs))[None, :]
    # smoothstep
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    a = g[np.ix_(y0, x0)]
    b = g[np.ix_(y0, x1)]
    c = g[np.ix_(y1, x0)]
    d = g[np.ix_(y1, x1)]
    top = a * (1 - fx) + b * fx
    bot = c * (1 - fx) + d * fx
    return top * (1 - fy) + bot * fy


def fbm(w: int, h: int, octaves: int, rng: np.random.Generator, base_cells: int = 4) -> np.ndarray:
    total = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    norm = 0.0
    cells = base_cells
    for _ in range(octaves):
        total += value_noise(w, h, cells, rng) * amp
        norm += amp
        amp *= 0.5
        cells *= 2
    return total / norm


def grunge(w: int, h: int, rng: np.random.Generator, amount: float = 0.18) -> np.ndarray:
    """Multiply-in grime, streaks and blotches. Returns a [0,1] multiplier."""
    base = fbm(w, h, 5, rng, 3)
    streaks = fbm(w, h, 3, rng, 8)
    # vertical streaks: stretch noise along y
    streak_img = Image.fromarray((streaks * 255).astype(np.uint8), "L").resize((w, h // 8 + 1))
    streak_img = streak_img.resize((w, h), Image.BILINEAR)
    s = np.asarray(streak_img, dtype=np.float32) / 255.0
    m = 1.0 - amount * (1.0 - base) - amount * 0.8 * (1.0 - s)
    return m.clip(0.35, 1.0)


# --------------------------------------------------------------------------
# Texture builders
# --------------------------------------------------------------------------

def save_set(out_dir: str, name: str, diff: Image.Image, height: np.ndarray,
             rough_base: float = 0.72, normal_strength: float = 2.0,
             metallic: float = 0.0, ao_strength: float = 1.0) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    paths = {}
    diff.save(os.path.join(out_dir, f"{name}_diff.png"))
    paths["diff"] = f"{name}_diff.png"

    nor = height_to_normal(height, normal_strength)
    nor.save(os.path.join(out_dir, f"{name}_nor.png"))
    paths["nor"] = f"{name}_nor.png"

    rough = height_to_rough(height, rough_base)
    rough.save(os.path.join(out_dir, f"{name}_rough.png"))
    paths["rough"] = f"{name}_rough.png"

    ao = height_to_ao(height, strength=ao_strength)
    ao.save(os.path.join(out_dir, f"{name}_ao.png"))
    paths["ao"] = f"{name}_ao.png"

    # ORM packed (occlusion, roughness, metallic) for glTF
    r_ch = np.asarray(rough.convert("L"), dtype=np.uint8)
    m_ch = np.full_like(r_ch, int(metallic * 255))
    orm = np.stack([np.asarray(ao, dtype=np.uint8), r_ch, m_ch], axis=-1)
    Image.fromarray(orm, "RGB").save(os.path.join(out_dir, f"{name}_orm.png"))
    paths["orm"] = f"{name}_orm.png"
    return paths


def tex_shop_sign(name: str, korean: str, sub: str, bg, fg, w=512, h=256,
                  vertical: bool = False, seed: int = 0) -> tuple[Image.Image, np.ndarray]:
    """A Korean shop sign: solid panel, Hangul wordmark, optional sub-line."""
    rng = np.random.default_rng(seed)
    W, H = (256, 1024) if vertical else (w, h)
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    # panel edge / frame
    frame = tuple(max(0, c - 34) for c in bg)
    d.rectangle([0, 0, W - 1, H - 1], outline=frame, width=max(3, W // 90))

    font_size = int(H * 0.42) if vertical else int(H * 0.46)
    font = find_font(font_size) or ImageFont.load_default()

    if vertical:
        # characters stacked vertically
        step = (H - 40) / max(1, len(korean))
        fs = int(min(step * 0.82, W * 0.72))
        f = find_font(fs) or font
        for i, ch in enumerate(korean):
            bb = d.textbbox((0, 0), ch, font=f)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            x = (W - tw) / 2 - bb[0]
            y = 20 + i * step + (step - th) / 2 - bb[1]
            d.text((x, y), ch, font=f, fill=fg)
    else:
        bb = d.textbbox((0, 0), korean, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text(((W - tw) / 2 - bb[0], (H - th) / 2 - bb[1] - H * 0.06), korean, font=font, fill=fg)
        if sub:
            f2 = find_font(max(12, int(H * 0.14))) or font
            b2 = d.textbbox((0, 0), sub, font=f2)
            d.text(((W - (b2[2] - b2[0])) / 2 - b2[0], H * 0.74), sub, font=f2, fill=fg)

    arr = np.asarray(img, dtype=np.float32) / 255.0
    gr = grunge(W, H, rng, 0.10)
    arr = arr * gr[..., None]

    # height: the sign face is flat, the frame is raised
    height = np.full((H, W), 128, dtype=np.uint8)
    fr = max(3, W // 90)
    height[:fr, :] = 190
    height[-fr:, :] = 190
    height[:, :fr] = 190
    height[:, -fr:] = 190
    height = height + (rng.random((H, W)) * 10 - 5).astype(np.int16)
    return Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)), height.clip(0, 255).astype(np.uint8)


def tex_awning(name: str, c1, c2, stripes: int = 8, w=512, h=256, seed: int = 0):
    """Korean vinyl shop awning: alternating stripes, slight sag, weathering."""
    rng = np.random.default_rng(seed)
    arr = np.zeros((h, w, 3), dtype=np.float32)
    sw = w / stripes
    for i in range(stripes):
        col = c1 if i % 2 == 0 else c2
        x0, x1 = int(i * sw), int((i + 1) * sw)
        arr[:, x0:x1] = col
    # horizontal seam lines
    for y in range(0, h, max(8, h // 20)):
        arr[y:y + 2, :] *= 0.86
    gr = grunge(w, h, rng, 0.22)
    arr = arr * gr[..., None]

    height = np.full((h, w), 120, dtype=np.uint8)
    for y in range(0, h, max(8, h // 20)):
        height[y:y + 2, :] = 150
    height = height + (rng.random((h, w)) * 8 - 4).astype(np.int16)
    return Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)), height.clip(0, 255).astype(np.uint8)


def tex_shutter(name: str, base, w=512, h=512, seed: int = 0):
    """Rolling security shutter: horizontal corrugated slats."""
    rng = np.random.default_rng(seed)
    slat = 18
    height = np.zeros((h, w), dtype=np.float32)
    for y in range(h):
        # rounded slat profile
        t = (y % slat) / slat
        height[y, :] = 90 + 110 * math.sin(t * math.pi)
    arr = np.repeat(height[..., None], 3, axis=2) / height.max()
    arr = arr * np.array(base, dtype=np.float32)
    arr = arr.clip(0, 1)
    gr = grunge(w, h, rng, 0.26)
    arr = arr * gr[..., None]
    h8 = (height / height.max() * 255).astype(np.uint8)
    return Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)), h8


def tex_concrete_wall(name: str, tint, w=512, h=512, seed: int = 0, blocks: bool = False):
    rng = np.random.default_rng(seed)
    n = fbm(w, h, 6, rng, 4)
    fine = fbm(w, h, 3, rng, 24)
    base = np.array(tint, dtype=np.float32)
    shade = (0.82 + 0.30 * n + 0.10 * fine)[..., None]
    arr = base[None, None, :] * shade
    arr = arr.clip(0, 1)
    height = (n * 0.7 + fine * 0.3) * 255

    if blocks:
        d = ImageDraw.Draw(Image.fromarray((arr * 255).astype(np.uint8)))
        img = Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        bh, bw = h // 8, w // 4
        for row in range(9):
            y = row * bh
            off = (bw // 2) if row % 2 else 0
            for col in range(5):
                x = col * bw + off
                d.rectangle([x, y, x + bw, y + bh], outline=(70, 70, 72), width=3)
        arr = np.asarray(img, dtype=np.float32) / 255.0
        hm = Image.fromarray(height.astype(np.uint8), "L")
        dm = ImageDraw.Draw(hm)
        for row in range(9):
            y = row * bh
            off = (bw // 2) if row % 2 else 0
            for col in range(5):
                x = col * bw + off
                dm.rectangle([x, y, x + bw, y + bh], outline=40, width=3)
        height = np.asarray(hm, dtype=np.float32)

    gr = grunge(w, h, rng, 0.20)
    arr = arr * gr[..., None]
    return (Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)),
            height.clip(0, 255).astype(np.uint8))


def tex_brick(name: str, mortar, brick_cols, w=512, h=512, seed: int = 0):
    rng = np.random.default_rng(seed)
    img = Image.new("RGB", (w, h), mortar)
    d = ImageDraw.Draw(img)
    height = Image.new("L", (w, h), 60)
    dh = ImageDraw.Draw(height)
    bw, bh = w // 8, h // 16
    for row in range(17):
        y = row * bh
        off = -(bw // 2) if row % 2 else 0
        for col in range(10):
            x = col * bw + off
            c = brick_cols[rng.integers(0, len(brick_cols))]
            c = tuple(int(v * (0.88 + 0.24 * rng.random())) for v in c)
            d.rectangle([x + 2, y + 2, x + bw - 2, y + bh - 2], fill=c)
            dh.rectangle([x + 2, y + 2, x + bw - 2, y + bh - 2], fill=200)
    arr = np.asarray(img, dtype=np.float32) / 255.0
    gr = grunge(w, h, rng, 0.18)
    arr = arr * gr[..., None]
    return (Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)),
            np.asarray(height, dtype=np.uint8))


def tex_apartment_wall(name: str, tint, floors: int = 15, bays: int = 6,
                       w=512, h=1024, seed: int = 0, lit_ratio: float = 0.25):
    """Korean apartment tower facade: regular window grid, some lit, some with AC units.

    The window openings are recessed in the height map, so the flat wall gains
    real depth when lit. Balcony bands alternate with plain wall floors.
    """
    rng = np.random.default_rng(seed)
    base = np.array(tint, dtype=np.float32)
    n = fbm(w, h, 5, rng, 3)
    arr = np.ones((h, w, 3), dtype=np.float32) * base[None, None, :]
    arr = arr * (0.88 + 0.22 * n)[..., None]

    height = np.full((h, w), 150, dtype=np.float32)
    fh = h // floors
    bw = w // bays

    for f in range(floors):
        y0 = f * fh
        y1 = y0 + fh
        # balcony band on every other floor (very Korean)
        is_balcony = (f % 2 == 1)
        if is_balcony:
            arr[y1 - 6:y1, :, :] *= 0.55      # slab shadow line
            height[y1 - 6:y1, :] = 215        # protruding slab
        for b in range(bays):
            x0 = b * bw
            # window inset
            wx0, wx1 = x0 + int(bw * 0.26), x0 + int(bw * 0.74)
            wy0, wy1 = y0 + int(fh * 0.28), y0 + int(fh * 0.72)
            lit = rng.random() < lit_ratio
            if lit:
                warm = np.array([1.0, 0.86, 0.62]) * (0.55 + 0.35 * rng.random())
                arr[wy0:wy1, wx0:wx1] = warm
            else:
                # dark glass, slight sky reflection at the top
                glass = np.array([0.18, 0.22, 0.27]) * (0.8 + 0.4 * rng.random())
                arr[wy0:wy1, wx0:wx1] = glass
                arr[wy0:wy0 + (wy1 - wy0) // 3, wx0:wx1] *= 1.5
            height[wy0:wy1, wx0:wx1] = 60     # recessed opening
            # window frame
            height[wy0 - 2:wy0, wx0:wx1] = 175
            height[wy1:wy1 + 2, wx0:wx1] = 175
            # AC condenser on some bays
            if rng.random() < 0.22:
                ax0, ax1 = wx1 - 18, wx1 - 2
                ay0, ay1 = wy1 - 16, wy1 - 2
                arr[ay0:ay1, ax0:ax1] = np.array([0.78, 0.79, 0.80])
                height[ay0:ay1, ax0:ax1] = 235

    gr = grunge(w, h, rng, 0.14)
    arr = arr * gr[..., None]
    return (Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)),
            height.clip(0, 255).astype(np.uint8))


def tex_asphalt(name: str, w=512, h=512, seed: int = 0):
    rng = np.random.default_rng(seed)
    n = fbm(w, h, 6, rng, 8)
    fine = fbm(w, h, 2, rng, 64)
    agg = rng.random((h, w))
    base = 0.115 + 0.055 * n + 0.03 * fine
    speck = np.where(agg > 0.965, 0.16, 0.0)
    base = base + speck
    arr = np.stack([base * 0.98, base, base * 1.04], axis=-1)
    height = (n * 0.55 + fine * 0.45) * 255
    gr = grunge(w, h, rng, 0.12)
    arr = arr * gr[..., None]
    return (Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)),
            height.clip(0, 255).astype(np.uint8))


def tex_pavement(name: str, w=512, h=512, seed: int = 0):
    """Korean sidewalk paving: square blocks with visible joints."""
    rng = np.random.default_rng(seed)
    n = fbm(w, h, 5, rng, 6)
    base = 0.46 + 0.14 * n
    arr = np.stack([base * 1.0, base * 0.99, base * 0.96], axis=-1)
    img = Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    height = Image.new("L", (w, h), 190)
    dh = ImageDraw.Draw(height)
    bs = w // 8
    for y in range(0, h + bs, bs):
        d.line([(0, y), (w, y)], fill=(58, 58, 60), width=3)
        dh.line([(0, y), (w, y)], fill=60, width=3)
    for x in range(0, w + bs, bs):
        d.line([(x, 0), (x, h)], fill=(58, 58, 60), width=3)
        dh.line([(x, 0), (x, h)], fill=60, width=3)
    arr = np.asarray(img, dtype=np.float32) / 255.0
    gr = grunge(w, h, rng, 0.18)
    arr = arr * gr[..., None]
    return (Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)),
            np.asarray(height, dtype=np.uint8))


def tex_shopfront(name: str, korean: str, w=512, h=512, seed: int = 0):
    """Ground-floor shopfront: glass, door, sign band above, interior suggestion."""
    rng = np.random.default_rng(seed)
    arr = np.ones((h, w, 3), dtype=np.float32) * np.array([0.82, 0.81, 0.79])
    height = np.full((h, w), 170, dtype=np.float32)

    # sign band across the top
    arr[0:int(h * 0.18), :, :] = np.array([0.90, 0.88, 0.84])
    height[0:int(h * 0.18), :] = 200

    # glass panels
    gx0, gx1 = int(w * 0.04), int(w * 0.96)
    gy0, gy1 = int(h * 0.22), int(h * 0.94)
    glass = np.array([0.13, 0.16, 0.20])
    # interior hint: warm patch behind the glass
    arr[gy0:gy1, gx0:gx1] = glass
    warm = np.array([0.95, 0.78, 0.50]) * 0.55
    ix0, ix1 = int(w * 0.30), int(w * 0.62)
    iy0, iy1 = int(h * 0.45), int(h * 0.80)
    arr[iy0:iy1, ix0:ix1] = warm
    # mullions
    for mx in range(gx0, gx1, max(24, (gx1 - gx0) // 5)):
        arr[gy0:gy1, mx:mx + 4] = np.array([0.30, 0.31, 0.33])
        height[gy0:gy1, mx:mx + 4] = 195
    arr[gy0:gy0 + 4, gx0:gx1] = np.array([0.30, 0.31, 0.33])
    height[gy0:gy0 + 4, gx0:gx1] = 195
    height[gy0:gy1, gx0:gx1] = 95

    img = Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    font = find_font(int(h * 0.11)) or ImageFont.load_default()
    bb = d.textbbox((0, 0), korean, font=font)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], h * 0.03), korean, font=font,
           fill=(40, 34, 28))

    arr = np.asarray(img, dtype=np.float32) / 255.0
    gr = grunge(w, h, rng, 0.12)
    arr = arr * gr[..., None]
    return (Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)),
            height.clip(0, 255).astype(np.uint8))


def tex_roof(name: str, tint, w=512, h=512, seed: int = 0):
    rng = np.random.default_rng(seed)
    n = fbm(w, h, 6, rng, 5)
    fine = fbm(w, h, 3, rng, 20)
    base = np.array(tint, dtype=np.float32)
    arr = base[None, None, :] * (0.80 + 0.34 * n + 0.10 * fine)[..., None]
    arr = arr.clip(0, 1)
    # waterproofing seams
    for y in range(0, h, 64):
        arr[y:y + 3, :, :] *= 0.72
    gr = grunge(w, h, rng, 0.24)
    arr = arr * gr[..., None]
    height = (n * 0.6 + fine * 0.4) * 255
    return (Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8)),
            height.clip(0, 255).astype(np.uint8))


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

SIGNS = [
    # (korean, sub, bg, fg, vertical)
    ("김밥천국", "분식 · 김밥 · 라면", (214, 52, 44), (255, 250, 240), False),
    ("세탁방", "세탁 전문", (36, 84, 160), (255, 255, 255), False),
    ("부동산", "전 · 월세", (28, 96, 60), (255, 252, 240), False),
    ("약국", "처방조제", (24, 110, 96), (255, 255, 255), False),
    ("커피", "CAFE", (94, 62, 40), (255, 250, 240), False),
    ("치킨", "후라이드 · 양념", (198, 40, 34), (255, 255, 255), False),
    ("편의점", "24시간", (26, 92, 168), (255, 255, 255), False),
    ("미용실", "헤어 · 파마", (120, 60, 120), (255, 250, 255), False),
    ("떡방", "떡 · 한과", (176, 130, 60), (255, 252, 240), False),
    ("노래방", "KARAOKE", (150, 30, 60), (255, 245, 240), False),
    ("삼겹살", "구이 전문", (150, 54, 30), (255, 250, 240), False),
    ("문구", "학용품", (30, 90, 130), (255, 255, 255), False),
]

VERTICAL_SIGNS = [
    ("호프", (200, 46, 40), (255, 250, 235)),
    ("당구장", (26, 60, 140), (255, 255, 255)),
    ("PC방", (30, 30, 34), (120, 220, 255)),
    ("모텔", (120, 30, 90), (255, 245, 250)),
    ("치과", (30, 110, 150), (255, 255, 255)),
    ("한의원", (40, 100, 60), (255, 252, 240)),
]

AWNING_COLORS = [
    ((212, 46, 44), (240, 238, 232)),
    ((36, 92, 176), (240, 238, 232)),
    ((34, 130, 70), (240, 238, 232)),
    ((220, 150, 30), (240, 238, 232)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="assets/textures/generated")
    args = ap.parse_args()
    out = args.out
    os.makedirs(out, exist_ok=True)
    made = []

    # --- Korean shop signs -------------------------------------------------
    for i, (kr, sub, bg, fg, _vert) in enumerate(SIGNS):
        img, hgt = tex_shop_sign(f"sign_{i:02d}", kr, sub, bg, fg, seed=100 + i)
        made.append(save_set(out, f"sign_{i:02d}", img, hgt, rough_base=0.34,
                             normal_strength=1.2, ao_strength=0.7))

    # --- vertical projecting signs ----------------------------------------
    for i, (kr, bg, fg) in enumerate(VERTICAL_SIGNS):
        img, hgt = tex_shop_sign(f"vsign_{i:02d}", kr, "", bg, fg, vertical=True,
                                 seed=200 + i)
        made.append(save_set(out, f"vsign_{i:02d}", img, hgt, rough_base=0.30,
                             normal_strength=1.2, ao_strength=0.7))

    # --- awnings -----------------------------------------------------------
    for i, (c1, c2) in enumerate(AWNING_COLORS):
        img, hgt = tex_awning(f"awning_{i:02d}", np.array(c1) / 255.0,
                              np.array(c2) / 255.0, seed=300 + i)
        made.append(save_set(out, f"awning_{i:02d}", img, hgt, rough_base=0.62,
                             normal_strength=1.6))

    # --- shutters ----------------------------------------------------------
    for i, base in enumerate([(0.42, 0.44, 0.46), (0.36, 0.38, 0.40), (0.50, 0.48, 0.44)]):
        img, hgt = tex_shutter(f"shutter_{i:02d}", base, seed=400 + i)
        made.append(save_set(out, f"shutter_{i:02d}", img, hgt, rough_base=0.55,
                             normal_strength=2.6, metallic=0.55))

    # --- walls -------------------------------------------------------------
    for i, tint in enumerate([(0.80, 0.79, 0.77), (0.72, 0.71, 0.69), (0.86, 0.84, 0.80)]):
        img, hgt = tex_concrete_wall(f"wall_concrete_{i:02d}", tint, seed=500 + i)
        made.append(save_set(out, f"wall_concrete_{i:02d}", img, hgt, rough_base=0.86,
                             normal_strength=1.3))
    for i, tint in enumerate([(0.78, 0.76, 0.72), (0.70, 0.68, 0.64)]):
        img, hgt = tex_concrete_wall(f"wall_block_{i:02d}", tint, blocks=True, seed=520 + i)
        made.append(save_set(out, f"wall_block_{i:02d}", img, hgt, rough_base=0.88,
                             normal_strength=2.2))

    # --- brick -------------------------------------------------------------
    img, hgt = tex_brick("wall_brick_00", (150, 146, 140),
                         [(150, 78, 62), (138, 70, 56), (160, 86, 68)], seed=600)
    made.append(save_set(out, "wall_brick_00", img, hgt, rough_base=0.90,
                         normal_strength=2.6))

    # --- apartment facades (the Korean residential look) -------------------
    for i, tint in enumerate([(0.86, 0.85, 0.82), (0.80, 0.79, 0.76), (0.90, 0.88, 0.84),
                              (0.76, 0.77, 0.78)]):
        img, hgt = tex_apartment_wall(f"facade_apt_{i:02d}", tint, floors=15, bays=6,
                                      seed=700 + i)
        made.append(save_set(out, f"facade_apt_{i:02d}", img, hgt, rough_base=0.66,
                             normal_strength=2.4))

    # --- shopfronts --------------------------------------------------------
    for i, (kr, _s, _bg, _fg, _v) in enumerate(SIGNS[:6]):
        img, hgt = tex_shopfront(f"shopfront_{i:02d}", kr, seed=800 + i)
        made.append(save_set(out, f"shopfront_{i:02d}", img, hgt, rough_base=0.30,
                             normal_strength=1.8, metallic=0.10))

    # --- ground ------------------------------------------------------------
    img, hgt = tex_asphalt("asphalt_00", seed=900)
    made.append(save_set(out, "asphalt_00", img, hgt, rough_base=0.90,
                         normal_strength=1.8))
    img, hgt = tex_pavement("pavement_00", seed=910)
    made.append(save_set(out, "pavement_00", img, hgt, rough_base=0.84,
                         normal_strength=2.2))

    # --- roofs -------------------------------------------------------------
    for i, tint in enumerate([(0.52, 0.53, 0.55), (0.44, 0.45, 0.47), (0.60, 0.58, 0.54)]):
        img, hgt = tex_roof(f"roof_{i:02d}", tint, seed=950 + i)
        made.append(save_set(out, f"roof_{i:02d}", img, hgt, rough_base=0.92,
                             normal_strength=1.5))

    print(f"Generated {len(made)} texture sets in {out}")
    total = sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out) if f.endswith('.png'))
    print(f"Total size: {total/1e6:.1f} MB across {len(os.listdir(out))} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
