"""Northeast house: a small Brazilian northeast home ("door and window" type) with a stepped, gabled parapet front,
built with the street-lamp method of the object-modeling skill (walls by floors, a drawn roof, the whole building
leaning at the end).

Anatomy: whitewashed body (yellow) with a dado band and corner pilasters (blue); a front parapet as a stepped gable
with an arch in the middle, a diamond, a cornice and finials; a colonial barrel-tile roof running to the back (hidden
behind the parapet at the front), a mortared ridge, a back gable; a double door with raised panels and a barred
transom; windows with solid shutters (one open, with a printed curtain and a clay water bottle); a high sidewalk with a
whitewashed curb; string chairs; columnar cacti; a round water cistern; festival bunting.

Front -Y, base z = 0. The ridge runs along Y (bend_roof works along X: rotate, bend, rotate back).

Live (Blender MCP):  p = r"<repo>/examples/northeast_house/northeast_house.py"
                     exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__file__": p, "__name__": "__main__"})
Background:          blender -b --factory-startup -P examples/northeast_house/northeast_house.py
"""
import importlib
import math
import os
import sys

from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "object-modeling",
                                "scripts"))
import architecture as arch  # noqa: E402
import rings  # noqa: E402
import workshop  # noqa: E402

importlib.reload(rings)
importlib.reload(workshop)
importlib.reload(arch)
Workshop = workshop.Workshop

COLLECTION = globals().get("COLLECTION", "Northeast House")
MATS = [("Cream", "#FFF1D6"), ("Flower", "#ED719F"), ("Gold", "#FFD166"), ("Stone", "#7C7691"),
        ("Navy", "#1B1F3A"), ("Lamp", "#FF6A1F"), ("Wood", "#F8A658"), ("DarkWood", "#B36D45"),
        ("Sage", "#91AD78"), ("Iron", "#4E4A66"),
        ("Blue", "#5AA6D6"), ("Tile", "#E27D4E")]          # blue of the trim and clay roof tile

# ---- numbers ------------------------------------------------------------------------------------------------------
HOUSE_X, HOUSE_Y = 5.4, 7.0             # front x depth (m)
Z_SIDEWALK = 0.34                       # high sidewalk (front door threshold)
Z_WALL = 3.2                            # top of the wall (tall ceiling of a countryside house)
CHAMFER = 0.07                          # plaster corner chamfer
PROFILE = [(0.3, 1.0, 1.0), (1.3, 0.978, 0.974), (2.2, 0.982, 0.979), (2.7, 0.998, 0.996), (3.0, 1.016, 1.02),
           (3.2, 1.03, 1.035)]
DADO = 0.7                              # height of the blue dado band
ROOF_W, ROOF_H = 3.2, 2.2               # half width to the eave, ridge height
SAG, SADDLE, CURL = 0.15, 0.14, 0.2
TILE_COL, TILE_LEN = 0.3, 0.46          # pitch of the pan/cap columns and tile length
PARAPET = [0.0, 0.55, 1.25, 1.95]       # inner edges of the parapet steps (|x|)
PARAPET_RISE = 0.32                     # how far each step rises above the roof line
ARCH_R = 0.55
WINDOW = (0.85, 1.25, 1.15, 1.65)       # width, height, sill height, x
DOOR = (1.1, 2.05, 0.35)                # width, height, transom
LEAN = (0.13, 0.08)
TILE_MATS = ["Tile"] * 5 + ["DarkWood", "Wood"]


# ---- pieces of the northeast house ----------------------------------------------------------------------------------
def window(w, width, height, open_deg=0.0, leaf="Blue", frame_mat="Cream", curtain=False):
    """Window with solid raised-panel shutters (no glass), frame with lintel, cornice and sill; facing -Y, base z=0."""
    vs = set()
    vs |= w.box((0, 0.0, height / 2), (width, 0.04, height), "Navy")                              # dark opening
    for sx in (-1, 1):
        vs |= w.box((sx * (width / 2 + 0.07), -0.04, height / 2), (0.14, 0.1, height + 0.04), frame_mat, chamfer=0.015)
    vs |= w.box((0, -0.05, height + 0.1), (width + 0.4, 0.12, 0.18), frame_mat, chamfer=0.02,
                rot=(0, w.rand(-1.5, 1.5), 0))
    vs |= w.box((0, -0.07, height + 0.22), (width + 0.52, 0.16, 0.07), frame_mat, chamfer=0.02)  # cornice
    vs |= w.box((0, -0.08, -0.05), (width + 0.36, 0.2, 0.09), frame_mat, chamfer=0.02, rot=(0, w.rand(-1.5, 1.5), 0))
    vs |= w.box((0, -0.03, -0.28), (0.15, 0.05, 0.15), "Blue", rot=(0, 45, 0))                    # diamond
    lw = width / 2 - 0.008
    for sx in (-1, 1):
        f = w.box((-sx * lw / 2, 0, height / 2), (lw, 0.045, height - 0.02), leaf, chamfer=0.008)
        for zc in (0.27 * height, 0.71 * height):
            for fy in (-1, 1):
                f |= w.box((-sx * lw / 2, fy * 0.03, zc), (lw - 0.12, 0.025, height * 0.34), leaf, chamfer=0.01)
        f |= w.box((-sx * 0.03, -0.045, 0.2 * height), (0.12, 0.015, 0.03), "Iron")              # hinges
        f |= w.box((-sx * 0.03, -0.045, 0.8 * height), (0.12, 0.015, 0.03), "Iron")
        if open_deg:
            w.move(f, (0, 0, sx * (open_deg + w.rand(-6, 6))), (sx * (width / 2 + 0.02), -0.13, 0))
        else:
            w.move(f, (0, 0, w.rand(-1, 1)), (sx * width / 2, -0.035, 0))
        vs |= f
    if curtain:                                                          # printed cotton: pink with dots
        vs |= w.bar((-width / 2, -0.03, height - 0.06), (width / 2, -0.03, height - 0.06), (0.025, 0.025), "Iron",
                    chamfer=0)
        for sx in (-1, 1):
            c = w.box((0, 0, 0), (0.27, 0.03, height * 0.82), "Flower", chamfer=0.01, taper=0.8)
            for k in range(5):
                c |= w.cylinder((w.rand(-0.09, 0.09), -0.02, w.rand(-0.4, 0.4) * height * 0.82), 0.022, 0.02,
                                w.rng.choice(("Gold", "Cream")), sides=6, rot=(90, 0, 0))
            w.move(c, (0, 0, sx * 6), (sx * (width / 2 - 0.16), -0.04, height * 0.57))
            vs |= c
        vs |= w.lathe([(0, 0.05), (0.03, 0.09), (0.12, 0.1), (0.18, 0.065), (0.24, 0.03), (0.3, 0.038)],
                      "DarkWood", sides=8, pos=(width * 0.22, -0.12, 0.0))                     # clay water bottle
        vs |= w.cylinder((width * 0.22, -0.12, 0.3), 0.032, 0.03, "Cream", sides=6)
    return vs


def double_door(w, width, height, transom, leaf="Blue", frame_mat="Cream"):
    """Double door with raised panels and a barred transom; facing -Y, base z=0."""
    vs = set()
    vs |= w.box((0, 0.0, (height + transom) / 2), (width, 0.04, height + transom), "Navy")
    for sx in (-1, 1):
        lw = width / 2 - 0.012
        f = w.box((-sx * lw / 2, 0, height / 2), (lw, 0.05, height - 0.01), leaf, chamfer=0.008)
        for zc, hh in ((0.17, 0.22), (0.5, 0.32), (0.83, 0.22)):
            f |= w.box((-sx * lw / 2, -0.033, zc * height), (lw - 0.13, 0.025, hh * height), leaf, chamfer=0.012)
        w.move(f, (0, w.rand(-0.8, 0.8), 0), (sx * width / 2, -0.035, 0))
        vs |= f
    vs |= w.box((0.07, -0.07, 0.48 * height), (0.06, 0.02, 0.16), "Iron", chamfer=0.01)            # plate
    vs |= w.lathe([(0, 0.02), (0.03, 0.035), (0.06, 0.04), (0.07, 0.0)], "Gold", sides=6, rot=(90, 0, 0),
                  pos=(0.07, -0.08, 0.45 * height))
    vs |= w.box((0, -0.04, height + 0.04), (width, 0.08, 0.08), frame_mat)                          # transom rail
    for k in range(1, 5):                                                                          # bars
        vs |= w.box((-width / 2 + k * width / 5, -0.025, height + transom / 2 + 0.04), (0.045, 0.04, transom - 0.08),
                    leaf)
    vs |= w.box((0, -0.025, height + transom / 2 + 0.04), (width, 0.03, 0.035), leaf)
    for sx in (-1, 1):
        vs |= w.box((sx * (width / 2 + 0.08), -0.04, (height + transom) / 2), (0.16, 0.1, height + transom + 0.04),
                    frame_mat, chamfer=0.015)
    vs |= w.box((0, -0.05, height + transom + 0.1), (width + 0.44, 0.12, 0.2), frame_mat, chamfer=0.02,
                rot=(0, w.rand(-1.5, 1.5), 0))
    vs |= w.box((0, -0.07, height + transom + 0.23), (width + 0.58, 0.16, 0.07), frame_mat, chamfer=0.02)
    vs |= w.box((0, -0.1, 0.03), (width + 0.34, 0.2, 0.06), "Stone", chamfer=0.02)                 # threshold
    return vs


def finial(w, pos, r=0.12):
    """Pine-cone finial on a square plate."""
    vs = w.box((pos[0], pos[1], pos[2] + 0.05), (2 * r + 0.06, 2 * r + 0.06, 0.1), "Cream", chamfer=0.02)
    vs |= w.lathe([(0.0, r * 0.55), (0.06, r * 0.9), (0.15, r), (0.24, r * 0.55), (0.3, r * 0.3),
                   (0.44, 0.0)], "Cream", sides=8, pos=(pos[0], pos[1], pos[2] + 0.1))
    return vs


def bricks(w, rows=(2, 4, 3, 1)):
    """Peeling plaster: bricks showing through the wall (plane y = 0, facing -Y), in staggered courses."""
    vs = set()
    for r, n in enumerate(rows):
        x0 = (r % 2) * 0.12 + w.rand(-0.05, 0.05) - 0.125 * n
        for k in range(n):
            vs |= w.box((x0 + k * 0.25, -0.012, r * 0.1), (0.22, 0.03, 0.08), w.rng.choice(("Tile", "Tile",
                        "DarkWood")), chamfer=0.01, rot=(0, w.rand(-3, 3), 0))
    return vs


def string_chair(w, color):
    """String chair: iron frame and colored vinyl strings (facing -Y, base z=0)."""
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
        y = -0.18 + k * 0.045
        vs |= w.box((0, y, zs + 0.012), (0.39, 0.03, 0.014), color if k % 2 == 0 else "Cream")
    for k in range(7):
        t = 0.12 + k * 0.12
        vs |= w.box((0, 0.2 + 0.1 * t, zs + 0.46 * t), (0.37, 0.014, 0.034), color if k % 2 == 0 else "Cream",
                    rot=(-12, 0, 0))
    return vs


def star_column(w, profile, ribs, valley, mat, pos):
    """Fluted column (cactus): star-shaped rings [(z, radius)], pointed tip."""
    m = w.mark()
    loops = []
    for z, r in profile:
        if r <= 1e-6:
            loops.append([w.bm.verts.new((0, 0, z))])
            continue
        n = 2 * ribs
        loops.append([w.bm.verts.new((math.cos(math.pi * j / ribs) * r * (1 if j % 2 == 0 else valley),
                                      math.sin(math.pi * j / ribs) * r * (1 if j % 2 == 0 else valley), z))
                      for j in range(n)])
    for X, Y in zip(loops[:-1], loops[1:]):
        if len(Y) == 1:
            for k in range(len(X)):
                w.bm.faces.new((X[k], X[(k + 1) % len(X)], Y[0]))
        else:
            rings.bridge(w.bm, X, Y)
    w.bm.faces.new(list(reversed(loops[0])))
    vs, fs = w.since(m)
    w.paint(fs, mat)
    return w.move(vs, pos=pos)


def cactus(w, pos, h=2.5):
    """Columnar cactus with three arms and flowers on the tips."""
    x, y, z = pos
    vs = star_column(w, [(0, 0.15), (0.3, 0.17), (1.4, 0.16), (h - 0.3, 0.15), (h - 0.12, 0.11), (h, 0.0)], 7, 0.8,
                     "Sage", (x, y, z))
    for (dx, dy), z0, ha in (((1, 0), 0.9, 1.0), ((-0.6, 0.8), 1.35, 0.75), ((-0.7, -0.7), 0.55, 0.55)):
        ax, ay = x + 0.44 * dx, y + 0.44 * dy
        vs |= w.tube([(x, y, z0), (x + 0.22 * dx, y + 0.22 * dy, z0 + 0.03), (ax, ay, z0 + 0.18),
                      (ax, ay, z0 + 0.4)], 0.105, "Sage", sides=8, smooth=2)
        vs |= star_column(w, [(0, 0.12), (ha - 0.2, 0.12), (ha - 0.08, 0.085), (ha, 0.0)], 6, 0.8, "Sage",
                          (ax, ay, z0 + 0.3))
        vs |= w.lathe([(0, 0.0), (0.05, 0.06), (0.08, 0.0)], "Cream", sides=5, pos=(ax, ay, z0 + 0.3 + ha - 0.05))
    vs |= w.lathe([(0, 0.0), (0.05, 0.07), (0.09, 0.0)], "Flower", sides=5, pos=(x, y, z + h - 0.06))
    return vs


def cistern(w, pos):
    """Round water cistern of precast plates, with a lid, a hand pump and a bucket."""
    x, y, z = pos
    vs = w.lathe([(0, 0.92), (0.08, 0.96), (1.0, 0.94), (1.0, 1.0), (1.1, 1.0), (1.1, 0.93), (1.42, 0.32)],
                 "Cream", sides=12, pos=pos)
    for zf in (0.35, 0.68):                                                                         # plate joints
        vs |= w.lathe([(zf, 0.955), (zf + 0.05, 0.955)], "Blue", sides=12, pos=pos)
    vs |= w.box((x, y, z + 1.46), (0.52, 0.52, 0.08), "Blue", chamfer=0.04, rot=(0, 0, w.rand(-8, 8)))
    vs |= w.bar((x - 0.75, y - 0.62, z + 0.0), (x - 0.75, y - 0.62, z + 1.15), (0.06, 0.06), "Iron")    # pump
    vs |= w.bar((x - 0.75, y - 0.62, z + 1.1), (x - 0.4, y - 0.85, z + 1.25), (0.035, 0.035), "Iron")
    vs |= w.bar((x - 0.75, y - 0.62, z + 0.85), (x - 1.0, y - 0.62, z + 0.75), (0.04, 0.04), "Iron")
    vs |= w.lathe([(0, 0.12), (0.26, 0.16), (0.26, 0.14), (0.04, 0.1)], "Blue", sides=8,
                  pos=(x - 1.15, y - 0.7, z))                                                       # bucket
    return vs


def bunting(w, p0, p1, drop, step=0.2):
    """A string of little triangular flags sagging between two points."""
    colors = ["Flower", "Gold", "Blue", "Sage", "Cream"]
    p0, p1 = Vector(p0), Vector(p1)
    n = max(2, round((p1 - p0).length / step))
    pts = [p0.lerp(p1, k / n) - Vector((0, 0, drop * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]
    vs = w.tube(pts, 0.012, "Iron", sides=4)
    for k in range(1, n):
        t = w.prism([(-0.07, 0.0), (0.07, 0.0), (0.0, -0.17)], -0.008, 0.008, w.rng.choice(colors))
        w.move(t, (w.rand(-8, 8), 0, 90), tuple(pts[k] - Vector((0, 0, 0.01))))
        vs |= t
    return vs


def barrel_tile_roof(w, length, W, H, mats, deck=0.08, eave_mat="DarkWood"):
    """Two slopes of barrel tiles (columns of wide low pans, a narrow cap on top, tapering upward), mortared ridge.
    Ridge along X at z = H, eaves at y = +-W, z = 0."""
    L2 = length / 2
    a = math.atan2(H, W)
    S = math.hypot(W, H)
    tl = TILE_LEN
    vs = set()
    ncol = max(2, round(length / TILE_COL))
    p = length / ncol
    for s in (-1, 1):
        d = Vector((0, s * math.cos(a), -math.sin(a)))
        n = Vector((0, s * math.sin(a), math.cos(a)))
        base = Matrix((Vector((s, 0, 0)), d, n)).transposed()
        nf = max(1, round(S / 0.5))
        for k in range(nf):                                          # deck (eave soffit), in segments
            c = Vector((0, 0, H)) + d * ((k + 0.5) * S / nf) - n * deck / 2
            lv = w.box((0, 0, 0), (length + 0.04, S / nf - 0.003 + (0.02 if k == nf - 1 else 0), deck), eave_mat,
                       segments=max(1, round(length / 0.6)))
            for v in lv:
                v.co = base @ v.co + c
            vs |= lv
        v_pos = S - tl / 2 + 0.1
        while v_pos > tl * 0.3:
            for c_ in range(ncol + 1):
                u = -L2 + c_ * p
                if c_ < ncol:                                        # pan
                    tv = w.box((0, 0, 0), (p * 0.78, tl * w.rand(0.96, 1.04), 0.03), w.rng.choice(mats),
                               chamfer=0.015, rot=(w.rand(3, 6), w.rand(-2, 2), w.rand(-2, 2)))
                    cc = Vector((0, 0, H)) + d * v_pos + n * 0.04 + Vector(((u + p / 2) * s, 0, 0))
                    for v in tv:
                        v.co = base @ v.co + cc
                    vs |= tv
                tv, _, _ = w.tower([(-tl / 2, 0.11, 0.035, 0.08), (tl / 2, 0.15, 0.045, 0.1)], w.rng.choice(mats),
                                   rot=(-90 + w.rand(4, 8), w.rand(-3, 3), w.rand(-3, 3)))     # cap
                cc = Vector((0, 0, H)) + d * (v_pos - 0.02) + n * 0.1 + Vector((u * s, 0, 0))
                for v in tv:
                    v.co = base @ v.co + cc
                vs |= tv
            v_pos -= tl * 0.72
    vs |= w.box((0, 0, H + 0.06), (length + 0.06, 0.36, 0.08), "Cream", segments=round(length / 0.4))   # mortar bed
    u = -L2 - 0.03
    while u < L2:
        tw = 0.42 * w.rand(0.92, 1.05)
        tv, _, _ = w.tower([(-tw / 2, 0.15, 0.05, 0.26), (tw / 2, 0.17, 0.055, 0.3)], w.rng.choice(mats),
                           rot=(w.rand(-3, 3), 90 + w.rand(-4, 4), 0), pos=(u + tw / 2, 0, H + 0.16))
        vs |= tv
        u += tw * 0.85
    return vs


# ---- the house ------------------------------------------------------------------------------------------------------
def northeast_house(name="Northeast_House", pos=(0, 0, 0), seed=7):
    w = Workshop(MATS, seed)
    ZS, ZW = Z_SIDEWALK, Z_WALL
    hx, hy = (HOUSE_X - 0.12) / 2, (HOUSE_Y - 0.12) / 2
    yF = -hy
    wall, ground, roof, touching = set(), set(), set(), set()   # touching: what touches the roof (gets the sag)
    crooked = lambda: (0, w.rand(-2.0, 2.0), 0)                                  # noqa: E731

    # roof geometry first (the parapet has to rise above its line)
    W, H = ROOF_W, ROOF_H
    a = math.atan2(H, W)
    deck = 0.08
    hx_mouth = hx * PROFILE[-1][1] + 0.05
    z_e = ZW + deck / math.cos(a) - H * (1 - hx_mouth / W) + SAG * math.sin(math.pi * hx_mouth / W)
    plane = lambda x: z_e + H * (1 - abs(x) / W)                                 # noqa: E731
    y0, y1 = yF + 0.05, hy + 0.55
    L, YC = y1 - y0, (y0 + y1) / 2

    # plaster, dado band and fillet
    wall |= w.box((0, 0, ZW / 2), (2 * hx, 2 * hy, ZW), "Gold", chamfer=CHAMFER)
    xp = DOOR[0] / 2 + 0.2
    for x0, x1 in ((-hx - 0.02, -xp), (xp, hx + 0.02)):                           # front (door gap)
        wall |= w.box(((x0 + x1) / 2, yF - 0.015, DADO / 2), (x1 - x0, 0.04, DADO), "Blue")
        wall |= w.box(((x0 + x1) / 2, yF - 0.03, DADO + 0.015), (x1 - x0, 0.07, 0.04), "Cream")
    for s in (-1, 1):                                                            # sides
        wall |= w.box((s * (hx + 0.015), 0, DADO / 2), (0.04, 2 * hy + 0.04, DADO), "Blue", segments=1)
        wall |= w.box((s * (hx + 0.03), 0, DADO + 0.015), (0.07, 2 * hy + 0.06, 0.04), "Cream")
    xback = 0.9
    for x0, x1 in ((-hx - 0.02, xback - xp), (xback + xp, hx + 0.02)):            # back (door gap)
        wall |= w.box(((x0 + x1) / 2, hy + 0.015, DADO / 2), (x1 - x0, 0.04, DADO), "Blue")
        wall |= w.box(((x0 + x1) / 2, hy + 0.03, DADO + 0.015), (x1 - x0, 0.07, 0.04), "Cream")

    # corner pilasters; the front ones rise to the outer step of the parapet
    z_out = plane(PARAPET[-1]) + PARAPET_RISE
    for sx in (-1, 1):
        for sy in (-1, 1):
            top = z_out if sy < 0 else ZW - 0.02
            cx, cy = sx * (hx - 0.12), sy * (hy - 0.12)
            wall |= w.box((cx, cy, top / 2), (0.36, 0.36, top), "Blue", chamfer=0.03,
                          rot=(0, w.rand(-0.6, 0.6), 0))
            wall |= w.box((cx, cy, 0.18), (0.44, 0.44, 0.36), "Blue", chamfer=0.04)              # base
            wall |= w.box((cx, cy, top + 0.05), (0.46, 0.46, 0.1), "Cream", chamfer=0.03)        # capital
            if sy < 0:
                wall |= finial(w, (cx + sx * 0.02, cy, top + 0.1))

    # front cornice
    wall |= w.box((0, yF - 0.06, ZW + 0.02), (2 * hx + 0.1, 0.16, 0.16), "Cream", chamfer=0.02, segments=12,
                  rot=(0, 0.7, 0))
    wall |= w.box((0, yF - 0.03, ZW - 0.13), (2 * hx - 0.3, 0.1, 0.07), "Cream", segments=12,
                  rot=(0, -0.5, 0))

    # parapet: stepped gable, each step rising above the roof line; arch in the middle
    edges = PARAPET + [hx]
    yp, ep = yF + 0.09, 0.22
    for i in range(len(PARAPET)):
        xi, xo = edges[i], edges[i + 1]
        top = plane(xi) + PARAPET_RISE
        sides = (0,) if i == 0 else (-1, 1)
        for s in sides:
            xc = s * (xi - 0.02 + xo) / 2 if i else 0.0                       # overlaps the neighbor: no welding
            wd = (xo - xi + 0.02) if i else 2 * xo
            wall |= w.box((xc, yp, (ZW + top) / 2), (wd, ep, top - ZW + 0.1), "Gold")
            wall |= w.box((xc, yp - 0.02, top + 0.04), (wd + 0.1, ep + 0.1, 0.09), "Cream", chamfer=0.02,
                          rot=(0, w.rand(-0.8, 0.8), 0))
            if i in (1, 2):                                                       # blue stripe
                wall |= w.box((xc, yF - 0.04, top - 0.2), (wd - 0.14, 0.04, 0.07), "Blue")
    zc = plane(0) + PARAPET_RISE + 0.08
    nv = 10
    arch_pts = [(ARCH_R * math.cos(math.pi * k / nv), zc + ARCH_R * math.sin(math.pi * k / nv)) for k in range(nv + 1)]
    pr = w.prism(arch_pts, yF - 0.01, yF + 0.2, "Gold")
    wall |= _to_front(w, pr)
    trim = [Vector((-u, yF - 0.04, z)) for u, z in [(ARCH_R + 0.05, zc)] +
            [((ARCH_R + 0.03) * math.cos(math.pi * k / nv), zc + (ARCH_R + 0.03) * math.sin(math.pi * k / nv))
             for k in range(nv + 1)] + [(-(ARCH_R + 0.05), zc)]]
    wall |= w.tube(trim, 0.06, "Cream", sides=4)
    wall |= w.box((0, yF - 0.05, zc + 0.12), (0.3, 0.06, 0.3), "Blue", chamfer=0.0, rot=(0, 45, 0))  # diamond
    wall |= w.box((0, yF - 0.07, zc + 0.12), (0.14, 0.04, 0.14), "Cream", rot=(0, 45, 0))
    wall |= finial(w, (0, yF + 0.08, zc + ARCH_R + 0.02), r=0.1)
    for s in (-1, 1):                                                             # finials on the middle steps
        wall |= finial(w, (s * (PARAPET[2] - 0.12), yF + 0.06, plane(PARAPET[1]) + PARAPET_RISE + 0.08), r=0.08)

    for s in (-1, 1):                                                             # small parapet pilasters
        wall |= w.box((s * PARAPET[1], yF - 0.035, (ZW + zc) / 2 + 0.02), (0.12, 0.06, zc - ZW - 0.1),
                      "Cream", chamfer=0.015, rot=(0, w.rand(-1, 1), 0))
    zt = (ZW + zc) / 2 + 0.05                                                     # cartouche
    wall |= w.box((0, yF - 0.03, zt), (0.72, 0.05, 0.42), "Cream", chamfer=0.03, rot=(0, w.rand(-1.5, 1.5), 0))
    wall |= w.box((0, yF - 0.05, zt), (0.56, 0.04, 0.27), "Blue", chamfer=0.02)
    for sx in (-1, 1):
        wall |= w.box((sx * 0.2, yF - 0.075, zt), (0.08, 0.02, 0.08), "Cream", rot=(0, 45, 0))
    wall |= w.box((0.95, yF - 0.02, ZS + 1.85), (0.2, 0.04, 0.2), "Cream", chamfer=0.02, rot=(0, 6, 0))  # number
    wall |= w.box((0.95, yF - 0.045, ZS + 1.85), (0.13, 0.02, 0.13), "Blue", rot=(0, 6, 0))

    # festival bunting: from the arch to the corner finials
    for s in (-1, 1):
        wall |= bunting(w, (s * 0.35, yF - 0.1, zc + 0.4), (s * (hx - 0.1), yF - 0.02, z_out + 0.3), 0.32)

    # front door and windows
    dw, dh, dt = DOOR
    v = double_door(w, dw, dh, dt)
    wall |= w.move(v, crooked(), (0, yF, ZS))
    ww, wh, wz, wx = WINDOW
    v = window(w, ww, wh, open_deg=158, curtain=True)
    wall |= w.move(v, crooked(), (-wx, yF, wz))
    v = window(w, ww, wh)
    wall |= w.move(v, crooked(), (wx, yF, wz))
    # sides and back
    for s, y, ab in ((-1, -1.1, 0), (1, 0.9, 150), (1, -1.9, 0), (-1, 1.9, 0)):
        v = window(w, ww, wh, open_deg=ab)
        g = crooked()
        wall |= w.move(v, (g[0], g[1], 90 * s), (s * hx, y, wz))
    for s, y, z in ((-1, 0.55, 2.35), (1, 2.5, 1.2), (1, -0.6, 2.5)):            # peeling plaster
        v = bricks(w, w.rng.choice(((2, 4, 3, 1), (1, 3, 2), (3, 4, 2, 2, 1))))
        wall |= w.move(v, (0, w.rand(-4, 4), 90 * s), (s * hx, y, z))
    v = bricks(w, (2, 3, 1))
    wall |= w.move(v, (0, 0, 180), (-1.0, hy, 2.6))
    v = double_door(w, 0.95, 2.1, 0.3)
    g = crooked()
    wall |= w.move(v, (g[0], g[1], 180), (xback, hy, 0.25))
    v = window(w, 0.7, 0.9)
    g = crooked()
    wall |= w.move(v, (g[0], g[1], 180), (-1.3, hy, 1.4))

    # back gable (vertices on the slopes: it bends with the roof), with a round vent
    zl = plane(hx) - deck / math.cos(a)
    apex = plane(0) - deck / math.cos(a)
    nv = 8
    pts = [(-hx, ZW - 0.05), (hx, ZW - 0.05)] + [(hx * (1 - k / nv), zl + (apex - zl) * k / nv) for k in range(nv + 1)]
    pts += [(-hx * k / nv, zl + (apex - zl) * (1 - k / nv)) for k in range(1, nv + 1)]
    pr = w.prism([(u, z) for u, z in pts], hy - 0.12, hy, "Gold")
    touching |= _to_front(w, pr)
    wall |= w.cylinder((0, hy + 0.03, ZW + 0.75), 0.24, 0.06, "Cream", sides=10, rot=(90, 0, 0))
    wall |= w.cylinder((0, hy + 0.05, ZW + 0.75), 0.16, 0.04, "Navy", sides=10, rot=(90, 0, 0))

    # wood-stove chimney, on the back slope to the right
    v = arch.chimney(w, 0.5, ZW - 0.2, plane(1.1) + 0.75, mats=("Cream", "Cream", "Gold"))
    w.lean(v, ZW, plane(1.1) + 1.0, w.rand(-0.1, 0.1), w.rand(-0.05, 0.05))
    touching |= w.move(v, pos=(1.1, 2.4, 0))
    wall |= touching

    # barrel-tile roof
    t = barrel_tile_roof(w, L, W, H, TILE_MATS, deck=deck)
    roof |= w.move(t, (0, 0, 90), (0, YC, z_e))
    # whitewashed mortar along the edge of the back gable
    for sx in (-1, 1):
        p0, p1 = Vector((sx * (W + 0.03), y1 + 0.01, z_e + 0.05)), Vector((0, y1 + 0.01, plane(0) + 0.08))
        nb = 8
        for k in range(nb):
            roof |= w.bar(p0.lerp(p1, k / nb), p0.lerp(p1, (k + 1) / nb), (0.22, 0.08), "Cream", chamfer=0.0,
                          extra=-0.004)

    # ground: slab, high sidewalk with a whitewashed curb, step, chairs, pot, cacti, cistern, bushes
    ground |= w.box((0, 0.1, 0.05), (2 * hx + 1.0, 2 * hy + 1.2, 0.1), "Stone", chamfer=0.08)
    ground |= w.box((0, yF - 0.55, ZS / 2), (2 * hx + 1.0, 1.2, ZS), "Stone", chamfer=0.05)
    ground |= w.box((0, yF - 1.17, ZS / 2 + 0.005), (2 * hx + 1.04, 0.12, ZS + 0.01), "Cream", chamfer=0.02,
                    segments=10, rot=(0, 0.4, 0))
    ground |= w.box((xback, hy + 0.3, 0.125), (1.35, 0.5, 0.25), "Stone", chamfer=0.04, rot=(0, 0, w.rand(-4, 4)))
    ground |= w.box((0, yF - 1.45, 0.085), (1.4, 0.5, 0.17), "Stone", chamfer=0.04, rot=(0, 0, w.rand(-3, 3)))
    for x, y, color, g in ((1.35, 0.55, "Flower", -12), (2.05, 0.6, "Blue", 10), (-2.3, 0.72, "Gold", 25)):
        v = string_chair(w, color)
        ground |= w.move(v, (0, 0, g + w.rand(-4, 4)), (x, yF - y, ZS))
    v = arch.pot(w, 0.2, 0.42, flowers=3)
    ground |= w.move(v, (0, 0, w.rand(0, 40)), (-0.98, yF - 0.3, ZS))
    ground |= cactus(w, (-hx - 1.35, -1.6, 0))
    ground |= cactus(w, (hx + 1.1, -3.4, 0), h=1.7)
    ground |= cistern(w, (hx + 1.55, 1.9, 0))
    for x, y, r in [(-hx - 0.7, 1.4, 0.32), (-hx - 0.9, 3.0, 0.4), (hx + 0.8, -1.2, 0.3), (-1.6, hy + 0.9, 0.35)]:
        ground |= w.bush((x, y, 0), r, flowers=w.rng.choice((0, 2, 3)))

    # 1) walls by floors
    wall = w.profile(wall, PROFILE)
    # 2) drawn roof (the ridge runs along Y: rotate to X, bend and rotate back)
    _bend(w, roof, L, W, YC, SAG, SADDLE, CURL)
    _bend(w, wall, L, W, YC, 0.0, SADDLE, CURL, z0=z_e, ramp=ZW - z_e)
    touching = {v for v in wall if v in touching}
    _bend(w, touching, L, W, YC, SAG, z0=ZW + 0.02, ramp=0.1)
    # 3) the whole house leans
    w.lean(wall | roof | ground, 0.1, zc + 1.0, LEAN[0] * w.rng.choice((-1, 1)), LEAN[1] * w.rng.choice((-1, 1)))
    return w.build(name, COLLECTION, pos)


def _to_front(w, pr):
    """Prism built in (u, z) with its thickness along x -> a plate on the front plane (u along x, thickness along y)."""
    return w.move(pr, (0, 0, 90))


def _bend(w, vs, L, W, yc, sag=0.0, saddle=0.0, curl=0.0, z0=None, ramp=0.6):
    w.move(vs, (0, 0, -90))
    w.bend_roof(vs, L, W, sag, saddle, curl, z0=z0, ramp=ramp, center=(yc, 0.0))
    w.move(vs, (0, 0, 90))


if __name__ == "__main__":
    obj, r = northeast_house(globals().get("NAME", "Northeast_House"))
    print(obj.name, r)
