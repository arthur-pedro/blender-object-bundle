"""Sertao townhouse: a two-storey town house from the Brazilian backcountry ("sertão"), built with the street-lamp method
applied to a building (skill object-modeling).

Anatomy (front -Y, base z = 0):
- concrete sidewalk with a curb; a band of dust at the foot of the walls;
- ground floor with its own belly (profile): a garage set back behind two barred gates with arches, a staircase showing
  through one and a little delivery scooter through the other, piers, lintel, a sconce, an electricity meter and the
  house number; a breeze-block panel and barred windows on the sides; a plank door at the back;
- slab belt (string course) on corbels;
- cantilevered balcony on corbels: a parapet of ceramic tiles (one plate at a time, each one crooked), a cap, a pipe
  handrail, posts, a beam, rafters and a corrugated roof (big plates with fat ribs) with flashing; a hammock and a bulb;
- upper floor with its own belly: an iron door to the balcony, barred windows, a big window with scrolls and the
  staircase showing through;
- roof slab with a drip edge, a parapet with a cap (its top line dips in the middle and rises at the ends), a blue water
  tank and a satellite dish;
- yard: vinyl string chairs, a mandacaru cactus, pots, a gas cylinder, a downpipe.

Live (Blender MCP):  p = r"<repo>/examples/sertao_townhouse/sertao_townhouse.py"
                     exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__file__": p, "__name__": "__main__"})
Background:          blender -b --factory-startup -P examples/sertao_townhouse/sertao_townhouse.py
"""
import importlib
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "object-modeling",
                                "scripts"))
import architecture as arch  # noqa: E402
import rings  # noqa: E402
import workshop  # noqa: E402

importlib.reload(rings)
importlib.reload(workshop)
importlib.reload(arch)
Workshop = workshop.Workshop

COLLECTION = globals().get("COLLECTION", "Sertao Townhouse")
MATS = [("Cream", "#FFF1D6"), ("Flower", "#ED719F"), ("Gold", "#FFD166"), ("Stone", "#7C7691"),
        ("Navy", "#1B1F3A"), ("Lamp", "#FF6A1F"), ("Wood", "#F8A658"), ("DarkWood", "#B36D45"),
        ("Sage", "#91AD78"), ("Iron", "#4E4A66"),
        ("DarkTeal", "#304346"), ("Concrete", "#B7AB91"), ("Dust", "#E9C398"), ("Clay", "#A85B42"),
        ("Blue", "#5AA6D6"), ("Tile", "#E27D4E"),
        ("Plaster", "#FFD9A6")]                     # the peach plaster of the sertão

# ---- numbers --------------------------------------------------------------------------------------------------------
HX, HY = 3.2, 4.5            # half width and half depth of the ground floor
ZW = 0.12                    # top of the sidewalk (floor)
ZT = 3.0                     # top of the ground-floor wall
RECESS = 0.9                 # back of the garage behind the gates
PIER, PIER_MID = 0.43, 0.5
GATE_H = 2.4
Z1 = 3.28                    # upper floor (top of the balcony slab)
YU = -2.15                   # front of the upper floor (back of the balcony)
ZU = 6.1                     # top of the upper wall
UP_CY = (YU + HY) / 2        # center of the upper floor in y
CHAMFER = 0.07
# walls by floors: ground, middle (waist) and top only; the bend is a single crease in the middle
PROFILE_GROUND = [(ZW, 1.0, 1.0), (1.5, 0.98, 0.982), (ZT, 1.025, 1.02)]
PROFILE_UPPER = [(3.3, 1.0, 1.0), (4.6, 0.98, 0.976), (ZU, 1.028, 1.03)]
BAL_X, BAL_Y = 3.42, -5.05   # balcony: half width and front (cantilever)
PARAPET = 1.0
ROOF_YW, ROOF_ZW = -2.2, 5.9   # balcony roof: at the wall (y, z of the rafter top)
ROOF_YF, ROOF_ZF = -5.3, 5.38  # at the edge
ROOF_SAG, ROOF_CURL = 0.07, 0.04
SLAB_SADDLE, SLAB_CURL = 0.06, 0.06
LEAN = (0.17, 0.1)
# stylized, not realistic: few chunky pieces with marked chamfers
FRAME_BAND, FRAME_DEPTH = 0.2, 0.17   # window frame: width of the band and how far it juts from the wall
FRAME_CORNER = 0.08                   # outer corner cut (seen from the front)
FRAME_CHAMFER = 0.05                  # chamfer on the front edge (outside) and on the mouth (inside)
BAR_PITCH = 0.34                      # grille bars: few and thick
GATE_FRAME = 0.09                     # gates: chunky frame
TILE_W, TILE_T, TILE_CORNER, TILE_GAP = 0.9, 0.05, 0.07, 0.04   # ceramic: big thick plates
TILE_BAND = 0.14                      # band of plaster showing below the ceramic
PARAPET_CAP = 0.13                    # parapet cap, chunky
ROOF_PLATES, ROOF_ROWS, ROOF_RIBS = 4, 2, 2   # balcony roof: big plates, fat ribs


# ---- pieces -----------------------------------------------------------------------------------------------------------


def grille_window(w, width, height, lit=False, scrolls=False, stairs=False, grille=True, band=FRAME_BAND):
    """Stylized window: chunky protruding frame, thick cornice and sill, glass deep at the back, a hopper window and a
    grille of few thick bars (facing -Y, opening base at z = 0)."""
    vs = set()
    W = width + 2 * band
    vs |= w.box((0, 0.01, height / 2), (width + 0.06, 0.04, height + 0.06), "Lamp" if lit else "Navy")
    if stairs:                                                  # the staircase inside shows through the glass
        vs |= w.bar((-width / 2 + 0.05, -0.02, 0.05), (width / 2 - 0.1, -0.02, height - 0.1), (0.12, 0.02), "DarkWood",
                    chamfer=0.0)
    vs |= arch.frame(w, width, height, band, FRAME_DEPTH, corner=FRAME_CORNER, chamfer=FRAME_CHAMFER)
    vs |= w.box((0, -0.1, height + band + 0.045), (W + 0.12, 0.25, 0.1), "Concrete", chamfer=0.04,
                rot=(0, w.rand(-2, 2), 0))                      # cornice
    vs |= w.box((0, -0.15, -band - 0.05), (W + 0.18, 0.33, 0.11), "Concrete", chamfer=0.05, taper=0.94,
                rot=(0, w.rand(-2, 2), 0))                      # sill
    n = max(2, round(height / 0.6))                              # hopper window: few chunky rails
    for k in range(1, n):
        vs |= w.box((0, -0.025, k * height / n), (width, 0.03, 0.055), "DarkTeal")
    if grille:
        y, zm = -0.08, height * 0.62
        nb = max(2, round(width / BAR_PITCH))
        for k in range(1, nb):
            x = -width / 2 + k * width / nb
            vs |= w.bar((x, y, -0.02), (x, y, height + 0.02), (0.05, 0.05), "DarkTeal", chamfer=0.0)
        vs |= w.bar((-width / 2 - 0.02, y - 0.002, zm), (width / 2 + 0.02, y - 0.002, zm), (0.055, 0.055), "DarkTeal",
                    chamfer=0.0)
        if scrolls:
            for cx in (-width / 4, width / 4):
                for s in (-1, 1):
                    vs |= arch.scroll(w, cx + s * 0.13, zm + 0.17, 0.14, s, y=y - 0.01, mat="DarkTeal")
                    vs |= arch.scroll(w, cx + s * 0.13, zm - 0.17, 0.14, s, y=y - 0.01, mat="DarkTeal")
    return vs


def hoop(w, center, r, thickness, mat, sides=8):
    """Upright square-section hoop facing -Y (grille medallion): 4 rings of n sides bridged all around."""
    m = w.mark()
    rs = [rings.polygon(w.bm, -thickness / 2, r + thickness / 2, sides),
          rings.polygon(w.bm, thickness / 2, r + thickness / 2, sides),
          rings.polygon(w.bm, thickness / 2, r - thickness / 2, sides),
          rings.polygon(w.bm, -thickness / 2, r - thickness / 2, sides)]
    for X, Y in zip(rs, rs[1:] + rs[:1]):
        rings.bridge(w.bm, X, Y)
    vs, fs = w.since(m)
    w.paint(fs, mat)
    return w.move(vs, (90, 0, 0), center)


def gate(w, width, height, mat="DarkTeal"):
    """Stylized two-leaf gate: chunky frame, one thick arch per leaf with a round medallion, few thick bars and a big
    padlock (plane y = 0, base z = 0)."""
    vs = set()
    lw = width / 2
    q = GATE_FRAME
    for cx in (-lw / 2, lw / 2):
        x0, x1 = cx - lw / 2 + q / 2 + 0.006, cx + lw / 2 - q / 2 - 0.006     # gap: the leaves do not weld
        for z in (q / 2 + 0.005, height - q / 2 - 0.005):
            vs |= w.bar((x0, 0, z), (x1, 0, z), (q, q), mat, chamfer=0.0)
        for x in (x0, x1):
            vs |= w.bar((x, 0, 0.0), (x, 0, height), (q, q), mat, chamfer=0.0)
        vs |= w.bar((x0, 0, 1.05), (x1, 0, 1.05), (0.07, 0.07), mat, chamfer=0.0)
        r = (x1 - x0) * 0.34
        zc = height - q - 0.08 - r
        pts = [(cx + r, 0.0, q), (cx + r, 0.0, zc)]
        pts += [(cx + r * math.cos(math.pi * k / 8), 0.0, zc + r * math.sin(math.pi * k / 8)) for k in range(1, 8)]
        pts += [(cx - r, 0.0, zc), (cx - r, 0.0, q)]
        vs |= w.tube(pts, 0.045, mat, sides=4)                                   # thick arch
        zm = zc + 0.02
        vs |= hoop(w, (cx, -0.005, zm), 0.13, 0.06, mat)                         # medallion
        vs |= w.bar((cx, 0.0, q), (cx, 0.0, zm - 0.13), (0.06, 0.06), mat, chamfer=0.0)
        vs |= w.bar((cx, 0.0, zm + 0.13), (cx, 0.0, zc + r), (0.06, 0.06), mat, chamfer=0.0)
        for s in (-1, 1):                                                        # one bar between the arch and the frame
            xb = cx + s * (r + (lw / 2 - q - r) / 2)
            vs |= w.bar((xb, 0.0, q), (xb, 0.0, height - q), (0.06, 0.06), mat, chamfer=0.0)
    vs |= w.box((0.08, -0.07, 1.1), (0.17, 0.07, 0.2), "Gold", chamfer=0.04, rot=(0, w.rand(-8, 8), 0))
    vs |= w.tube([(0.03, -0.07, 1.19), (0.03, -0.07, 1.28), (0.13, -0.07, 1.28), (0.13, -0.07, 1.19)], 0.02, "Iron",
                 sides=4)
    return vs


def iron_door(w, width, height):
    """Two-leaf iron door to the balcony: panels below, glass with a grille above (facing -Y)."""
    vs = set()
    vs |= w.box((0, 0, height / 2), (width, 0.04, height), "Navy")
    vs |= arch.frame(w, width, height, 0.18, FRAME_DEPTH, corner=FRAME_CORNER,
                     chamfer=FRAME_CHAMFER)                        # the bottom leg sits on the slab
    vs |= w.box((0, -0.1, height + 0.18 + 0.045), (width + 0.48, 0.25, 0.1), "Concrete", chamfer=0.04,
                rot=(0, w.rand(-2, 2), 0))                    # cornice
    vs |= w.box((0, -0.12, 0.025), (width + 0.4, 0.26, 0.06), "Concrete", chamfer=0.03)          # threshold
    lw = width / 2 - 0.01
    for sx in (-1, 1):
        cx = sx * width / 4
        f = w.box((cx, -0.03, height / 2), (lw, 0.05, height - 0.02), "DarkTeal", chamfer=0.008)
        f |= w.box((cx, -0.06, height * 0.24), (lw - 0.14, 0.02, height * 0.32), "DarkTeal", chamfer=0.01)  # panel
        f |= w.box((cx, -0.06, height * 0.69), (lw - 0.14, 0.02, height * 0.42), "Lamp")               # glass
        for k in range(1, 4):
            xb = cx - (lw - 0.14) / 2 + k * (lw - 0.14) / 4
            f |= w.bar((xb, -0.075, height * 0.48), (xb, -0.075, height * 0.9), (0.022, 0.022), "DarkTeal", chamfer=0.0)
        f |= w.lathe([(0, 0.018), (0.04, 0.03), (0.06, 0.0)], "Gold", sides=6, rot=(90, 0, 0),
                     pos=(sx * 0.06, -0.06, height * 0.45))
        w.move(f, (0, w.rand(-0.8, 0.8), 0), (0, 0, 0))
        vs |= f
    return vs


def breeze_blocks(w, nx, nz, p=0.2):
    """Breeze-block panel: a plaster grid with a diamond in each cell, dark background (facing -Y, base z = 0)."""
    vs = set()
    width, height = nx * p, nz * p
    vs |= w.box((0, 0, height / 2), (width, 0.04, height), "Navy")
    for i in range(nx + 1):
        vs |= w.box((-width / 2 + i * p, -0.04, height / 2), (0.035, 0.07, height + 0.035), "Plaster")
    for j in range(nz + 1):
        vs |= w.box((0, -0.041, j * p), (width + 0.035, 0.07, 0.035), "Plaster")
    for i in range(nx):
        for j in range(nz):
            vs |= w.box((-width / 2 + (i + 0.5) * p, -0.035, (j + 0.5) * p), (p * 0.4, 0.05, p * 0.4), "Plaster",
                        rot=(0, 45 + w.rand(-4, 4), 0))
    vs |= w.move(arch.frame(w, width + 0.04, height + 0.04, 0.17, FRAME_DEPTH, corner=FRAME_CORNER,
                            chamfer=FRAME_CHAMFER), pos=(0, 0, -0.02))
    return vs


def cactus_can(w):
    """Reused paint can with a label and a little cactus with a flower (base z = 0)."""
    vs = w.cylinder((0, 0, 0.11), 0.13, 0.22, "Blue", sides=8)
    vs |= w.lathe([(0.07, 0.137), (0.15, 0.137)], "Cream", sides=8)                                      # label
    vs |= w.lathe([(0.2, 0.14), (0.225, 0.14)], "Iron", sides=8)                                         # rim
    vs |= w.cylinder((0, 0, 0.215), 0.12, 0.02, "DarkWood", sides=8)
    vs |= ribbed_column(w, [(0, 0.06), (0.2, 0.068), (0.27, 0.045), (0.31, 0.0)], 6, 0.75, "Sage", (0, 0, 0.2))
    vs |= ribbed_column(w, [(0, 0.04), (0.1, 0.045), (0.14, 0.0)], 5, 0.75, "Sage", (0.07, 0.0, 0.32))
    vs |= w.tube([(0.02, 0.0, 0.33), (0.07, 0.0, 0.335)], 0.03, "Sage", sides=5)
    vs |= w.lathe([(0, 0.0), (0.03, 0.05), (0.06, 0.0)], "Flower", sides=5, pos=(0, 0, 0.49))
    return vs


def string_chair(w, color):
    """Vinyl string chair: iron frame and colored strings (facing -Y, base z = 0)."""
    vs = set()
    zs = 0.42
    for sx in (-1, 1):
        vs |= w.bar((sx * 0.22, -0.21, 0), (sx * 0.2, -0.19, zs), (0.025, 0.025), "Iron", chamfer=0)
        vs |= w.bar((sx * 0.22, 0.23, 0), (sx * 0.2, 0.2, zs), (0.025, 0.025), "Iron", chamfer=0)
        vs |= w.bar((sx * 0.2, 0.2, zs), (sx * 0.19, 0.3, 0.88), (0.025, 0.025), "Iron", chamfer=0)
        vs |= w.bar((sx * 0.2, -0.2, zs), (sx * 0.2, 0.2, zs), (0.025, 0.025), "Iron", chamfer=0)
    vs |= w.bar((-0.2, -0.2, zs), (0.2, -0.2, zs), (0.025, 0.025), "Iron", chamfer=0)
    vs |= w.bar((-0.19, 0.3, 0.88), (0.19, 0.3, 0.88), (0.025, 0.025), "Iron", chamfer=0)
    for k in range(9):
        vs |= w.box((0, -0.18 + k * 0.045, zs + 0.012), (0.39, 0.03, 0.014), color if k % 2 == 0 else "Cream")
    for k in range(7):
        t = 0.12 + k * 0.12
        vs |= w.box((0, 0.2 + 0.1 * t, zs + 0.46 * t), (0.37, 0.014, 0.034), color if k % 2 == 0 else "Cream",
                    rot=(-12, 0, 0))
    return vs


def ribbed_column(w, profile, ribs, valley, mat, pos):
    """Ribbed column (cactus): star-shaped rings [(z, radius)], pointed tip."""
    m = w.mark()
    rs = []
    for z, r in profile:
        if r <= 1e-6:
            rs.append([w.bm.verts.new((0, 0, z))])
            continue
        rs.append([w.bm.verts.new((math.cos(math.pi * j / ribs) * r * (1 if j % 2 == 0 else valley),
                                   math.sin(math.pi * j / ribs) * r * (1 if j % 2 == 0 else valley), z))
                   for j in range(2 * ribs)])
    for X, Y in zip(rs[:-1], rs[1:]):
        if len(Y) == 1:
            for k in range(len(X)):
                w.bm.faces.new((X[k], X[(k + 1) % len(X)], Y[0]))
        else:
            rings.bridge(w.bm, X, Y)
    w.bm.faces.new(list(reversed(rs[0])))
    vs, fs = w.since(m)
    w.paint(fs, mat)
    return w.move(vs, pos=pos)


def mandacaru(w, pos, h=2.5):
    """Mandacaru cactus: a ribbed trunk and three arms that turn up, cream buds and a flower on top."""
    x, y, z = pos
    vs = ribbed_column(w, [(0, 0.15), (0.3, 0.17), (1.4, 0.16), (h - 0.3, 0.15), (h - 0.12, 0.11), (h, 0.0)], 7, 0.8,
                       "Sage", (x, y, z))
    for (dx, dy), z0, ha in (((1, 0), 0.9, 1.0), ((-0.6, 0.8), 1.35, 0.75), ((-0.7, -0.7), 0.55, 0.55)):
        ax, ay = x + 0.44 * dx, y + 0.44 * dy
        vs |= w.tube([(x, y, z + z0), (x + 0.22 * dx, y + 0.22 * dy, z + z0 + 0.03), (ax, ay, z + z0 + 0.18),
                      (ax, ay, z + z0 + 0.4)], 0.105, "Sage", sides=8, smooth=2)
        vs |= ribbed_column(w, [(0, 0.12), (ha - 0.2, 0.12), (ha - 0.08, 0.085), (ha, 0.0)], 6, 0.8, "Sage",
                            (ax, ay, z + z0 + 0.3))
        vs |= w.lathe([(0, 0.0), (0.05, 0.06), (0.08, 0.0)], "Cream", sides=5,
                      pos=(ax, ay, z + z0 + 0.3 + ha - 0.05))
    vs |= w.lathe([(0, 0.0), (0.05, 0.07), (0.09, 0.0)], "Flower", sides=5, pos=(x, y, z + h - 0.06))
    return vs


def scooter(w):
    """Little delivery scooter (front +X, base z = 0)."""
    vs = set()
    for x in (-0.62, 0.62):
        vs |= w.cylinder((x, 0, 0.3), 0.3, 0.1, "Navy", sides=10, rot=(90, 0, 0))
        vs |= w.cylinder((x, 0, 0.3), 0.13, 0.13, "Cream", sides=8, rot=(90, 0, 0))
    vs |= w.box((0.0, 0, 0.6), (0.95, 0.26, 0.24), "Flower", chamfer=0.05, taper=0.85)
    vs |= w.box((-0.25, 0, 0.8), (0.66, 0.27, 0.11), "Navy", chamfer=0.05)                      # seat
    vs |= w.box((-0.68, 0, 0.92), (0.4, 0.4, 0.34), "Cream", chamfer=0.04, rot=(0, 0, w.rand(-4, 4)))  # top box
    vs |= w.box((0.5, 0, 0.8), (0.12, 0.36, 0.5), "Flower", chamfer=0.04, rot=(0, -18, 0))       # leg shield
    vs |= w.bar((0.62, 0, 0.3), (0.5, 0, 1.05), (0.05, 0.05), "Iron")                            # fork
    vs |= w.bar((0.48, -0.27, 1.07), (0.48, 0.27, 1.07), (0.035, 0.035), "Iron", chamfer=0.0)     # handlebar
    vs |= w.cylinder((0.58, 0, 0.98), 0.075, 0.06, "Lamp", sides=8, rot=(0, 90, 0))              # headlight
    vs |= w.box((-0.62, 0, 0.62), (0.4, 0.12, 0.04), "Flower", rot=(0, 12, 0))                   # mudguard
    return vs


def exposed_bricks(w, courses):
    """Peeling plaster: bricks showing (plane y = 0, facing -Y), staggered courses; a patch of mortar."""
    vs = w.box((0, -0.006, 0.12 * len(courses) / 2 - 0.06),
               (0.28 * max(courses) + 0.12, 0.012, 0.12 * len(courses) + 0.08), "Dust", chamfer=0.0)
    for r, n in enumerate(courses):
        x0 = (r % 2) * 0.13 + w.rand(-0.05, 0.05) - 0.135 * (n - 1)
        for k in range(n):
            vs |= w.box((x0 + k * 0.27, -0.02, r * 0.11), (0.24, 0.03, 0.09), w.rng.choice(("Tile", "Tile",
                        "Clay")), chamfer=0.01, rot=(0, w.rand(-3, 3), 0))
    return vs


def air_conditioner(w):
    """Window air conditioner on the wall: box, grille, fan and iron bracket (facing -Y, centered at z = 0)."""
    vs = w.box((0, -0.19, 0.0), (0.78, 0.34, 0.32), "Cream", chamfer=0.03)
    for k in range(5):
        vs |= w.box((0.12, -0.365, -0.1 + k * 0.05), (0.42, 0.02, 0.022), "Iron")
    vs |= w.cylinder((-0.22, -0.365, 0.0), 0.11, 0.02, "Iron", sides=10, rot=(90, 0, 0))
    vs |= w.cylinder((-0.22, -0.375, 0.0), 0.035, 0.02, "Cream", sides=6, rot=(90, 0, 0))
    for x in (-0.3, 0.3):
        vs |= w.bar((x, -0.02, -0.17), (x, -0.34, -0.17), (0.03, 0.03), "Iron", chamfer=0.0)
        vs |= w.bar((x, -0.02, -0.45), (x, -0.3, -0.19), (0.03, 0.03), "Iron", chamfer=0.0)
    vs |= w.tube([(0.3, -0.25, -0.16), (0.36, -0.25, -0.22), (0.36, -0.25, -0.5)], 0.012, "Cream", sides=4)   # drain
    return vs


def birdcage(w):
    """Round birdcage with a canary (base at z = 0)."""
    vs = w.cylinder((0, 0, 0.02), 0.17, 0.04, "DarkWood", sides=10)
    n = 10
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        vs |= w.tube([(0.15 * math.cos(a), 0.15 * math.sin(a), 0.04), (0.15 * math.cos(a), 0.15 * math.sin(a), 0.26),
                      (0.07 * math.cos(a), 0.07 * math.sin(a), 0.37)], 0.007, "Gold", sides=4)
    vs |= w.lathe([(0.34, 0.09), (0.38, 0.08), (0.4, 0.0)], "Wood", sides=8)
    vs |= w.bar((-0.12, 0, 0.12), (0.12, 0, 0.12), (0.015, 0.015), "DarkWood", chamfer=0.0)           # perch
    vs |= w.lathe([(0.0, 0.0), (0.03, 0.04), (0.07, 0.035), (0.1, 0.0)], "Gold", sides=6,
                  pos=(0.0, 0.0, 0.125))                                                              # canary
    vs |= w.lathe([(0.0, 0.0), (0.02, 0.03), (0.05, 0.0)], "Gold", sides=6, pos=(0.04, 0.0, 0.22))     # head
    vs |= w.lathe([(0.0, 0.012), (0.03, 0.0)], "Tile", sides=4, rot=(0, 90, 0), pos=(0.085, 0.0, 0.245))
    return vs


def mount(w, vs, side, u, z, plane, wobble=1.6):
    """Sets a piece (built facing -Y) on a wall: F front, B back, R side +X, L side -X."""
    g = w.rand(-wobble, wobble)
    rot = {"F": (0, g, 0), "B": (0, g, 180), "R": (0, g, 90), "L": (0, g, -90)}[side]
    pos = (u, plane, z) if side in "FB" else (plane, u, z)
    return w.move(vs, rot, pos)


# ---- the house --------------------------------------------------------------------------------------------------------
def townhouse(name="Sertao_Townhouse", pos=(0, 0, 0), seed=11):
    w = Workshop(MATS, seed)
    ground_floor, upper, top, balcony, ground = set(), set(), set(), set(), set()
    yF = -HY                      # front of the piers
    yG = -HY + RECESS             # back of the garage

    # == ground floor ==
    # side walls in one piece (front to back, no seam), the core between them, the middle pier and the lintel
    for s in (-1, 1):
        ground_floor |= w.box((s * (HX - PIER / 2), 0, ZT / 2), (PIER, 2 * HY, ZT), "Plaster", chamfer=CHAMFER)
    ground_floor |= w.box((0, (yG + HY) / 2, ZT / 2), (2 * (HX - PIER) + 0.04, HY - yG, ZT), "Plaster")
    gw = (2 * HX - 2 * PIER - PIER_MID) / 2
    ground_floor |= w.box((0, (yF + yG) / 2, GATE_H / 2 + ZW / 2 + 0.015), (PIER_MID, RECESS, GATE_H + ZW + 0.03),
                          "Plaster", chamfer=0.03)
    ground_floor |= w.box((0, (yF + yG) / 2, (ZW + GATE_H + ZT) / 2), (2 * (HX - PIER) + 0.06, RECESS, ZT - GATE_H - ZW),
                          "Plaster", chamfer=0.03, segments=10)                                        # lintel
    ground_floor |= w.box((0, yG - 0.006, (ZW + GATE_H + ZW) / 2), (2 * HX - 2 * PIER, 0.014, GATE_H), "Dust")
    xg = [-HX + PIER + gw / 2, HX - PIER - gw / 2]
    for x in xg:
        v = gate(w, gw - 0.04, GATE_H - 0.02)
        ground_floor |= w.move(v, (0, w.rand(-0.6, 0.6), 0), (x, yF + 0.1, ZW))
    for k in range(8):                                                     # staircase behind the left gate
        x = -0.55 - k * 0.28
        z_step = ZW + (k + 1) * 0.29
        ground_floor |= w.box((x, yG - 0.33, (ZW + z_step) / 2), (0.3, 0.62, z_step - ZW), "Plaster")
        ground_floor |= w.box((x - 0.01, yG - 0.34, z_step + 0.015), (0.31, 0.66, 0.03), "Concrete",
                              rot=(0, 0, w.rand(-2, 2)))
    ground_floor |= w.tube([(-0.45, yG - 0.66, ZW + 0.9), (-0.45 - 7 * 0.28, yG - 0.66, ZW + 0.9 + 7 * 0.29)], 0.025,
                           "DarkTeal", sides=6)
    # band of dust at the base (sides and back) and on the piers
    for s in (-1, 1):
        ground_floor |= w.box((s * (HX + 0.012), 0, ZW + 0.2), (0.03, 2 * HY - 0.1, 0.4), "Dust")
    ground_floor |= w.box((0, HY + 0.012, ZW + 0.2), (2 * HX - 0.1, 0.03, 0.4), "Dust")
    for x0, x1 in ((-HX, -HX + PIER), (-PIER_MID / 2, PIER_MID / 2), (HX - PIER, HX)):
        ground_floor |= w.box(((x0 + x1) / 2, yF - 0.012, ZW + 0.2), (x1 - x0 - 0.06, 0.03, 0.4), "Dust")
    # sconce, electricity meter, house number
    v = arch.sconce(w, 1.25)                                               # caricature: bigger than real
    ground_floor |= w.move(v, (0, w.rand(-3, 3), w.rand(-6, 6)), (0, yF, 1.98))
    ground_floor |= w.box((-HX + PIER / 2, yF - 0.06, 1.55), (0.3, 0.12, 0.42), "Cream", chamfer=0.02,
                          rot=(0, w.rand(-3, 3), 0))
    ground_floor |= w.box((-HX + PIER / 2, yF - 0.125, 1.6), (0.16, 0.02, 0.12), "Navy")
    ground_floor |= w.box((0, yF - 0.02, 1.6), (0.26, 0.04, 0.18), "Blue", chamfer=0.02, rot=(0, w.rand(-5, 5), 0))
    ground_floor |= w.box((0, yF - 0.045, 1.6), (0.18, 0.02, 0.1), "Cream")
    # ground-floor sides and back
    v = breeze_blocks(w, 7, 8)
    ground_floor |= mount(w, v, "R", -1.4, 0.85, HX)
    v = grille_window(w, 1.5, 0.95)
    ground_floor |= mount(w, v, "R", 2.3, 1.45, HX)
    v = grille_window(w, 0.75, 0.65, band=0.16)
    ground_floor |= mount(w, v, "L", 2.8, 1.8, -HX)
    v = exposed_bricks(w, (2, 4, 3, 1))                                    # peeling plaster
    ground_floor |= mount(w, v, "L", -1.0, 1.25, -HX, wobble=4)
    v = arch.door(w, 0.95, 2.1, small_window=False)
    ground_floor |= mount(w, v, "B", -1.6, ZW + 0.16, HY, wobble=1.0)
    v = grille_window(w, 1.35, 1.0, lit=True)
    ground_floor |= mount(w, v, "B", 1.5, 1.3, HY)
    # slab belt (string course) and corbels
    ground_floor |= w.box((0, 0, (2.95 + 3.22) / 2), (2 * HX + 0.16, 2 * HY + 0.2, 0.27), "Plaster", chamfer=0.05,
                          segments=8)
    corbels = [(s * (HX + 0.06), y, 90) for s in (-1, 1) for y in (-3.0, -0.6, 1.8, 4.0)]
    corbels += [(x, HY + 0.06, 0) for x in (-2.4, 0.0, 2.4)]
    for x, y, g in corbels:
        v = w.box((0, 0, 2.83), (0.2, 0.14, 0.22), "Plaster", chamfer=0.02, taper=1.6)
        ground_floor |= w.move(v, (0, 0, g), (x, y, 0))

    # == balcony (cantilevered, stays out of the profile) ==
    balcony |= w.box((0, (BAL_Y + YU) / 2, (3.0 + Z1) / 2), (2 * BAL_X, YU - BAL_Y, Z1 - 3.0), "Plaster", chamfer=0.04,
                     segments=10)
    for x in (-2.95, -0.98, 0.98, 2.95):                                 # front corbels (side profile)
        pts = [(-HY - 0.12, 3.0), (BAL_Y + 0.02, 3.0), (BAL_Y + 0.02, 2.88), (-HY - 0.12, 2.6)]
        balcony |= w.prism(pts, x - 0.09, x + 0.09, "Plaster")
    zp0, zp1 = Z1, Z1 + PARAPET
    e = 0.16
    balcony |= w.box((0, BAL_Y + e / 2, (zp0 + zp1) / 2), (2 * BAL_X, e, PARAPET), "Plaster", segments=10)
    for s in (-1, 1):
        balcony |= w.box((s * (BAL_X - e / 2), (BAL_Y + e + YU) / 2, (zp0 + zp1) / 2),
                         (e, YU - BAL_Y - e - 0.02, PARAPET), "Plaster")
    # stylized ceramic: one row of big thick plates, outer corners cut (seen from the front), two alternating colors,
    # each plate a little crooked; a band of plaster shows below
    th = PARAPET - TILE_BAND

    def plates(x0, x1, plane, k0):
        vs = set()
        n = max(1, round((x1 - x0) / TILE_W))
        pw = (x1 - x0) / n
        for i in range(n):
            color = ("Tile", "Clay")[(i + k0) % 2]
            v = w.box((0, 0, 0), (pw - TILE_GAP, th - TILE_GAP, TILE_T), color, chamfer=TILE_CORNER)  # lying down
            vs |= w.move(v, (90 + w.rand(-1.5, 1.5), w.rand(-2.5, 2.5), w.rand(-1, 1)),
                         (x0 + (i + 0.5) * pw, plane - TILE_T / 2 + 0.01, zp0 + TILE_BAND + th / 2))
        return vs

    balcony |= plates(-BAL_X, BAL_X, BAL_Y, 0)
    v = plates(BAL_Y, YU - 0.05, 0, 1)                                   # side +X: turns 90 (x becomes y)
    balcony |= w.move(v, (0, 0, 90), (BAL_X, 0, 0))
    v = plates(-(YU - 0.05), -BAL_Y, 0, 1)                               # side -X: turns -90
    balcony |= w.move(v, (0, 0, -90), (-BAL_X, 0, 0))
    # chunky parapet cap, overhanging, with cut corners
    cz = zp1 + PARAPET_CAP / 2 - 0.01
    balcony |= w.box((0, BAL_Y + e / 2 - 0.02, cz), (2 * BAL_X + 0.22, e + 0.24, PARAPET_CAP), "Concrete",
                     chamfer=0.05, segments=10)
    for s in (-1, 1):
        balcony |= w.box((s * (BAL_X - e / 2 + 0.04), (BAL_Y + YU) / 2 + 0.12, cz),
                         (e + 0.22, YU - BAL_Y - 0.25, PARAPET_CAP - 0.01), "Concrete", chamfer=0.05)
    # thick pipe handrail, few thick uprights
    zc0 = zp1 + PARAPET_CAP - 0.01
    zr = zp1 + 0.36
    yr = BAL_Y + e / 2
    corners = [Vector(c) for c in ((BAL_X - e / 2, YU - 0.1, zr), (BAL_X - e / 2, yr, zr), (-BAL_X + e / 2, yr, zr),
                                   (-BAL_X + e / 2, YU - 0.1, zr))]
    pts = []
    for a, b in zip(corners[:-1], corners[1:]):                    # points in between: the pipe bends with the roof
        n = max(1, round((b - a).length / 0.5))
        pts += [tuple(a.lerp(b, k / n)) for k in range(n)]
    pts.append(tuple(corners[-1]))
    balcony |= w.tube(pts, 0.05, "DarkTeal", sides=6)
    for x in (-1.7, 1.7):
        balcony |= w.bar((x, yr, zc0), (x, yr, zr), (0.06, 0.06), "DarkTeal", chamfer=0.0)
    for s in (-1, 1):
        balcony |= w.bar((s * (BAL_X - e / 2), -3.6, zc0), (s * (BAL_X - e / 2), -3.6, zr), (0.06, 0.06),
                         "DarkTeal", chamfer=0.0)
    # posts, beam, rafters, corrugated roof plates, flashing
    tana = (ROOF_ZW - ROOF_ZF) / (ROOF_YW - ROOF_YF)
    ang = math.atan(tana)
    rafter_top = lambda y: ROOF_ZW - (ROOF_YW - y) * tana      # noqa: E731
    yp = BAL_Y + e / 2
    zbeam = rafter_top(yp) - 0.1 - 0.08
    for x in (-BAL_X + 0.12, 0.0, BAL_X - 0.12):
        balcony |= w.box((x, yp, (Z1 + zbeam - 0.08) / 2), (0.2, 0.2, zbeam - 0.08 - Z1), "Plaster", chamfer=0.025,
                         rot=(w.rand(-1, 1), w.rand(-1.2, 1.2), 0))
        balcony |= w.box((x, yp, zbeam - 0.11), (0.27, 0.27, 0.06), "Plaster", chamfer=0.02)
    balcony |= w.box((0, yp, zbeam), (2 * BAL_X + 0.4, 0.15, 0.16), "DarkWood", chamfer=0.03, segments=14,
                     rot=(0, w.rand(-0.6, 0.6), 0))
    for x in (-1.6, 1.6):                                                 # knee braces on the middle post
        balcony |= w.bar((0.0 + 0.1 * (1 if x > 0 else -1), yp, zbeam - 0.55), (x * 0.35, yp, zbeam - 0.08),
                         (0.07, 0.09), "DarkWood")
    nx = 8
    for k in range(nx):
        x = -BAL_X - 0.05 + k * (2 * BAL_X + 0.1) / (nx - 1)
        lc = (ROOF_YW - ROOF_YF) / math.cos(ang)                # rafter in segments: bends with the roof
        v = w.box((0, 0, 0), (lc, 0.11, 0.14), "DarkWood", chamfer=0.03, segments=8)
        w.move(v, (0, 0, -90))
        ym = (ROOF_YW + ROOF_YF) / 2 + 0.05
        balcony |= w.move(v, (math.degrees(ang), w.rand(-1, 1), 0), (x, ym, rafter_top(ym) - 0.05))
    S = (ROOF_YW - ROOF_YF) / math.cos(ang) + 0.05
    pw = (2 * BAL_X + 0.3) / ROOF_PLATES
    L = S / ROOF_ROWS + 0.18                                     # longer than the row: the rows overlap
    for f in range(ROOF_ROWS):
        for k in range(ROOF_PLATES):
            mat = "Dust" if (k + 2 * f) % 5 == 2 else "Concrete"
            v = arch.roof_plate(w, pw + 0.05, L, ROOF_RIBS, mat)
            y0 = f * (S - L) / max(1, ROOF_ROWS - 1)
            z0 = 0.06 + 0.07 * (ROOF_ROWS - 1 - f) + 0.02 * (k % 2)   # the upper row over the lower one
            w.move(v, (w.rand(-1.5, 1.5), w.rand(-1.5, 1.5), w.rand(-1.2, 1.2)), (0, y0, z0))
            xc = -BAL_X - 0.15 + (k + 0.5) * pw
            balcony |= w.on_plane(v, -1, ang, (xc, ROOF_YW, ROOF_ZW + 0.005))
    balcony |= w.box((0, ROOF_YF - 0.1, rafter_top(ROOF_YF) + 0.02), (2 * BAL_X + 0.45, 0.1, 0.24), "DarkTeal",
                     chamfer=0.04, segments=14)
    flashing = w.box((0, 0, 0), (2 * BAL_X + 0.4, 0.3, 0.08), "DarkTeal", chamfer=0.03, segments=14)
    balcony |= w.move(flashing, (-math.degrees(ang) * 0.5, 0, 0), (0, ROOF_YW - 0.1, ROOF_ZW + 0.2))
    # bulb and hammock
    lx, ly = 1.3, -3.7
    balcony |= w.tube([(lx, ly, rafter_top(ly) - 0.1), (lx, ly, rafter_top(ly) - 0.45)], 0.01, "Iron", sides=4)
    balcony |= w.lathe([(0, 0.0), (0.04, 0.07), (0.12, 0.08), (0.18, 0.04), (0.2, 0.0)], "Lamp", sides=8,
                       pos=(lx, ly, rafter_top(ly) - 0.65))
    pA, pB = Vector((-0.6, YU - 0.12, 5.0)), Vector((-BAL_X + 0.25, BAL_Y + 0.3, 4.75))
    d = (pB - pA)
    nrm = d.cross(Vector((0, 0, 1))).normalized()
    pt = lambda t: pA + d * t - Vector((0, 0, 0.6 * 4 * t * (1 - t)))     # noqa: E731
    for off, mat in ((-0.17, "Flower"), (0.0, "Gold"), (0.17, "Blue")):
        pts = []
        for i in range(9):
            t = 0.15 + 0.7 * i / 8
            pts.append(tuple(pt(t) + nrm * off * math.sin(math.pi * i / 8) ** 0.6))
        balcony |= w.tube(pts, 0.075, mat, sides=6, smooth=2)
    balcony |= w.tube([tuple(pA), tuple(pt(0.15))], 0.014, "Cream", sides=4)
    balcony |= w.tube([tuple(pt(0.85)), tuple(pB)], 0.014, "Cream", sides=4)
    gx, gy = 2.5, -3.45                                                   # birdcage with a canary on a rafter
    balcony |= w.tube([(gx, gy, rafter_top(gy) - 0.1), (gx, gy, rafter_top(gy) - 0.32)], 0.008, "Iron", sides=4)
    balcony |= w.move(birdcage(w), (0, 0, w.rand(0, 40)), (gx, gy, rafter_top(gy) - 0.72))

    # == upper floor ==
    upper |= w.box((0, UP_CY, (3.22 + ZU) / 2), (2 * HX + 0.1, HY - YU, ZU - 3.22), "Plaster", chamfer=0.06)
    v = iron_door(w, 1.0, 2.1)
    upper |= mount(w, v, "F", 0.45, Z1, YU, wobble=0.8)
    v = grille_window(w, 1.4, 1.3, lit=True)
    upper |= mount(w, v, "F", 2.2, Z1 + 0.85, YU)
    xs = HX + 0.05
    v = grille_window(w, 1.8, 1.6, scrolls=True, stairs=True)
    upper |= mount(w, v, "R", -0.5, Z1 + 0.7, xs)
    for y in (1.75, 3.55):
        v = grille_window(w, 1.2, 1.5)
        upper |= mount(w, v, "R", y, Z1 + 0.7, xs)
    v = grille_window(w, 1.15, 1.25)
    upper |= mount(w, v, "L", 1.45, Z1 + 0.85, -xs)
    v = air_conditioner(w)
    upper |= mount(w, v, "L", -0.6, 5.05, -xs, wobble=1.5)
    v = exposed_bricks(w, (3, 2, 1))
    upper |= mount(w, v, "L", 3.4, 4.35, -xs, wobble=4)
    for x in (-1.5, 1.5):
        v = grille_window(w, 1.3, 1.15)
        upper |= mount(w, v, "B", x, Z1 + 0.95, HY)

    # == roof slab, parapet, water tank, satellite dish ==
    lx0, ly0, ly1 = HX + 0.38, YU - 0.42, HY + 0.42
    zl0, zl1 = ZU - 0.02, ZU + 0.18
    top |= w.box((0, (ly0 + ly1) / 2, (zl0 + zl1) / 2), (2 * lx0, ly1 - ly0, zl1 - zl0), "Iron", chamfer=0.04,
                 segments=12)
    pb, ph = 0.16, 0.42
    for y in (ly0 + 0.08 + pb / 2, ly1 - 0.08 - pb / 2):
        top |= w.box((0, y, zl1 + ph / 2), (2 * lx0 - 0.16, pb, ph), "Plaster", segments=12)
        top |= w.box((0, y, zl1 + ph + 0.035), (2 * lx0 - 0.08, pb + 0.1, 0.07), "Iron", chamfer=0.02, segments=12)
    for s in (-1, 1):
        x = s * (lx0 - 0.08 - pb / 2)
        top |= w.box((x, (ly0 + ly1) / 2, zl1 + ph / 2), (pb, ly1 - ly0 - 0.16 - 2 * pb + 0.02, ph), "Plaster")
        top |= w.box((x, (ly0 + ly1) / 2, zl1 + ph + 0.035), (pb + 0.1, ly1 - ly0 - 0.16 - 2 * pb - 0.1, 0.07),
                     "Iron", chamfer=0.02)
    cx, cy = 1.55, 2.9
    for dx in (-0.4, 0.0, 0.4):
        top |= w.box((cx + dx, cy, zl1 + 0.12), (0.22, 1.3, 0.24), "Concrete", chamfer=0.03,
                     rot=(0, 0, w.rand(-3, 3)))
    zb = zl1 + 0.24
    top |= w.lathe([(0, 0.55), (0.72, 0.63), (0.72, 0.68), (0.82, 0.68), (0.82, 0.6), (0.98, 0.22), (1.04, 0.0)],
                   "Blue", sides=12, pos=(cx, cy, zb))
    for zf in (0.25, 0.5):
        top |= w.lathe([(zf, 0.585 + 0.11 * zf), (zf + 0.05, 0.59 + 0.11 * zf)], "Blue", sides=12,
                       pos=(cx, cy, zb))
    top |= w.tube([(cx - 0.55, cy, zb + 0.15), (cx - 0.9, cy, zb + 0.15), (cx - 0.9, cy, zl1 + 0.02)], 0.035,
                  "Cream", sides=6)
    px, py = -2.3, 3.6                                                      # satellite dish
    top |= w.bar((px, py, zl1), (px, py, zl1 + 0.9), (0.06, 0.06), "Iron", chamfer=0.0)
    top |= w.lathe([(0, 0.0), (0.05, 0.2), (0.12, 0.38), (0.15, 0.42)], "Cream", sides=10, rot=(-55, 0, 25),
                   pos=(px, py - 0.05, zl1 + 0.95))
    top |= w.bar((px, py - 0.05, zl1 + 0.95), (px - 0.2, py - 0.45, zl1 + 1.2), (0.03, 0.03), "Iron", chamfer=0.0)
    top |= w.box((px - 0.2, py - 0.45, zl1 + 1.22), (0.08, 0.08, 0.1), "Iron", chamfer=0.02)

    # == ground: sidewalk, curb, scooter, chairs, mandacaru, pots, gas cylinder, downpipe ==
    ground |= w.box((0.6, -0.7, ZW / 2), (8.2, 11.2, ZW), "Concrete", chamfer=0.12)
    ground |= w.box((0.6, -6.3, 0.08), (8.2, 0.16, 0.16), "Cream", chamfer=0.03, segments=10)
    ground |= w.box((xg[0] + 0.2, yF - 0.5, ZW + 0.01), (gw, 0.9, 0.02), "Dust", rot=(0, 0, w.rand(-2, 2)))
    ground |= w.box((xg[1] - 0.1, yF - 0.5, ZW + 0.01), (gw * 0.9, 0.9, 0.02), "Dust", rot=(0, 0, w.rand(-2, 2)))
    v = scooter(w)
    ground |= w.move(v, (0, 0, 180), (xg[1], yG - 0.38, ZW))
    for (x, y, g), color in (((4.05, -3.6, 160), "Flower"), ((4.15, -2.6, 200), "Blue")):
        v = string_chair(w, color)
        ground |= w.move(v, (0, 0, g), (x, y, ZW))
    ground |= mandacaru(w, (4.1, 3.6, ZW), 2.7)
    v = arch.pot(w, 0.2, 0.42, flowers=3)
    ground |= w.move(v, (0, 0, w.rand(0, 40)), (-0.7, HY + 0.45, ZW))
    ground |= w.box((-1.6, HY + 0.3, ZW + 0.08), (1.3, 0.45, 0.16), "Concrete", chamfer=0.04,
                    rot=(0, 0, w.rand(-3, 3)))
    ground |= w.lathe([(0, 0.13), (0.04, 0.17), (0.36, 0.17), (0.44, 0.1), (0.48, 0.05), (0.56, 0.05)], "Blue",
                      sides=8, pos=(-2.65, HY + 0.32, ZW))
    v = arch.potted_plant(w)
    ground |= w.move(v, (0, 0, w.rand(0, 360)), (-3.0, -5.35, ZW))
    v = cactus_can(w)
    ground |= w.move(v, (0, 0, w.rand(0, 360)), (-3.38, -4.82, ZW))
    for x, y, r in [(-3.0, 4.65, 0.3), (3.95, 1.0, 0.26)]:
        ground |= w.bush((x, y, ZW), r, flowers=w.rng.choice((0, 2)))
    ground |= w.tube([(HX + 0.2, HY + 0.1, ZU - 0.05), (HX + 0.2, HY + 0.1, 0.4), (HX + 0.2, HY + 0.3, ZW + 0.1)],
                     0.05, "DarkTeal", sides=8)

    # 1) walls by floors (each floor with its own belly; whatever is attached to them follows)
    ground_floor = w.profile(ground_floor, PROFILE_GROUND)
    upper = w.profile(upper, PROFILE_UPPER, center=(0.0, UP_CY))
    # 2) balcony roof: concave plates and ends that rise; posts and handrail follow gradually
    w.bend_roof(balcony, 2 * BAL_X + 0.4, ROOF_YW - ROOF_YF, ROOF_SAG, 0.0, ROOF_CURL, z0=zp1 + 0.1, ramp=0.3,
                center=(0.0, ROOF_YW))
    # 3) the roof slab dips in the middle and rises at the ends; the top of the upper wall follows
    w.bend_roof(upper | top, 2 * lx0, 100.0, 0.0, SLAB_SADDLE, SLAB_CURL, z0=5.45, ramp=ZU - 5.45)
    # 4) the whole house leans
    everything = ground_floor | upper | top | balcony | ground
    w.lean(everything, ZW, 7.55, LEAN[0] * w.rng.choice((-1, 1)), LEAN[1] * w.rng.choice((-1, 1)))
    return w.build(name, COLLECTION, pos)


if __name__ == "__main__":
    obj, r = townhouse(globals().get("NAME", "Sertao_Townhouse"))
    print(obj.name, r)
