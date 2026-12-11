"""Generate the DiffAnyDoc app icon.

Run from the repository root:

    .venv/bin/python tools/make_icon.py

The icon is a minimalist white Delta (Δ) with a two-tone red/green diff bar
inside: comparison is the product, not decoration.  SVG is the source of
truth for the UI; PNG/ICO are rasterised here for the native window and for
the Windows build.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

SIZE = 512
SCALE = 4
BLUE = "#3584e4"
WHITE = "#ffffff"
NEUTRAL = "#9fb3c8"
REMOVED = "#e01b24"
ADDED = "#2ec27e"

OUT = Path(__file__).resolve().parents[1] / "src" / "diffanydoc" / "web" / "static"

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <rect width="512" height="512" rx="112" fill="#3584e4"/>
  <polygon points="256,122 114,374 398,374" fill="#ffffff" stroke="#ffffff" stroke-width="28" stroke-linejoin="round"/>
  <rect x="212" y="246" width="88" height="16" rx="8" fill="#9fb3c8"/>
  <rect x="180" y="288" width="68" height="16" rx="8" fill="#e01b24"/>
  <rect x="264" y="288" width="68" height="16" rx="8" fill="#2ec27e"/>
</svg>
"""


def _s(value: float) -> int:
    return round(value * SCALE)


def _bar(draw: ImageDraw.ImageDraw, x: float, y: float, w: float, fill: str) -> None:
    draw.rounded_rectangle(
        (_s(x), _s(y), _s(x + w), _s(y + 16)),
        radius=_s(8),
        fill=fill,
    )


def render() -> Image.Image:
    image = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (0, 0, SIZE * SCALE - 1, SIZE * SCALE - 1), radius=_s(112), fill=BLUE
    )

    # Rounded-corner white Delta triangle.
    tri = [(_s(256), _s(122)), (_s(114), _s(374)), (_s(398), _s(374))]
    draw.polygon(tri, fill=WHITE)
    stroke_w = _s(28)
    draw.line([*tri, tri[0]], fill=WHITE, width=stroke_w, joint="curve")
    r = stroke_w // 2
    for x, y in tri:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=WHITE)

    # Minimalist diff bars inside the Delta.
    _bar(draw, 212, 246, 88, NEUTRAL)
    _bar(draw, 180, 288, 68, REMOVED)
    _bar(draw, 264, 288, 68, ADDED)

    return image.resize((SIZE, SIZE), Image.Resampling.LANCZOS)

    return image.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    icon = render()
    icon.save(OUT / "icon.png")
    icon.resize((32, 32), Image.Resampling.LANCZOS).save(OUT / "icon-32.png")
    icon.save(
        OUT / "icon.ico",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    (OUT / "icon.svg").write_text(SVG, encoding="utf-8")
    print(f"wrote {OUT / 'icon.svg'}, icon.png, icon-32.png and icon.ico")


if __name__ == "__main__":
    main()
