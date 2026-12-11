"""Corner store with the family house at the back, built with the street-lamp method applied to a building.

The sign reads BODEGA: that is the store's name. A "bodega" is the small neighborhood grocery of northeastern Brazil,
usually on a street corner, selling a bit of everything (drinks, canned food, sacks of beans, popsicles, cooking gas),
often with the owner's family living at the back.

Anatomy (front -Y, side street -X, base z = 0):
- wide corner sidewalk with a curb; payphone hood, bench, plastic table and chairs, crates, a popsicle freezer, a cage
  of gas cylinders, a stray dog lying down;
- hollow store (walls as slabs, with a belly): chamfered corner with an open roll-up door, two roll-up doors on the
  front (one half down, in slats), a striped awning, a tilting window and a painted ad on the side;
- inside: red floor, full shelves (bottles, cans, boxes), a counter with a display case, scales and jars, sacks,
  a bunch of bananas, a ceiling fan and a lamp;
- parapet with the BODEGA sign in block letters, a pediment on the chamfer with a giant popsicle; corrugated roof
  falling toward the back;
- the family house at the back, gable end to the side street: two-slope tiled roof, door, windows, a yard with a
  water tower.

Live (Blender MCP):  p = r"<repo>/examples/corner_store/corner_store.py"
                     exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__file__": p, "__name__": "__main__"})
Background:          blender -b --factory-startup -P examples/corner_store/corner_store.py
"""
import importlib
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "object-modeling",
                                "scripts"))
import architecture as A  # noqa: E402
import rings as R  # noqa: E402
import workshop  # noqa: E402

importlib.reload(R)
importlib.reload(workshop)
importlib.reload(A)
Workshop = workshop.Workshop

COLLECTION = globals().get("COLLECTION", "Corner Store")
MATS = [("Cream", "#FFF1D6"), ("Flower", "#ED719F"), ("Gold", "#FFD166"), ("Stone", "#7C7691"),
        ("Navy", "#1B1F3A"), ("Lamp", "#FF6A1F"), ("Wood", "#F8A658"), ("DarkWood", "#B36D45"),
        ("Sage", "#91AD78"), ("Iron", "#4E4A66"),
        ("DarkTeal", "#304346"), ("Concrete", "#B7AB91"), ("Dust", "#E9C398"), ("Clay", "#A85B42"),
        ("Blue", "#5AA6D6"), ("Tile", "#E27D4E"), ("Plaster", "#FFD9A6")]
COLORS = ["Flower", "Gold", "Blue", "Sage", "Cream", "Tile", "Lamp", "Clay"]

# ---- numbers --------------------------------------------------------------------------------------------------------
HX, HY = 3.5, 3.0            # store: half width and half depth (wall axis)
T = 0.22                     # wall thickness
ZB = 0.2                     # store floor
ZP = 3.6                     # top of the wall
CH = 1.4                     # corner chamfer (-X, -Y)
ZV = 2.6                     # top of the door openings
PARAPET = 1.15               # parapet height
PROFILE = [(0.0, 1.0, 1.0), (1.2, 0.98, 0.978), (2.2, 0.985, 0.982), (2.9, 1.0, 1.0), (3.35, 1.018, 1.02),
           (ZP, 1.028, 1.03)]
ROOF_Z0, ROOF_Z1, ROOF_Y1 = ZP + 0.75, ZP + 0.1, HY + 0.38      # corrugated roof: high at the front, low at the back
PARAPET_SADDLE, PARAPET_CURL = 0.07, 0.08
# house at the back
RX, RY0, RY1, RZP = 3.3, HY + 0.4, HY + 5.0, 2.9
HOUSE_W, HOUSE_H = (RY1 - RY0) / 2 + 0.45, 1.9
HOUSE_PROFILE = [(ZB, 1.0, 1.0), (1.2, 0.98, 0.975), (2.2, 0.99, 0.99), (RZP, 1.025, 1.03)]
SAG, SADDLE, CURL = 0.12, 0.1, 0.14
LEAN = (0.14, 0.09)

FONT = {
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
}


# ---- pieces -----------------------------------------------------------------------------------------------------------
def slab(w, p0, p1, z0, z1, t, mat, ext=0.0, chamfer=0.0):
    """Wall slab between two points (x, y), thickness t centered on the line; ext extends the ends."""
    p0, p1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    d = p1 - p0
    c = (p0 + p1) / 2
    ang = math.degrees(math.atan2(d.y, d.x))
    return w.box((c.x, c.y, (z0 + z1) / 2), (d.length + 2 * ext, t, z1 - z0), mat, chamfer=chamfer, rot=(0, 0, ang))


def block_letters(w, text, px, mat):
    """Block letters (5x7 font), each row of each letter in runs; plane y = 0, front -Y, base z = 0."""
    vs = set()
    width = (len(text) * 6 - 1) * px
    for i, ch in enumerate(text):
        x0 = -width / 2 + i * 6 * px
        for r, line in enumerate(FONT[ch]):
            z = (6 - r) * px
            k = 0
            while k < 5:
                if line[k] == "1":
                    k1 = k
                    while k1 < 5 and line[k1] == "1":
                        k1 += 1
                    vs |= w.box((x0 + (k + k1) / 2 * px, -0.03, z + px / 2), ((k1 - k) * px - 0.012, 0.06, px - 0.014),
                                mat, chamfer=0.008, rot=(0, w.rand(-2, 2), 0))
                    k = k1
                else:
                    k += 1
    return vs


def popsicle(w):
    """Giant chocolate-dipped popsicle (base of the stick at z = 0)."""
    vs = w.box((0, 0, 0.18), (0.08, 0.05, 0.4), "Wood", chamfer=0.02)
    vs |= w.box((0, 0, 0.62), (0.5, 0.16, 0.5), "Cream", chamfer=0.07)
    vs |= w.box((0, 0, 1.02), (0.54, 0.19, 0.4), "DarkWood", chamfer=0.08, taper=0.94)
    for x, h in ((-0.17, 0.12), (-0.04, 0.2), (0.1, 0.09), (0.2, 0.15)):              # drips
        vs |= w.box((x, -0.07, 0.82 - h / 2 + 0.02), (0.08, 0.06, h), "DarkWood", chamfer=0.02, taper=0.7)
    for k in range(7):                                                                  # sprinkles
        vs |= w.box((w.rand(-0.2, 0.2), -0.1, w.rand(0.9, 1.15)), (0.05, 0.02, 0.018), w.rng.choice(COLORS),
                    rot=(0, w.rand(0, 180), 0))
    return vs


def rollup_door(w, width, h, down=0.0):
    """Open roll-up door: guides, roller box and the bottom bar; down > 0 = slats lowered to h - down
    (front -Y, plane y = 0, base z = 0)."""
    vs = set()
    for sx in (-1, 1):
        vs |= w.box((sx * (width / 2 - 0.03), -0.02, h / 2), (0.06, 0.08, h), "Iron")
    vs |= w.box((0, 0.12, h + 0.12), (width + 0.1, 0.3, 0.26), "Iron", chamfer=0.04)
    zb = h - max(down, 0.12)
    if down > 0:
        n = max(2, round(down / 0.08))
        for k in range(n):
            vs |= w.box((0, -0.01 - 0.012 * (k % 2), zb + (k + 0.5) * down / n), (width - 0.08, 0.03, down / n - 0.006),
                        "Stone" if k % 2 else "Concrete")
    vs |= w.box((0, -0.02, zb - 0.03), (width - 0.06, 0.06, 0.07), "Iron", chamfer=0.01, rot=(0, w.rand(-1.5, 1.5), 0))
    vs |= w.tube([(-0.12, -0.06, zb - 0.06), (-0.12, -0.08, zb - 0.12), (0.12, -0.08, zb - 0.12),
                  (0.12, -0.06, zb - 0.06)], 0.014, "Iron", sides=4)                              # handle
    return vs


def grilled_window(w, width, h):
    """Tilting window with surround, sill and bars (front -Y, base z = 0)."""
    vs = w.box((0, 0, h / 2), (width, 0.04, h), "Navy")
    for sx in (-1, 1):
        vs |= w.box((sx * (width / 2 + 0.06), -0.035, h / 2 + 0.03), (0.12, 0.09, h + 0.18), "Cream", chamfer=0.015)
    vs |= w.box((0, -0.035, h + 0.07), (width + 0.26, 0.09, 0.12), "Cream", chamfer=0.015)
    vs |= w.box((0, -0.09, -0.04), (width + 0.34, 0.2, 0.07), "Concrete", chamfer=0.02)
    for k in range(1, 3):
        vs |= w.box((0, -0.03, k * h / 3), (width, 0.03, 0.035), "DarkTeal")
    for z in (0.03, h - 0.03):
        vs |= w.bar((-width / 2 + 0.006, -0.08, z), (width / 2 - 0.006, -0.08, z), (0.04, 0.04), "DarkTeal",
                    chamfer=0.0)
    n = max(2, round(width / 0.11))
    for k in range(n + 1):
        x = -width / 2 + 0.02 + k * (width - 0.04) / n
        vs |= w.bar((x, -0.08, 0.0), (x, -0.08, h), (0.026, 0.026), "DarkTeal", chamfer=0.0)
    return vs


def shutter_window(w, width, h, opened=0.0, leaf="Blue", frame="Cream"):
    """Window with solid paneled shutters (front -Y, base z = 0)."""
    vs = w.box((0, 0.0, h / 2), (width, 0.04, h), "Navy")
    for sx in (-1, 1):
        vs |= w.box((sx * (width / 2 + 0.07), -0.04, h / 2), (0.14, 0.1, h + 0.04), frame, chamfer=0.015)
    vs |= w.box((0, -0.05, h + 0.1), (width + 0.4, 0.12, 0.18), frame, chamfer=0.02, rot=(0, w.rand(-1.5, 1.5), 0))
    vs |= w.box((0, -0.08, -0.05), (width + 0.36, 0.2, 0.09), frame, chamfer=0.02, rot=(0, w.rand(-1.5, 1.5), 0))
    fw = width / 2 - 0.008
    for sx in (-1, 1):
        f = w.box((-sx * fw / 2, 0, h / 2), (fw, 0.045, h - 0.02), leaf, chamfer=0.008)
        for zc in (0.27 * h, 0.71 * h):
            f |= w.box((-sx * fw / 2, -0.03, zc), (fw - 0.12, 0.025, h * 0.34), leaf, chamfer=0.01)
        if opened:
            w.move(f, (0, 0, sx * (opened + w.rand(-6, 6))), (sx * (width / 2 + 0.02), -0.13, 0))
        else:
            w.move(f, (0, 0, w.rand(-1, 1)), (sx * width / 2, -0.035, 0))
        vs |= f
    return vs


def double_door(w, width, h, hb, leaf="Blue", frame="Cream"):
    """Two-leaf paneled door with a barred transom (front -Y, base z = 0)."""
    vs = w.box((0, 0.0, (h + hb) / 2), (width, 0.04, h + hb), "Navy")
    for sx in (-1, 1):
        fw = width / 2 - 0.012
        f = w.box((-sx * fw / 2, 0, h / 2), (fw, 0.05, h - 0.01), leaf, chamfer=0.008)
        for zc, hh in ((0.17, 0.22), (0.5, 0.32), (0.83, 0.22)):
            f |= w.box((-sx * fw / 2, -0.033, zc * h), (fw - 0.13, 0.025, hh * h), leaf, chamfer=0.012)
        w.move(f, (0, w.rand(-0.8, 0.8), 0), (sx * width / 2, -0.035, 0))
        vs |= f
    vs |= w.lathe([(0, 0.02), (0.03, 0.035), (0.06, 0.04), (0.07, 0.0)], "Gold", sides=6, rot=(90, 0, 0),
                  pos=(0.07, -0.08, 0.45 * h))
    vs |= w.box((0, -0.04, h + 0.04), (width, 0.08, 0.08), frame)
    for k in range(1, 5):
        vs |= w.box((-width / 2 + k * width / 5, -0.025, h + hb / 2 + 0.04), (0.045, 0.04, hb - 0.08), leaf)
    for sx in (-1, 1):
        vs |= w.box((sx * (width / 2 + 0.08), -0.04, (h + hb) / 2), (0.16, 0.1, h + hb + 0.04), frame, chamfer=0.015)
    vs |= w.box((0, -0.05, h + hb + 0.1), (width + 0.44, 0.12, 0.2), frame, chamfer=0.02,
                rot=(0, w.rand(-1.5, 1.5), 0))
    vs |= w.box((0, -0.1, 0.03), (width + 0.34, 0.2, 0.06), "Stone", chamfer=0.02)
    return vs


def corrugated_sheet(w, width, S, waves, mat):
    """Corrugated sheet lying down: x from -width/2 to width/2, y from 0 to S (down the slope), z up."""
    vs = set()
    ws = width / waves
    for k in range(waves):
        v = w.box((0, 0, 0), (S, ws + 0.006, 0.018), mat, segments=max(2, round(S / 0.7)))
        vs |= w.move(v, (0, 0, 90), (-width / 2 + (k + 0.5) * ws, S / 2, 0.022 * (k % 2)))
    return vs


def product(w, x, y, z):
    """One little shelf item: bottle, can or box."""
    kind = w.rng.choice(("bottle", "can", "box", "bottle", "can"))
    color = w.rng.choice(COLORS)
    if kind == "bottle":
        h = w.rand(0.22, 0.3)
        return w.lathe([(0, 0.04), (h * 0.6, 0.04), (h * 0.75, 0.016), (h, 0.016)], color, sides=6, pos=(x, y, z))
    if kind == "can":
        return w.cylinder((x, y, z + 0.06), 0.035, 0.12, color, sides=6)
    return w.box((x, y, z + 0.11), (0.1, 0.07, 0.22), color, chamfer=0.01, rot=(0, 0, w.rand(-8, 8)))


def shelves(w, x0, x1, y, zs, depth=0.34):
    """Shelving against the wall (front -Y from y), boards at zs, full of products."""
    vs = set()
    for x in (x0, x1):
        vs |= w.box((x, y - depth / 2, zs[-1] / 2 + 0.05), (0.04, depth, zs[-1] + 0.1), "DarkWood")
    for z in zs:
        vs |= w.box(((x0 + x1) / 2, y - depth / 2, z), (x1 - x0 + 0.04, depth, 0.03), "Wood",
                    rot=(0, w.rand(-0.6, 0.6), 0))
        x = x0 + 0.08
        while x < x1 - 0.07:
            vs |= product(w, x, y - depth / 2 + w.rand(-0.04, 0.04), z + 0.015)
            x += w.rand(0.11, 0.15)
    return vs


def counter(w, width):
    """Counter with a top, display case, scales and candy jars (front -Y, base z = 0)."""
    vs = w.box((0, 0, 0.5), (width, 0.55, 1.0), "DarkWood", chamfer=0.03)
    for k in range(int(width / 0.5)):
        vs |= w.box((-width / 2 + 0.25 + k * 0.5, -0.285, 0.5), (0.4, 0.02, 0.8), "Wood", chamfer=0.02)
    vs |= w.box((0, 0.0, 1.02), (width + 0.08, 0.65, 0.05), "Concrete", chamfer=0.02)
    vs |= w.box((-width / 4, 0.0, 1.22), (width * 0.4, 0.45, 0.34), "Blue", chamfer=0.02)             # display case
    vs |= w.box((width / 4, 0.0, 1.1), (0.3, 0.25, 0.1), "Flower", chamfer=0.02)                     # scales
    vs |= w.cylinder((width / 4, 0.0, 1.17), 0.14, 0.03, "Cream", sides=8)
    vs |= w.cylinder((width / 4, 0.1, 1.3), 0.08, 0.05, "Cream", sides=8, rot=(90, 0, 0))
    for k in range(3):                                                                               # jars
        x = width / 2 - 0.15 - k * 0.17
        vs |= w.cylinder((x, -0.12, 1.15), 0.065, 0.2, "Blue", sides=8)
        vs |= w.cylinder((x, -0.12, 1.27), 0.07, 0.04, w.rng.choice(COLORS), sides=8)
    return vs


def sack(w, color="Cream"):
    vs = w.lathe([(0, 0.18), (0.08, 0.22), (0.45, 0.2), (0.55, 0.14), (0.6, 0.1), (0.66, 0.12)], color, sides=7)
    vs |= w.box((0, -0.2, 0.3), (0.18, 0.03, 0.12), "Flower")
    return vs


def bananas(w):
    """Hanging bunch of bananas (top at z = 0)."""
    vs = w.tube([(0, 0, 0), (0, 0, -0.45)], 0.02, "Iron", sides=4)
    vs |= w.cylinder((0, 0, -0.55), 0.04, 0.25, "DarkWood", sides=6)
    for k in range(10):
        a = 2 * math.pi * k / 10
        z = -0.5 - 0.08 * (k % 3)
        b = w.lathe([(0, 0.0), (0.03, 0.03), (0.13, 0.034), (0.19, 0.0)], "Gold", sides=5)
        vs |= w.move(b, (0, 110, math.degrees(a)), (0.04 * math.cos(a), 0.04 * math.sin(a), z))
    return vs


def ceiling_fan(w):
    vs = w.bar((0, 0, 0), (0, 0, -0.35), (0.03, 0.03), "Iron", chamfer=0.0)
    vs |= w.cylinder((0, 0, -0.4), 0.1, 0.1, "Cream", sides=8)
    for k in range(3):
        p = w.box((0.33, 0, 0), (0.48, 0.13, 0.015), "Cream", chamfer=0.03, rot=(12, 0, 0))
        vs |= w.move(p, (0, 0, 120 * k + 15), (0, 0, -0.42))
    return vs


def freezer(w):
    """Chest freezer for popsicles (front -Y, base z = 0)."""
    vs = w.box((0, 0, 0.45), (1.15, 0.62, 0.8), "Cream", chamfer=0.05)
    vs |= w.box((0, 0, 0.88), (1.18, 0.65, 0.07), "Cream", chamfer=0.045, rot=(w.rand(-1, 1), 0, 0))
    vs |= w.box((0, -0.315, 0.5), (0.95, 0.02, 0.48), "Blue", chamfer=0.04)
    vs |= w.box((0.15, -0.33, 0.52), (0.13, 0.02, 0.3), "Gold", chamfer=0.04, rot=(0, 15, 0))
    vs |= w.box((0.15, -0.33, 0.33), (0.025, 0.02, 0.12), "Wood", rot=(0, 15, 0))
    vs |= w.box((0, -0.34, 0.84), (0.3, 0.04, 0.03), "Iron")
    for sx in (-1, 1):
        for sy in (-1, 1):
            vs |= w.cylinder((sx * 0.5, sy * 0.24, 0.03), 0.035, 0.06, "Iron", sides=6)
    return vs


def crate(w, color):
    vs = w.box((0, 0, 0.14), (0.45, 0.32, 0.28), color, chamfer=0.02)
    vs |= w.box((0, -0.165, 0.21), (0.16, 0.02, 0.05), "Navy")                                     # handle
    for i in range(4):
        for j in range(3):
            x, y = -0.165 + i * 0.11, -0.1 + j * 0.1
            vs |= w.lathe([(0.2, 0.03), (0.27, 0.03), (0.3, 0.014), (0.34, 0.016)], "DarkWood", sides=5,
                          pos=(x, y, 0))
    return vs


def plastic_table(w):
    vs = w.cylinder((0, 0, 0.72), 0.42, 0.03, "Cream", sides=10)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        vs |= w.bar((0.26 * math.cos(a), 0.26 * math.sin(a), 0.71), (0.32 * math.cos(a), 0.32 * math.sin(a), 0),
                    (0.04, 0.04), "Cream", chamfer=0.0)
    for x, y in ((-0.1, 0.05), (0.12, -0.1)):
        vs |= w.lathe([(0, 0.04), (0.18, 0.04), (0.24, 0.015), (0.29, 0.015)], "DarkWood", sides=6,
                      pos=(x, y, 0.735))
    for x, y in ((0.15, 0.15), (-0.2, -0.15)):
        vs |= w.cylinder((x, y, 0.78), 0.03, 0.09, "Gold", sides=6)
    return vs


def plastic_chair(w, color):
    """Plastic bar chair with armrests (front -Y, base z = 0)."""
    vs = w.box((0, 0, 0.44), (0.46, 0.42, 0.04), color, chamfer=0.05)
    vs |= w.box((0, 0.23, 0.74), (0.44, 0.04, 0.5), color, chamfer=0.06, rot=(-12, 0, 0), taper=1.1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            vs |= w.bar((sx * 0.19, sy * 0.17, 0.43), (sx * 0.24, sy * 0.22, 0.0), (0.04, 0.04), color, chamfer=0.0)
        vs |= w.box((sx * 0.24, 0.02, 0.64), (0.05, 0.4, 0.03), color, chamfer=0.01)
        vs |= w.bar((sx * 0.24, -0.16, 0.45), (sx * 0.24, -0.16, 0.63), (0.04, 0.03), color, chamfer=0.0)
    return vs


def gas_cylinder(w):
    vs = w.lathe([(0, 0.15), (0.05, 0.17), (0.42, 0.17), (0.5, 0.12), (0.53, 0.04), (0.6, 0.04)], "Blue", sides=8)
    vs |= w.lathe([(0.48, 0.1), (0.62, 0.1)], "Blue", sides=8)
    return vs


def gas_cage(w):
    """Iron cage with gas cylinders (front -Y, base z = 0)."""
    vs = set()
    cw, d, h = 1.1, 0.6, 1.05
    for x in (-cw / 2, cw / 2):
        for y in (-d / 2, d / 2):
            vs |= w.bar((x, y, 0), (x, y, h), (0.04, 0.04), "Iron", chamfer=0.0)
    for z in (0.05, h):
        for y in (-d / 2, d / 2):
            vs |= w.bar((-cw / 2 + 0.006, y, z), (cw / 2 - 0.006, y, z), (0.035, 0.035), "Iron", chamfer=0.0)
        for x in (-cw / 2, cw / 2):
            vs |= w.bar((x, -d / 2 + 0.006, z + 0.03), (x, d / 2 - 0.006, z + 0.03), (0.035, 0.035), "Iron",
                        chamfer=0.0)
    for k in range(1, 8):
        x = -cw / 2 + k * cw / 8
        vs |= w.bar((x, -d / 2, 0.05), (x, -d / 2, h), (0.022, 0.022), "Iron", chamfer=0.0)
    vs |= w.box((0, 0, h + 0.06), (cw + 0.08, d + 0.08, 0.03), "Iron")
    for k, x in enumerate((-0.33, 0.0, 0.33)):
        vs |= w.move(gas_cylinder(w), (0, 0, w.rand(0, 60)), (x, 0.02 * (k % 2), 0.07))
    return vs


def payphone(w):
    """Payphone hood: a hollow egg-shaped shell open to the front, handset, cord and post (front -Y, base z = 0)."""
    m = w.mark()
    prof = [(0, 0.42), (0.2, 0.41), (0.36, 0.34), (0.48, 0.2), (0.54, 0.06),
            (0.49, 0.05), (0.43, 0.16), (0.32, 0.29), (0.17, 0.36), (0, 0.375)]
    rings = [R.polygon(w.bm, z, r, 12, turn=15) for z, r in prof]
    for X, Y in zip(rings[:-1], rings[1:]):
        R.bridge(w.bm, X, Y)
    R.bridge(w.bm, rings[-1], rings[0])                                    # shell rim
    vs, fs = w.since(m)
    w.paint(fs, "Gold")
    for v in vs:
        v.co.y *= 1.3
    w.move(vs, (-90, 0, 0), (0, 0.0, 1.85))
    vs |= w.bar((0, 0.6, 0.0), (0, 0.6, 2.0), (0.09, 0.09), "Iron")
    vs |= w.bar((0, 0.6, 1.95), (0, 0.45, 2.05), (0.07, 0.07), "Iron")
    vs |= w.box((0, 0.33, 1.7), (0.2, 0.12, 0.34), "Cream", chamfer=0.02)                       # phone
    vs |= w.box((-0.04, 0.25, 1.72), (0.05, 0.05, 0.2), "Navy", chamfer=0.015)                  # handset
    vs |= w.tube([(-0.04, 0.25, 1.62), (-0.08, 0.2, 1.5), (0.0, 0.22, 1.45), (0.02, 0.27, 1.56)], 0.01, "Navy",
                 sides=4, smooth=2)
    return vs


def dog(w):
    """Caramel stray dog lying down (front +X, base z = 0)."""
    vs = w.lathe([(-0.36, 0.0), (-0.3, 0.12), (0.0, 0.16), (0.22, 0.14), (0.3, 0.0)], "Wood", sides=6,
                 rot=(0, 90, 0), pos=(0, 0, 0.14))
    vs |= w.lathe([(-0.11, 0.0), (-0.06, 0.1), (0.05, 0.1), (0.1, 0.0)], "Wood", sides=6,
                  rot=(0, 90, 0), pos=(0.4, 0, 0.17))                                               # head
    vs |= w.box((0.54, 0, 0.14), (0.12, 0.1, 0.08), "Cream", chamfer=0.02)                           # muzzle
    vs |= w.cylinder((0.6, 0, 0.16), 0.025, 0.03, "Navy", sides=5, rot=(0, 90, 0))                  # nose
    for sy in (-1, 1):
        vs |= w.box((0.36, sy * 0.09, 0.25), (0.1, 0.03, 0.12), "DarkWood", chamfer=0.01, rot=(sy * 30, 0, 0))
        vs |= w.box((0.33, sy * 0.06, 0.04), (0.32, 0.07, 0.07), "Wood", chamfer=0.02)                # paws
        vs |= w.box((0.47, sy * 0.045, 0.22), (0.02, 0.03, 0.03), "Navy")                              # eyes
    vs |= w.tube([(-0.34, 0, 0.12), (-0.48, 0.05, 0.08), (-0.56, 0.16, 0.05), (-0.52, 0.25, 0.04)], 0.035, "Wood",
                 sides=5, smooth=2)
    return vs


def painted_ad(w, width, h):
    """Ad painted on the wall: background, frame, sun and stripes (plane y = 0, front -Y, base z = 0)."""
    vs = w.box((0, -0.01, h / 2), (width, 0.02, h), "Blue", chamfer=0.04)
    for z in (0.0, h):
        vs |= w.box((0, -0.02, z), (width + 0.08, 0.03, 0.08), "Cream")
    for x in (-width / 2, width / 2):
        vs |= w.box((x, -0.021, h / 2), (0.08, 0.03, h), "Cream")
    vs |= w.cylinder((-width * 0.28, -0.025, h * 0.55), h * 0.3, 0.02, "Gold", sides=12, rot=(90, 0, 0))
    for k, z in enumerate((0.7, 0.5, 0.3)):
        vs |= w.box((width * 0.15, -0.025, h * z), (width * (0.5 - 0.1 * k), 0.02, h * 0.1),
                    "Flower" if k == 0 else "Cream", chamfer=0.03)
    return vs


def water_tower(w, h=2.6):
    """Wooden tower with a blue water tank (base z = 0)."""
    vs = set()
    for sx in (-1, 1):
        for sy in (-1, 1):
            vs |= w.bar((sx * 0.6, sy * 0.6, 0), (sx * 0.45, sy * 0.45, h), (0.12, 0.12), "DarkWood")
    for s in (-1, 1):
        vs |= w.bar((s * 0.55, -0.55, 0.4), (s * 0.48, 0.48, h - 0.4), (0.06, 0.08), "Wood")
        vs |= w.bar((-0.55, s * 0.55, 0.4), (0.48, s * 0.48, h - 0.4), (0.08, 0.06), "Wood")
    vs |= w.box((0, 0, h + 0.05), (1.2, 1.2, 0.1), "Wood", chamfer=0.03)
    vs |= w.lathe([(0, 0.45), (0.7, 0.5), (0.7, 0.54), (0.78, 0.54), (0.78, 0.48), (0.92, 0.18), (0.97, 0.0)],
                  "Blue", sides=12, pos=(0, 0, h + 0.1))
    vs |= w.tube([(0.45, 0.0, h + 0.15), (0.6, 0.0, h + 0.15), (0.6, 0.0, 0.5), (0.6, -1.5, 0.5)], 0.035, "Cream",
                 sides=6)
    return vs


def on_wall(w, vs, side, u, z, plane, wobble=1.6):
    """Sets a piece (built facing -Y) on a wall: F front, B back, R right (+X side), L left (-X side)."""
    g = w.rand(-wobble, wobble)
    rot = {"F": (0, g, 0), "B": (0, g, 180), "R": (0, g, 90), "L": (0, g, -90)}[side]
    pos = (u, plane, z) if side in "FB" else (plane, u, z)
    return w.move(vs, rot, pos)


# ---- the store --------------------------------------------------------------------------------------------------------
def corner_store(name="Corner_Store", pos=(0, 0, 0), seed=37):
    w = Workshop(MATS, seed)
    store, roof, house, house_roof, ground = set(), set(), set(), set(), set()
    e = T / 2 - 0.01                                       # the slabs fit into each other without coinciding
    xa, ya = -HX + CH, -HY                                 # start of the chamfer on the front
    xb, yb = -HX, -HY + CH                                 # start of the chamfer on the side

    # == store walls (hollow) ==
    openings = [(-1.6, 0.2), (0.8, 2.6)]
    cut_x = [xa] + [v for pair in openings for v in pair] + [HX]
    for k in range(0, len(cut_x), 2):                                    # solid stretches of the front
        store |= slab(w, (cut_x[k], ya), (cut_x[k + 1], ya), 0, ZV, T, "Plaster")
    store |= slab(w, (xa, ya), (HX, ya), ZV, ZP, T, "Plaster", ext=e)    # front lintel
    lc = math.hypot(xa - xb, ya - yb)                                    # chamfer with the door in the middle
    pc = lambda t: (xb + (xa - xb) * t, yb + (ya - yb) * t)              # noqa: E731
    ab = 0.32 / lc
    store |= slab(w, pc(0), pc(ab), 0, ZV, T, "Plaster", ext=0.1)       # goes into the neighbor walls
    store |= slab(w, pc(1 - ab), pc(1), 0, ZV, T, "Plaster", ext=0.1)
    store |= slab(w, pc(0), pc(1), ZV, ZP, T, "Plaster", ext=0.12)
    store |= slab(w, (xb, yb), (xb, HY), 0, ZP, T, "Plaster", ext=e)    # side-street wall
    store |= slab(w, (HX, ya), (HX, HY), 0, ZP, T, "Plaster", ext=e)    # neighbor-side wall
    store |= slab(w, (-HX, HY), (HX, HY), 0, ZP + 0.12, T, "Plaster", ext=-e)   # back
    fy = PROFILE[-1][2]
    store |= w.prism([(-HY / fy, ZP - 0.02), (HY / fy, ZP - 0.02), (HY / fy, ROOF_Z1 + 0.05),
                      (-HY / fy, ROOF_Z0 - 0.02)], HX - T / 2 + 0.01, HX + T / 2 - 0.01, "Plaster")   # +X gable
    # floor, ceiling, wainscot
    i = T / 2 - 0.02                                                     # floor and ceiling follow the chamfer
    plan = [(xa + 0.04, ya + i), (HX - i, ya + i), (HX - i, HY - i), (-HX + i, HY - i), (xb + i, yb + 0.04)]
    for z0, z1, mat in ((0.0, ZB, "Clay"), (ZP - 0.11, ZP - 0.01, "Cream")):
        v = w.prism([(y, -x) for x, y in plan], z0, z1, mat)
        store |= w.move(v, (0, -90, 0))
    for (p0, p1) in (((xb, yb + 0.1), (xb, HY - 0.1)), ((HX, ya + 0.1), (HX, HY - 0.1))):
        s = -1 if p0[0] < 0 else 1
        store |= slab(w, (p0[0] + s * (T / 2 + 0.012), p0[1]), (p1[0] + s * (T / 2 + 0.012), p1[1]), 0, 0.5, 0.03,
                      "Dust")
    # roll-up doors, awning, window, painted ad, lantern
    for k, (x0, x1) in enumerate(openings):
        v = rollup_door(w, x1 - x0, ZV, down=1.0 if k == 1 else 0.0)
        store |= on_wall(w, v, "F", (x0 + x1) / 2, 0.0, ya - T / 2, wobble=0.4)
    v = rollup_door(w, lc - 0.64, ZV)
    cx, cy = pc(0.5)
    n = Vector((-1, -1)).normalized()
    store |= w.move(v, (0, 0, -45), (cx + n.x * T / 2, cy + n.y * T / 2, 0.0))
    v = A.awning(w, -1.85, 2.85, ZV + 0.45, depth=1.05, drop=0.45)
    store |= w.move(v, (0, w.rand(-0.8, 0.8), 0), (0, ya - T / 2, 0))
    v = grilled_window(w, 1.0, 0.9)
    store |= on_wall(w, v, "L", -0.5, 1.4, xb - T / 2)
    v = painted_ad(w, 2.2, 1.35)
    store |= on_wall(w, v, "L", 1.75, 1.35, xb - T / 2, wobble=2.5)
    v = A.wall_lantern(w)
    store |= w.move(v, (0, 0, -90 + w.rand(-6, 6)), (xb - T / 2, -1.1, 3.05))
    # inside: shelves, counter, sacks, bananas, ceiling fan, lamp
    store |= shelves(w, -3.1, 2.9, HY - T / 2, [0.75, 1.25, 1.75, 2.25])
    store |= w.move(shelves(w, -1.6, 1.4, 0.0, [0.75, 1.25, 1.75, 2.25]), (0, 0, -90), (HX - T / 2, 0.6, 0))
    store |= w.move(counter(w, 2.8), (0, 0, w.rand(-1, 1)), (-0.9, 0.85, ZB))
    for x, y, g in ((1.3, -1.6, 10), (1.75, -1.75, -20), (1.5, -1.3, 40)):
        store |= w.move(sack(w), (0, 0, g), (x, y, ZB))
    store |= w.move(bananas(w), (0, 0, 30), (-0.6, -2.2, ZP - 0.11))
    store |= w.move(ceiling_fan(w), (0, 0, w.rand(0, 120)), (0.4, -0.3, ZP - 0.11))
    store |= w.tube([(1.7, -0.6, ZP - 0.11), (1.7, -0.6, ZP - 0.5)], 0.01, "Iron", sides=4)
    store |= w.lathe([(0, 0.0), (0.04, 0.07), (0.12, 0.08), (0.18, 0.04), (0.2, 0.0)], "Lamp", sides=8,
                     pos=(1.7, -0.6, ZP - 0.7))

    # == parapet (front, chamfer and side street), sign and popsicle ==
    zp1 = ZP + PARAPET
    pt = 0.2
    store |= slab(w, (xa, ya), (HX, ya), ZP, zp1, pt, "Plaster", ext=0.08)
    store |= slab(w, (xb, yb), (xb, HY), ZP, zp1 - 0.35, pt, "Plaster", ext=0.08)
    store |= slab(w, pc(0), pc(1), ZP, zp1 + 0.55, pt, "Plaster", ext=0.04)          # pediment on the chamfer
    for p0, p1, zt, ex in (((xa, ya), (HX, ya), zp1, 0.14), ((xb, yb), (xb, HY), zp1 - 0.35, 0.14),
                           (pc(0), pc(1), zp1 + 0.55, 0.08)):
        store |= slab(w, p0, p1, zt, zt + 0.07, pt + 0.12, "Concrete", ext=ex, chamfer=0.02)   # coping
        store |= slab(w, p0, p1, ZP + 0.05, ZP + 0.17, pt + 0.1, "Cream", ext=ex - 0.02)      # frieze
    store |= slab(w, pc(0.15), pc(0.85), zp1 + 0.55, zp1 + 0.7, pt, "Plaster")                 # pediment step
    store |= slab(w, pc(0.15), pc(0.85), zp1 + 0.7, zp1 + 0.76, pt + 0.1, "Concrete", ext=0.04)
    # sign board with the block letters
    lx, lw, lh = 0.85, 4.1, 0.8
    zl = ZP + 0.24
    store |= w.box((lx, ya - pt / 2 - 0.03, zl + lh / 2), (lw, 0.06, lh), "Gold", chamfer=0.04,
                   rot=(0, w.rand(-1, 1), 0))
    for sz in (0, 1):
        store |= w.box((lx, ya - pt / 2 - 0.07, zl + sz * lh), (lw + 0.1, 0.05, 0.07), "Flower")
    for sx in (-1, 1):
        store |= w.box((lx + sx * lw / 2, ya - pt / 2 - 0.071, zl + lh / 2), (0.07, 0.05, lh), "Flower")
    v = block_letters(w, "BODEGA", 0.088, "Flower")
    store |= w.move(v, (0, w.rand(-1.5, 1.5), 0), (lx, ya - pt / 2 - 0.06, zl + 0.12))
    v = popsicle(w)
    cx, cy = pc(0.5)
    store |= w.move(v, (0, 14, -45), (cx, cy, zp1 + 0.76))

    # == corrugated roof falling toward the back ==
    tana = (ROOF_Z0 - ROOF_Z1) / (ROOF_Y1 + HY)
    ang = math.atan(tana)
    for k in range(9):
        width = (2 * HX + 0.4) / 9
        xc = -HX - 0.1 + (k + 0.5) * width
        x_min = xc - width / 2
        y0 = -HY + max(0.0, (xa - x_min)) if x_min < xa else -HY        # behind the chamfer
        S = (ROOF_Y1 - y0) / math.cos(ang)
        v = corrugated_sheet(w, width + 0.16, S, 9, "Concrete" if k != 3 else "Dust")
        w.move(v, (0, w.rand(-0.4, 0.4), w.rand(-0.4, 0.4)), (0, 0, 0.014 * (k % 2)))
        roof |= w.on_plane(v, 1, ang, (xc, y0, ROOF_Z0 - (y0 + HY) * tana))

    # == house at the back ==
    rcy = (RY0 + RY1) / 2
    rhy = (RY1 - RY0) / 2
    house |= w.box((0, rcy, (ZB + RZP) / 2 - 0.02), (2 * RX, RY1 - RY0, RZP - ZB + 0.04), "Plaster", chamfer=0.06)
    for s in (-1, 1):
        house |= w.box((s * (RX + 0.012), rcy, ZB + 0.3), (0.03, RY1 - RY0 - 0.3, 0.6), "Blue")
    house |= w.box((0, RY1 + 0.012, ZB + 0.3), (2 * RX - 0.3, 0.03, 0.6), "Blue")
    v = double_door(w, 1.0, 2.1, 0.35)
    house |= on_wall(w, v, "L", RY0 + 1.4, ZB, -RX, wobble=0.8)
    v = shutter_window(w, 0.9, 1.2, opened=75)
    house |= on_wall(w, v, "L", RY1 - 1.0, ZB + 1.0, -RX)
    v = shutter_window(w, 0.9, 1.2)
    house |= on_wall(w, v, "R", rcy, ZB + 1.0, RX)
    v = shutter_window(w, 0.8, 1.0)
    house |= on_wall(w, v, "B", -1.2, ZB + 1.1, RY1)
    W, H = HOUSE_W, HOUSE_H
    a = math.atan2(H, W)
    deck = 0.07
    fyr = HOUSE_PROFILE[-1][2]
    hy_mouth = rhy * fyr + 0.05
    z_e = RZP + deck / math.cos(a) - H * (1 - hy_mouth / W) + SAG * math.sin(math.pi * hy_mouth / W)
    plane = lambda y: z_e + H * (1 - abs(y - rcy) / W)                 # noqa: E731
    apex = plane(rcy) - deck / math.cos(a)
    Lr = 2 * RX + 0.8
    t = w.roof(Lr, W, H, ["Tile"] * 4 + ["Clay"], tile=(0.36, 0.42, 0.05), eave_mat="DarkWood", curl=0, deck=deck)
    house_roof |= w.move(t, pos=(0, rcy, z_e))
    zb, nv = RZP - 0.02, 8
    ybr = W * (1 - (RZP + deck / math.cos(a) - z_e) / H) / fyr
    pts = [(rcy - ybr, zb), (rcy + ybr, zb)] + [(rcy + ybr * (1 - k / nv), zb + (apex - zb) * k / nv)
                                                for k in range(1, nv + 1)]
    pts += [(rcy - ybr * k / nv, zb + (apex - zb) * (1 - k / nv)) for k in range(1, nv)]
    for s in (-1, 1):
        x0, x1 = sorted((s * (RX - 0.12), s * RX))
        house |= w.prism(pts, x0, x1, "Plaster")
        house |= w.cylinder((s * (RX + 0.01), rcy, RZP + 0.65), 0.22, 0.05, "Cream", sides=8, rot=(0, 90, 0))
        house |= w.cylinder((s * (RX + 0.03), rcy, RZP + 0.65), 0.15, 0.05, "Navy", sides=8, rot=(0, 90, 0))
        xbb = s * (Lr / 2 + 0.01)
        for sy in (-1, 1):
            p0, p1 = Vector((xbb, rcy + sy * (W + 0.05), z_e - 0.12)), Vector((xbb, rcy, plane(rcy) + 0.02))
            for k in range(8):
                house_roof |= w.bar(p0.lerp(p1, k / 8), p0.lerp(p1, (k + 1) / 8), (0.06, 0.2), "Cream", chamfer=0.0,
                                    extra=-0.004)
    ground |= w.box((-RX - 0.4, RY0 + 1.4, 0.1), (0.45, 1.3, 0.2), "Concrete", chamfer=0.04)          # doorstep
    ground |= w.box((0, rcy, ZB / 2), (2 * RX + 0.2, RY1 - RY0 + 0.2, ZB), "Concrete", chamfer=0.04)
    ground |= w.move(water_tower(w), (0, 0, w.rand(-8, 8)), (1.6, RY1 + 1.7, 0.0))

    # == corner sidewalk, lot and sidewalk things ==
    ground |= w.box((-1.0, 3.0, 0.02), (9.4, 15.6, 0.04), "Dust", chamfer=0.1)
    ground |= w.box((-0.75, -4.1, 0.075), (9.48, 1.8, 0.15), "Concrete", chamfer=0.3)
    ground |= w.box((-4.495, 1.96, 0.076), (1.95, 13.88, 0.15), "Concrete", chamfer=0.3)
    ground |= w.box((-0.75, -5.06, 0.09), (9.4, 0.14, 0.18), "Cream", chamfer=0.03, segments=10)       # curb
    ground |= w.box((-5.55, 1.95, 0.09), (0.14, 13.8, 0.18), "Cream", chamfer=0.03, segments=10, rot=(0, 0, 0))
    ground |= w.move(freezer(w), (0, 0, w.rand(-4, 4)), (0.5, -3.55, 0.15))
    for k, (dx, dz, g) in enumerate(((0.0, 0.0, 3), (0.02, 0.28, -6), (-0.02, 0.56, 8), (0.03, 0.84, -4))):
        ground |= w.move(crate(w, ("Flower", "Gold", "Flower", "Blue")[k]), (0, 0, g),
                         (-1.85 + dx, -3.42, 0.15 + dz))
    ground |= w.move(crate(w, "Gold"), (0, 0, 25), (-2.45, -3.85, 0.15))
    ground |= w.move(plastic_table(w), (0, 0, 10), (3.1, -4.25, 0.15))
    for (x, y, g), color in (((3.1, -4.9, 175), "Cream"), ((3.75, -4.0, 105), "Cream"), ((2.45, -3.95, -80), "Gold")):
        ground |= w.move(plastic_chair(w, color), (0, 0, g + w.rand(-8, 8)), (x, y, 0.15))
    ground |= w.move(payphone(w), (0, 0, -35), (-4.75, -4.35, 0.15))
    v = A.bench(w, 2.0)
    ground |= w.move(v, (0, 0, -90 + w.rand(-3, 3)), (xb - T / 2 - 0.42, 0.0, 0.15))
    ground |= w.move(gas_cage(w), (0, 0, -90), (xb - T / 2 - 0.4, 2.3, 0.15))
    ground |= w.move(dog(w), (0, 0, 160), (1.7, -4.45, 0.15))
    for x, y, r in ((3.9, 3.8, 0.4), (-3.9, 8.3, 0.35), (3.6, 9.2, 0.3)):
        ground |= w.bush((x, y, 0.04), r, flowers=w.rng.choice((0, 3)))

    # 1) walls by floors (the store and the house, each with its own belly)
    store = w.profile(store, PROFILE)
    house = w.profile(house, HOUSE_PROFILE, center=(0.0, rcy))
    # 2) the parapet dips in the middle and rises at the ends; the corrugated roof is concave
    w.bend_roof(store | roof, 2 * HX + 0.4, 100.0, 0.0, PARAPET_SADDLE, PARAPET_CURL, z0=ZP - 0.4, ramp=0.4)
    w.bend_roof(roof, 2 * HX + 0.4, ROOF_Y1 + HY, 0.05, 0.0, 0.0, center=(0.0, -HY))
    # 3) the house roof is drawn; the top of the wall follows it; the sag only touches the gable
    w.bend_roof(house_roof, Lr, W, SAG, SADDLE, CURL, center=(0.0, rcy))
    w.bend_roof(house, Lr, W, 0.0, SADDLE, CURL, z0=z_e, ramp=RZP - z_e, center=(0.0, rcy))
    w.bend_roof(house, Lr, W, SAG, z0=RZP + 0.18, ramp=0.5, center=(0.0, rcy))
    # 4) everything leans
    everything = store | roof | house | house_roof | ground
    w.lean(everything, ZB, zp1 + 1.6, LEAN[0] * w.rng.choice((-1, 1)), LEAN[1] * w.rng.choice((-1, 1)))
    return w.build(name, COLLECTION, pos)


if __name__ == "__main__":
    obj, r = corner_store(globals().get("NAME", "Corner_Store"))
    print(obj.name, r)
