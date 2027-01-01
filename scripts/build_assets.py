"""Build the profile artwork: hero banners and project plates.

    pip install numpy matplotlib pillow playwright
    python scripts/build_assets.py --name "your display name"

The hero plots a real run: gradient descent with momentum on a Rosenbrock
surface, drawn over that surface's own contour lines. The plates only crop and
place unedited screenshots from scripts/captures. Rendering uses installed
Chrome. Typeface: Mona Sans (SIL OFL, see scripts/fonts/OFL.txt).

To add a project: save a 1440x900 screenshot as scripts/captures/<name>.webp,
add an entry to PLATES, run this script, then copy a project block in README.md.
"""
import argparse
import html
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CAP = (ROOT / "scripts/captures").as_uri()
FONT = (ROOT / "scripts/fonts/MonaSans.ttf").as_uri()
FOCUS = "Data & AI Engineering"
TAGLINE = "Building intelligent systems that make a difference."

THEMES = {
    "dark": dict(bg="#0A0A0B", ink="#F4F2F0", soft="#B9B4B1", line="#F4F2F0", alpha=.30, red="#E5141B"),
    "light": dict(bg="#F3F2F1", ink="#141213", soft="#55504E", line="#141213", alpha=.30, red="#B80D13"),
}

A, B = 1.0, 6.0


def f(x, y):
    return (A - x) ** 2 + B * (y - x ** 2) ** 2


def descend(start=(-1.55, 2.75), lr=0.006, beta=0.86, steps=400):
    p, v, out = np.array(start, float), np.zeros(2), [np.array(start, float)]
    for _ in range(steps):
        x, y = p
        g = np.array([-2 * (A - x) - 4 * B * x * (y - x * x), 2 * B * (y - x * x)])
        v = beta * v - lr * g
        p = p + v
        out.append(p.copy())
    return np.array(out)


def surface(w, h, xr, yr):
    """Contours and descent path as SVG, mapped to a w x h canvas."""
    X, Y = np.meshgrid(np.linspace(*xr, 700), np.linspace(*yr, 500))
    cs = plt.contour(X, Y, f(X, Y), levels=np.geomspace(.03, 260, 26))
    px = lambda x: (x - xr[0]) / (xr[1] - xr[0]) * w
    py = lambda y: h - (y - yr[0]) / (yr[1] - yr[0]) * h
    d = []
    for level in cs.allsegs:
        for seg in level:
            if len(seg) > 2:
                d.append("M" + "L".join(f"{px(x):.1f} {py(y):.1f}" for x, y in seg))
    plt.close("all")
    run = [(px(x), py(y)) for x, y in descend()]
    return " ".join(d), run


def hero(name, theme, w, h, xr, yr, size, tag, pad, fade, lw):
    t = THEMES[theme]
    contours, run = surface(w, h, xr, yr)
    path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in run)
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{lw*1.15}"/>' for x, y in run[1:60])
    (sx, sy), (ex, ey) = run[0], run[-1]
    return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Mona;src:url({FONT});font-weight:200 900;font-stretch:75% 125%}}
*{{margin:0}}body{{width:{w}px;height:{h}px;background:{t['bg']};position:relative;overflow:hidden;font-family:Mona}}
svg{{position:absolute;inset:0}}.c{{-webkit-mask:{fade}}}
div{{position:absolute;left:{pad}px;bottom:{pad}px;color:{t['ink']}}}
h1{{font-size:{size}px;font-weight:800;font-stretch:118%;letter-spacing:-.045em;line-height:.92;margin-left:-.05em}}
p{{font-size:{tag}px;font-weight:450;line-height:1.3;color:{t['soft']};margin-top:{tag*.85:.0f}px;text-wrap:balance}}p b{{display:block;font-weight:650;color:{t['ink']}}}
</style><svg class=c width={w} height={h}><path d="{contours}" fill=none stroke="{t['line']}" stroke-opacity="{t['alpha']}" stroke-width="{lw*.4}"/></svg>
<svg width={w} height={h}><path d="{path}" fill=none stroke="{t['red']}" stroke-width="{lw}" stroke-linejoin=round />
<g fill="{t['red']}">{dots}</g>
<circle cx="{sx}" cy="{sy}" r="{lw*2.6}" fill="{t['bg']}" stroke="{t['red']}" stroke-width="{lw}"/>
<circle cx="{ex}" cy="{ey}" r="{lw*3.4}" fill="{t['red']}"/></svg>
<div><h1>{html.escape(name)}</h1><p><b>{html.escape(FOCUS)}</b>{TAGLINE}</p></div>"""


PLATE = """<!doctype html><meta charset=utf-8><style>*{margin:0;box-sizing:border-box}
body{width:%dpx;height:%dpx;background:%s;position:relative;overflow:hidden}
.s{position:absolute;overflow:hidden;background-repeat:no-repeat}</style>%s"""


def shot(name, x, y, w, h, scale, ox=0, oy=0, css="", vw=1440):
    """Place a capture; scale is display px per CSS px, ox/oy the crop origin."""
    return (f'<div class=s style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{css};'
            f"background-image:url({CAP}/{name}.webp);background-size:{vw*scale:.1f}px auto;"
            f'background-position:{-ox*scale:.1f}px {-oy*scale:.1f}px"></div>')


SH = "box-shadow:0 30px 70px rgba(0,0,0,.38);border-radius:14px"
PLATES = {
    "demlx": (1700, 1120, "#A80C12",
              shot("demlx-home", 90, 90, 1300, 812, 1300 / 1440, css=SH)
              + shot("demlx-lesson", 935, 575, 675, 545, .83, ox=562, oy=222, css=SH.replace("14px", "14px 14px 0 0"))),
    "mindtrace": (1700, 800, "#B9B1F7",
                  shot("mindtrace-diagnostic", 150, 80, 1400, 720, 1400 / 1440, css=SH.replace("14px", "14px 14px 0 0"))),
    "gedamak": (1700, 800, "#BFE0D0",
                shot("gedamak-operator", 90, 90, 1180, 620, 1180 / 1260, ox=90, css=SH)
                + shot("gedamak-ticket", 1220, 70, 370, 721, 370 / 390, vw=390, css=SH.replace("14px", "30px"))),
    "cameleon": (1700, 720, "#111",
                 "".join(shot(n, i * 567, 0, 567, 720, .87, ox=93, oy=72)
                         for i, n in enumerate(["cameleon-bike", "cameleon-tent", "cameleon-backpack"]))),
}


ICONS = {
    "linkedin": '<path d="M6.5 9.5v9M6.5 5.6v.1M11 18.5v-9M11 13.4c0-2.3 1.4-3.9 3.5-3.9s3.3 1.5 3.3 3.9v5.1"/>',
    "email": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 7 8.5 6.5L20.5 7"/>',
    "site": '<path d="M7 17 17 7M8.5 7H17v8.5"/>',
}
# file: (label, icon, background, border, width). Solid fills read on both themes.
BUTTONS = {
    "linkedin": ("LinkedIn", "linkedin", "#C41017", "#C41017", 148),
    "email": ("Email me", "email", "#2B2729", "#7A7376", 150),
    "demlx": ("Visit DEMLX", "site", "#C41017", "#C41017", 172),
}


def button(label, icon, bg, border, w):
    return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Mona;src:url({FONT});font-weight:200 900;font-stretch:75% 125%}}
*{{margin:0;box-sizing:border-box}}html,body{{background:transparent}}
div{{width:{w}px;height:44px;border-radius:8px;background:{bg};border:1px solid {border};color:#fff;
font:600 16px Mona;display:flex;align-items:center;justify-content:center;gap:10px}}
</style><div><svg width=20 height=20 viewBox="0 0 24 24" fill=none stroke=#fff stroke-width=2.2
stroke-linecap=round stroke-linejoin=round>{ICONS[icon]}</svg>{label}</div>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--hero-only", action="store_true")
    ap.add_argument("--out", type=Path, default=ROOT / "assets")
    a = ap.parse_args()
    jobs = []
    for theme in THEMES:
        jobs.append((f"hero/hero-{theme}.png", 1700, 620, 1, hero(
            a.name, theme, 1700, 620, (-8.35, 1.5), (-.6, 3.1), 190, 37, 84,
            "linear-gradient(90deg,transparent 48%,#000 76%)", 4.2)))
        jobs.append((f"hero/hero-{theme}-mobile.png", 800, 820, 1, hero(
            a.name, theme, 800, 820, (-2.5, 2.1), (-3.0, 3.1), 118, 36, 52,
            "linear-gradient(180deg,#000 44%,transparent 62%)", 4.2)))
    if not a.hero_only:
        jobs += [(f"projects/{n}.webp", w, h, 1, PLATE % (w, h, bg, body)) for n, (w, h, bg, body) in PLATES.items()]
        jobs += [(f"branding/button-{n}.png", b[4], 44, 3, button(*b)) for n, b in BUTTONS.items()]
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome")
        for rel, w, h, dpr, doc in jobs:
            page = b.new_page(viewport=dict(width=w, height=h), device_scale_factor=dpr)
            tmp = ROOT / "scripts/_page.html"
            tmp.write_text(doc, encoding="utf8")
            page.goto(tmp.as_uri())
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(250)
            img = Image.open(io.BytesIO(page.screenshot(omit_background=True)))
            out = a.out / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            if out.parent.name == "branding":
                img.save(out, optimize=True)
            elif out.suffix == ".png":
                img.convert("RGB").quantize(128, dither=Image.Dither.NONE).save(out, optimize=True)
            else:
                img.convert("RGB").save(out, quality=86, method=6)
            tmp.unlink()
            page.close()
            print(f"{rel}  {w}x{h}  {out.stat().st_size // 1024} KB")
        b.close()


if __name__ == "__main__":
    main()
