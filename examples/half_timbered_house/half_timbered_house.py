"""A storybook half-timbered house, modeled from a single 3/4 illustration with the object-modeling method.

Anatomy (built with the ridge along X and turned 90 degrees at the end, so the door gable faces -Y):
- ground floor of thick whitewashed plaster that flares out like a skirt at the bottom; an arched plank door framed by
  a few fat stones; two oversized box lanterns;
- long side: a big diamond-lattice window with a flower box, a small arched door under a wooden hood, a ring, a round
  plaque, a band of stones at the base;
- the upper floor juts out over fat curved corbels, with joist heads showing under the floor beam; chunky
  half-timbering (few thick posts, a rail, one straight brace and one curved brace);
- a tall gable that juts out again, with a small lattice window; a very steep shingle roof with concave slopes, a
  dipped ridge and the gable eave tip flicking up; exposed purlins and fat barge boards;
- two dormers (one with a flower box), a crooked brick chimney with a mushroom cap, ivy hanging on the corners;
- on the ground: barrels, a clay pot, a stone doorstep, tufts.

Run it live (Blender MCP or the Text Editor):
    p = r"<this file>"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__file__": p, "__name__": "__main__"})
In the background:  blender -b --factory-startup -P examples/half_timbered_house/half_timbered_house.py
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

COLLECTION = globals().get("COLLECTION", "Half-Timbered House")
MATS = [("Cream", "#FFF1D6"), ("Flower", "#ED719F"), ("Gold", "#FFD166"), ("Stone", "#7C7691"),
        ("Navy", "#1B1F3A"), ("Lamp", "#FF6A1F"), ("Wood", "#F8A658"), ("DarkWood", "#B36D45"),
        ("Sage", "#91AD78"), ("Iron", "#4E4A66"), ("Blue", "#5AA6D6"), ("Tile", "#E27D4E"),
        ("Clay", "#A85B42"), ("LightStone", "#A39DB5"), ("WhitePlaster", "#F2EEE6")]

# ---- numbers (built with the ridge along X, door gable at -X, long side facing -Y) ---------------------------------
HX0, HY0 = 3.0, 2.25         # ground floor: half length (along the ridge) and half depth
Z1 = 2.75                    # top of the ground floor (upper floor beam)
JETTY = 0.35                 # the upper floor juts out over the corbels
HX1, HY1 = HX0 + JETTY, HY0 + JETTY
PX, PY = HX1 - 0.04, HY1 - 0.04                 # upper plaster face (the timbers stick out of it)
Z2 = 4.95                    # top of the upper floor (eave, gable beam)
GABLE_JUT = 0.12             # the gable juts out again
# walls by floors: floor, waist, top (one crease). The ground floor flares out at the bottom like a skirt
PROFILE_GROUND = [(0.0, 1.05, 1.06), (1.45, 0.98, 0.975), (Z1, 1.0, 1.0)]
PROFILE_UPPER = [(Z1 + 0.25, 1.0, 1.0), (3.95, 0.982, 0.975), (Z2, 1.03, 1.035)]
FX, FY = PROFILE_UPPER[-1][1], PROFILE_UPPER[-1][2]
XG = HX1 + GABLE_JUT                            # gable plane (after the profile)
ROOF = (2 * (XG + 0.62), HY1 * FY + 0.66, 4.5)  # length, half width to the eave, ridge height
SAG, SADDLE, CURL = 0.22, 0.2, 0.45
FLICK = (0.45, 0.15)                            # the gable eave tip flicks up: front (door), back
SHINGLE = (0.62, 0.74, 0.07)                    # big shingles (half the rows and columns)
SHINGLES = ["Tile"] * 3 + ["Clay"] * 2 + ["DarkWood"]
LEAN = (0.18, 0.12)
TIMBER = "DarkWood"
PLASTER = "WhitePlaster"


# ---- placing on a wall ------------------------------------------------------------------------------------------------
TURN = {"F": 0, "B": 180, "R": 90, "L": -90}


def place(w, vs, side, u, z, plane, wobble=1.5):
    """A piece built facing -Y (base at its own z) goes onto a wall: F = -Y, B = +Y, R = +X, L = -X.
    u = position along the wall in the piece's local x (on side L, positive local x goes to -Y)."""
    g = w.rand(-wobble, wobble) if wobble else 0.0
    if side == "F":
        pos = (u, -plane, z)
    elif side == "B":
        pos = (-u, plane, z)
    elif side == "L":
        pos = (-plane, -u, z)
    else:
        pos = (plane, u, z)
    return w.move(vs, (0, g, TURN[side]), pos)


# ---- pieces -----------------------------------------------------------------------------------------------------------
def lattice_window(w, width, height, cols=1, rows=1, flower_box=True, band=0.13, depth=0.13):
    """Stylized diamond-lattice window: a fat protruding timber frame with a chamfer, blue glass, a few thick bars in
    diamonds (3 each way per pane), thick mullion and transom, a sill and a flower box with red flowers.
    Faces -Y, bottom of the opening at z = 0."""
    vs = w.box((0, 0.02, height / 2), (width + 0.04, 0.06, height + 0.04), "Blue")
    vs |= A.frame(w, width, height, band, depth, mat=TIMBER, corner=0.05, chamfer=0.04)
    pw, ph = width / cols, height / rows
    for c in range(1, cols):
        vs |= w.box((-width / 2 + c * pw, -0.035, height / 2), (0.09, 0.08, height), TIMBER, chamfer=0.02)
    for r in range(1, rows):
        vs |= w.box((0, -0.04, r * ph), (width, 0.07, 0.09), TIMBER, chamfer=0.02)
    for c in range(cols):
        for r in range(rows):
            x0, z0 = -width / 2 + c * pw, r * ph

            def p(s, t):
                return (x0 + s * pw, -0.02, z0 + t * ph)
            for k in (0.5, 1.0, 1.5):                                       # s + t = k
                s0, s1 = max(0.0, k - 1), min(1.0, k)
                vs |= w.bar(p(s0, k - s0), p(s1, k - s1), (0.05, 0.03), "Cream", chamfer=0.0, extra=-0.01)
            for k in (-0.5, 0.0, 0.5):                                      # s - t = k
                s0, s1 = max(0.0, k), min(1.0, 1 + k)
                vs |= w.bar(p(s0, s0 - k), p(s1, s1 - k), (0.05, 0.03), "Cream", chamfer=0.0, extra=-0.01)
    vs |= w.box((0, -0.13, -0.07), (width + 2 * band + 0.14, 0.3, 0.1), TIMBER, chamfer=0.04,
                rot=(0, w.rand(-2, 2), 0))                                  # sill
    if flower_box:
        vs |= w.box((0, -0.2, 0.09), (width * 0.92, 0.2, 0.22), "Wood", chamfer=0.04, taper=1.08)
        n = max(2, round(width / 0.32))
        for k in range(n):
            x = -width * 0.4 + k * (width * 0.8) / (n - 1)
            vs |= w.bush((x, -0.2, 0.14), 0.15 * w.rand(0.85, 1.1), flowers=4, flower_mat="Flower")
    return vs


def arched_door(w, width, spring, jut=0.15, hood=False):
    """Arched door: 3 fat planks whose tops follow the arch, two big iron straps, a pull ring; a surround of a few
    fat stones (staggered jambs and voussoirs with a bigger keystone). Faces -Y, base z = 0; spring = arch start."""
    r = width / 2
    vs = w.box((0, 0.03, (spring + r) / 2), (width + 0.04, 0.06, spring + r + 0.04), "Navy")
    n_planks = 3
    for k in range(n_planks):
        xa, xb = -r + k * width / n_planks + 0.012, -r + (k + 1) * width / n_planks - 0.012
        top = lambda x: spring + math.sqrt(max(0.0, r * r - x * x)) - 0.01     # noqa: E731
        xs = [xa, (2 * xa + xb) / 3, (xa + 2 * xb) / 3, xb]
        pts = [(-xa, 0.0), (-xb, 0.0)] + [(-x, top(x)) for x in reversed(xs)]
        t = w.prism(pts, -0.06, 0.0, "Wood")
        vs |= w.move(t, (0, w.rand(-0.6, 0.6), 90), (0, 0, 0))
    for z in (0.45, spring - 0.15):                                         # big straps
        vs |= w.box((-0.04, -0.075, z), (width * 0.8, 0.03, 0.1), "Iron", chamfer=0.03)
        vs |= w.cylinder((width * 0.36, -0.08, z), 0.07, 0.03, "Iron", sides=6, rot=(90, 0, 0))
    vs |= ring(w, (r * 0.45, -0.1, spring * 0.55), 0.08, 0.035, "Iron")
    # surround of fat stones
    z = 0.0
    k = 0
    while z < spring - 0.05:
        hh = min(0.42 * w.rand(0.9, 1.1), spring - z)
        for sx in (-1, 1):
            wide = 0.3 if (k + (sx > 0)) % 2 else 0.22
            vs |= w.box((sx * (r + wide / 2 + 0.01), -jut / 2 + 0.03, z + hh / 2), (wide, jut, hh - 0.025),
                        "LightStone", chamfer=0.04, rot=(0, w.rand(-2, 2), 0))
        z += hh
        k += 1
    n_arch = 7
    for k in range(n_arch):
        th = math.pi * (k + 0.5) / n_arch
        key = k == n_arch // 2
        radial = 0.36 if key else 0.28
        cen = Vector((math.cos(th) * (r + radial / 2 + 0.01), 0, spring + math.sin(th) * (r + radial / 2 + 0.01)))
        tangent = math.pi * (r + radial / 2) / n_arch - 0.03 + (0.05 if key else 0)
        v = w.box((0, 0, 0), (tangent, jut + (0.04 if key else 0), radial), "LightStone", chamfer=0.035, taper=1.0)
        vs |= w.move(v, (0, 90 - math.degrees(th) + w.rand(-3, 3), 0),
                     (cen.x, -jut / 2 + 0.03 - (0.02 if key else 0), cen.z))
    if hood:                                                                # wooden hood on knee braces
        zc = spring + r + 0.5
        vs |= w.box((0, -0.22, zc), (width + 0.55, 0.48, 0.12), TIMBER, chamfer=0.04, rot=(-8, w.rand(-2, 2), 0))
        for sx in (-1, 1):
            vs |= w.bar((sx * (r + 0.25), 0.0, zc - 0.45), (sx * (r + 0.25), -0.36, zc - 0.05), (0.1, 0.1), TIMBER,
                        chamfer=0.02)
    vs |= w.box((0, -0.22, 0.06), (width + 0.6, 0.45, 0.12), "Stone", chamfer=0.05,
                rot=(0, 0, w.rand(-3, 3)))                                  # doorstep
    return vs


def ring(w, center, r, thickness, mat, sides=8):
    """Upright ring with a square section, facing -Y."""
    m = w.mark()
    rings = [R.polygon(w.bm, -thickness / 2, r + thickness / 2, sides),
             R.polygon(w.bm, thickness / 2, r + thickness / 2, sides),
             R.polygon(w.bm, thickness / 2, r - thickness / 2, sides),
             R.polygon(w.bm, -thickness / 2, r - thickness / 2, sides)]
    for X, Y in zip(rings, rings[1:] + rings[:1]):
        R.bridge(w.bm, X, Y)
    vs, fs = w.since(m)
    w.paint(fs, mat)
    return w.move(vs, (90, 0, 0), center)


def box_lantern(w, scale=1.25):
    """Oversized wall lantern: back plate, a shelf on a knee brace, a square glowing glass box with thick posts, a
    pyramid cap with a knob and a pendant (faces -Y, shelf at z = 0)."""
    vs = w.box((0, -0.03, 0.1), (0.2, 0.06, 0.5), "Iron", chamfer=0.05)
    vs |= w.box((0, -0.2, 0.0), (0.34, 0.34, 0.06), TIMBER, chamfer=0.05)
    vs |= w.bar((0, -0.05, -0.3), (0, -0.3, -0.03), (0.06, 0.06), TIMBER, chamfer=0.015)
    vs |= w.box((0, -0.2, 0.2), (0.2, 0.2, 0.34), "Lamp")
    for sx in (-1, 1):
        for sy in (-1, 1):
            vs |= w.box((sx * 0.105, -0.2 + sy * 0.105, 0.2), (0.05, 0.05, 0.36), "Iron", chamfer=0.012)
    vs |= w.box((0, -0.2, 0.05), (0.26, 0.26, 0.04), "Iron", chamfer=0.04)
    vs |= w.lathe([(0.37, 0.2), (0.42, 0.2), (0.6, 0.0)], "Iron", sides=4, ring_turn=45, pos=(0, -0.2, 0))
    vs |= w.lathe([(0.58, 0.0), (0.63, 0.045), (0.69, 0.0)], "Gold", sides=6, pos=(0, -0.2, 0))
    vs |= w.lathe([(-0.16, 0.0), (-0.09, 0.05), (-0.03, 0.0)], "Iron", sides=6, pos=(0, -0.2, 0))
    for v in vs:
        v.co *= scale
    return vs


def barrel(w, h=0.78, r=0.3):
    """Barrel as a 10-sided lathe, two thick hoops and a lid."""
    vs = w.lathe([(0, r * 0.86), (h * 0.12, r * 0.95), (h * 0.5, r), (h * 0.88, r * 0.95), (h, r * 0.86)],
                 "Wood", sides=10)
    for z in (0.15, 0.85):
        rr = r * (0.95 if z < 0.3 or z > 0.7 else 1) + 0.018
        vs |= w.lathe([(h * z - 0.035, rr), (h * z + 0.035, rr)], "Iron", sides=10)
    vs |= w.cylinder((0, 0, h + 0.015), r * 0.8, 0.03, TIMBER, sides=10)
    return vs


def clay_pot(w):
    """Fat clay pot with a dark band and a lipped mouth."""
    vs = w.lathe([(0, 0.14), (0.1, 0.24), (0.36, 0.29), (0.58, 0.21), (0.7, 0.13), (0.74, 0.17), (0.8, 0.17),
                  (0.8, 0.12)], "Clay", sides=9)
    vs |= w.lathe([(0.4, 0.29), (0.47, 0.27)], TIMBER, sides=9)
    return vs


def corbel(w, out, h, t=0.2):
    """Fat corbel: a quarter ellipse coming out of the wall, top at z = 0, wall face at y = 0."""
    n = 5
    pts = [(0.05, 0.0), (-out, 0.0)] + [(-out * math.cos(math.pi / 2 * k / n), -h * math.sin(math.pi / 2 * k / n))
                                        for k in range(1, n)] + [(0.05, -h)]
    return w.prism(pts, -t / 2, t / 2, TIMBER)


def half_timbering(w, length, z0, z1, posts, rail_z, openings=(), braces=(), curved=()):
    """Timber frame of one storey (faces -Y, plane y = 0, absolute z): a top plate with heads passing the corners,
    fat slightly crooked posts, a mid rail (skipped across openings), straight braces and curved knee braces."""
    vs = w.box((0, -0.045, z1 - 0.1), (length + 0.42, 0.14, 0.2), TIMBER, chamfer=0.035, segments=10,
               rot=(0, w.rand(-0.6, 0.6), 0))
    for u in posts:
        vs |= w.box((u, -0.035, (z0 + z1 - 0.2) / 2), (0.2, 0.11, z1 - 0.2 - z0 + 0.02), TIMBER, chamfer=0.025,
                    rot=(0, w.rand(-1.6, 1.6), 0))
    for a, b in zip(posts[:-1], posts[1:]):
        if not any(a - 0.01 <= oa and ob <= b + 0.01 for oa, ob in openings):
            vs |= w.box(((a + b) / 2, -0.03, rail_z), (b - a, 0.09, 0.16), TIMBER, chamfer=0.02,
                        rot=(0, w.rand(-1.5, 1.5), 0))
    for u0, za, u1, zb in braces:
        vs |= w.bar((u0, -0.03, za), (u1, -0.03, zb), (0.17, 0.09), TIMBER, chamfer=0.02)
    for pts in curved:
        vs |= w.tube([(x, -0.03, z) for x, z in pts], 0.075, TIMBER, sides=4, smooth=2)
    return vs


def dormer(w, xd, yf, wd, hd, Hd, win_w, win_h, flower_box, plane, W, H, z_e):
    """Dormer on the front slope (-Y): plaster cheeks, corner posts, a lattice window, a small shingle roof whose
    front tip flicks up, and a plaster gable."""
    vs = set()
    zd0 = plane(yf) - 0.35
    zd1 = zd0 + hd
    yb = -W * (1 - (zd1 + Hd + 0.1 - z_e) / H)
    vs |= w.box((xd, (yf + yb) / 2, (zd0 + zd1) / 2), (wd, yb - yf, zd1 - zd0), PLASTER, chamfer=0.04)
    for sx in (-1, 1):
        vs |= w.box((xd + sx * (wd / 2 - 0.07), yf - 0.04, (zd0 + zd1) / 2 + 0.03), (0.16, 0.11, zd1 - zd0 + 0.06),
                    TIMBER, chamfer=0.02, rot=(0, w.rand(-2, 2), 0))
    vs |= w.box((xd, yf - 0.05, zd1 - 0.05), (wd + 0.12, 0.13, 0.16), TIMBER, chamfer=0.03)
    v = lattice_window(w, win_w, win_h, flower_box=flower_box, band=0.11, depth=0.11)
    vs |= w.move(v, (0, w.rand(-2, 2), 0), (xd, yf, zd0 + 0.58))
    Wd = wd / 2 + 0.32
    Ld = yb - yf + 0.4
    td = w.roof(Ld, Wd, Hd, SHINGLES, tile=(0.44, 0.52, 0.06), curl=0, deck=0.06)
    w.bend_roof(td, Ld, Wd, 0.06, 0.0, 0.1)
    for v in td:                                                            # only the front tip flicks up
        if v.co.x > 0:
            v.co.z -= 0.1 * min(1.0, abs(v.co.x) / (Ld / 2)) ** 3
    vs |= w.move(td, (0, 0, 90), (xd, (yf - 0.4 + yb) / 2, zd1 - 0.02))
    deck_d = 0.06 / math.cos(math.atan2(Hd, Wd))
    z_side = zd1 - 0.02 + Hd * (1 - (wd / 2) / Wd) - deck_d - 0.01
    z_top = zd1 - 0.02 + Hd - deck_d - 0.01
    pr = w.prism([(-wd / 2, zd1), (wd / 2, zd1), (wd / 2, z_side), (0, z_top), (-wd / 2, z_side)], -0.03, 0.03,
                 PLASTER)
    vs |= w.move(pr, (0, 0, 90), (xd, yf + 0.02, 0))
    vs |= w.box((xd, yf - 0.06, (zd1 + z_top) / 2), (0.12, 0.08, z_top - zd1 - 0.05), TIMBER, chamfer=0.02)
    return vs


def brick_chimney(w, width, z0, z1):
    """Brick chimney in thick staggered courses, a few bricks sticking out, a wide collar and a mushroom cap."""
    vs = set()
    z, k = z0, 0
    while z < z1:
        hh = 0.3 * w.rand(0.92, 1.08)
        vs |= w.box((w.rand(-0.02, 0.02), w.rand(-0.02, 0.02), z + hh / 2),
                    (width * w.rand(0.96, 1.03), width * w.rand(0.96, 1.03), hh - 0.015),
                    "LightStone" if k % 3 else "Stone", chamfer=0.04, rot=(0, 0, w.rand(-3, 3)))
        if z > z1 - 1.6:
            for _ in range(2):                                              # bricks sticking out
                f = w.rng.choice((0, 90, 180, 270))
                v = w.box((w.rand(-width * 0.25, width * 0.25), -width / 2 - 0.015, 0), (0.3, 0.08, hh * 0.7),
                          "LightStone", chamfer=0.02)
                vs |= w.move(v, (0, 0, f), (0, 0, z + hh / 2))
        z += hh
        k += 1
    vs |= w.box((0, 0, z + 0.07), (width + 0.18, width + 0.18, 0.14), "Stone", chamfer=0.05)
    vs |= w.box((0, 0, z + 0.22), (width * 0.62, width * 0.62, 0.18), "LightStone", chamfer=0.04)
    vs |= w.lathe([(0.3, 0.12), (0.38, 0.36), (0.5, 0.42), (0.64, 0.38), (0.76, 0.24), (0.82, 0.0)], "Cream",
                  sides=8, pos=(0, 0, z))                                   # mushroom cap
    return vs


def ivy(w, top, length, n=7):
    """Ivy hanging on a corner: a vine tube going down and big drooping leaves."""
    x, y, z = top
    pts = [(x, y, z), (x + 0.05, y - 0.04, z - length * 0.35), (x - 0.03, y - 0.06, z - length * 0.7),
           (x + 0.02, y - 0.05, z - length)]
    vs = w.tube(pts, 0.022, "Sage", sides=4, smooth=2)
    for k in range(n):
        t = (k + 0.5) / n
        b = Vector(pts[0]).lerp(Vector(pts[-1]), t) + Vector((0, -0.04, 0))
        heading = math.radians(w.rand(-150, -30))
        vs |= A.big_leaf(w, b, heading, math.radians(w.rand(-10, 25)), w.rand(0.26, 0.34), w.rand(0.16, 0.2),
                         droop=0.8)
    return vs


# ---- the house --------------------------------------------------------------------------------------------------------
def house(name="Half_Timbered_House", pos=(0, 0, 0), seed=41):
    w = Workshop(MATS, seed)
    ground_floor, upper, roof, ground = set(), set(), set(), set()

    # == ground floor: thick plaster flaring out like a skirt ==
    ground_floor |= w.box((0, 0, (Z1 + 0.05) / 2), (2 * HX0, 2 * HY0, Z1 + 0.05), PLASTER, chamfer=0.12)
    for x0, x1 in ((0.45, 1.15), (2.72, HX0 - 0.05)):
        ground_floor |= w.stones(x0, x1, 0.0, 0.62, 0.16, ["Stone", "LightStone", "Stone"], y=-HY0, rows=2, size=0.5)
    v = w.stones(0.9, HY0 - 0.15, 0.0, 0.45, 0.16, ["Stone", "LightStone"], y=0, rows=1, size=0.5)
    ground_floor |= w.move(v, (0, 0, -90), (-HX0, 0, 0))
    for (side, u, z, sw) in (("F", -2.6, 0.55, 0.5), ("F", 0.9, 2.2, 0.45), ("L", 1.6, 2.1, 0.55),
                             ("B", 1.0, 1.6, 0.5), ("R", -0.8, 1.2, 0.5)):        # loose stones in the plaster
        v = w.box((0, -0.03, 0), (sw, 0.12, 0.3), "LightStone", chamfer=0.05)
        ground_floor |= place(w, v, side, u, z, HY0 if side in "FB" else HX0, wobble=4)
    # door gable (-X): arched door and two lanterns
    v = arched_door(w, 1.15, 1.5)
    ground_floor |= place(w, v, "L", -0.35, 0.0, HX0, wobble=0.8)
    for u in (-1.45, 0.75):
        ground_floor |= place(w, box_lantern(w), "L", u, 1.55, HX0, wobble=3)
    # long side (-Y): big lattice window, small door with a hood, ring and round plaque
    v = lattice_window(w, 1.3, 1.25, cols=2, rows=2)
    ground_floor |= place(w, v, "F", -0.35, 0.95, HY0)
    v = arched_door(w, 0.82, 1.4, hood=True)
    ground_floor |= place(w, v, "F", 1.95, 0.0, HY0, wobble=1.0)
    v = ring(w, (0, -0.05, 0), 0.22, 0.07, "Wood", sides=10)
    ground_floor |= place(w, v, "F", -1.95, 1.2, HY0, wobble=8)
    v = w.bar((0, 0.0, 0), (0, -0.42, 0), (0.06, 0.06), "Iron", chamfer=0.015)
    v |= w.cylinder((0, -0.32, -0.2), 0.16, 0.05, "Gold", sides=8, rot=(90, 0, 0))
    v |= w.bar((0, -0.32, -0.04), (0, -0.32, 0.0), (0.03, 0.03), "Iron", chamfer=0.0)
    ground_floor |= place(w, v, "F", -1.95, 2.15, HY0, wobble=0)
    # back and far end: one window each
    ground_floor |= place(w, lattice_window(w, 0.9, 0.9, flower_box=False), "B", 0.6, 1.0, HY0)
    ground_floor |= place(w, lattice_window(w, 0.8, 0.8), "R", 0.5, 1.05, HX0)

    # == upper floor deck: beam, joist heads and corbels ==
    for s in (-1, 1):
        upper |= w.box((w.rand(-0.05, 0.05), s * (HY1 - 0.11), Z1 + 0.1), (2 * HX1 + 0.5, 0.3, 0.27), TIMBER,
                       chamfer=0.05, segments=12, rot=(0, w.rand(-0.6, 0.6), 0))
        upper |= w.box((s * (HX1 - 0.11), w.rand(-0.05, 0.05), Z1 + 0.11), (2 * HY1 + 0.47, 0.3, 0.27), TIMBER,
                       chamfer=0.05, segments=10, rot=(0, w.rand(-0.6, 0.6), 90))
    for side, us, plane in (("F", [-2.2, -1.5, 0.3, 1.0, 2.7], HY0), ("B", [-2.2, -1.1, 0.0, 1.1, 2.2], HY0),
                            ("L", [-1.9, -1.2, 0.5, 1.6], HX0), ("R", [-1.5, -0.5, 0.5, 1.5], HX0)):
        for u in us:                                                        # joist heads
            v = w.box((0, -JETTY / 2 + 0.03, 0), (0.15, JETTY + 0.08, 0.15), TIMBER, chamfer=0.03)
            upper |= place(w, v, side, u, Z1 - 0.095, plane, wobble=2)
    for side, us, plane in (("F", [-2.75, -1.55, 0.75, 2.8], HY0), ("B", [-2.75, 2.75], HY0),
                            ("L", [-2.0, 2.0], HX0), ("R", [-2.0, 2.0], HX0)):
        for u in us:                                                        # fat corbels
            upper |= place(w, corbel(w, JETTY + 0.05, 0.8), side, u, Z1 - 0.01, plane, wobble=0)

    # == upper floor: plaster + half-timbering ==
    upper |= w.box((0, 0, (Z1 + Z2) / 2 + 0.02), (2 * PX, 2 * PY, Z2 - Z1 - 0.04), PLASTER, chamfer=0.06)
    zr = Z1 + 0.9                                                           # mid rail
    # long front (-Y)
    posts = [-PX + 0.1, -2.25, -1.25, -0.25, 0.75, 1.6, 2.92, PX - 0.1]
    v = half_timbering(w, 2 * PX, Z1 + 0.24, Z2, posts, zr, openings=[(1.6, 2.92)],
                       braces=[(-PX + 0.15, Z1 + 0.3, -2.3, Z2 - 0.25)],
                       curved=[[(0.82, Z1 + 0.3), (1.12, Z1 + 0.95), (1.55, Z1 + 1.32)]])
    upper |= place(w, v, "F", 0, 0, PY, wobble=0)
    v = lattice_window(w, 0.85, 0.8)
    upper |= place(w, v, "F", 2.26, Z1 + 0.78, PY)
    upper |= ivy(w, (PX + 0.06, -PY - 0.12, Z2 - 0.15), 1.5)
    upper |= ivy(w, (-PX - 0.02, -PY - 0.12, Z2 - 0.3), 0.9, n=4)
    # door gable (-X), positive local x = -Y
    posts = [-PY + 0.1, -1.15, 0.55, 1.5, PY - 0.1]
    v = half_timbering(w, 2 * PY, Z1 + 0.24, Z2, posts, zr, openings=[(-1.15, 0.55)],
                       braces=[(1.55, Z1 + 0.3, PY - 0.15, Z2 - 0.25), (-PY + 0.15, Z2 - 0.25, -1.2, Z1 + 0.3)])
    upper |= place(w, v, "L", 0, 0, PX, wobble=0)
    v = lattice_window(w, 1.1, 0.78, cols=2)
    upper |= place(w, v, "L", -0.3, Z1 + 0.78, PX)
    # back (+Y) and far end (+X)
    posts = [-PX + 0.1, -2.0, -0.6, 0.6, 1.6, PX - 0.1]
    v = half_timbering(w, 2 * PX, Z1 + 0.24, Z2, posts, zr, openings=[(-0.6, 0.6)],
                       braces=[(1.65, Z1 + 0.3, PX - 0.15, Z2 - 0.25)])
    upper |= place(w, v, "B", 0, 0, PY, wobble=0)
    upper |= place(w, lattice_window(w, 0.8, 0.75, flower_box=False), "B", 0.0, Z1 + 0.8, PY)
    posts = [-PY + 0.1, -0.9, 0.9, PY - 0.1]
    v = half_timbering(w, 2 * PY, Z1 + 0.24, Z2, posts, zr, openings=[(-0.9, 0.9)])
    upper |= place(w, v, "R", 0, 0, PX, wobble=0)
    upper |= place(w, lattice_window(w, 0.85, 0.75), "R", 0.0, Z1 + 0.8, PX)

    # == shingle roof and gables ==
    L, W, H = ROOF
    a = math.atan2(H, W)
    deck = 0.08
    hy_mouth = PY * FY + 0.1
    z_e = Z2 + deck / math.cos(a) - H * (1 - hy_mouth / W) + SAG * math.sin(math.pi * hy_mouth / W)
    plane = lambda y: z_e + H * (1 - abs(y) / W)                          # noqa: E731
    apex = plane(0) - deck / math.cos(a)
    t = w.roof(L, W, H, SHINGLES, tile=SHINGLE, curl=0, step=0.6, deck=deck)
    roof |= w.move(t, pos=(0, 0, z_e))
    zb, nv = Z2 - 0.02, 8
    yb = W * (1 - (Z2 + deck / math.cos(a) - z_e) / H) / FY
    pts = [(-yb, zb), (yb, zb)] + [(yb * (1 - k / nv), zb + (apex - zb) * k / nv) for k in range(1, nv + 1)]
    pts += [(-yb * k / nv, zb + (apex - zb) * (1 - k / nv)) for k in range(1, nv)]
    xgb = XG / FX                                                           # the profile opens x by FX above Z2
    for s in (-1, 1):
        x0, x1 = sorted((s * (xgb - 0.16), s * xgb))
        upper |= w.prism(pts, x0, x1, PLASTER)                              # gable
        upper |= w.box((s * (xgb - 0.06), 0, Z2 + 0.08), (2 * PY + 0.5, 0.26, 0.22), TIMBER, chamfer=0.04,
                       segments=10, rot=(0, w.rand(-0.6, 0.6), 90))         # gable beam
        for y in (-1.6, 0.0, 1.6):                                          # small corbels
            upper |= w.box((s * (PX / FX + 0.06), y, Z2 - 0.14), (0.16, 0.18, 0.32), TIMBER, chamfer=0.03, taper=1.9)
        # gable timbers: rail, window posts and king post
        zr2 = Z2 + 1.15
        half = yb * (1 - (zr2 - zb) / (apex - zb))
        xe = s * (xgb + 0.03)
        upper |= w.box((xe, 0, zr2), (2 * half, 0.1, 0.17), TIMBER, chamfer=0.02, rot=(0, w.rand(-1.5, 1.5), 90))
        if s < 0:
            for y in (-0.62, 0.62):
                upper |= w.box((xe, y, (Z2 + 0.2 + zr2) / 2), (0.1, 0.18, zr2 - Z2 - 0.2), TIMBER, chamfer=0.02,
                               rot=(w.rand(-2, 2), 0, 0))
            v = lattice_window(w, 0.55, 0.62, flower_box=False, band=0.11, depth=0.12)
            upper |= w.move(v, (w.rand(-2, 2), 0, -90), (xe - 0.02, 0.0, zr2 + 0.28))
            upper |= w.box((xe, 0, (zr2 + 1.05 + apex) / 2), (0.1, 0.18, apex - zr2 - 1.05), TIMBER, chamfer=0.02)
        else:
            for sy in (-1, 1):
                upper |= w.bar((xe, sy * 1.5, Z2 + 0.22), (xe, sy * 0.25, zr2 - 0.05), (0.1, 0.16), TIMBER,
                               chamfer=0.02)
            upper |= w.box((xe, 0, (zr2 + apex) / 2), (0.1, 0.18, apex - zr2 - 0.08), TIMBER, chamfer=0.02)
        # fat barge boards in segments and exposed purlins under the gable eave
        xb = s * (L / 2 + 0.01)
        for sy in (-1, 1):
            p0, p1 = Vector((xb, sy * (W + 0.06), z_e - 0.16)), Vector((xb, 0, plane(0) + 0.04))
            for k in range(8):
                roof |= w.bar(p0.lerp(p1, k / 8), p0.lerp(p1, (k + 1) / 8), (0.14, 0.32), TIMBER, chamfer=0.0,
                              extra=-0.004)
        for y in (-2.1, -1.0, 0.0, 1.0, 2.1):
            hh = 0.26 if y == 0 else 0.2
            xa, xz = s * (XG - 0.1), s * (L / 2 + 0.14)
            roof |= w.box(((xa + xz) / 2, y, plane(y) - deck / math.cos(a) - hh / 2 - 0.01),
                          (abs(xz - xa), 0.17, hh), TIMBER, chamfer=0.035, segments=3)

    # dormers on the front slope and the chimney
    upper |= dormer(w, -0.55, -1.55, 1.15, 1.3, 0.85, 0.5, 0.5, True, plane, W, H, z_e)
    upper |= dormer(w, 1.95, -2.35, 1.7, 1.45, 1.15, 0.72, 0.62, False, plane, W, H, z_e)
    v = brick_chimney(w, 0.75, Z2, plane(0.7) + 1.9)
    w.lean(v, Z2, plane(0.7) + 2.9, 0.12, -0.06)
    upper |= w.move(v, pos=(2.75 / FX, 0.7, 0))

    # == ground ==
    for x, y, g in ((-HX0 - 0.5, 1.95, 20), (HX0 + 0.1, -HY0 - 0.45, -10)):
        ground |= w.move(barrel(w), (0, 0, g), (x, y, 0))
    ground |= w.move(barrel(w, 0.6, 0.25), (0, 0, 40), (HX0 + 0.45, -HY0 + 0.1, 0))
    ground |= w.move(clay_pot(w), (0, 0, w.rand(0, 40)), (-HX0 - 0.5, -1.05, 0))
    for x, y, r in ((-HX0 - 0.35, 2.55, 0.25), (-HX0 - 0.3, -1.6, 0.2), (-1.3, -HY0 - 0.35, 0.22),
                    (0.7, -HY0 - 0.3, 0.18), (HX0 + 0.3, 1.2, 0.24), (-0.5, HY0 + 0.3, 0.22)):
        ground |= w.bush((x, y, 0), r, flowers=w.rng.choice((0, 0, 3)))
    for x, y, r in ((-HX0 - 1.1, 1.2, 0.18), (1.2, -HY0 - 0.6, 0.14)):
        ground |= w.box((x, y, r * 0.4), (r * 2.2, r * 1.7, r * 0.8), "Stone", chamfer=0.06,
                        rot=(0, 0, w.rand(0, 90)))

    # 1) walls by floors (each storey with its own crease)
    ground_floor = w.profile(ground_floor, PROFILE_GROUND)
    upper = w.profile(upper, PROFILE_UPPER)
    # 2) the drawn roof; the top of the wall follows the ridge and ends; the sag only touches gables and dormers
    w.bend_roof(roof, L, W, SAG, SADDLE, CURL)
    for v in roof:                                                          # flick: only the gable eave tips
        t_ = max(0.0, min(1.0, (abs(v.co.x) - XG) / (L / 2 - XG + 0.15)))
        v.co.z += FLICK[0 if v.co.x < 0 else 1] * t_ * t_
    w.bend_roof(upper, L, W, 0.0, SADDLE, CURL, z0=z_e, ramp=Z2 - z_e)
    w.bend_roof(upper, L, W, SAG, z0=Z2 + 0.18, ramp=0.6)
    # 3) the whole house leans, then turns so the door gable faces the street (-Y)
    everything = ground_floor | upper | roof | ground
    w.lean(everything, 0.3, apex + 1.0, LEAN[0] * w.rng.choice((-1, 1)), LEAN[1] * w.rng.choice((-1, 1)))
    w.move(everything, (0, 0, 90))
    return w.build(name, COLLECTION, pos)


if __name__ == "__main__":
    obj, result = house(globals().get("NAME", "Half_Timbered_House"))
    print(obj.name, result)
