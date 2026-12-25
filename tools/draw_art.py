"""Generate the original SVG illustrations used by the birthday site.

Run: python tools/draw_art.py
The generated files in assets/images are committed, so the website
does not need this script (or any build step) at deploy time.
"""
from __future__ import annotations

from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "images"
OUT.mkdir(parents=True, exist_ok=True)

FLOWER_KINDS = {
    "wine": {
        "outer": "#7d343b", "mid": "#a14950", "inner": "#b95e63",
        "center": "#d5a15e", "center2": "#8d3a40", "vein": "#ffe5d5", "vein_opacity": ".25",
        "shadow": "#4a1c24",
    },
    "coral": {
        "outer": "#b65049", "mid": "#d16e5e", "inner": "#e28b76",
        "center": "#e1ae68", "center2": "#b64f44", "vein": "#ffe9d7", "vein_opacity": ".28",
        "shadow": "#51211f",
    },
    "blush": {
        "outer": "#d99890", "mid": "#e7b1a4", "inner": "#f2cbbe",
        "center": "#d39b5a", "center2": "#b3615c", "vein": "#fff4eb", "vein_opacity": ".42",
        "shadow": "#582d2b",
    },
    "cream": {
        "outer": "#f0dcc3", "mid": "#f7e8d6", "inner": "#fdf4e8",
        "center": "#d4a160", "center2": "#b98855", "vein": "#c39d72", "vein_opacity": ".42",
        "shadow": "#59382c",
    },
}

PETAL_DEFS = """
    <path id="petalOuter" d="M0 10C-36-10-46-43-26-61C-13-74 13-74 26-61C46-43 36-10 0 10Z"/>
    <path id="petalMid" d="M0 7C-25-8-34-31-19-45C-9-56 9-56 19-45C34-31 25-8 0 7Z"/>
    <path id="petalInner" d="M0 5C-17-5-22-20-12-30C-5-37 5-37 12-30C22-20 17-5 0 5Z"/>
    <path id="veinOuter" d="M0-18C-8-30-7-45 0-55"/>
    <path id="veinMid" d="M0-12C-6-21-5-32 0-39"/>
"""


def leaf(x: float, y: float, rotation: float, scale: float, color: str, vein: str = "#eef0db") -> str:
    return (
        f'<g transform="translate({x} {y}) rotate({rotation}) scale({scale})">'
        f'<path d="M0 0C17-16 45-21 74-7C55 15 24 20 0 0Z" fill="{color}"/>'
        f'<path d="M5-1C26-4 46-7 67-7" fill="none" stroke="{vein}" stroke-opacity=".42" stroke-width="1.25" stroke-linecap="round"/>'
        f'<path d="M23-4C29-10 36-13 43-14M35 1C41-5 48-8 55-9M24 3C31 7 38 9 46 10" fill="none" stroke="{vein}" stroke-opacity=".25" stroke-width="1" stroke-linecap="round"/>'
        f"</g>"
    )


def stem(path: str, color: str = "#586b53", width: float = 4.2, opacity: float = 1) -> str:
    return (
        f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"/>'
    )


def rose(cx: float, cy: float, scale: float = 1, rotation: float = 0, kind: str = "wine") -> str:
    palette = FLOWER_KINDS[kind]
    outer_angles = [0, 45, 90, 135, 180, 225, 270, 315]
    mid_angles = [21, 66, 112, 158, 203, 247, 293, 338]
    inner_angles = [8, 68, 128, 188, 248, 308]
    parts = [
        f'<g transform="translate({cx} {cy}) rotate({rotation}) scale({scale})" filter="url(#flowerShadow)">'
    ]
    parts.append(f'<g fill="{palette["outer"]}">')
    for angle in outer_angles:
        tweak = 1.02 if angle in (0, 90, 180, 270) else 0.97
        parts.append(f'<use href="#petalOuter" transform="rotate({angle}) scale({tweak})"/>')
    parts.append("</g>")
    parts.append(
        f'<g fill="none" stroke="{palette["vein"]}" stroke-opacity="{palette["vein_opacity"]}" '
        f'stroke-width="1.8" stroke-linecap="round">'
    )
    for angle in outer_angles:
        parts.append(f'<use href="#veinOuter" transform="rotate({angle})"/>')
    parts.append("</g>")
    parts.append(f'<g fill="{palette["mid"]}">')
    for angle in mid_angles:
        parts.append(f'<use href="#petalMid" transform="rotate({angle}) scale(.93)"/>')
    parts.append("</g>")
    parts.append(
        f'<g fill="none" stroke="{palette["vein"]}" stroke-opacity="{palette["vein_opacity"]}" '
        f'stroke-width="1.45" stroke-linecap="round">'
    )
    for angle in mid_angles[::2]:
        parts.append(f'<use href="#veinMid" transform="rotate({angle})"/>')
    parts.append("</g>")
    parts.append(f'<g fill="{palette["inner"]}">')
    for angle in inner_angles:
        parts.append(f'<use href="#petalInner" transform="rotate({angle}) scale(.93)"/>')
    parts.append("</g>")
    parts.append(f'<circle r="11.5" fill="{palette["center"]}"/>')
    parts.append(f'<circle r="6.2" fill="{palette["center2"]}" opacity=".9"/>')
    for index in range(9):
        angle = index * 40 + 12
        parts.append(
            f'<circle cx="{cos(angle):.2f}" cy="{sin(angle):.2f}" r="1.7" '
            f'fill="{palette["center2"]}" opacity=".62"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def cos(degrees: float) -> float:
    from math import cos as _cos, radians
    return _cos(radians(degrees))


def sin(degrees: float) -> float:
    from math import sin as _sin, radians
    return _sin(radians(degrees))


def berries(cx: float, cy: float, radius: float, count: int, colors: list[str], seed: int = 0) -> str:
    rng = Random(seed)
    parts = [f'<g transform="translate({cx} {cy})">']
    for index in range(count):
        angle = (index / max(1, count)) * 360 + rng.uniform(-18, 18)
        distance = radius * rng.uniform(0.25, 1.0)
        bx = cos(angle) * distance
        by = sin(angle) * distance * 0.85
        size = rng.uniform(4.5, 8.0)
        color = colors[index % len(colors)]
        parts.append(f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{size:.2f}" fill="{color}"/>')
        parts.append(
            f'<circle cx="{bx - size * 0.28:.2f}" cy="{by - size * 0.3:.2f}" r="{size * 0.26:.2f}" '
            f'fill="#fff8ee" opacity=".38"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def tiny_daisy(cx: float, cy: float, scale: float = 1.0, rotation: float = 0, color: str = "#fbf1df") -> str:
    parts = [f'<g transform="translate({cx} {cy}) rotate({rotation}) scale({scale})">']
    for angle in range(0, 360, 72):
        parts.append(
            f'<ellipse cx="0" cy="-14" rx="6.2" ry="12.5" fill="{color}" transform="rotate({angle})"/>'
        )
    parts.append('<circle r="5.4" fill="#d6a45f"/><circle r="2.3" fill="#a6733e"/>')
    parts.append("</g>")
    return "".join(parts)


def paper_grain(width: int, height: int, opacity: float = 0.055) -> str:
    return (
        f'<rect width="{width}" height="{height}" filter="url(#paperNoise)" opacity="{opacity}" '
        f'style="mix-blend-mode:multiply"/>'
    )


def svg_open(width: int, height: int, extra_defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" fill="none">'
        "<defs>"
        f'<filter id="flowerShadow" x="-35%" y="-35%" width="170%" height="170%">'
        '<feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#3e2020" flood-opacity=".24"/>'
        "</filter>"
        '<filter id="softBlur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="26"/></filter>'
        '<filter id="paperNoise" x="0" y="0" width="100%" height="100%">'
        '<feTurbulence type="fractalNoise" baseFrequency=".78" numOctaves="2" seed="17" stitchTiles="stitch"/>'
        '<feColorMatrix type="saturate" values="0"/></filter>'
        f"{PETAL_DEFS}{extra_defs}</defs>"
    )


# ---------------------------------------------------------------------------
# Hero bouquet
# ---------------------------------------------------------------------------

def draw_hero() -> str:
    defs = """
    <linearGradient id="heroBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#e9c7b6"/><stop offset=".52" stop-color="#edd1c2"/><stop offset="1" stop-color="#e7c4b0"/>
    </linearGradient>
    <radialGradient id="heroHalo" cx=".5" cy=".42" r=".55">
      <stop offset="0" stop-color="#fff4e7" stop-opacity=".9"/><stop offset=".65" stop-color="#f9e5d5" stop-opacity=".36"/><stop offset="1" stop-color="#f9e5d5" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="vaseBody" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#eef0dc"/><stop offset=".34" stop-color="#d8ddc4"/><stop offset=".7" stop-color="#bdc6aa"/><stop offset="1" stop-color="#96a58c"/>
    </linearGradient>
    <linearGradient id="vaseShade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#65775f" stop-opacity=".35"/><stop offset=".35" stop-color="#fffbe9" stop-opacity=".25"/><stop offset=".75" stop-color="#fffbe9" stop-opacity="0"/><stop offset="1" stop-color="#5d6f59" stop-opacity=".25"/>
    </linearGradient>
    <linearGradient id="tableWarm" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#eed8c6"/><stop offset="1" stop-color="#e4c5b1"/>
    </linearGradient>
    """
    parts = [svg_open(640, 784, defs)]
    parts.append('<rect width="640" height="784" fill="url(#heroBg)"/>')
    parts.append('<circle cx="320" cy="296" r="255" fill="url(#heroHalo)"/>')
    parts.append('<circle cx="320" cy="296" r="236" stroke="#fff4e7" stroke-opacity=".32" stroke-width="1.2"/>')

    # tiny gold pinpoints in the background
    sparkles = [(76, 112, 3.4), (112, 64, 2.1), (572, 92, 3.2), (534, 150, 2.0), (596, 390, 2.6), (58, 420, 2.2), (494, 48, 2.4), (154, 44, 2.1)]
    for x, y, r in sparkles:
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f8e6bc" opacity=".8"/>')
    parts.append('<path d="M566 155l5 13 13 5-13 5-5 13-5-13-13-5 13-5Z" fill="#f7e1b4" opacity=".8"/>')
    parts.append('<path d="M86 180l3.5 9 9 3.5-9 3.5-3.5 9-3.5-9-9-3.5 9-3.5Z" fill="#f7e1b4" opacity=".65"/>')

    # back foliage
    parts.append(stem("M318 526C302 454 262 372 238 276", "#526650", 4.2))
    parts.append(stem("M324 526C342 435 389 354 445 278", "#586c52", 4.0))
    parts.append(stem("M318 526C291 424 251 311 210 218", "#61745a", 3.3))
    parts.append(stem("M324 526C363 426 435 320 500 246", "#5a6e55", 3.3))
    parts.append(stem("M316 526C282 442 196 378 150 322", "#66785e", 3.5))
    parts.append(stem("M322 526C342 455 380 390 414 340", "#536750", 3.6))
    parts.append(stem("M316 526C288 485 252 458 228 428", "#63775d", 3.0))
    parts.append(stem("M322 526C361 496 405 465 438 440", "#5c7058", 3.1))
    parts.append(stem("M320 526C300 446 269 361 268 312", "#5b6e55", 3.8))
    parts.append(stem("M322 526C336 448 360 356 366 304", "#4f644e", 3.8))

    back_leaves = [
        (268, 448, -148, 1.02, "#596e55"), (348, 451, -30, 1.02, "#66795d"),
        (314, 370, -146, 0.94, "#50654f"), (318, 372, -22, 0.94, "#62765b"),
        (282, 330, 172, 0.9, "#7d8f70"), (356, 318, 12, 0.92, "#556a53"),
        (250, 264, 158, 0.96, "#6f8265"), (372, 250, 26, 0.95, "#4f6450"),
        (204, 364, 166, 0.85, "#60745b"), (226, 300, 206, 0.78, "#89997b"),
        (480, 324, 58, 0.86, "#5d7157"), (496, 370, -28, 0.74, "#809171"),
        (406, 200, -38, 0.74, "#6c7e62"), (462, 268, 9, 0.7, "#526750"),
        (178, 257, -120, 0.77, "#5c7057"), (152, 224, -158, 0.62, "#809173"),
        (380, 154, -46, 0.6, "#677a5d"), (250, 190, -128, 0.65, "#819175"),
    ]
    for values in back_leaves:
        parts.append(leaf(*values))

    # airy branches with golden berries
    parts.append(stem("M324 522C376 444 465 356 552 276", "#718268", 1.8, 0.9))
    parts.append(stem("M322 522C282 428 188 312 101 248", "#738369", 1.8, 0.9))
    parts.append(stem("M318 522C326 410 419 262 488 164", "#6c7f65", 1.8, 0.88))
    parts.append(stem("M320 522C388 456 482 426 574 414", "#6d7f66", 1.6, 0.82))
    parts.append(leaf(484, 362, -48, 0.48, "#91a083"))
    parts.append(leaf(493, 354, 18, 0.44, "#7c8d70"))
    parts.append(leaf(390, 366, -128, 0.5, "#879777"))
    parts.append(leaf(372, 336, -24, 0.45, "#75886b"))
    parts.append(leaf(192, 344, 157, 0.45, "#8b9b7c"))
    parts.append(leaf(162, 321, -105, 0.42, "#74876a"))
    parts.append(leaf(466, 277, -92, 0.43, "#889878"))
    parts.append(leaf(438, 236, -25, 0.4, "#7a8d6f"))
    parts.append(leaf(529, 306, 176, 0.42, "#7e8f71"))
    parts.append(leaf(526, 390, 48, 0.42, "#7d8f70"))
    parts.append(leaf(141, 280, 188, 0.42, "#7c8d6d"))
    parts.append(leaf(116, 260, -117, 0.38, "#879878"))

    parts.append(berries(552, 274, 33, 9, ["#e9d5a8", "#f5e5c4", "#d7b57a", "#b76a5a"], 3))
    parts.append(berries(101, 246, 31, 8, ["#e8cf9c", "#f4dfb8", "#c99564", "#d77f6f"], 8))
    parts.append(berries(490, 160, 29, 8, ["#f1dcb0", "#e7c78e", "#b96658", "#f7ead0"], 13))
    parts.append(berries(575, 414, 21, 6, ["#ecd4a3", "#b86557", "#f5e2bf"], 21))

    # little white filler flowers
    parts.append(tiny_daisy(546, 350, 0.72, 14, "#fbf3e5"))
    parts.append(tiny_daisy(122, 294, 0.62, 30, "#fcf1df"))
    parts.append(tiny_daisy(406, 208, 0.58, 8, "#fbf0df"))
    parts.append(tiny_daisy(510, 452, 0.55, 20, "#fcf3e4"))

    # vase sits in front of stems, behind lower blossoms
    parts.append('<ellipse cx="320" cy="735" rx="108" ry="15" fill="#6e4639" opacity=".22"/>')
    parts.append(
        '<path d="M262 510C264 540 250 560 229 588C194 638 206 701 247 722C285 742 355 742 393 722C434 701 446 638 411 588C390 560 376 540 378 510Z" fill="url(#vaseBody)"/>'
    )
    parts.append(
        '<path d="M262 510C264 540 250 560 229 588C194 638 206 701 247 722C285 742 355 742 393 722C434 701 446 638 411 588C390 560 376 540 378 510Z" fill="url(#vaseShade)"/>'
    )
    parts.append('<path d="M272 538C254 587 240 655 263 702M296 542C279 592 269 668 286 720M327 544V725M354 542C372 588 381 667 362 721M380 538C397 587 411 650 392 702" stroke="#71846f" stroke-opacity=".36" stroke-width="2" stroke-linecap="round"/>')
    parts.append('<path d="M234 592C262 613 378 613 406 592" stroke="#e2bb78" stroke-width="3" stroke-linecap="round" opacity=".9"/>')
    parts.append('<path d="M247 635C267 655 373 655 393 635" stroke="#eef0dc" stroke-opacity=".42" stroke-width="1.5" stroke-linecap="round"/>')
    parts.append('<ellipse cx="320" cy="510" rx="59" ry="16" fill="#b5bea3"/>')
    parts.append('<ellipse cx="320" cy="510" rx="49" ry="11" fill="#73836b"/>')
    parts.append('<path d="M275 509C297 502 342 502 365 509" stroke="#9eac92" stroke-width="2.2" stroke-linecap="round"/>')
    parts.append('<path d="M286 691C304 698 337 698 354 691" stroke="#eff1dc" stroke-opacity=".35" stroke-width="2" stroke-linecap="round"/>')

    # main roses, placed left-to-right, back to front
    roses = [
        (248, 174, 0.55, -24, "blush"),
        (376, 156, 0.5, 18, "cream"),
        (120, 257, 0.52, -18, "coral"),
        (512, 226, 0.48, 15, "wine"),
        (180, 353, 1.02, -14, "cream"),
        (432, 330, 1.04, 13, "blush"),
        (303, 286, 1.22, -8, "wine"),
        (210, 470, 0.79, 22, "blush"),
        (340, 428, 0.82, 7, "coral"),
        (430, 468, 0.68, -7, "cream"),
        (487, 400, 0.44, -26, "coral"),
    ]
    for values in roses:
        parts.append(rose(*values))

    # a few leaves in front for depth
    parts.append(leaf(284, 472, -155, 0.62, "#576d55"))
    parts.append(leaf(363, 478, -22, 0.62, "#6c7f64"))
    parts.append(leaf(467, 430, -58, 0.5, "#5a7058"))
    parts.append(leaf(143, 426, 174, 0.56, "#788b6e"))

    # tiny loose petals
    for x, y, rot, color in [(274, 520, 22, "#e7b3a7"), (418, 526, -16, "#c76a60"), (154, 490, -35, "#f3dcc2"), (506, 470, 25, "#d4978a")]:
        parts.append(
            f'<ellipse cx="{x}" cy="{y}" rx="9" ry="4.5" fill="{color}" opacity=".9" transform="rotate({rot} {x} {y})"/>'
        )

    parts.append('<rect y="744" width="640" height="40" fill="url(#tableWarm)"/>')
    parts.append('<path d="M0 744H640" stroke="#fff6e7" stroke-opacity=".5" stroke-width="1.5"/>')
    parts.append(paper_grain(640, 784, 0.06))
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Memory 1 — kitchen
# ---------------------------------------------------------------------------

def draw_kitchen() -> str:
    defs = """
    <linearGradient id="kWall" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#e5bba5"/><stop offset=".55" stop-color="#dca98f"/><stop offset="1" stop-color="#cc957c"/>
    </linearGradient>
    <linearGradient id="kTable" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#b86650"/><stop offset=".25" stop-color="#a95745"/><stop offset="1" stop-color="#8e4739"/>
    </linearGradient>
    <linearGradient id="kBowl" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff5e6"/><stop offset=".5" stop-color="#f2dfc8"/><stop offset="1" stop-color="#d7b89b"/>
    </linearGradient>
    <linearGradient id="kBowlRim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#f8e9d6"/><stop offset=".5" stop-color="#fff8ed"/><stop offset="1" stop-color="#e7cfb5"/>
    </linearGradient>
    <linearGradient id="kPlate" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff8ed"/><stop offset=".65" stop-color="#f0dbc2"/><stop offset="1" stop-color="#d6b596"/>
    </linearGradient>
    <linearGradient id="kDumpling" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff5e3"/><stop offset=".7" stop-color="#f1d9b7"/><stop offset="1" stop-color="#d8b58b"/>
    </linearGradient>
    <linearGradient id="kLight" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff7e8" stop-opacity=".45"/><stop offset="1" stop-color="#fff7e8" stop-opacity="0"/>
    </linearGradient>
    """
    parts = [svg_open(800, 1000, defs)]
    parts.append('<rect width="800" height="1000" fill="url(#kWall)"/>')
    # window light / shadows on the wall
    parts.append('<path d="M0 0H360L150 650H0Z" fill="url(#kLight)"/>')
    parts.append('<path d="M386 0H520L305 650H170Z" fill="#fff4e4" opacity=".1"/>')
    parts.append('<path d="M598 0H650L440 650H388Z" fill="#fff4e4" opacity=".07"/>')
    parts.append('<path d="M0 560C170 525 284 566 403 558C560 547 673 517 800 553V646H0Z" fill="#c08b73" opacity=".34"/>')
    # hanging sprigs top-left
    parts.append('<path d="M28 0C67 89 130 137 188 185M86 68C99 127 91 174 69 214M125 122C180 138 213 173 231 217" stroke="#65795d" stroke-width="4" stroke-linecap="round"/>')
    for values in [(74, 80, 40, 1.0, "#60755a"), (110, 112, 155, 0.95, "#748769"), (91, 130, 80, 0.8, "#52684f"), (160, 157, 20, 0.85, "#6d8064"), (183, 165, 110, 0.72, "#879677"), (62, 188, 136, 0.72, "#728469")]:
        parts.append(leaf(*values))
    parts.append(berries(66, 214, 22, 7, ["#f0d7a9", "#dcb179", "#f7e7c8"], 5))
    # table
    parts.append('<rect y="632" width="800" height="368" fill="url(#kTable)"/>')
    parts.append('<path d="M0 633C190 605 570 612 800 640" stroke="#e7bea2" stroke-opacity=".34" stroke-width="3" fill="none"/>')
    parts.append('<ellipse cx="410" cy="820" rx="315" ry="110" fill="#5d2c28" opacity=".25" filter="url(#softBlur)"/>')
    # tablecloth corner, left
    parts.append('<path d="M0 676C125 660 222 693 301 756L251 905C174 863 78 841 0 852Z" fill="#f4e3d1" opacity=".93"/>')
    parts.append('<path d="M29 706C91 709 154 724 217 753M45 748C109 751 156 769 200 794M42 796C88 799 130 810 170 826" stroke="#cf9d82" stroke-opacity=".55" stroke-width="3" stroke-linecap="round"/>')
    parts.append('<path d="M0 676C125 660 222 693 301 756L290 780C213 722 117 692 0 704Z" fill="#fff6e8" opacity=".28"/>')

    # steam behind bowls
    def steam(d: str, opacity: float, width: float = 5) -> str:
        return f'<path d="{d}" stroke="#fff9ef" stroke-opacity="{opacity}" stroke-width="{width}" stroke-linecap="round" fill="none"/>'
    parts.append(steam("M230 536C208 499 251 475 229 432C208 392 246 366 229 328", ".5"))
    parts.append(steam("M280 532C309 491 265 463 288 419C307 382 273 353 288 318", ".34", 4))
    parts.append(steam("M543 546C523 510 562 486 541 445C522 407 554 380 541 346", ".46"))
    parts.append(steam("M407 633C385 594 432 573 406 532C386 498 419 479 406 449", ".36", 4))

    # left bowl (rice)
    parts.append('<ellipse cx="252" cy="694" rx="122" ry="38" fill="#482522" opacity=".3"/>')
    parts.append('<path d="M141 572C151 648 186 694 252 695C319 694 352 648 363 572Z" fill="url(#kBowl)"/>')
    parts.append('<path d="M145 575C163 648 198 688 252 690C305 688 338 648 358 575" stroke="#c89378" stroke-width="5" stroke-opacity=".4" fill="none"/>')
    parts.append('<path d="M150 616C187 642 219 649 254 649C290 649 322 640 356 616" stroke="#b45145" stroke-width="6" stroke-opacity=".8" fill="none"/>')
    parts.append('<path d="M205 606C198 626 201 648 213 662" stroke="#b45145" stroke-opacity=".72" stroke-width="2.4" stroke-linecap="round"/>')
    parts.append('<path d="M241 611V658M272 607V656" stroke="#b45145" stroke-opacity=".5" stroke-width="2" stroke-linecap="round"/>')
    parts.append('<ellipse cx="252" cy="572" rx="111" ry="34" fill="url(#kBowlRim)"/>')
    parts.append('<ellipse cx="252" cy="572" rx="97" ry="27" fill="#f0dbc1"/>')
    parts.append('<path d="M165 567C187 538 211 530 231 547C245 523 276 520 294 544C313 533 334 548 344 569C309 597 208 602 165 567Z" fill="#fff8e9"/>')
    parts.append('<path d="M190 563C206 555 224 558 234 569C248 552 268 551 282 566C297 558 314 564 322 575C285 586 225 585 190 563Z" fill="#f2dfc7" opacity=".8"/>')
    for x, y in [(190, 559), (212, 548), (236, 557), (258, 546), (280, 557), (301, 562), (219, 571), (267, 572)]:
        parts.append(f'<ellipse cx="{x}" cy="{y}" rx="3.4" ry="1.7" fill="#d5b48f" opacity=".65" transform="rotate(-20 {x} {y})"/>')
    # right soup bowl
    parts.append('<ellipse cx="566" cy="700" rx="108" ry="33" fill="#482522" opacity=".28"/>')
    parts.append('<path d="M468 587C477 651 506 697 566 699C627 697 654 651 664 587Z" fill="url(#kBowl)" transform="translate(0 0)"/>')
    parts.append('<path d="M471 589C488 651 518 692 566 694C614 692 644 651 661 589" stroke="#c89378" stroke-width="4.5" stroke-opacity=".4" fill="none"/>')
    parts.append('<path d="M478 627C510 651 538 657 566 657C598 657 625 648 654 627" stroke="#778769" stroke-width="6" stroke-opacity=".8" fill="none"/>')
    parts.append('<ellipse cx="566" cy="587" rx="99" ry="30" fill="url(#kBowlRim)"/>')
    parts.append('<ellipse cx="566" cy="587" rx="86" ry="24" fill="#d59a5c"/>')
    parts.append('<ellipse cx="566" cy="586" rx="78" ry="20" fill="#dfaa6c"/>')
    parts.append('<path d="M503 582C522 568 546 575 563 569C584 580 605 569 626 579C611 596 580 604 550 600C528 600 512 593 503 582Z" fill="#e9bb7d" opacity=".85"/>')
    for x, y, rot in [(516, 583, -10), (541, 577, 24), (564, 584, 12), (590, 578, -25), (611, 583, 15), (548, 593, -12), (579, 594, 22)]:
        parts.append(f'<ellipse cx="{x}" cy="{y}" rx="9" ry="3.2" fill="#6f845e" transform="rotate({rot} {x} {y})"/>')
    parts.append('<path d="M611 552C632 538 655 532 682 536" stroke="#e4c7a9" stroke-width="10" stroke-linecap="round" fill="none"/>')

    # central plate and dumplings
    parts.append('<ellipse cx="407" cy="849" rx="235" ry="70" fill="#4c2724" opacity=".34"/>')
    parts.append('<ellipse cx="407" cy="832" rx="230" ry="70" fill="url(#kPlate)"/>')
    parts.append('<ellipse cx="407" cy="828" rx="201" ry="56" fill="#f8ebd8"/>')
    parts.append('<ellipse cx="407" cy="826" rx="174" ry="45" fill="none" stroke="#ba5147" stroke-width="4" stroke-opacity=".64"/>')
    parts.append('<ellipse cx="407" cy="826" rx="159" ry="38" fill="none" stroke="#ca9f74" stroke-width="1.5" stroke-opacity=".62"/>')
    # sauce dish
    parts.append('<ellipse cx="568" cy="832" rx="50" ry="24" fill="#ead2b8"/>')
    parts.append('<ellipse cx="568" cy="830" rx="38" ry="16" fill="#7c352f"/>')
    parts.append('<ellipse cx="557" cy="826" rx="13" ry="4.5" fill="#d56550" opacity=".8"/>')
    parts.append('<ellipse cx="580" cy="832" rx="12" ry="4" fill="#e3a45f" opacity=".75"/>')
    # dumplings: soft crescent shapes, pleats on top
    dumplings = [(283, 806, -11, 1.02), (353, 795, 2, 1.08), (431, 795, 7, 1.04), (501, 805, 13, 1.02), (365, 844, -4, 1.12), (445, 843, 9, 1.0)]
    for cx, cy, rot, sc in dumplings:
        parts.append(
            f'<g transform="translate({cx} {cy}) rotate({rot}) scale({sc})">'
            '<ellipse cx="0" cy="18" rx="54" ry="14" fill="#6b3b2c" opacity=".17"/>'
            '<path d="M-52 9C-47-25-24-39 3-39C30-39 49-23 54 9C38 29 18 37 0 37C-19 37-39 29-52 9Z" fill="url(#kDumpling)"/>'
            '<path d="M-47 7C-39-14-21-26 2-27C25-26 41-14 49 7" stroke="#cdaa7d" stroke-width="2.2" fill="none" opacity=".8"/>'
            '<path d="M-29 4C-20-8-10-15 2-16C15-15 25-7 32 4M-14-7C-7-15 3-18 11-15M-34-4C-27-13-19-18-11-18M17-17C22-12 26-7 29-1" stroke="#b88f61" stroke-width="2.3" stroke-linecap="round" fill="none" opacity=".75"/>'
            '<path d="M-31 14C-15 24 11 27 34 13" stroke="#fff8eb" stroke-width="3" stroke-linecap="round" opacity=".55" fill="none"/>'
            '</g>'
        )
    # chopsticks
    parts.append('<g transform="translate(548 717) rotate(-29)">'
                 '<rect x="0" y="0" width="238" height="8" rx="4" fill="#6b3c31"/>'
                 '<rect x="0" y="18" width="238" height="8" rx="4" fill="#7a4538"/>'
                 '<rect x="8" y="2" width="56" height="3" rx="1.5" fill="#dfb285" opacity=".72"/>'
                 '<rect x="8" y="20" width="56" height="3" rx="1.5" fill="#e7bd92" opacity=".6"/>'
                 '</g>')
    # small cup on right
    parts.append('<ellipse cx="692" cy="759" rx="49" ry="14" fill="#462421" opacity=".25"/>')
    parts.append('<path d="M650 686C652 728 668 751 695 752C723 751 739 728 741 686Z" fill="#d7d4b9"/>')
    parts.append('<ellipse cx="696" cy="687" rx="45" ry="13" fill="#f0ead4"/>')
    parts.append('<ellipse cx="696" cy="687" rx="36" ry="9" fill="#9b6a3b"/>')
    parts.append('<path d="M737 698C769 693 766 731 739 733" stroke="#bfc3a6" stroke-width="8" stroke-linecap="round" fill="none"/>')
    parts.append('<path d="M663 702C668 721 678 735 693 739" stroke="#fff7e6" stroke-opacity=".55" stroke-width="4" stroke-linecap="round"/>')
    # loose cloth fold foreground
    parts.append('<path d="M0 918C104 888 218 902 316 944C371 968 333 1000 333 1000H0Z" fill="#d9aa8e" opacity=".52"/>')
    parts.append('<path d="M24 943C104 922 184 932 250 957" stroke="#f7e5d2" stroke-opacity=".35" stroke-width="3" stroke-linecap="round"/>')
    parts.append(paper_grain(800, 1000, 0.065))
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Memory 2 — lamp
# ---------------------------------------------------------------------------

def draw_lamp() -> str:
    defs = """
    <linearGradient id="lNight" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#182b30"/><stop offset=".6" stop-color="#223a3c"/><stop offset="1" stop-color="#324e47"/>
    </linearGradient>
    <linearGradient id="lWall" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#334842"/><stop offset="1" stop-color="#233632"/>
    </linearGradient>
    <radialGradient id="lGlow" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#ffd89a" stop-opacity=".92"/><stop offset=".26" stop-color="#ffc477" stop-opacity=".55"/><stop offset=".58" stop-color="#f5a65e" stop-opacity=".2"/><stop offset="1" stop-color="#f5a65e" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="lShade" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#ffe1a8"/><stop offset=".38" stop-color="#f6c47d"/><stop offset=".75" stop-color="#df9b54"/><stop offset="1" stop-color="#b9733d"/>
    </linearGradient>
    <linearGradient id="lTable" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#9c644c"/><stop offset=".45" stop-color="#7e4b3c"/><stop offset="1" stop-color="#5b332d"/>
    </linearGradient>
    <linearGradient id="lMoon" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff6d8"/><stop offset="1" stop-color="#e9c68d"/>
    </linearGradient>
    <linearGradient id="lFrame" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#564237"/><stop offset="1" stop-color="#302420"/>
    </linearGradient>
    """
    parts = [svg_open(800, 1000, defs)]
    parts.append('<rect width="800" height="1000" fill="url(#lWall)"/>')
    # soft wall diagonals
    parts.append('<path d="M0 0H180L420 780H0Z" fill="#3f574c" opacity=".22"/>')
    parts.append('<circle cx="534" cy="624" r="390" fill="url(#lGlow)"/>')

    # arched window opening
    parts.append('<path d="M174 770V348C174 165 288 82 405 82C522 82 636 165 636 348V770Z" fill="url(#lNight)"/>')
    # night sky details clipped manually (stay within window)
    parts.append('<circle cx="514" cy="280" r="51" fill="url(#lMoon)"/>')
    parts.append('<circle cx="535" cy="266" r="46" fill="#203a3d"/>')
    parts.append('<circle cx="514" cy="280" r="68" fill="#ffe6ac" opacity=".08"/>')
    for x, y, r in [(258, 226, 2.6), (313, 158, 2.1), (457, 173, 2.8), (578, 245, 2), (315, 297, 1.7), (343, 362, 2.1), (560, 362, 2.5), (262, 381, 1.6), (475, 405, 1.8), (588, 189, 1.7), (220, 305, 1.8)]:
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f7e2b3" opacity=".82"/>')
    parts.append('<path d="M290 208l2.6 7 7 2.6-7 2.6-2.6 7-2.6-7-7-2.6 7-2.6Z" fill="#f7e2b3" opacity=".8"/>')
    parts.append('<path d="M558 306l2 5 5 2-5 2-2 5-2-5-5-2 5-2Z" fill="#f7e2b3" opacity=".7"/>')
    # far silhouettes in window
    parts.append('<path d="M174 592C226 552 275 564 316 586C357 548 419 563 463 593C514 557 579 575 636 604V770H174Z" fill="#172d31"/>')
    parts.append('<path d="M174 654C247 621 303 640 358 665C427 632 490 646 545 669C590 647 622 654 636 672V770H174Z" fill="#112629"/>')
    for x, y, sc in [(223, 547, 1), (287, 571, 0.8), (574, 560, 1.05), (604, 593, 0.72)]:
        parts.append(f'<g transform="translate({x} {y}) scale({sc})" stroke="#1b3232" stroke-width="5" stroke-linecap="round"><path d="M0 66V0M0 22L-27 2M0 34L29 9M0 47L-22 33"/></g>')
    # rain/light streaks outside
    for x1, y1, x2, y2 in [(220, 236, 226, 276), (274, 311, 279, 341), (358, 212, 364, 246), (419, 332, 424, 362), (486, 208, 491, 239), (584, 421, 590, 457), (252, 437, 258, 470), (342, 474, 348, 501), (550, 482, 556, 514), (460, 470, 465, 497)]:
        parts.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#b5ced1" stroke-opacity=".25" stroke-width="2" stroke-linecap="round"/>')

    # window frame (double)
    parts.append('<path d="M154 789V345C154 148 274 54 405 54C536 54 656 148 656 345V789" stroke="url(#lFrame)" stroke-width="38" fill="none" stroke-linejoin="round"/>')
    parts.append('<path d="M161 780V345C161 157 278 68 405 68C532 68 649 157 649 345V780" stroke="#9a7a5b" stroke-opacity=".46" stroke-width="3" fill="none"/>')
    parts.append('<path d="M405 74V788M168 416H642" stroke="#3b2d27" stroke-width="18"/>')
    parts.append('<path d="M405 74V788M168 416H642" stroke="#937257" stroke-opacity=".45" stroke-width="2"/>')
    parts.append('<rect x="132" y="775" width="548" height="30" rx="9" fill="#3e2e28"/>')
    parts.append('<rect x="132" y="775" width="548" height="7" rx="3.5" fill="#8d6f56" opacity=".5"/>')

    # window sill plant, left
    parts.append('<g transform="translate(255 730)">')
    parts.append('<ellipse cx="0" cy="35" rx="58" ry="12" fill="#0e1e20" opacity=".42" filter="url(#softBlur)"/>')
    parts.append('<path d="M-26-36C-35-86-54-113-88-140M-10-38C-6-97 13-134 44-161M4-39C28-81 62-104 94-115M-20-38C-46-64-82-72-111-66M12-38C38-58 68-62 102-51" stroke="#586b52" stroke-width="4.5" stroke-linecap="round"/>')
    for values in [(-64, -95, 206, 0.78, "#4f6652"), (-30, -79, -130, 0.68, "#6d8165"), (25, -99, -35, 0.74, "#5a7059"), (64, -95, -48, 0.66, "#738569"), (78, -57, 14, 0.6, "#4a6250"), (-80, -79, 180, 0.66, "#708368"), (-52, -111, -128, 0.54, "#879777"), (14, -128, -68, 0.54, "#879777"), (29, -70, 50, 0.52, "#65795e")]:
        parts.append(leaf(*values))
    parts.append('<path d="M-43-39H43L33 27C27 40-27 40-33 27Z" fill="#b3604f"/>')
    parts.append('<path d="M-43-39H43" stroke="#e1a088" stroke-width="5"/>')
    parts.append('<path d="M-22-15C-11-9 12-9 23-15" stroke="#edc1a6" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/>')
    parts.append("</g>")

    # table surface
    parts.append('<path d="M0 806C202 780 587 782 800 808V1000H0Z" fill="url(#lTable)"/>')
    parts.append('<path d="M0 807C202 781 587 783 800 809" stroke="#e0b083" stroke-opacity=".42" stroke-width="3" fill="none"/>')
    parts.append('<ellipse cx="528" cy="867" rx="300" ry="112" fill="#ffd48b" opacity=".11" filter="url(#softBlur)"/>')

    # table runner / open book and cup left
    parts.append('<path d="M62 870C200 842 355 847 481 882L512 1000H48Z" fill="#cbb49b" opacity=".35"/>')
    # open book
    parts.append('<g transform="translate(158 835) rotate(-6)">')
    parts.append('<ellipse cx="117" cy="99" rx="146" ry="21" fill="#281b1b" opacity=".36" filter="url(#softBlur)"/>')
    parts.append('<path d="M-5 19C39 1 82 1 122 20V84C84 68 42 68 0 84Z" fill="#f1dfc6"/>')
    parts.append('<path d="M122 20C162 1 205 1 247 19L240 84C198 68 160 68 122 84Z" fill="#f8ebd8"/>')
    parts.append('<path d="M122 20V84" stroke="#b9956f" stroke-width="2.5"/>')
    for i in range(5):
        y = 32 + i * 9
        parts.append(f'<path d="M20 {y}C51 {y-6} 81 {y-5} 108 {y+5}" stroke="#a78969" stroke-opacity=".55" stroke-width="2.2" stroke-linecap="round"/>')
        parts.append(f'<path d="M137 {y+5}C164 {y-5} 192 {y-6} 223 {y}" stroke="#a78969" stroke-opacity=".55" stroke-width="2.2" stroke-linecap="round"/>')
    parts.append('<path d="M4 9C46-7 88-7 122 11C159-7 200-7 242 8" stroke="#8f3d36" stroke-width="8" stroke-linecap="round" fill="none"/>')
    parts.append('<path d="M19 92L112 91M134 91L228 92" stroke="#d3b48d" stroke-width="2"/>')
    parts.append("</g>")
    # cup + saucer
    parts.append('<ellipse cx="278" cy="925" rx="61" ry="15" fill="#281b1b" opacity=".32" filter="url(#softBlur)"/>')
    parts.append('<ellipse cx="276" cy="915" rx="64" ry="20" fill="#d5c6b0"/>')
    parts.append('<ellipse cx="276" cy="910" rx="47" ry="14" fill="#9e7e62"/>')
    parts.append('<path d="M230 840C233 881 248 903 276 905C304 903 320 881 322 840Z" fill="#e1d0b8"/>')
    parts.append('<ellipse cx="276" cy="840" rx="46" ry="13" fill="#f4e6d0"/>')
    parts.append('<ellipse cx="276" cy="840" rx="37" ry="9" fill="#6f4130"/>')
    parts.append('<path d="M320 853C350 847 348 884 320 886" stroke="#d6c1a6" stroke-width="8" stroke-linecap="round" fill="none"/>')
    parts.append('<path d="M302 646C291 622 310 609 299 586C290 566 306 552 300 534" stroke="#ffe3b0" stroke-opacity=".36" stroke-width="5" stroke-linecap="round" fill="none"/>')
    parts.append('<path d="M318 621C310 604 323 593 315 575" stroke="#ffe3b0" stroke-opacity=".25" stroke-width="3.5" stroke-linecap="round" fill="none"/>')

    # lamp base glow and lamp itself (right)
    parts.append('<ellipse cx="532" cy="840" rx="135" ry="32" fill="#261716" opacity=".38" filter="url(#softBlur)"/>')
    parts.append('<ellipse cx="532" cy="828" rx="75" ry="19" fill="#7a4e31"/>')
    parts.append('<path d="M490 825C485 801 494 780 513 771H551C570 780 579 801 574 825Z" fill="#a56e3f"/>')
    parts.append('<path d="M500 816C498 797 505 784 517 778H547C559 784 566 797 564 816Z" fill="#d49a56"/>')
    parts.append('<rect x="523" y="748" width="18" height="66" rx="9" fill="#b57c45"/>')
    parts.append('<rect x="527" y="748" width="5" height="66" rx="2.5" fill="#efc384" opacity=".55"/>')
    parts.append('<ellipse cx="532" cy="744" rx="22" ry="8" fill="#b9824d"/>')
    # lampshade
    # Tapered fabric shade with a gently curved lower edge.
    parts.append('<path d="M497 524H567L598 662C574 679 549 686 532 686C515 686 490 679 466 662Z" fill="url(#lShade)"/>')
    parts.append('<path d="M497 524H567" stroke="#fff0c7" stroke-width="4" stroke-linecap="round"/>')
    parts.append('<path d="M480 629C505 643 558 643 584 629" stroke="#fff0c7" stroke-opacity=".3" stroke-width="3" stroke-linecap="round"/>')
    parts.append('<path d="M511 536L491 656M531 534V674M552 536L573 656" stroke="#b87338" stroke-opacity=".28" stroke-width="3" stroke-linecap="round"/>')
    parts.append('<path d="M466 662C491 680 517 687 532 687C548 687 573 680 598 662" stroke="#8e552f" stroke-opacity=".7" stroke-width="5" stroke-linecap="round"/>')
    parts.append('<path d="M520 684C524 700 540 700 544 684" fill="#f7d698"/>')
    parts.append('<ellipse cx="532" cy="695" rx="15" ry="24" fill="#ffe8b0" opacity=".9" filter="url(#softBlur)"/>')
    # warm dust motes in the light
    for x, y, r in [(442, 566, 2.2), (476, 500, 1.8), (598, 542, 2), (624, 606, 1.6), (414, 654, 1.8), (639, 510, 1.5), (456, 613, 2.2), (669, 654, 2.0)]:
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffe5b2" opacity=".62"/>')
    # foreground sprigs at the bottom corners
    parts.append('<g opacity=".9"><path d="M0 977C55 933 98 918 150 914M44 1000C89 959 129 941 184 939M0 925C28 887 57 864 93 850" stroke="#344b41" stroke-width="7" stroke-linecap="round" fill="none"/>')
    for values in [(43, 939, 27, 1.14, "#31483f"), (85, 926, -20, 1.0, "#3f594b"), (124, 923, 12, 0.85, "#506655"), (57, 965, -30, 0.82, "#405a4b"), (24, 902, -65, 0.72, "#4c6452")]:
        parts.append(leaf(*values, "#a4b59f"))
    parts.append("</g>")
    # right edge foliage / curtain edge
    parts.append('<path d="M752 0C724 183 717 380 748 562C766 675 790 747 800 782V0Z" fill="#4e3439" opacity=".8"/>')
    parts.append('<path d="M781 0C759 194 759 393 784 575C792 639 799 699 800 730" stroke="#a36c61" stroke-opacity=".22" stroke-width="6" fill="none"/>')
    parts.append(paper_grain(800, 1000, 0.07))
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Memory 3 — a slow walk
# ---------------------------------------------------------------------------

def draw_walk() -> str:
    defs = """
    <linearGradient id="wSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f3dcc3"/><stop offset=".48" stop-color="#efcfb5"/><stop offset="1" stop-color="#e8bfa7"/>
    </linearGradient>
    <radialGradient id="wSun" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#fff7df"/><stop offset=".38" stop-color="#ffe9b9"/><stop offset=".72" stop-color="#f3c588" stop-opacity=".6"/><stop offset="1" stop-color="#f3c588" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="wHillFar" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#b6c0a3"/><stop offset="1" stop-color="#93a07f"/>
    </linearGradient>
    <linearGradient id="wHillMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#95a37e"/><stop offset="1" stop-color="#7b8b66"/>
    </linearGradient>
    <linearGradient id="wGround" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#7f9066"/><stop offset="1" stop-color="#5d6f4e"/>
    </linearGradient>
    <linearGradient id="wPath" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#e6cba6"/><stop offset="1" stop-color="#d5b089"/>
    </linearGradient>
    <linearGradient id="wDress" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#b76058"/><stop offset="1" stop-color="#8e3f43"/>
    </linearGradient>
    <linearGradient id="wChildCoat" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#d4a45f"/><stop offset="1" stop-color="#ae7a3f"/>
    </linearGradient>
    """
    parts = [svg_open(800, 1000, defs)]
    parts.append('<rect width="800" height="1000" fill="url(#wSky)"/>')
    parts.append('<circle cx="592" cy="268" r="184" fill="url(#wSun)"/>')
    parts.append('<circle cx="592" cy="268" r="82" fill="#f9e8c4" opacity=".9"/>')
    # delicate clouds
    parts.append('<path d="M104 212C145 181 205 184 243 203C277 183 328 190 349 218C268 229 184 229 104 212Z" fill="#fff4e4" opacity=".42"/>')
    parts.append('<path d="M87 306C129 285 171 286 211 303C241 289 281 294 297 313C238 325 152 323 87 306Z" fill="#fff4e4" opacity=".35"/>')
    parts.append('<path d="M508 363C538 345 572 347 604 363C628 351 653 356 670 370C617 382 559 381 508 363Z" fill="#fff4e4" opacity=".3"/>')
    # birds
    for x, y, s in [(178, 286, 1.0), (233, 253, 0.74), (330, 308, 0.64), (656, 206, 0.8)]:
        parts.append(f'<path d="M{x - 24*s:.1f} {y:.1f}C{x - 14*s:.1f} {y - 15*s:.1f} {x - 5*s:.1f} {y - 12*s:.1f} {x:.1f} {y:.1f}C{x + 7*s:.1f} {y - 14*s:.1f} {x + 18*s:.1f} {y - 14*s:.1f} {x + 29*s:.1f} {y - 2*s:.1f}" stroke="#7f6a57" stroke-opacity=".6" stroke-width="{3.2*s:.1f}" stroke-linecap="round" fill="none"/>')
    # hills
    parts.append('<path d="M0 542C104 470 184 490 263 521C352 466 463 455 541 508C634 463 718 480 800 506V1000H0Z" fill="url(#wHillFar)"/>')
    parts.append('<path d="M0 610C131 533 254 562 348 608C467 543 582 549 693 593C738 566 769 559 800 565V1000H0Z" fill="url(#wHillMid)"/>')
    parts.append('<path d="M0 705C167 647 305 678 438 715C573 666 700 667 800 706V1000H0Z" fill="url(#wGround)"/>')
    # distant trees on hills
    for x, y, scale in [(112, 511, 0.8), (174, 519, 0.6), (669, 506, 0.9), (716, 515, 0.62), (318, 603, 0.58), (583, 590, 0.5)]:
        parts.append(f'<g transform="translate({x} {y}) scale({scale})"><rect x="-3" y="0" width="6" height="28" fill="#5e5d49"/><circle cx="0" cy="-12" r="23" fill="#708063"/><circle cx="-16" cy="-1" r="17" fill="#68795d"/><circle cx="17" cy="0" r="19" fill="#78876a"/></g>')
    # path
    parts.append('<path d="M312 571C339 614 352 664 329 717C299 786 219 878 117 1000H708C585 857 499 783 460 716C431 664 437 614 457 571Z" fill="url(#wPath)"/>')
    parts.append('<path d="M312 571C339 614 352 664 329 717C299 786 219 878 117 1000" stroke="#f0d9b7" stroke-opacity=".6" stroke-width="5"/>')
    parts.append('<path d="M457 571C437 614 431 664 460 716C499 783 585 857 708 1000" stroke="#b48c66" stroke-opacity=".45" stroke-width="4"/>')
    # path pebbles and stripes
    for x, y, rx, ry, rot in [(407, 591, 15, 4, -4), (390, 640, 24, 6, -7), (378, 701, 35, 8, -9), (337, 780, 50, 11, -13), (268, 867, 73, 15, -22), (472, 620, 18, 4, 8), (478, 677, 25, 6, 11), (503, 752, 42, 9, 13), (566, 841, 63, 12, 23)]:
        parts.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#f5dfc0" opacity=".46" transform="rotate({rot} {x} {y})"/>')
    for x, y, s in [(325, 741, 1), (527, 817, 1.2), (221, 912, 1.5), (610, 925, 1.6)]:
        parts.append(f'<path d="M{x} {y}l{7*s:.1f} {-15*s:.1f}l{10*s:.1f} {17*s:.1f}" stroke="#a98661" stroke-opacity=".55" stroke-width="{3*s:.1f}" stroke-linecap="round" fill="none"/>')

    # grass tufts and flowers foreground
    rng = Random(24)
    for index in range(46):
        x = rng.uniform(16, 784)
        y = rng.choice([rng.uniform(742, 804), rng.uniform(830, 990)])
        # keep the path mostly clear
        if 540 < y < 770 and 310 < x < 480:
            continue
        if y > 805 and 180 < x < 680:
            continue
        size = rng.uniform(0.6, 1.25)
        color = rng.choice(["#4f654e", "#637958", "#708367", "#a4b28d"])
        parts.append(f'<path d="M{x:.1f} {y:.1f}c-2 {-18*size:.1f} -9 {-24*size:.1f} -15 {-29*size:.1f}M{x:.1f} {y:.1f}c3 {-20*size:.1f} 11 {-26*size:.1f} 16 {-27*size:.1f}M{x:.1f} {y:.1f}c0 {-19*size:.1f} 2 {-31*size:.1f} 2 {-39*size:.1f}" stroke="{color}" stroke-width="{3.2*size:.1f}" stroke-linecap="round" fill="none"/>')
    for x, y, scale, color in [(83, 829, 1.05, "#fbf3e4"), (144, 767, 0.8, "#f2d7a3"), (688, 789, 0.95, "#fbf3e4"), (744, 890, 1.2, "#f0d4a0"), (184, 925, 1.15, "#f9ead4"), (92, 962, 0.85, "#e9b6a4"), (668, 961, 0.95, "#f9ead4"), (296, 819, 0.7, "#f5dcad"), (579, 735, 0.7, "#fbf3e4")]:
        parts.append(tiny_daisy(x, y, scale, rng.uniform(0, 50), color))

    # shadows under figures
    parts.append('<ellipse cx="380" cy="760" rx="90" ry="18" fill="#6a563f" opacity=".28" filter="url(#softBlur)"/>')

    # adult figure (left) seen from behind
    parts.append('<g transform="translate(0 0)">')
    # legs & shoes
    parts.append('<path d="M354 700L347 752M377 700L386 751" stroke="#d7b090" stroke-width="15" stroke-linecap="round"/>')
    parts.append('<path d="M338 755C344 749 354 749 360 757C356 765 342 765 338 755ZM381 755C386 748 396 748 402 756C397 764 384 764 381 755Z" fill="#4d3330"/>')
    # skirt / dress
    parts.append('<path d="M348 613C335 645 321 683 311 716C333 733 384 737 413 720C401 684 397 646 394 613Z" fill="url(#wDress)"/>')
    parts.append('<path d="M346 634C367 646 389 644 404 634M335 672C357 686 392 684 410 670" stroke="#efbcac" stroke-opacity=".27" stroke-width="3" stroke-linecap="round" fill="none"/>')
    parts.append('<path d="M339 715C358 727 388 726 408 719" stroke="#efbcac" stroke-opacity=".35" stroke-width="3" fill="none"/>')
    # torso / blouse
    parts.append('<path d="M351 565C347 584 344 603 348 622C364 634 390 633 407 620C403 600 400 581 394 563C379 555 363 556 351 565Z" fill="#f3e2cc"/>')
    parts.append('<path d="M351 625C368 635 389 634 407 623" stroke="#c39672" stroke-width="3" opacity=".45" fill="none"/>')
    # neck & head
    parts.append('<rect x="364" y="542" width="18" height="27" rx="9" fill="#d9b090"/>')
    parts.append('<ellipse cx="373" cy="538" rx="27" ry="31" fill="#d7aa89"/>')
    parts.append('<path d="M345 535C343 510 359 495 380 496C400 500 408 520 401 540C395 526 380 522 365 525C357 528 350 532 345 535Z" fill="#49312d"/>')
    parts.append('<circle cx="378" cy="492" r="15" fill="#49312d"/>')
    parts.append('<path d="M362 512C371 502 385 503 394 512" stroke="#83645a" stroke-opacity=".55" stroke-width="2.4" stroke-linecap="round" fill="none"/>')
    parts.append('<path d="M352 551C344 561 341 575 342 586" stroke="#d7aa89" stroke-width="12" stroke-linecap="round"/>')
    parts.append('<path d="M391 558C402 568 412 580 423 590" stroke="#d7aa89" stroke-width="12" stroke-linecap="round"/>')
    parts.append('<path d="M348 559C344 570 344 582 345 590" stroke="#f3e2cc" stroke-width="16" stroke-linecap="round"/>')
    parts.append('<path d="M389 557C400 566 410 577 420 586" stroke="#f3e2cc" stroke-width="16" stroke-linecap="round"/>')
    parts.append("</g>")

    # child figure (right) holding hands
    parts.append('<g>')
    parts.append('<path d="M429 679L424 717M450 679L457 716" stroke="#d7b090" stroke-width="12" stroke-linecap="round"/>')
    parts.append('<path d="M415 719C421 713 431 714 435 721C431 728 419 728 415 719ZM451 719C456 712 466 712 472 719C468 726 455 726 451 719Z" fill="#4d3330"/>')
    parts.append('<path d="M426 602C419 626 415 652 412 681C431 695 456 694 471 683C466 652 461 624 457 600Z" fill="url(#wChildCoat)"/>')
    parts.append('<path d="M428 620C439 630 452 631 460 622" stroke="#fff0d4" stroke-opacity=".35" stroke-width="3" stroke-linecap="round" fill="none"/>')
    parts.append('<path d="M419 678C432 688 451 688 467 680" stroke="#774f29" stroke-opacity=".35" stroke-width="3" fill="none"/>')
    # head and hair
    parts.append('<rect x="435" y="576" width="15" height="21" rx="7.5" fill="#d9b090"/>')
    parts.append('<ellipse cx="441" cy="565" rx="23" ry="26" fill="#d7aa89"/>')
    parts.append('<path d="M418 564C416 544 428 533 444 533C460 535 468 548 463 567C457 555 445 551 433 553C427 555 422 559 418 564Z" fill="#55372f"/>')
    parts.append('<path d="M429 542C433 532 438 529 443 530M440 539C447 529 454 530 458 538" stroke="#55372f" stroke-width="8" stroke-linecap="round"/>')
    # left arm reaches to adult
    parts.append('<path d="M424 606C412 608 403 598 395 590" stroke="#d7aa89" stroke-width="11" stroke-linecap="round"/>')
    parts.append('<path d="M426 603C414 607 403 598 396 590" stroke="#d4a45f" stroke-width="14" stroke-linecap="round"/>')
    # joined hands (adult right sleeve ends around 423,588; child left hand)
    parts.append('<ellipse cx="422" cy="590" rx="11" ry="8" fill="#d7aa89" transform="rotate(20 422 590)"/>')
    # right arm
    parts.append('<path d="M459 606C468 617 472 627 474 637" stroke="#d4a45f" stroke-width="13" stroke-linecap="round"/>')
    parts.append('<path d="M474 638C479 642 480 648 478 653" stroke="#d7aa89" stroke-width="10" stroke-linecap="round"/>')
    # tiny flower in right hand
    parts.append('<path d="M478 651C483 643 491 633 501 627" stroke="#5d7357" stroke-width="2.6" stroke-linecap="round"/>')
    parts.append(tiny_daisy(503, 625, 0.55, 0, "#f8e9d1"))
    parts.append("</g>")

    # foreground foliage framing bottom corners
    parts.append('<g>')
    for x, y, rot, s, col in [(12, 994, -78, 1.5, "#425a48"), (40, 981, -52, 1.2, "#506851"), (3, 936, -88, 1.05, "#60765d"), (768, 982, -109, 1.5, "#425a48"), (744, 975, -135, 1.22, "#506851"), (799, 925, -103, 1.05, "#687c62")]:
        parts.append(leaf(x, y, rot, s, col, "#d2ddbe"))
    parts.append("</g>")
    parts.append(paper_grain(800, 1000, 0.055))
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Memory 4 — flowers on a table
# ---------------------------------------------------------------------------

def draw_flowers() -> str:
    defs = """
    <linearGradient id="fWall" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#eed7c7"/><stop offset=".55" stop-color="#e4c3b1"/><stop offset="1" stop-color="#d7aa96"/>
    </linearGradient>
    <linearGradient id="fTable" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ba765d"/><stop offset=".3" stop-color="#a35e4b"/><stop offset="1" stop-color="#824a3d"/>
    </linearGradient>
    <linearGradient id="fVase" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fbf0dd"/><stop offset=".45" stop-color="#edd9bb"/><stop offset="1" stop-color="#c9a77f"/>
    </linearGradient>
    <linearGradient id="fLight" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff8e9" stop-opacity=".58"/><stop offset="1" stop-color="#fff8e9" stop-opacity="0"/>
    </linearGradient>
    """
    parts = [svg_open(800, 1000, defs)]
    parts.append('<rect width="800" height="1000" fill="url(#fWall)"/>')
    # window light shapes
    parts.append('<path d="M444 0H800V690L132 866V652Z" fill="url(#fLight)"/>')
    parts.append('<path d="M108 0H198L542 763H452Z" fill="#fff4e5" opacity=".11"/>')
    parts.append('<path d="M610 0H662L800 380V500Z" fill="#fff4e5" opacity=".09"/>')
    # large pale halo behind bouquet
    parts.append('<circle cx="390" cy="355" r="255" fill="#f9eadc" opacity=".44"/>')
    parts.append('<circle cx="390" cy="355" r="232" stroke="#fff6e8" stroke-opacity=".5" stroke-width="1.5"/>')
    # table
    parts.append('<path d="M0 728C206 697 567 701 800 743V1000H0Z" fill="url(#fTable)"/>')
    parts.append('<path d="M0 729C206 698 567 702 800 744" stroke="#f2d2b4" stroke-opacity=".38" stroke-width="4" fill="none"/>')
    # tablecloth
    parts.append('<path d="M0 818C148 791 265 802 374 839C489 878 628 873 800 839V1000H0Z" fill="#f7e8d5" opacity=".94"/>')
    parts.append('<path d="M0 818C148 791 265 802 374 839C489 878 628 873 800 839" stroke="#d6a98a" stroke-opacity=".4" stroke-width="3" fill="none"/>')
    parts.append('<path d="M0 863C154 837 274 847 380 880C495 916 627 910 800 880" stroke="#d5a78a" stroke-opacity=".55" stroke-width="3" stroke-dasharray="3 11" stroke-linecap="round" fill="none"/>')

    # stems
    for d, color, width in [
        ("M394 692C365 596 292 499 235 424", "#586d54", 5.0),
        ("M396 692C397 598 418 494 471 411", "#566b52", 5.2),
        ("M394 692C383 576 360 429 337 327", "#62765c", 4.5),
        ("M397 692C442 592 509 504 568 456", "#5c7058", 4.0),
        ("M392 692C352 612 287 557 224 538", "#65795d", 3.8),
        ("M398 692C411 602 430 516 442 463", "#4f6550", 4.2),
        ("M395 692C384 589 349 381 300 267", "#66795f", 3.6),
        ("M397 692C417 557 473 373 545 282", "#5a6e55", 3.4),
        ("M394 692C361 604 319 466 244 342", "#50654f", 3.5),
    ]:
        parts.append(stem(d, color, width))

    # foliage behind
    for values in [
        (329, 549, -153, 1.05, "#5a6f57"), (446, 567, -26, 1.08, "#546952"),
        (324, 477, 175, 0.95, "#7b8c6e"), (403, 473, -15, 0.95, "#61755c"),
        (271, 427, 170, 0.88, "#6b7e63"), (469, 442, 25, 0.9, "#4f6450"),
        (281, 343, -155, 0.8, "#7d8f70"), (400, 350, 22, 0.86, "#586d55"),
        (517, 518, 58, 0.88, "#61745b"), (544, 552, -25, 0.78, "#829274"),
        (231, 491, 163, 0.75, "#5f745a"), (485, 344, -53, 0.78, "#6c7f64"),
        (546, 392, 46, 0.7, "#51674f"), (263, 290, 206, 0.7, "#8b9b7d"),
        (463, 288, -28, 0.66, "#6d8065"), (355, 300, -150, 0.68, "#5e725a"),
        (589, 498, 63, 0.62, "#7a8c6f"), (208, 572, 154, 0.7, "#76896c"),
    ]:
        parts.append(leaf(*values))

    # airy branches
    parts.append(stem("M396 688C461 598 544 481 632 402", "#738568", 2.1, 0.9))
    parts.append(stem("M394 688C347 573 275 397 172 304", "#728469", 2.1, 0.9))
    parts.append(stem("M396 688C429 531 478 330 481 208", "#6b7e64", 2.0, 0.88))
    parts.append(stem("M395 688C364 582 338 457 303 373", "#6f8267", 1.7, 0.82))
    for values in [(562, 492, -46, 0.48, "#899a7c"), (583, 507, 21, 0.42, "#73876a"), (300, 388, -118, 0.46, "#87987a"), (281, 372, -32, 0.42, "#778a6d"), (487, 254, 60, 0.42, "#8a9b7b"), (458, 254, -42, 0.42, "#76896c"), (228, 383, 155, 0.42, "#7e9071")]:
        parts.append(leaf(*values))
    parts.append(berries(632, 402, 30, 8, ["#efd7a9", "#e4bd83", "#bb6858", "#f8ead1"], 4))
    parts.append(berries(172, 304, 28, 8, ["#f4dfb8", "#e5c18a", "#a95e55"], 11))
    parts.append(berries(481, 208, 27, 7, ["#f6e5c7", "#eacb96", "#c27362"], 17))
    parts.append(tiny_daisy(540, 545, 0.66, 10, "#fdf3e3"))
    parts.append(tiny_daisy(208, 453, 0.58, 24, "#fcf2e2"))
    parts.append(tiny_daisy(591, 450, 0.52, 0, "#fbf1df"))
    parts.append(tiny_daisy(383, 246, 0.55, 32, "#fff4e3"))

    # vase
    parts.append('<ellipse cx="399" cy="859" rx="112" ry="20" fill="#552b25" opacity=".24" filter="url(#softBlur)"/>')
    parts.append('<path d="M344 676C346 713 328 746 310 782C287 827 306 856 345 869C373 878 425 878 453 869C492 856 510 827 487 782C469 746 452 713 454 676Z" fill="url(#fVase)"/>')
    parts.append('<path d="M344 676C346 713 328 746 310 782C287 827 306 856 345 869C373 878 425 878 453 869C492 856 510 827 487 782C469 746 452 713 454 676Z" stroke="#b8946e" stroke-opacity=".4" stroke-width="2"/>')
    parts.append('<path d="M362 700C343 748 329 802 345 845M392 699C382 752 376 814 389 867M420 700C434 746 453 801 441 856" stroke="#b28f6c" stroke-opacity=".35" stroke-width="3" stroke-linecap="round"/>')
    parts.append('<ellipse cx="399" cy="676" rx="56" ry="15" fill="#e4cfb0"/>')
    parts.append('<ellipse cx="399" cy="677" rx="45" ry="10" fill="#82907a"/>')
    parts.append('<path d="M323 749C355 765 440 765 474 749" stroke="#b48d64" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/>')
    parts.append('<path d="M351 836C371 845 423 846 447 834" stroke="#fff9eb" stroke-opacity=".48" stroke-width="5" stroke-linecap="round"/>')
    parts.append('<path d="M316 792C322 815 334 836 354 849" stroke="#fff9eb" stroke-opacity=".38" stroke-width="5" stroke-linecap="round"/>')

    # flowers
    for values in [
        (545, 287, 0.48, 18, "cream"),
        (244, 342, 0.5, -22, "blush"),
        (303, 375, 0.44, 8, "wine"),
        (590, 477, 0.42, -12, "coral"),
        (235, 425, 0.98, -12, "blush"),
        (470, 414, 0.98, 14, "coral"),
        (337, 332, 1.14, -9, "cream"),
        (394, 493, 0.8, 7, "wine"),
        (555, 470, 0.64, -15, "cream"),
        (276, 539, 0.66, 25, "coral"),
    ]:
        parts.append(rose(*values))
    parts.append(leaf(365, 557, -155, 0.6, "#576d55"))
    parts.append(leaf(445, 547, -23, 0.6, "#6a7e63"))
    parts.append(leaf(300, 598, 167, 0.54, "#778a6d"))
    parts.append(leaf(506, 552, -58, 0.49, "#5a7058"))
    for x, y, rot, color in [(356, 638, 22, "#e7b3a7"), (432, 611, -16, "#c76a60"), (515, 622, 30, "#f3dcc2"), (209, 600, -30, "#d4978a")]:
        parts.append(f'<ellipse cx="{x}" cy="{y}" rx="9" ry="4.2" fill="{color}" opacity=".9" transform="rotate({rot} {x} {y})"/>')

    # teacup to the right
    parts.append('<ellipse cx="642" cy="893" rx="72" ry="20" fill="#55302a" opacity=".25" filter="url(#softBlur)"/>')
    parts.append('<ellipse cx="642" cy="878" rx="82" ry="24" fill="#efe0cb"/>')
    parts.append('<ellipse cx="642" cy="875" rx="58" ry="15" fill="#b39370"/>')
    parts.append('<path d="M583 787C587 838 607 864 642 866C677 864 699 838 703 787Z" fill="#f3e5d1"/>')
    parts.append('<path d="M590 808C614 823 671 822 696 806" stroke="#b3544a" stroke-width="6" stroke-linecap="round" fill="none" opacity=".82"/>')
    parts.append('<ellipse cx="643" cy="787" rx="60" ry="17" fill="#fff7ea"/>')
    parts.append('<ellipse cx="643" cy="787" rx="48" ry="11" fill="#8e5a3e"/>')
    parts.append('<path d="M700 802C743 796 740 844 704 846" stroke="#ecdbc2" stroke-width="10" stroke-linecap="round" fill="none"/>')
    for x, y, s, rot in [(159, 875, 0.9, 10), (200, 892, 0.68, 38), (118, 906, 0.62, 20)]:
        parts.append(tiny_daisy(x, y, s, rot, "#fcf1df"))
    # little folded napkin bottom-left
    parts.append('<path d="M40 908C96 884 160 887 207 914L190 1000H28Z" fill="#efdac2" opacity=".9"/>')
    parts.append('<path d="M48 912C99 892 153 896 193 916M45 938C86 925 132 926 174 939" stroke="#c7987d" stroke-opacity=".5" stroke-width="3" stroke-linecap="round" fill="none"/>')
    # soft top-left framing leaves
    parts.append('<g>')
    for x, y, rot, s, col in [(0, 14, 31, 1.45, "#7c8e71"), (22, 0, 67, 1.2, "#62775e"), (0, 86, -11, 1.1, "#8f9f82"), (-18, 150, 34, 0.95, "#6d8165")]:
        parts.append(leaf(x, y, rot, s, col, "#f3eddb"))
    parts.append("</g>")
    parts.append(paper_grain(800, 1000, 0.06))
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Small shared assets
# ---------------------------------------------------------------------------

def draw_grain() -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240">'
        '<filter id="n" x="0" y="0" width="100%" height="100%">'
        '<feTurbulence type="fractalNoise" baseFrequency=".83" numOctaves="3" stitchTiles="stitch" seed="5"/>'
        '<feColorMatrix type="saturate" values="0"/></filter>'
        '<rect width="240" height="240" filter="url(#n)" opacity=".48"/>'
        "</svg>"
    )


def draw_favicon() -> str:
    return """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="32" fill="#7a3031"/>
  <circle cx="32" cy="32" r="27" fill="none" stroke="#f1d6b2" stroke-opacity=".5" stroke-width="1.2" stroke-dasharray="1 4" stroke-linecap="round"/>
  <g transform="translate(32 31)" fill="#f9ead4">
    <ellipse cx="0" cy="-11" rx="7" ry="11"/>
    <ellipse cx="0" cy="-11" rx="7" ry="11" transform="rotate(72)"/>
    <ellipse cx="0" cy="-11" rx="7" ry="11" transform="rotate(144)"/>
    <ellipse cx="0" cy="-11" rx="7" ry="11" transform="rotate(216)"/>
    <ellipse cx="0" cy="-11" rx="7" ry="11" transform="rotate(288)"/>
    <circle r="5.6" fill="#d6a45f"/>
    <circle r="2.4" fill="#9b6339"/>
  </g>
</svg>
"""


def main() -> None:
    outputs = {
        "hero-bouquet.svg": draw_hero(),
        "memory-kitchen.svg": draw_kitchen(),
        "memory-lamp.svg": draw_lamp(),
        "memory-walk.svg": draw_walk(),
        "memory-flowers.svg": draw_flowers(),
        "paper-grain.svg": draw_grain(),
        "favicon.svg": draw_favicon(),
    }
    for name, content in outputs.items():
        path = OUT / name
        path.write_text(content.strip() + "\n", encoding="utf-8")
        print(f"{name:<24} {len(content.encode('utf-8')) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
