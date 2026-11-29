"""Catalog-format glyphs for NAHPU, as filled and outlined SVG pairs.

These are not part of the icon font. NAHPU renders them as SVG assets from
``assets/icons/catalog_formats/``, one pair per catalog format.

Shapes follow the catalog-format glyphs on the NAHPU website (nahpu-docs,
``src/components/landing/CatalogFormats.astro``). Each glyph is fitted to the
Material 24dp grid: ink inside the 20x20 live area (2dp padding) and 2dp
strokes. The outlined variant is drawn as a 2dp ring inside the filled
silhouette, so both variants share one bounding box. Every file is a single
filled path, so it renders the same in any SVG renderer.
"""

import math
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union

STROKE = 2.0
#: Counters smaller than this close up at 24px, so they are filled in.
MIN_HOLE_AREA = 3.0
LIVE_AREA = (2.0, 22.0)
DEFAULT_OUTPUT = Path("output", "icons", "catalog_formats")


class CatalogGlyphError(Exception):
    """Raised when a glyph leaves the Material live area."""


def ellipse(cx, cy, rx, ry):
    return affinity.scale(Point(cx, cy).buffer(1, 64), rx, ry)


def circle(cx, cy, r):
    return Point(cx, cy).buffer(r, 64)


def poly(*pts):
    return Polygon(pts)


def arc(cx, cy, r, start, end, steps=48):
    """Arc from ``start`` to ``end`` degrees (y axis down)."""
    return [
        (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
        for a in (start + (end - start) * i / steps for i in range(steps + 1))
    ]


def bezier(p0, p1, p2, p3, steps=24):
    out = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        out.append(
            (
                mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0],
                mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1],
            )
        )
    return out


class Glyph:
    """``parts`` are ``(shape, mode)`` pairs in paint order. In the outlined
    variant a ``ring`` part becomes a 2dp ring and a ``solid`` part stays
    filled; each part hides the ink of earlier parts beneath it. Lines are
    2dp round-capped strokes. Dots are eyes: knocked out of solid ink, drawn
    as a dot inside a hollow part. Cutouts are 1dp gaps in the filled
    variant only. ``outlined`` replaces the outlined variant with strokes."""

    def __init__(self, parts, lines=(), dots=(), cutouts=(), outlined=None, extra=None):
        self.parts = parts
        self.lines = lines
        self.dots = dots
        self.cutouts = cutouts
        self.outlined_override = outlined
        self.extra = extra

    def transform(self, scale, dx, dy):
        def t(g):
            return affinity.translate(affinity.scale(g, scale, scale, origin=(0, 0)), dx, dy)

        def tl(pts):
            return [(x * scale + dx, y * scale + dy) for x, y in pts]

        return Glyph(
            [(t(s), mode) for s, mode in self.parts],
            [tl(line) for line in self.lines],
            [(x * scale + dx, y * scale + dy, r * scale) for x, y, r in self.dots],
            [tl(line) for line in self.cutouts],
            None
            if self.outlined_override is None
            else [tl(line) for line in self.outlined_override],
            None if self.extra is None else t(self.extra),
        )

    def strokes(self, lines, width=STROKE):
        if not lines:
            return Polygon()
        return unary_union(
            [LineString(line).buffer(width / 2, 32, cap_style="round") for line in lines]
        )

    def filled(self):
        shape = unary_union([s for s, _ in self.parts] + [self.strokes(self.lines)])
        if self.extra is not None:
            shape = unary_union([shape, self.extra])
        if self.cutouts:
            shape = shape.difference(self.strokes(self.cutouts, 1.0))
        for x, y, r in self.dots:
            shape = shape.difference(circle(x, y, r))
        return shape

    def outlined(self):
        if self.outlined_override is not None:
            return self.strokes(self.outlined_override)
        shape = Polygon()
        for part, mode in self.parts:
            ink = part.difference(part.buffer(-STROKE, 32)) if mode == "ring" else part
            shape = unary_union([shape.difference(part), ink])
        shape = fill_small_holes(unary_union([shape, self.strokes(self.lines)]))
        for x, y, r in self.dots:
            if shape.contains(Point(x, y)):
                shape = shape.difference(circle(x, y, r))
            else:
                shape = unary_union([shape, circle(x, y, r)])
        return shape


def fill_small_holes(shape):
    polys = shape.geoms if isinstance(shape, MultiPolygon) else [shape]
    out = []
    for p in polys:
        holes = [h for h in p.interiors if Polygon(h).area >= MIN_HOLE_AREA]
        out.append(Polygon(p.exterior, holes))
    return unary_union(out)


def fit(glyph):
    """Scale and centre onto the Material keyline: 20dp for round marks,
    18dp for marks that fill their bounding box."""
    scale, dx, dy = 1.0, 0.0, 0.0
    for _ in range(6):
        g = glyph.transform(scale, dx, dy)
        ink = unary_union([g.filled(), g.outlined()])
        minx, miny, maxx, maxy = ink.bounds
        w, h = maxx - minx, maxy - miny
        coverage = ink.area / (w * h)
        t = min(max((coverage - 0.785) / (1 - 0.785), 0), 1)
        target = 20 - 2 * t
        k = target / max(w, h)
        scale *= k
        dx = dx * k + (12 - (minx + maxx) / 2 * k)
        dy = dy * k + (12 - (miny + maxy) / 2 * k)
    return glyph.transform(scale, dx, dy)


def ring_d(coords):
    pts = list(coords)[:-1]
    head = f"M{pts[0][0]:.2f} {pts[0][1]:.2f}"
    return head + "".join(f"L{x:.2f} {y:.2f}" for x, y in pts[1:]) + "Z"


def to_svg(shape, name="glyph"):
    shape = shape.simplify(0.02)
    polys = shape.geoms if isinstance(shape, MultiPolygon) else [shape]
    d = ""
    for p in polys:
        d += ring_d(p.exterior.coords)
        for h in p.interiors:
            d += ring_d(h.coords)
    low, high = LIVE_AREA
    minx, miny, maxx, maxy = shape.bounds
    if min(minx, miny) < low - 0.01 or max(maxx, maxy) > high + 0.01:
        raise CatalogGlyphError(f"{name} leaves the live area: {shape.bounds}")
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
        'viewBox="0 0 24 24" fill="#000000">\n'
        f'  <path fill-rule="evenodd" d="{d}"/>\n</svg>\n'
    )


def mammal():
    return Glyph(
        parts=[
            (ellipse(9.8, 15, 6.2, 4.2), "ring"),
            (poly((19.2, 11.4), (22.8, 12.8), (19.2, 14.2)), "solid"),
            (circle(14.8, 8.2, 2.4), "solid"),
            (circle(16.4, 12.2, 3.2), "solid"),
        ],
        lines=[bezier((4, 15.4), (1.4, 15.8), (0.8, 20.2), (4.6, 20.5))],
        dots=[(17, 11.4, 0.8)],
    )


def bird():
    return Glyph(
        parts=[
            (poly((1.6, 17.8), (8, 12.6), (9.4, 16)), "solid"),
            (ellipse(11.8, 13.2, 5.4, 4.4), "ring"),
            (poly((19.2, 7.4), (22.8, 8.6), (19.2, 9.8)), "solid"),
            (circle(16.6, 8.2, 3), "solid"),
        ],
        lines=[[(10.4, 17.4), (10.4, 21)], [(14.2, 17), (14.2, 21)]],
        dots=[(17.2, 7.6, 0.8)],
    )


def herp():
    body = bezier((3.6, 17.6), (3.6, 13.6), (7.3, 10.6), (12, 10.6))
    body += bezier((12, 10.6), (16.7, 10.6), (20.4, 13.6), (20.4, 17.6))[1:]
    body += bezier((20.4, 17.6), (20.4, 18.7), (19.9, 19.5), (19, 19.5))[1:]
    body += [(5, 19.5)]
    body += bezier((5, 19.5), (4.1, 19.5), (3.6, 18.7), (3.6, 17.6))[1:]
    return Glyph(
        parts=[
            (Polygon(body), "ring"),
            (circle(8.2, 8.4, 3), "solid"),
            (circle(15.8, 8.4, 3), "solid"),
        ],
        lines=[[(4.6, 19.5), (2.4, 21.6)], [(19.4, 19.5), (21.6, 21.6)]],
        dots=[(8.2, 8.2, 1), (15.8, 8.2, 1)],
    )


def insect():
    return Glyph(
        parts=[(ellipse(12, 14, 4.6, 6.6), "ring"), (circle(12, 6.4, 2.6), "solid")],
        lines=[
            [(10.4, 4.4), (8.4, 2.2)],
            [(13.6, 4.4), (15.6, 2.2)],
            [(7.4, 10.4), (3.6, 8.6)],
            [(7.2, 14), (3, 14)],
            [(7.4, 17.6), (3.8, 19.6)],
            [(16.6, 10.4), (20.4, 8.6)],
            [(16.8, 14), (21, 14)],
            [(16.6, 17.6), (20.2, 19.6)],
        ],
    )


def fish():
    body = bezier((6.6, 12), (9.5, 8.2), (13.5, 6.6), (16.7, 6.6))
    body += bezier((16.7, 6.6), (19.5, 6.6), (21.3, 9), (22, 12))[1:]
    body += bezier((22, 12), (21.3, 15), (19.5, 17.4), (16.7, 17.4))[1:]
    body += bezier((16.7, 17.4), (13.5, 17.4), (9.5, 15.8), (6.6, 12))[1:]
    tail = poly((7.6, 12), (2, 6.4), (2, 17.6)).buffer(-0.4).buffer(0.4)
    return Glyph(
        parts=[(tail, "solid"), (Polygon(body), "ring")],
        dots=[(18, 10.8, 1)],
    )


def fossil():
    """Ammonite, after the docs glyph: outer whorl from the bottom round to
    the left, an inner whorl, and three ribs. The filled variant fills the
    outer chamber and splits it with septa."""
    outer = arc(12, 12, 9, 90, -160.6)
    inner = arc(12, 12, 4.6, 90, -155.7)
    ribs = [[(3.5, 9), (1.4, 7.8)], [(6.6, 6.2), (5.4, 4.2)], [(10.4, 4.4), (10, 2.2)]]
    band = Polygon(arc(12, 12, 9, 90, -160.6) + arc(12, 12, 5.6, -160.6, 90))
    septa = []
    for a in (30, -30, -90, -140):
        r0, r1 = 6.9, 10.4
        septa.append(
            [
                (12 + r0 * math.cos(math.radians(a)), 12 + r0 * math.sin(math.radians(a))),
                (12 + r1 * math.cos(math.radians(a)), 12 + r1 * math.sin(math.radians(a))),
            ]
        )
    return Glyph(
        parts=[],
        lines=[outer, inner, ribs[0]],
        cutouts=septa,
        outlined=[outer, inner] + ribs,
        extra=band,
    )


GLYPHS = {
    "mammalogy": mammal,
    "ornithology": bird,
    "herpetology": herp,
    "invertebrate_zoology": insect,
    "ichthyology": fish,
    "paleontology": fossil,
}


def write_catalog_glyphs(output_dir=DEFAULT_OUTPUT):
    """Write ``{format}_filled.svg`` and ``{format}_outlined.svg`` for every
    catalog format. Returns the written paths."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name, build in GLYPHS.items():
        glyph = fit(build())
        for variant, shape in (("filled", glyph.filled()), ("outlined", glyph.outlined())):
            path = out / f"{name}_{variant}.svg"
            path.write_text(to_svg(shape, path.stem))
            written.append(path)
    return written
