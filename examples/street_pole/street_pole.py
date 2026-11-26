"""Concrete street light pole (I-section), toy style: a shaft that tapers by floors with a ledge halfway, a channel on
the front and back (a recess) with little bolt holes, dust at the base, a swan-neck arm (tapers, collars, a scroll
underneath) and a three-piece luminaire (flattened capsule housing, bulging amber lens with a wide highlight, oval
bulb), an insulator rack with spools, a band with a hook, a hanging coil of wire, a splice box and a down cable; the
whole pole leans at the end.

The pole is one object (`Street_Pole`) with three children: `Street_Pole_Housing`, `Street_Pole_Lens` and
`Street_Pole_Bulb`.

Live (Blender MCP):  p = r"<repo>/examples/street_pole/street_pole.py"
                     exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__file__": p, "__name__": "__main__"})
                     NIGHT = 1 in those globals lights the bulb and a golden glow on the lens rim (Blender only).
Background:          blender -b --factory-startup -P examples/street_pole/street_pole.py
"""
import importlib
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "object-modeling",
                                "scripts"))
import rings as R  # noqa: E402
import workshop  # noqa: E402

importlib.reload(R)
importlib.reload(workshop)
Workshop = workshop.Workshop

NAME = globals().get("NAME", "Street_Pole")
NIGHT = globals().get("NIGHT", 0)
COLLECTION = globals().get("COLLECTION", "Street Pole")

# ---- colors ------------------------------------------------------------------------------------------------------
MATS = [("Concrete", "#B7AB91"), ("Dust", "#E9C398"), ("DarkTeal", "#304346"),
        ("Clay", "#A85B42"), ("Navy", "#1B1F3A"), ("Gold", "#FFD166"), ("Sage", "#91AD78"),
        ("Flower", "#ED719F")]
MATS_LENS = [("Lens", "#D3A258"), ("Highlight", "#FFF6E0")]
MATS_BULB = [("Bulb", "#FFF0B0")]
NIGHT_BULB = ("#FFA940", 2.6)             # warm emission of the oval at night
NIGHT_RIM = ("#FFB830", 4.0)              # golden lens rim at night (fresnel)
NIGHT_CORE = 0.22                         # the middle of the lens glows faintly, amber

# ---- numbers (meters) --------------------------------------------------------------------------------------------
# shaft: (z, width x, chamfer, depth y). A foot that flares, dust up to 1.0, ledge at 3.60, chamfered top.
SHAFT_LOW = [(0.00, 0.42, 0.03, 0.34), (0.18, 0.385, 0.03, 0.31), (1.00, 0.366, 0.03, 0.294),
             (3.60, 0.322, 0.028, 0.262)]
SHAFT_HIGH = [(3.60, 0.300, 0.025, 0.245), (5.60, 0.268, 0.022, 0.215), (8.20, 0.226, 0.02, 0.180),
              (8.28, 0.186, 0.016, 0.142)]
CHUNKY = 1.18                   # toy: the shaft thicker than a real one
SHAFT_LOW = [(z, wd * CHUNKY, c, d * CHUNKY) for z, wd, c, d in SHAFT_LOW]
SHAFT_HIGH = [(z, wd * CHUNKY, c, d * CHUNKY) for z, wd, c, d in SHAFT_HIGH]
DUST = 1.00                     # dusty base
CHANNEL = dict(side=0.055, depth=0.04)
CHANNEL_LOW = (0.30, 0.18)      # margins (bottom, top) of the lower and upper channel
CHANNEL_HIGH = (0.18, 0.32)
BOLT_Z = [5.45 + k * 0.28 for k in range(9)]

# arm: swan neck. Leaves the sleeve, rises in a curve, lies down and reaches the luminaire almost straight.
# Tapers from R0 to R1.
ARM = [(0, -0.10, 6.90), (0, -0.30, 7.00), (0, -0.52, 7.24), (0, -0.80, 7.47), (0, -1.10, 7.56), (0, -1.36, 7.55)]
ARM_R = (0.068, 0.044)
COLLARS = (0.10, 0.55, 0.97)    # position along the arm (0 = sleeve, 1 = luminaire)
SLEEVE_Z = 6.90
ARM_BANDS = (6.62, 7.14)
# scroll underneath: a leg out of the plate + a spiral (center, outer -> inner radius, turns)
SCROLL_LEG = [(0, -0.13, 6.63), (0, -0.33, 6.76), (0, -0.50, 6.93)]
SCROLL = dict(cy=-0.62, cz=7.14, r0=0.19, r1=0.045, turns=1.3)
SCROLL_R = 0.022

# luminaire (local: neck at the origin, nose toward -Y, z up). Housing: floors along the length
# (length, width, height); wide chamfer = CHAMFER of the height; nearly flat bottom (the lens sits against it).
HOUSING = [(0.00, 0.20, 0.10), (0.04, 0.31, 0.145), (0.10, 0.39, 0.175), (0.20, 0.44, 0.19), (0.60, 0.46, 0.19),
           (0.76, 0.44, 0.182), (0.86, 0.39, 0.162), (0.93, 0.31, 0.13), (0.975, 0.20, 0.09), (0.995, 0.10, 0.05)]
CHAMFER = 0.42
FLAT_BOTTOM = 0.85              # 1 = the whole bottom on one plane; 0 = symmetric capsule
TILT = -4                       # degrees: nose a little up
# lens: superellipse outline (half length, half width, exponent), dome floors (drop, scale)
LENS = dict(y0=-0.50, a=0.40, b=0.175, n=2.6, points=20)
LENS_DOME = [(-0.015, 1.0), (0.0, 1.0), (0.028, 0.95), (0.055, 0.83), (0.072, 0.64)]   # 0 = housing bottom
OVAL = dict(a=0.22, b=0.088, h=0.02, overshoot=0.013)   # bulb: half sizes; overshoot = how far it passes the lens
HIGHLIGHT = dict(ang=(158, 232), floor=(1.15, 2.55), offset=(0.003, 0.009))   # outline degrees, dome floors

RACK = (7.35, 8.05)             # rack bands; spools between them
SPOOLS = [7.40 + k * 0.13 for k in range(5)]
WIRE_BAND = 5.90
LEAN = dict(z0=0.25, z1=8.3, dx=0.17, dy=0.07)


def section(z):
    """(width x, depth y) of the shaft at height z (interpolated; the 3.60 ledge counts as the upper one)."""
    P = SHAFT_LOW if z < SHAFT_HIGH[0][0] else SHAFT_HIGH
    for a, b in zip(P[:-1], P[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return a[1] + t * (b[1] - a[1]), a[3] + t * (b[3] - a[3])
    return P[-1][1], P[-1][3]


def catmull(points, smooth):
    P = [Vector(p) for p in points]
    Q = [P[0]] + P + [P[-1]]
    S = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for k in range(smooth):
            t = k / smooth
            S.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                            (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return S + [P[-1]]


def tapered_tube(w, points, r0, r1, mat, sides=8, smooth=4, turn=22.5):
    """Tube through points (Catmull-Rom) that tapers from r0 to r1 along its length. Returns (vertices, path, tangents,
    fraction of the length at each point)."""
    P = catmull(points, smooth)
    dist = [0.0]
    for a, b in zip(P[:-1], P[1:]):
        dist.append(dist[-1] + (b - a).length)
    m = w.mark()
    rings, tans, u_prev = [], [], None
    for k, p in enumerate(P):
        t = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
        u = t.cross(Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 0, 1))).normalized()
        if u_prev is not None and u.dot(u_prev) < 0:
            u = -u
        u_prev = u
        v = t.cross(u).normalized()
        r = r0 + (r1 - r0) * dist[k] / dist[-1]
        g = math.radians(turn)
        rings.append([w.bm.verts.new(p + r * (math.cos(2 * math.pi * j / sides + g) * u +
                                              math.sin(2 * math.pi * j / sides + g) * v)) for j in range(sides)])
        tans.append(t)
    for X, Y in zip(rings[:-1], rings[1:]):
        R.bridge(w.bm, X, Y)
    w.bm.faces.new(list(reversed(rings[0])))
    w.bm.faces.new(rings[-1])
    vs, fs = w.since(m)
    w.paint(fs, mat)
    return vs, P, tans, [d / dist[-1] for d in dist]


def on_path(P, frac, f):
    """Point and index on the path at fraction f of the length."""
    k = min(range(len(frac)), key=lambda i: abs(frac[i] - f))
    return P[k], k


def collar(w, center, tangent, radius, width, mat, sides=8):
    """Collar: a short straight-sided cylinder around the tube, facing along the path."""
    vs = w.lathe([(-width / 2, radius), (width / 2, radius)], mat, sides=sides)
    Rm = Vector((0, 0, 1)).rotation_difference(tangent).to_matrix()
    for v in vs:
        v.co = Rm @ v.co + center
    return vs


def superellipse(ang, a, b, n):
    c, s = math.cos(ang), math.sin(ang)
    return (b * math.copysign(abs(c) ** (2 / n), c), a * math.copysign(abs(s) ** (2 / n), s))


def child_object(w, name, parent):
    ob, r = w.build(name, COLLECTION)
    ob.parent = parent
    return ob, r


def band(w, z, h=0.07, extra=0.014, ears=True):
    """Clamp around the shaft, with ears and bolts on the sides (+-x)."""
    wx, wy = section(z)
    g = (w.rand(-1.5, 1.5), w.rand(-1.5, 1.5), 0)
    w.box((0, 0, z), (wx + 2 * extra, wy + 2 * extra, h), "DarkTeal", chamfer=0.03, rot=g)
    if ears:
        for s in (-1, 1):
            x = s * (wx / 2 + extra + 0.022)
            w.box((x, 0, z), (0.05, 0.035, h * 0.9), "DarkTeal", chamfer=0.008, rot=g)
            w.cylinder((x, 0, z), 0.013, 0.09, "Navy", sides=6, rot=(90, 0, 0))


def on_lens(ang_deg, floor, bottom):
    """Point on the lens surface: angle on the outline and fractional floor of the dome."""
    L = LENS
    i = min(int(floor), len(LENS_DOME) - 2)
    t = floor - i
    drop = LENS_DOME[i][0] + t * (LENS_DOME[i + 1][0] - LENS_DOME[i][0])
    scale = LENS_DOME[i][1] + t * (LENS_DOME[i + 1][1] - LENS_DOME[i][1])
    x, y = superellipse(math.radians(ang_deg), L["a"], L["b"], L["n"])
    return Vector((x * scale, L["y0"] + y * scale, bottom - drop))


def street_pole(name=NAME):
    w = Workshop(MATS, seed=7)
    bm = w.bm

    # ---- 1. shaft (before anything else: the recesses pick faces by side) ----------------------------------------
    m = w.mark()
    R.stack(bm, SHAFT_LOW + SHAFT_HIGH)
    _, shaft_fs = w.since(m)
    columns = []
    for n in ((0, -1, 0), (0, 1, 0)):
        columns.append((R.side_faces(bm, SHAFT_LOW[1][0], SHAFT_LOW[-1][0], n, tol=0.1), CHANNEL_LOW))
        columns.append((R.side_faces(bm, SHAFT_HIGH[0][0], SHAFT_HIGH[-2][0], n, tol=0.1), CHANNEL_HIGH))
    columns = [([f for f in fs if f in shaft_fs], mg) for fs, mg in columns]
    for fs, (b, c) in columns:
        R.recess(bm, fs, bottom=b, top=c, **CHANNEL)
    _, shaft_fs = w.since(m)
    for f in shaft_fs:
        f.material_index = w.index["Dust" if f.calc_center_median().z < DUST else "Concrete"]

    # little bolt holes at the back of the channel (half buried in it)
    for z in BOLT_Z:
        wx, wy = section(z)
        for s in (-1, 1):
            w.box((0, s * (wy / 2 - CHANNEL["depth"]), z), (0.034, 0.03, 0.034), "Navy")

    # ---- 2. ground: dusty cement pad, pebbles, bush ---------------------------------------------------------------
    w.box((0, 0, 0.035), (0.82, 0.74, 0.07), "Dust", chamfer=0.1, rot=(0, 0, 6))
    w.box((-0.33, -0.36, 0.03), (0.16, 0.12, 0.06), "Concrete", chamfer=0.03, rot=(3, -4, 20))
    w.box((0.42, -0.2, 0.025), (0.1, 0.09, 0.05), "Concrete", chamfer=0.02, rot=(-3, 2, -14))
    w.bush((0.3, 0.26, 0.04), 0.2, flowers=3)

    # ---- 3. arm (front, -Y, toward the street) -------------------------------------------------------------------
    for z in ARM_BANDS:
        band(w, z)
    wx, wy = section(SLEEVE_Z)
    yf = -wy / 2
    w.box((0, yf - 0.012, 6.88), (0.13, 0.024, 0.66), "DarkTeal", chamfer=0.015, rot=(0, 1.2, 0))      # plate
    w.box((0, yf - 0.075, SLEEVE_Z), (0.17, 0.11, 0.21), "DarkTeal", chamfer=0.035, taper=0.9)          # sleeve
    for x in (-0.05, 0.05):                                                                              # bolts
        w.cylinder((x, yf - 0.135, SLEEVE_Z + 0.055), 0.016, 0.03, "Navy", sides=6, rot=(90, 0, 0))
    _, Pb, Tb, Fb = tapered_tube(w, ARM, *ARM_R, "DarkTeal", sides=8, smooth=5)
    for f in COLLARS:
        p, k = on_path(Pb, Fb, f)
        r = ARM_R[0] + (ARM_R[1] - ARM_R[0]) * f
        collar(w, p, Tb[k], r * 1.32, 0.05, "DarkTeal")
        collar(w, p, Tb[k], r * 1.14, 0.09, "DarkTeal")

    # scroll: a leg from the plate to below the spiral; the spiral touches the arm from below and curls inward
    S = SCROLL
    pts = [Vector(p) for p in SCROLL_LEG]
    n_sp = int(S["turns"] * 12)
    for k in range(n_sp + 1):
        t = k / n_sp
        th = math.radians(-90 - 360 * S["turns"] * t)
        r = S["r0"] + (S["r1"] - S["r0"]) * t
        pts.append(Vector((0, S["cy"] + r * math.cos(th), S["cz"] + r * math.sin(th))))
    tapered_tube(w, pts, SCROLL_R, SCROLL_R * 0.8, "DarkTeal", sides=6, smooth=2, turn=30)
    end = pts[-1]
    w.lathe([(-0.028, 0.0), (-0.018, 0.022), (0.0, 0.028), (0.018, 0.022), (0.028, 0.0)], "DarkTeal", sides=8,
            rot=(90, 0, 0), pos=tuple(end))                                                         # ball at the tip

    # ---- 4. three-piece luminaire (built locally and taken to the tip of the arm) ---------------------------------
    wh, wl, wb = Workshop(MATS, seed=11), Workshop(MATS_LENS, seed=12), Workshop(MATS_BULB, seed=13)
    HMAX = max(h for _, _, h in HOUSING)
    # housing: upright rings (z = length), then laid toward -Y (the ring y becomes the height)
    m = wh.mark()
    rings = []
    for z, wd, h in HOUSING:
        cy = (h - HMAX) / 2 * FLAT_BOTTOM
        rings.append(R.ring(wh.bm, z, wd, h, chamfer=min(h * CHAMFER, wd / 2 - 0.005), center=(0, cy)))
    for X, Y in zip(rings[:-1], rings[1:]):
        R.bridge(wh.bm, X, Y)
    wh.bm.faces.new(list(reversed(rings[0])))
    wh.bm.faces.new(rings[-1])
    vs_h, fs_h = wh.since(m)
    wh.paint(fs_h, "DarkTeal")
    R.rotate(wh.bm, vs_h, 90, "X")
    bottom = -HMAX / 2                                    # housing bottom (local z)
    # neck: the sleeve the arm goes into, and the photocell on top
    wh.lathe([(-0.06, 0.058), (0.0, 0.058), (0.0, 0.07), (0.035, 0.07)], "DarkTeal", sides=8, rot=(90, 0, 0),
             pos=(0, 0.02, -0.005))
    ytop = -0.30
    wh.lathe([(0.0, 0.046), (0.022, 0.046), (0.022, 0.036), (0.05, 0.03), (0.062, 0.0)], "Navy", sides=8,
             pos=(0, ytop, HMAX / 2 - 0.012))

    # lens: convex dome with a superellipse outline, 1.5 cm into the housing
    L = LENS
    angs = [2 * math.pi * k / L["points"] for k in range(L["points"])]
    m = wl.mark()
    dome = []
    for drop, scale in LENS_DOME:
        ring = []
        for a in angs:
            x, y = superellipse(a, L["a"], L["b"], L["n"])
            ring.append(wl.bm.verts.new((x * scale, L["y0"] + y * scale, bottom - drop)))
        dome.append(ring)
    for X, Y in zip(dome[:-1], dome[1:]):
        R.bridge(wl.bm, list(reversed(X)), list(reversed(Y)))
    wl.bm.faces.new(dome[0])
    wl.bm.faces.new(list(reversed(dome[-1])))
    _, fs_l = wl.since(m)
    wl.paint(fs_l, "Lens")

    # wide highlight: a thin long sliver on top of the lens, along the left side of the dome
    H = HIGHLIGHT
    dome_center = Vector((0, L["y0"], bottom + 0.05))
    cols = 6
    grid = [[on_lens(H["ang"][0] + (H["ang"][1] - H["ang"][0]) * c / cols, fl, bottom) for c in range(cols + 1)]
            for fl in H["floor"]]
    # thinner at the ends: the end columns shrink toward the middle of the strip
    for c in (0, cols):
        mid = (grid[0][c] + grid[1][c]) / 2
        for row in grid:
            row[c] = mid + (row[c] - mid) * 0.35
    m = wl.mark()
    layers = []
    for d in H["offset"]:
        layers.append([[wl.bm.verts.new(p + (p - dome_center).normalized() * d) for p in row] for row in grid])
    inner, outer = layers
    for c in range(cols):
        wl.bm.faces.new((outer[0][c], outer[0][c + 1], outer[1][c + 1], outer[1][c]))
        wl.bm.faces.new((inner[0][c], inner[1][c], inner[1][c + 1], inner[0][c + 1]))
    rim = [(0, c) for c in range(cols + 1)] + [(1, c) for c in range(cols, -1, -1)]
    for (i0, c0), (i1, c1) in zip(rim, rim[1:] + rim[:1]):
        wl.bm.faces.new((inner[i0][c0], inner[i1][c1], outer[i1][c1], outer[i0][c0]))
    _, fs_r = wl.since(m)
    wl.paint(fs_r, "Highlight")

    # bulb: a flattened oval, its belly passes the lens a little (shows as an oval inside it)
    Ov = OVAL
    z_low = bottom - LENS_DOME[-1][0] - Ov["overshoot"]
    vs_o = wb.lathe([(-1.0, 0.0), (-0.72, 0.7), (0.0, 1.0), (0.72, 0.7), (1.0, 0.0)], "Bulb", sides=12)
    for v in vs_o:
        v.co = Vector((v.co.x * Ov["b"], L["y0"] + v.co.y * Ov["a"], z_low + Ov["h"] + v.co.z * Ov["h"]))

    # take the three pieces to the tip of the arm (tilted), along the direction of the end of the arm
    tip = Vector(ARM[-1])
    end_dir = (Vector(ARM[-1]) - Vector(ARM[-2])).normalized()
    drop_deg = math.degrees(math.atan2(end_dir.z, -end_dir.y))
    Mx = Matrix.Rotation(math.radians(-drop_deg + TILT), 3, "X")
    for ws in (wh, wl, wb):
        for v in ws.bm.verts:
            v.co = Mx @ v.co + tip

    # ---- 5. insulator rack with spools (+X side, up high) --------------------------------------------------------
    for z in RACK:
        band(w, z, ears=False)
    zr = (RACK[0] + RACK[1]) / 2
    wx, _ = section(zr)
    xp = wx / 2 + 0.15
    w.box((wx / 2 + 0.03, 0, zr), (0.024, 0.075, RACK[1] - RACK[0] + 0.06), "DarkTeal", chamfer=0.01)
    for z in RACK:
        w.box((wx / 2 + 0.1, 0, z), (0.16, 0.055, 0.026), "DarkTeal", chamfer=0.01)
    w.cylinder((xp, 0, zr), 0.012, RACK[1] - RACK[0], "DarkTeal", sides=6)
    SPOOL = [(0.0, 0.05), (0.016, 0.056), (0.028, 0.036), (0.052, 0.036), (0.064, 0.056), (0.08, 0.05)]
    for z in SPOOLS:
        w.lathe(SPOOL, "Clay", sides=8, pos=(xp, 0, z), ring_turn=w.rand(0, 40))

    # ---- 6. wire band: hook, coil of wire, splice box, down cable ------------------------------------------------
    band(w, WIRE_BAND)
    wx, wy = section(WIRE_BAND)
    gx = -0.6                                                     # hook: leaves the -X side and rises at the tip
    w.bar((-wx / 2, 0, WIRE_BAND), (gx, 0, WIRE_BAND + 0.04), (0.028, 0.028), "DarkTeal", chamfer=0.005)
    w.bar((gx, 0, WIRE_BAND + 0.025), (gx - 0.01, 0, WIRE_BAND + 0.13), (0.026, 0.026), "DarkTeal", chamfer=0.005)
    COIL_R, TURNS = 0.022, 2.5          # half a turn more: the loose end comes out from below
    cx, rx, rz = -0.43, 0.19, 0.27
    cz = WIRE_BAND + 0.04 * (-cx - wx / 2) / (-gx - wx / 2) - 0.014 - COIL_R - rz
    pts = []
    n = int(10 * TURNS)
    for k in range(n + 1):
        a = 2 * math.pi * k / 10
        t = k / n
        pts.append((cx + (rx + 0.015 * math.sin(3 * t)) * math.sin(a), -0.05 + 0.1 * t,
                    cz + rz * math.cos(a) - 0.03 * t * (1 - math.cos(a)) / 2))
    w.tube(pts, COIL_R, "Navy", sides=6, smooth=2)
    w.tube([(cx - 0.02, 0.05, cz - rz - 0.02), (cx + 0.1, 0.0, cz - rz - 0.18), (cx + 0.06, -0.03, cz - rz - 0.34)],
           0.02, "Navy", sides=6, smooth=3)                          # loose end of the coil

    bx, by, bz = -0.1, -wy / 2 - 0.2, WIRE_BAND - 0.42             # splice box lying along x
    BOX = [(-0.19, 0.05), (-0.16, 0.082), (-0.12, 0.082), (-0.12, 0.071), (0.12, 0.071), (0.12, 0.082), (0.16, 0.082),
           (0.19, 0.05)]
    w.lathe(BOX, "Navy", sides=8, rot=(0, 90, 4), pos=(bx, by, bz))
    w.tube([(bx - 0.04, by, bz + 0.07), (bx - 0.06, by + 0.04, bz + 0.25), (-0.06, -wy / 2 - 0.02, WIRE_BAND - 0.03)],
           0.012, "Navy", sides=5, smooth=3)                         # strap tied to the band
    w.tube([(bx + 0.19, by, bz), (0.2, by + 0.05, bz + 0.02), (wx / 2 - 0.01, -wy / 2 - 0.02, WIRE_BAND - 0.1),
            (0.11, -0.14, 6.6)], 0.013, "Navy", sides=5, smooth=3)   # down to the arm plate

    # ---- 7. little number plate (+X side, at eye height) ---------------------------------------------------------
    zp = 2.25
    wx, _ = section(zp)
    w.box((wx / 2 + 0.007, 0, zp), (0.014, 0.15, 0.2), "Gold", chamfer=0.012)
    for dz, wd in ((0.04, 0.1), (-0.03, 0.07)):
        w.box((wx / 2 + 0.016, 0, zp + dz), (0.006, wd, 0.028), "Navy")

    # ---- 8. lean everything (the four meshes alike), check, objects ----------------------------------------------
    for ws in (w, wh, wl, wb):
        R.close(ws.bm)
        ws.lean(list(ws.bm.verts), **LEAN)
    obj, r = w.build(name, COLLECTION)
    print("check pole", r)
    for ws, suffix in ((wh, "Housing"), (wl, "Lens"), (wb, "Bulb")):
        _, r = child_object(ws, f"{name}_{suffix}", obj)
        print("check", suffix, r)
    return obj


# ---- 9. night (Blender only): warm emission on the oval, golden lens rim -----------------------------------------
def night(on):
    mb = bpy.data.materials["Bulb"]
    b = next(nd for nd in mb.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (*workshop.srgb(NIGHT_BULB[0]), 1)
    b.inputs["Emission Strength"].default_value = NIGHT_BULB[1] * on
    ml = bpy.data.materials["Lens"]
    nt = ml.node_tree
    b = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    lw = next((nd for nd in nt.nodes if nd.type == "LAYER_WEIGHT"), None) or nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = next((nd for nd in nt.nodes if nd.type == "VALTORGB"), None) or nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.3, 0.75
    ramp.color_ramp.elements[0].color = (*[c * NIGHT_CORE for c in workshop.srgb(MATS_LENS[0][1])], 1)
    ramp.color_ramp.elements[1].color = (*workshop.srgb(NIGHT_RIM[0]), 1)
    nt.links.new(lw.outputs["Fresnel"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = NIGHT_RIM[1] * on
    b = next(nd for nd in bpy.data.materials["Highlight"].node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (*workshop.srgb(MATS_LENS[1][1]), 1)   # the highlight is no dark hole
    b.inputs["Emission Strength"].default_value = 0.8 * on


if __name__ == "__main__":
    street_pole(NAME)
    night(NIGHT)
