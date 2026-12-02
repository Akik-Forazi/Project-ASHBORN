#!/usr/bin/env python3
"""Post-pass for "The Walk" storyboard (Project-ASHBORN Game 1 opening).

Reads the 6 AI-generated base panels from raw/ and writes the final
storyboard panels:

  01 normal market      -> subtle grain + gentle vignette (no card)
  02 flicker 1 (market) -> cold editorial flash grade (desaturate, contrast,
                           cold shift, slight lift) + grain
  03 the Ajumma         -> title card "THE AJUMMA — jjajangmyeon cart owner"
  04 flicker 2 (corridor) -> same flash grade as 02
  05 Mateo + Foreman Kim -> stacked title cards on the right
  06 gate / cut to black -> vignette + bottom fade to black

Title cards are rendered by PIL (deterministic spelling, clean sans
typography, Korean-drama intro card style: tracked caps name, thin rule,
smaller role line, soft scrim behind for legibility). The AI only paints
the plate; it never paints text.

Usage: python3 the_walk_post.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

SB = ("/home/z/my-project/download/Project-ASHBORN/game-1/"
      "assets/storyboard/the_walk")
RAW = f"{SB}/raw"
W, H = 1344, 768

FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_R = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def font(paths, size):
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise SystemExit(f"no font found in {paths}")


F_NAME = font(FONTS, 46)
F_ROLE = font(FONT_R, 27)


def load(name):
    im = Image.open(f"{RAW}/{name}.png").convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    return im


def grain(im, amount=5):
    a = np.asarray(im).astype(np.int16)
    rng = np.random.default_rng(7)
    n = rng.integers(-amount, amount + 1, a.shape, dtype=np.int16)
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def vignette(im, strength=0.30):
    a = np.asarray(im).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    v = 1.0 - strength * np.clip(r - 0.55, 0, 1) ** 1.5
    return Image.fromarray((np.clip(a * v[..., None], 0, 1) * 255).astype(np.uint8))


def flicker_grade(im):
    """Cold, slightly overexposed editorial flash — NOT supernatural."""
    im = ImageEnhance.Color(im).enhance(0.72)
    im = ImageEnhance.Contrast(im).enhance(1.10)
    im = ImageEnhance.Brightness(im).enhance(1.05)
    a = np.asarray(im).astype(np.float32)
    a[..., 2] *= 1.03  # cold blue shift
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def fade_to_black_bottom(im, frac=0.34, power=1.6):
    a = np.asarray(im).astype(np.float32) / 255.0
    yy = np.arange(H) / H
    f = np.clip((yy - (1 - frac)) / frac, 0, 1) ** power
    a *= (1 - f)[:, None, None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def tracked(draw, xy, text, font, fill, tracking=8):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return x - tracking


def title_card(im, x, y, name, role, scrim=True):
    """Korean-drama style intro card: tracked caps name, thin rule, role."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # measure tracked width
    wid = 0
    for ch in name:
        wid += d.textlength(ch, font=F_NAME) + 8
    wid -= 8
    role_w = d.textlength(role, font=F_ROLE)
    block_w = int(max(wid, role_w)) + 56
    block_h = 170
    if scrim:  # soft dark gradient behind the text block (left edge solid)
        for i in range(block_w):
            a = int(150 * (1 - i / block_w))
            d.rectangle([x + i, y - 34, x + i + 1, y + block_h - 34], fill=(6, 9, 13, a))
    tx = x + 28
    nx = tracked(d, (tx, y), name, F_NAME, (242, 246, 250, 255))
    d.rectangle([tx, y + 66, tx + min(wid, 430), y + 69], fill=(242, 246, 250, 235))
    d.text((tx, y + 86), role, font=F_ROLE, fill=(196, 205, 214, 255))
    out = im.convert("RGBA")
    out.alpha_composite(overlay)
    return out.convert("RGB")


SLATE_H = 80
F_HDR = font(FONTS, 15)
F_L1 = font(FONTS, 17)
F_L2 = font(FONT_R, 15)


def slate(im, header, l1, l2):
    """Game-production slate bar under the panel: shot id, timing at 60 fps,
    camera/plate/audio data for engine implementation (not film credits)."""
    W2, H2 = im.size
    out = Image.new("RGB", (W2, H2 + SLATE_H), (14, 17, 21))
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    d.rectangle([0, H2, W2, H2 + 2], fill=(70, 80, 92))
    for text, f, color, y in ((header, F_HDR, (148, 158, 170), H2 + 8),
                              (l1, F_L1, (236, 241, 246), H2 + 30),
                              (l2, F_L2, (168, 178, 190), H2 + 54)):
        if d.textlength(text, font=f) > W2 - 32:
            print(f"  WARNING: slate line overflows: {text[:50]}...")
        d.text((16, y), text, font=f, fill=color)
    return out


def hdr(n):
    return (f"THE WALK — GAME 1 OPENING CINEMATIC (GODOT 4.7) — "
            f"PANEL {n:02d}/06 — CONCEPT STORYBOARD, O-C00 COMPANION")


SLATES = {
    1: ("SHOT 01 · NORMAL · 0:00–0:09 (540 f @ 60 fps) · CAM: OTS follow, eye 1.9 m, FOV 68, dolly 1.4 m/s on Oido-ro",
        "PLATE: concept — Ahsan rig + market set pending · ENGINE REF: eng_cam_01_street.png (oido_realistic_map.glb @ dawn)"),
    2: ("SHOT 02 · FLICKER 1 · 0:04.20 · 1 FRAME = 16.7 ms @ 60 fps · CAM: unchanged — no cut, Ahsan never reacts",
        "VFX: single-frame swap Ahsan→Zero (tactical rig) + blood decal on wet asphalt · cold LUT (sat 0.72, contrast 1.10, lift 1.05)"),
    3: ("SHOT 03 · NORMAL + TITLE UI · 0:09–0:16 · CAM: OTS follow continues · UI: CanvasLayer side card, slide-in 0.4 s, hold 2.5 s",
        "CARD: THE AJUMMA — jjajangmyeon cart owner · PLATE: concept — ajumma NPC + cart prop pending · AUD: steam, ladle, walla"),
    4: ("SHOT 04 · FLICKER 2 · 0:12.60 · 1 FRAME = 16.7 ms @ 60 fps · CAM: unchanged — no cut, Ahsan never reacts",
        "VFX: single-frame env swap → corridor + Zero (rifle stock grip, muzzle down), bodies as dim silhouettes · cold LUT"),
    5: ("SHOT 05 · NORMAL + TITLE UI ×2 · 0:16–0:24 · CARDS: MATEO — Filipino coworker / FOREMAN KIM — yard boss",
        "UI: CanvasLayer side cards, sequential · PLATE: concept — yard NPC models pending (U-036 cast) · AUD: gulls, container clank, wind"),
    6: ("SHOT 06 · FINAL · 0:24–0:30 · CAM: OTS follow → hold at gate · AUD: keyfob two-note chirp @ 0:27.5 (D-013) — fob in pocket",
        "FADE 0.6 s → CUT TO BLACK → handover to playable O-C01 (match cut on gate light) · ENGINE REF: eng_cam_02_approach.png"),
}


def main():
    finals = []

    p1 = slate(grain(vignette(load("p1_market_base"), 0.18)), hdr(1), *SLATES[1])
    p1.save(f"{SB}/01_the_walk_normal_market.png"); finals.append("01_the_walk_normal_market.png")

    p2 = slate(grain(vignette(flicker_grade(load("p2_flicker1_base")))), hdr(2), *SLATES[2])
    p2.save(f"{SB}/02_the_walk_flicker1_zero_market.png"); finals.append("02_the_walk_flicker1_zero_market.png")

    p3 = grain(vignette(load("p3_ajumma_base"), 0.18))
    p3 = title_card(p3, W - 560, 300, "THE AJUMMA", "jjajangmyeon cart owner")
    p3 = slate(p3, hdr(3), *SLATES[3])
    p3.save(f"{SB}/03_the_walk_ajumma_titlecard.png"); finals.append("03_the_walk_ajumma_titlecard.png")

    p4 = slate(grain(vignette(flicker_grade(load("p4_flicker2_base")))), hdr(4), *SLATES[4])
    p4.save(f"{SB}/04_the_walk_flicker2_zero_corridor.png"); finals.append("04_the_walk_flicker2_zero_corridor.png")

    p5 = grain(vignette(load("p5_mateo_kim_base"), 0.18))
    p5 = title_card(p5, W - 560, 250, "MATEO", "Filipino coworker")
    p5 = title_card(p5, W - 560, 430, "FOREMAN KIM", "yard boss")
    p5 = slate(p5, hdr(5), *SLATES[5])
    p5.save(f"{SB}/05_the_walk_mateo_kim_titlecards.png"); finals.append("05_the_walk_mateo_kim_titlecards.png")

    p6 = slate(grain(fade_to_black_bottom(vignette(load("p6_gate_base"), 0.26))), hdr(6), *SLATES[6])
    p6.save(f"{SB}/06_the_walk_gate_cut_to_black.png"); finals.append("06_the_walk_gate_cut_to_black.png")

    # numeric self-check: dimensions + non-blank + card presence
    for f in finals:
        im = Image.open(f"{SB}/{f}").convert("L")
        h = im.histogram()
        nonwhite = 1 - h[255] / sum(h)
        print(f"{f}: {im.size} non-white={nonwhite:.3f} bytes={os.path.getsize(f'{SB}/{f}')//1024}KB")


if __name__ == "__main__":
    main()
