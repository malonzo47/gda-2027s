# 0 Description -----------------------------------------------------------
# Builds the session motif SVGs used by all three design drafts.
#
# Every shape carries a class (m-grid, m-line, m-f1 ...) instead of a color.
# motifs.css maps those classes to CSS custom properties (--m-ink,
# --m-fill-1 ...), and each draft's SCSS sets the properties. So one SVG set
# recolors with whichever theme is active, and the SVGs stay tiny.
#
# The geometry is "hand-authored" in the sense that every motif is drawn
# from simple rules here (a lattice of tract-like polygons, a synthetic
# two-peak terrain for contours, an orthographic graticule for the globe).
# Generating it from code keeps the files small and lets us regenerate them
# if the design changes.
#
# Run from the drafts folder:  python _motifs/build_motifs.py
# Output: _motifs/<name>.svg  (one per motif)

# 1 Libraries --------------------------------------------------------------
import math
import pathlib

import numpy as np
import matplotlib
matplotlib.use("Agg")           # no window; we only need contour geometry
import matplotlib.pyplot as plt

# 2 User Data ---------------------------------------------------------------
OUT = pathlib.Path(__file__).parent
RNG = np.random.default_rng(7)   # fixed seed: same drawings every run

# Real rows from sf's nc data (NAME, BIR74, SID74), used in the table motifs
NC_ROWS = [("Ashe", 1091, 1), ("Alleghany", 487, 0), ("Surry", 3188, 5),
           ("Currituck", 508, 1), ("Northampton", 1421, 9)]

# 3 Small helpers -------------------------------------------------------------
def f(v):
    """Format a coordinate with at most one decimal (keeps files small)."""
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def path_d(pts, close=False):
    """SVG path data for a list of (x, y) points."""
    if len(pts) < 2:
        return ""
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)
    return d + (" Z" if close else "")


def smooth_d(pts, close=False):
    """Smooth SVG path through points (Catmull-Rom converted to cubic
    Beziers). Contours stay curved with few vertices, so files stay small."""
    pts = [tuple(p) for p in pts]
    if close and pts[0] != pts[-1]:
        pts.append(pts[0])
    n = len(pts)
    if n < 3:
        return path_d(pts, close)
    d = [f"M{f(pts[0][0])} {f(pts[0][1])}"]
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else (pts[-2] if close else pts[0])
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else (pts[1] if close else pts[-1])
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}")
    return " ".join(d) + (" Z" if close else "")


def svg_wrap(w, h, body, name):
    """Wrap shapes in an <svg> root. aria-hidden: the motifs are decorative."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'class="motif-svg motif-{name}" aria-hidden="true" focusable="false">'
            f'{body}</svg>\n')


def lattice(x0, y0, nx, ny, cell, jitter):
    """Jittered lattice corners: (ny+1) x (nx+1) array of points.
    Quads between neighboring corners read as a tract mosaic."""
    pts = np.zeros((ny + 1, nx + 1, 2))
    for j in range(ny + 1):
        for i in range(nx + 1):
            jx = 0 if i in (0, nx) else RNG.uniform(-jitter, jitter)
            jy = 0 if j in (0, ny) else RNG.uniform(-jitter, jitter)
            pts[j, i] = (x0 + i * cell + jx, y0 + j * cell + jy)
    return pts


def quad(pts, i, j):
    """Corners of lattice cell (i, j), clockwise."""
    return [tuple(pts[j, i]), tuple(pts[j, i + 1]),
            tuple(pts[j + 1, i + 1]), tuple(pts[j + 1, i])]


def terrain(w, h, n=120):
    """Synthetic two-peak terrain on a w x h box. Returns X, Y, Z grids."""
    x = np.linspace(0, w, n)
    y = np.linspace(0, h, int(n * h / w))
    X, Y = np.meshgrid(x, y)
    Z = (1.00 * np.exp(-(((X - 0.35 * w) / (0.22 * w)) ** 2 + ((Y - 0.45 * h) / (0.35 * h)) ** 2))
         + 0.75 * np.exp(-(((X - 0.72 * w) / (0.16 * w)) ** 2 + ((Y - 0.62 * h) / (0.28 * h)) ** 2))
         + 0.08 * np.sin(X / (0.09 * w)) * np.cos(Y / (0.13 * h)))
    return X, Y, Z


def contour_paths(X, Y, Z, levels, step=2):
    """Contour lines as SVG path strings, one list per level.
    step thins the vertices to keep the files small."""
    cs = plt.contour(X, Y, Z, levels=levels)
    out = []
    for segs in cs.allsegs:
        level_paths = []
        for seg in segs:
            if len(seg) < 4:
                continue
            pts = seg[::step]
            closed = np.allclose(seg[0], seg[-1])
            level_paths.append(smooth_d(pts, close=closed))
        out.append(level_paths)
    plt.close("all")
    return out


def ortho(lat, lon, lat0, lon0, r, cx, cy):
    """Orthographic projection. Returns (x, y, visible)."""
    p, l, p0, l0 = map(math.radians, (lat, lon, lat0, lon0))
    cosc = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)
    x = r * math.cos(p) * math.sin(l - l0)
    y = r * (math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0))
    return cx + x, cy - y, cosc > 0


def globe_lines(lat0, lon0, r, cx, cy, step=15):
    """Visible graticule lines of an orthographic globe, as path strings.
    Returns (parallels, meridians, equator)."""
    def trace(points):
        runs, run = [], []
        for x, y, vis in points:
            if vis:
                run.append((x, y))
            elif run:
                runs.append(run); run = []
        if run:
            runs.append(run)
        return [path_d(rn) for rn in runs if len(rn) > 1]

    pars, mers = [], []
    for lat in range(-75, 90, step):
        pts = [ortho(lat, lon, lat0, lon0, r, cx, cy) for lon in range(-180, 181, 8)]
        (pars if lat != 0 else []).extend(trace(pts))
    for lon in range(-180, 180, step):
        pts = [ortho(lat, lon, lat0, lon0, r, cx, cy) for lat in range(-90, 91, 8)]
        mers.extend(trace(pts))
    eq = trace([ortho(0, lon, lat0, lon0, r, cx, cy) for lon in range(-180, 181, 3)])
    return pars, mers, eq


def g(cls, inner):
    return f'<g class="{cls}">{inner}</g>'


def paths(cls, ds):
    return "".join(f'<path class="{cls}" d="{d}"/>' for d in ds if d)


def text(x, y, s, cls="m-text", anchor="start"):
    return f'<text class="{cls}" x="{f(x)}" y="{f(y)}" text-anchor="{anchor}">{s}</text>'


def write(name, svg):
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"{name:12s} {len(svg.encode()):6d} bytes")


# 4 Session 5: attribute data (a data frame with a geometry column) -----------
def motif_dataframe():
    W, H = 480, 300
    cols = [("NAME", 118), ("BIR74", 74), ("SID74", 66), ("geometry", 150)]
    x0, y0, rh = 36, 52, 38
    body = []
    # Column header band and type row, like a printed tibble
    xs = [x0]
    for _, w in cols:
        xs.append(xs[-1] + w)
    body.append(f'<rect class="m-f3" x="{xs[3]}" y="{y0 - 34}" width="{cols[3][1]}" '
                f'height="{rh * 5 + 34}"/>')                       # geometry column tint
    for k, (nm, w) in enumerate(cols):
        body.append(text(xs[k] + 8, y0 - 16, nm, "m-text m-strong"))
        body.append(text(xs[k] + 8, y0 - 3, ["&lt;chr&gt;", "&lt;dbl&gt;", "&lt;dbl&gt;",
                                              "&lt;MULTIPOLYGON&gt;"][k], "m-text m-small"))
    body.append(f'<path class="m-line" d="M{x0} {y0 + 4} H{xs[-1]}"/>')
    # Rows: real values, plus a small county outline in the geometry cell
    for r, (nm, b, s) in enumerate(NC_ROWS):
        y = y0 + 4 + r * rh
        body.append(text(xs[0] + 8, y + 24, nm))
        body.append(text(xs[2] - 10, y + 24, str(b), anchor="end"))
        body.append(text(xs[3] - 10, y + 24, str(s), anchor="end"))
        cx, cy = xs[3] + 40, y + 19
        pts = [(cx + 34 * math.cos(t) * RNG.uniform(.6, 1), cy + 12 * math.sin(t) * RNG.uniform(.6, 1))
               for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
        body.append(f'<path class="m-f1" d="{path_d(pts, True)}"/>')
        if r < 4:
            body.append(f'<path class="m-grid" d="M{x0} {y + rh} H{xs[-1]}"/>')
    # Accent frame around the geometry column: the "sticky" one
    body.append(f'<rect class="m-acc" x="{xs[3]}" y="{y0 - 34}" width="{cols[3][1]}" '
                f'height="{rh * 5 + 38}"/>')
    write("dataframe", svg_wrap(W, H, "".join(body), "dataframe"))


# 5 Session 6: joins (two tables, key lines between them) ---------------------
def motif_join():
    W, H = 480, 300
    left = ["24510010100", "24510010200", "24510010300", "24510010400", "24510010500"]
    right = ["24510010300", "24510010100", "24510010500", "24510010200"]  # one key missing
    body = []
    lx, rx, y0, rh, cw = 24, 300, 54, 36, 156
    body.append(text(lx, y0 - 20, "tracts", "m-text m-strong"))
    body.append(text(rx, y0 - 20, "places", "m-text m-strong"))
    for k, key in enumerate(left):
        y = y0 + k * rh
        body.append(f'<rect class="m-f2" x="{lx}" y="{y}" width="{cw}" height="{rh - 6}"/>')
        body.append(text(lx + 10, y + 20, key, "m-text m-mono"))
    for k, key in enumerate(right):
        y = y0 + k * rh
        body.append(f'<rect class="m-f1" x="{rx}" y="{y}" width="{cw}" height="{rh - 6}"/>')
        body.append(text(rx + 10, y + 20, key, "m-text m-mono"))
    # Curves from each left key to its match; the unmatched one ends in NA
    for k, key in enumerate(left):
        y1 = y0 + k * rh + (rh - 6) / 2
        if key in right:
            y2 = y0 + right.index(key) * rh + (rh - 6) / 2
            body.append(f'<path class="m-line" d="M{lx + cw} {f(y1)} C{lx + cw + 60} {f(y1)} '
                        f'{rx - 60} {f(y2)} {rx} {f(y2)}"/>')
            body.append(f'<circle class="m-dot" cx="{lx + cw}" cy="{f(y1)}" r="3.5"/>')
            body.append(f'<circle class="m-dot" cx="{rx}" cy="{f(y2)}" r="3.5"/>')
        else:
            y2 = y0 + 4 * rh + (rh - 6) / 2
            body.append(f'<path class="m-acc m-dash" d="M{lx + cw} {f(y1)} C{lx + cw + 60} {f(y1)} '
                        f'{rx - 60} {f(y2)} {rx} {f(y2)}"/>')
            body.append(f'<rect class="m-acc" x="{rx}" y="{y0 + 4 * rh}" width="{cw}" height="{rh - 6}"/>')
            body.append(text(rx + 10, y0 + 4 * rh + 20, "NA", "m-text m-accent-text"))
    write("join", svg_wrap(W, H, "".join(body), "join"))


# 6 Session 4: CRS (wireframe globe, flattened grid) ---------------------------
def motif_globe():
    W, H = 480, 300
    pars, mers, eq = globe_lines(25, -40, 112, 130, 150)
    body = [f'<circle class="m-paper-fill m-line" cx="130" cy="150" r="112"/>',
            paths("m-thin", pars + mers), paths("m-acc", eq)]
    # The same graticule unrolled onto a flat (equirectangular) sheet
    fx, fy, fw, fh = 290, 70, 170, 160
    grid = []
    for k in range(13):
        grid.append(f"M{f(fx + k * fw / 12)} {fy} V{fy + fh}")
    for k in range(13):
        if k != 6:
            grid.append(f"M{fx} {f(fy + k * fh / 12)} H{fx + fw}")
    body.append(f'<rect class="m-f3" x="{fx}" y="{fy}" width="{fw}" height="{fh}"/>')
    body.append(paths("m-thin", grid))
    body.append(f'<path class="m-acc" d="M{fx} {fy + fh / 2} H{fx + fw}"/>')
    body.append(f'<rect class="m-line" x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="none"/>')
    # Arrow: projecting = flattening
    body.append('<path class="m-line" d="M250 150 C262 132 274 132 282 140"/>'
                '<path class="m-line" d="M276 134 L283 141 L274 143"/>')
    write("globe", svg_wrap(W, H, "".join(body), "globe"))


# 7 Session 3: data models (a raster beside a vector layer) -------------------
def motif_datamodels():
    W, H = 480, 300
    X, Y, Z = terrain(200, 200, 10)
    body = []
    # Raster: 10 x 10 cells, three classes from the terrain
    cell = 20
    q = np.quantile(Z, [0.4, 0.75])
    for j in range(10):
        for i in range(10):
            z = Z[j, i]
            cls = "m-f3" if z < q[0] else ("m-f2" if z < q[1] else "m-f1")
            body.append(f'<rect class="{cls} m-cell" x="{30 + i * cell}" y="{50 + j * cell}" '
                        f'width="{cell}" height="{cell}"/>')
    body.append('<rect class="m-line" x="30" y="50" width="200" height="200" fill="none"/>')
    # Vector: one polygon, one line, three points on the same footprint
    body.append('<rect class="m-grid" x="250" y="50" width="200" height="200" fill="none"/>')
    poly = [(270, 90), (350, 70), (410, 110), (395, 175), (320, 190), (282, 150)]
    body.append(f'<path class="m-f2 m-line-fill" d="{path_d(poly, True)}"/>')
    body.append('<path class="m-acc" d="M258 230 C300 200 330 236 370 210 S430 190 446 160"/>')
    for (x, y) in [(300, 120), (360, 140), (420, 225)]:
        body.append(f'<circle class="m-dot" cx="{x}" cy="{y}" r="6"/>')
    write("datamodels", svg_wrap(W, H, "".join(body), "datamodels"))


# 8 Session 7: points in polygons (spatial join) ------------------------------
def motif_spatialjoin():
    W, H = 480, 300
    pts = lattice(30, 30, 6, 4, 70, 14)
    body = []
    hi = (2, 1)                       # the highlighted tract
    for j in range(4):
        for i in range(6):
            cls = "m-f1" if (i, j) == hi else "m-f3"
            body.append(f'<path class="{cls}" d="{path_d(quad(pts, i, j), True)}"/>')
    # Facilities: three inside the highlighted tract, others scattered
    inside = [(205, 125), (225, 148), (190, 152)]
    others = [(80, 70), (330, 90), (410, 200), (120, 250), (300, 230), (380, 60), (60, 180)]
    for x, y in others:
        body.append(f'<circle class="m-dot" cx="{x}" cy="{y}" r="5"/>')
    for x, y in inside:
        body.append(f'<circle class="m-dot-acc" cx="{x}" cy="{y}" r="6"/>')
    body.append(f'<path class="m-acc" d="{path_d(quad(pts, *hi), True)}"/>')
    write("spatialjoin", svg_wrap(W, H, "".join(body), "spatialjoin"))


# 9 Session 9: buffers (a road, its zone, the tracts it touches) ---------------
def motif_buffer():
    W, H = 480, 300
    pts = lattice(20, 20, 7, 4, 64, 12)
    body = []
    for j in range(4):
        for i in range(7):
            body.append(f'<path class="m-f3" d="{path_d(quad(pts, i, j), True)}"/>')
    road = "M10 230 C110 200 150 90 250 110 S380 210 470 70"
    body.append(f'<path class="m-buffer" d="{road}"/>')          # the 300 m zone
    body.append(f'<path class="m-line m-road" d="{road}"/>')
    # One facility with its ring buffer
    body.append('<circle class="m-acc m-dash" cx="120" cy="80" r="40"/>')
    body.append('<circle class="m-dot-acc" cx="120" cy="80" r="6"/>')
    write("buffer", svg_wrap(W, H, "".join(body), "buffer"))


# 10 Session 11: rasters (contour stack over a DEM tile) -----------------------
def motif_dem():
    W, H = 480, 300
    X, Y, Z = terrain(W, H, 90)
    levels = np.linspace(0.1, 1.05, 14)
    body = []
    # A raster tile in one corner: the cells the contours were traced from
    Xc, Yc, Zc = terrain(W, H, 24)
    q = np.quantile(Zc, [0.35, 0.7])
    cw = W / 24
    for j in range(Zc.shape[0]):
        for i in range(24):
            if i * cw > 300 and j * cw > 120:
                z = Zc[j, i]
                cls = "m-f3" if z < q[0] else ("m-f2" if z < q[1] else "m-f1")
                body.append(f'<rect class="{cls} m-cell" x="{f(i * cw)}" y="{f(j * cw)}" '
                            f'width="{f(cw)}" height="{f(cw)}"/>')
    for k, lev in enumerate(contour_paths(X, Y, Z, levels, step=5)):
        cls = "m-line m-index" if k % 5 == 4 else "m-thin"   # every 5th: index contour
        body.append(paths(cls, lev))
    write("dem", svg_wrap(W, H, "".join(body), "dem"))


# 11 Fallback: a quadrangle frame with graticule ticks -------------------------
def motif_fallback():
    W, H = 480, 300
    X, Y, Z = terrain(W, H, 80)
    body = [f'<rect class="m-line" x="20" y="20" width="440" height="260" fill="none"/>']
    ticks = []
    for k in range(1, 8):
        x = 20 + k * 55
        ticks += [f"M{x} 20 v10", f"M{x} 280 v-10"]
    for k in range(1, 5):
        y = 20 + k * 52
        ticks += [f"M20 {y} h10", f"M460 {y} h-10"]
    body.append(paths("m-line", ticks))
    for lev in contour_paths(X, Y, Z, np.linspace(0.2, 1.0, 7), step=3):
        body.append(paths("m-thin", lev))
    write("fallback", svg_wrap(W, H, "".join(body), "fallback"))


# 12 Home: hero with layers each draft can switch on or off --------------------
def motif_hero():
    W, H = 1200, 420
    layers = []
    # Graticule with neatline ticks
    gl = [f"M{x} 0 V{H}" for x in range(0, W + 1, 100)] + [f"M0 {y} H{W}" for y in range(0, H + 1, 70)]
    layers.append(g("layer-graticule", paths("m-grid", gl)))
    # Terrain contours across the whole width
    X, Y, Z = terrain(W, H, 110)
    cps = contour_paths(X, Y, Z, np.linspace(0.08, 1.05, 14), step=6)
    inner = "".join(paths("m-line m-index" if k % 5 == 4 else "m-thin", lev) for k, lev in enumerate(cps))
    layers.append(g("layer-contours", inner))
    # Raster patch on the right: the terrain as cells
    Xc, Yc, Zc = terrain(W, H, 50)
    q = np.quantile(Zc, [0.3, 0.55, 0.8])
    cw = W / 50
    cells = []
    for j in range(Zc.shape[0]):
        for i in range(50):
            if i >= 32:
                z = Zc[j, i]
                k = int(np.searchsorted(q, z))
                cells.append(f'<rect class="m-ramp-{k}" x="{f(i * cw)}" y="{f(j * cw)}" '
                             f'width="{f(cw + .3)}" height="{f(cw + .3)}"/>')
    layers.append(g("layer-raster", "".join(cells)))
    # Vector layer: tract mosaic on the left, a road, facility points
    pts = lattice(0, 0, 7, 5, 84, 16)
    quads = "".join(f'<path class="m-tract" d="{path_d(quad(pts, i, j), True)}"/>'
                    for j in range(5) for i in range(7))
    road = '<path class="m-line m-road" d="M0 330 C140 300 220 170 380 190 S560 320 700 260"/>'
    dots = "".join(f'<circle class="m-dot" cx="{x}" cy="{y}" r="5"/>'
                   for x, y in [(90, 90), (210, 140), (260, 260), (420, 80), (500, 230), (150, 360), (610, 120)])
    layers.append(g("layer-vector", quads + road + dots))
    # Orbit ground track and a small wireframe globe
    track = [(x, 210 - 150 * math.sin((x - 80) / 190)) for x in range(0, W + 1, 12)]
    pars, mers, eq = globe_lines(20, -60, 120, 1040, 210, step=20)
    orbit = (paths("m-acc m-dash", [path_d(track)]) +
             '<circle class="m-paper-fill m-line" cx="1040" cy="210" r="120"/>' +
             paths("m-thin", pars + mers) + paths("m-acc", eq))
    layers.append(g("layer-orbit", orbit))
    write("hero", svg_wrap(W, H, "".join(layers), "hero"))


# 13 Build all ------------------------------------------------------------------
for fn in (motif_dataframe, motif_join, motif_globe, motif_datamodels,
           motif_spatialjoin, motif_buffer, motif_dem, motif_fallback, motif_hero):
    fn()
