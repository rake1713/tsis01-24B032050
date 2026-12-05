"""Logo generator: letters from Inter (OFL) are converted to SVG paths,
so the logo looks the same everywhere (img, favicon, other sites)."""
import math, io
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SRC = "src/assets/fonts/inter-latin.woff2"
_cache = {}
def font(wght):
    if wght not in _cache:
        f = TTFont(SRC); f.flavor = None
        _cache[wght] = instancer.instantiateVariableFont(f, {"wght": wght})
    return _cache[wght]

def text_path(s, size, x, y, wght=900, tracking=0.0, anchor="start"):
    """Return (path d, advance width) for a string, baseline at y."""
    f = font(wght); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm
    sc = size / upm
    names = [cmap[ord(c)] for c in s]
    widths = [gs[n].width * sc + tracking for n in names]
    total = sum(widths) - tracking
    cx = x - (total / 2 if anchor == "middle" else 0)
    d = []
    for n, w in zip(names, widths):
        pen = SVGPathPen(gs)
        gs[n].draw(TransformPen(pen, (sc, 0, 0, -sc, cx, y)))
        d.append(pen.getCommands()); cx += w
    return " ".join(d), total

def ring_text(s, cx, cy, r, size, wght=800):
    """Letters placed along a circle (clockwise from the top-left)."""
    f = font(wght); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm
    sc = size / upm
    names = [cmap[ord(c)] for c in s]
    widths = [gs[n].width * sc for n in names]
    gap = (2 * math.pi * r - sum(widths)) / len(s)
    out, pos = [], 0.0
    for n, w in zip(names, widths):
        mid = pos + w / 2
        ang = mid / r - math.pi / 2          # 0 at top
        px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
        rot = ang + math.pi / 2
        a, b, c, d = math.cos(rot) * sc, math.sin(rot) * sc, -math.sin(rot) * sc, math.cos(rot) * sc
        # glyph origin shifted by -w/2 along the tangent so the glyph is centred
        ox = px - math.cos(rot) * w / 2
        oy = py - math.sin(rot) * w / 2
        pen = SVGPathPen(gs)
        gs[n].draw(TransformPen(pen, (a, b, -c, -d, ox, oy)))
        out.append(pen.getCommands()); pos += w + gap
    return " ".join(out)

INK, PAPER, ORANGE = "#0d0d0d", "#efeee9", "#ff4b12"

def logo_a():
    d, w = text_path("rt", 40, 9, 46, 900, -2.2)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="{INK}"/>'
            f'<path d="{d}" fill="{PAPER}"/><circle cx="{9 + w + 6.5:.2f}" cy="41" r="5.2" fill="{ORANGE}"/></svg>')

def logo_b():
    # R and T share the top bar; one orange circle.
    g = (f'<path fill="{INK}" d="M14 15h38v8H43v26h-8V23h-4.2a10.5 10.5 0 0 1-4.6 18.9L33 49h-9.3l-6.2-11.5V49H14z'
         f'M17.5 23v10h7.8a5 5 0 0 0 0-10z"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="32" fill="{ORANGE}"/>{g}</svg>'

def logo_c():
    ring = ring_text("RAMAZAN · TANIRBERGEN · ", 32, 32, 23.2, 6.4, 800)
    d, w = text_path("RT", 16.5, 32, 38, 900, -0.8, "middle")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="31" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>'
            f'<path d="{ring}" fill="{INK}"/><circle cx="32" cy="32" r="15" fill="{INK}"/><path d="{d}" fill="{PAPER}"/>'
            f'<circle cx="43.5" cy="20.5" r="4" fill="{ORANGE}"/></svg>')

if __name__ == "__main__":
    for name, fn in [("a-dot", logo_a), ("b-lig", logo_b), ("c-ring", logo_c)]:
        open(f"design-drafts/logo/{name}.svg", "w").write(fn())
    print("ok")
