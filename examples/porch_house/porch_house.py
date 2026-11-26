"""Backcountry porch house: a single-storey house with a front porch, built with the street-lamp method of the
object-modeling skill (walls by floors, a drawn roof, the whole building leaning at the end).

Anatomy (front -Y, base z = 0):
- packed-earth yard with a low wall, pillars with finials and a little iron gate; a path of flat stones; a low tree;
  chickens;
- a high plinth (the house sidewalk) with steps;
- a tall single-storey body, walls with a belly (profile), chunky corner pilasters, a painted dado band, two rows of
  tiles under the eave, a double door with a transom, shuttered windows (one open, with a curtain);
- a colonial barrel-tile roof with two slopes (ridge along the street), side gables with a round vent, fascia boards;
- a front porch under its own lean-to roof: big floor tiles, fat round columns, a low wall with a coping, a beam,
  rafters, rocking chairs, a bench, a water jar, hanging ferns, a lantern;
- a kitchen lean-to at the back, plank door, a wood-stove chimney puffing smoke;
- backyard: a clothesline with laundry.

Stylized, not realistic: few chunky pieces with marked chamfers, oversized accessories.

Live (Blender MCP):  p = r"<repo>/examples/porch_house/porch_house.py"
                     exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__file__": p, "__name__": "__main__"})
Background:          blender -b --factory-startup -P examples/porch_house/porch_house.py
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

COLLECTION = globals().get("COLLECTION", "Porch House")
MATS = [("Cream", "#FFF1D6"), ("Flower", "#ED719F"), ("Gold", "#FFD166"), ("Stone", "#7C7691"),
        ("Navy", "#1B1F3A"), ("Lamp", "#FF6A1F"), ("Wood", "#F8A658"), ("DarkWood", "#B36D45"),
        ("Sage", "#91AD78"), ("Iron", "#4E4A66"),
        ("DarkTeal", "#304346"), ("Concrete", "#B7AB91"), ("Dust", "#E9C398"), ("Clay", "#A85B42"),
        ("Blue", "#5AA6D6"), ("Tile", "#E27D4E"), ("Plaster", "#FFD9A6")]

# ---- numbers --------------------------------------------------------------------------------------------------------
HX, HY = 4.5, 3.0            # half width (along the street) and half depth of the body
Z_FLOOR = 0.45               # plinth (house and porch floor)
Z_WALL = 4.2                 # top of the wall (tall ceiling)
CHAMFER = 0.07
# walls by floors: floor, waist and top only; the bend is a single crease in the middle
PROFILE = [(Z_FLOOR, 1.0, 1.0), (2.3, 0.975, 0.97), (Z_WALL, 1.03, 1.035)]
ROOF = (2 * HX + 1.0, 3.65, 2.3)            # length, half width to the eave, ridge height
SAG, SADDLE, CURL = 0.15, 0.12, 0.18
# stylized, not realistic: few chunky pieces with a marked chamfer
TILE_COL, TILE_LEN = 0.56, 0.82             # barrel tiles in big pieces (half the columns and rows)
FRAME_BAND, FRAME_DEPTH = 0.18, 0.16        # door and window frame: band width and how far it juts out of the wall
FRAME_CORNER, FRAME_CHAMFER = 0.07, 0.05    # outer corner cut and edge chamfer
FLOOR_TILE = 0.72                           # porch floor: big tiles
PORCH_COLUMNS_X = [-4.35, -1.25, 1.25, 4.35]    # porch columns: 4 fat ones
YARD_PILLARS_X = [-5.9, -3.4, -0.85, 0.85, 3.4, 5.9]
TILE_MATS = ["Tile"] * 5 + ["Clay", "Wood"]
PORCH_Y = -5.75              # front of the porch plinth
PORCH_COL_Y = -5.55          # column line
PORCH_W, PORCH_ZW, PORCH_TAN = 3.0, 3.85, 0.325    # lean-to: reach (from the wall), top at the wall, slope
PORCH_L = 2 * HX + 0.6
KITCHEN = (0.6, 4.3, 5.4, 2.66)    # kitchen lean-to: x0, x1, back y, top of the wall
KITCHEN_ZW, KITCHEN_TAN, KITCHEN_W = 3.6, 0.36, 2.7
KITCHEN_PROFILE = [(Z_FLOOR, 1.0, 1.0), (1.55, 0.98, 0.975), (KITCHEN[3], 1.02, 1.025)]
LEAN = (0.16, 0.1)


# ---- pieces -----------------------------------------------------------------------------------------------------------
def window(w, width, height, open_deg=0.0, leaf="Blue", frame_mat="Cream", curtain=False):
    """Stylized window with solid shutters (no glass): chunky protruding frame with cut corners, thick cornice and
    sill, each shutter with two fat raised panels and big hinges; facing -Y, opening base at z = 0."""
    vs = set()
    W = width + 2 * FRAME_BAND
    vs |= w.box((0, 0.0, height / 2), (width + 0.06, 0.04, height + 0.06), "Navy")
    vs |= arch.frame(w, width, height, FRAME_BAND, FRAME_DEPTH, mat=frame_mat, corner=FRAME_CORNER,
                     chamfer=FRAME_CHAMFER)
    vs |= w.box((0, -0.1, height + FRAME_BAND + 0.05), (W + 0.14, 0.26, 0.11), "Concrete", chamfer=0.045,
                rot=(0, w.rand(-2, 2), 0))                                  # cornice
    vs |= w.box((0, -0.14, -FRAME_BAND - 0.055), (W + 0.2, 0.32, 0.11), "Concrete", chamfer=0.05, taper=0.94,
                rot=(0, w.rand(-2, 2), 0))                                  # sill
    lw = width / 2 - 0.01
    for sx in (-1, 1):
        f = w.box((-sx * lw / 2, 0, height / 2), (lw, 0.05, height - 0.02), leaf, chamfer=0.015)
        for zc in (0.27 * height, 0.72 * height):
            f |= w.box((-sx * lw / 2, -0.04, zc), (lw - 0.16, 0.04, height * 0.33), leaf, chamfer=0.035)   # panel
        for zc in (0.18 * height, 0.82 * height):
            f |= w.box((-sx * 0.05, -0.04, zc), (0.17, 0.03, 0.06), "Iron", chamfer=0.015)            # hinge
        if open_deg:                                                     # open: rests outside the frame
            w.move(f, (0, 0, sx * (open_deg + w.rand(-6, 6))),
                   (sx * (width / 2 + FRAME_BAND - 0.02), -FRAME_DEPTH - 0.03, 0))
        else:
            w.move(f, (0, 0, w.rand(-1, 1)), (sx * width / 2, -0.04, 0))
        vs |= f
    if curtain:                                                          # printed cotton: pink with a few big dots
        vs |= w.bar((-width / 2, -0.03, height - 0.07), (width / 2, -0.03, height - 0.07), (0.045, 0.045), "Iron",
                    chamfer=0)
        for sx in (-1, 1):
            c = w.box((0, 0, 0), (0.3, 0.04, height * 0.82), "Flower", chamfer=0.015, taper=0.78)
            for k in range(3):
                c |= w.cylinder((w.rand(-0.06, 0.06), -0.025, (k - 1) * 0.27 * height + w.rand(-0.04, 0.04)), 0.045,
                                0.025, w.rng.choice(("Gold", "Cream")), sides=6, rot=(90, 0, 0))
            w.move(c, (0, 0, sx * 6), (sx * (width / 2 - 0.17), -0.04, height * 0.55))
            vs |= c
    return vs


def double_door(w, width, height, transom, leaf="Blue", frame_mat="Cream"):
    """Stylized double door with a transom: chunky protruding frame around everything, leaves with two fat raised
    panels, a transom of a few thick bars, thick cornice, big knob and a stone threshold; facing -Y, base z = 0."""
    vs = set()
    vs |= w.box((0, 0.0, (height + transom) / 2), (width + 0.06, 0.04, height + transom + 0.06), "Navy")
    vs |= arch.frame(w, width, height + transom, FRAME_BAND, FRAME_DEPTH, mat=frame_mat, corner=FRAME_CORNER,
                     chamfer=FRAME_CHAMFER)
    for sx in (-1, 1):
        lw = width / 2 - 0.012
        f = w.box((-sx * lw / 2, 0, height / 2), (lw, 0.06, height - 0.01), leaf, chamfer=0.015)
        for zc, hh in ((0.25, 0.36), (0.72, 0.4)):
            f |= w.box((-sx * lw / 2, -0.045, zc * height), (lw - 0.16, 0.04, hh * height), leaf, chamfer=0.04)
        w.move(f, (0, w.rand(-0.8, 0.8), 0), (sx * width / 2, -0.04, 0))
        vs |= f
    vs |= w.box((0.09, -0.09, 0.48 * height), (0.09, 0.03, 0.22), "Iron", chamfer=0.02)              # plate
    vs |= w.lathe([(0, 0.03), (0.04, 0.05), (0.08, 0.055), (0.1, 0.0)], "Gold", sides=6, rot=(90, 0, 0),
                  pos=(0.09, -0.1, 0.45 * height))                                                  # knob
    vs |= w.box((0, -0.04, height + 0.05), (width + 0.02, 0.1, 0.1), frame_mat, chamfer=0.02)         # transom rail
    for k in (1, 2):                                                                                # transom bars
        vs |= w.box((-width / 2 + k * width / 3, -0.03, height + transom / 2 + 0.05), (0.07, 0.06, transom - 0.1),
                    leaf, chamfer=0.015)
    vs |= w.box((0, -0.15, height + transom + FRAME_BAND + 0.06), (width + 2 * FRAME_BAND + 0.18, 0.3, 0.12),
                "Concrete", chamfer=0.05, rot=(0, w.rand(-1.5, 1.5), 0))                           # cornice
    vs |= w.box((0, -0.16, 0.04), (width + 2 * FRAME_BAND + 0.12, 0.3, 0.08), "Stone", chamfer=0.04)  # threshold
    return vs


def barrel_tile_roof(w, length, W, H, mats, deck=0.08, eave_mat="DarkWood", slopes=(-1, 1), ridge=True):
    """Barrel-tile slopes (wide low pan tiles, a narrow cap on top, tapering upward). Ridge along X at z = H, eaves at
    y = +-W, z = 0. slopes=(-1,) or (1,) = a lean-to (front only or back only)."""
    L2 = length / 2
    a = math.atan2(H, W)
    S = math.hypot(W, H)
    tl = TILE_LEN
    vs = set()
    ncol = max(2, round(length / TILE_COL))
    p = length / ncol
    for s in slopes:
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
                if c_ < ncol:                                        # pan: wide thick plate
                    tv = w.box((0, 0, 0), (p * 0.8, tl * w.rand(0.96, 1.04), 0.05), w.rng.choice(mats),
                               chamfer=0.03, rot=(w.rand(3, 6), w.rand(-2, 2), w.rand(-2, 2)))
                    cc = Vector((0, 0, H)) + d * v_pos + n * 0.05 + Vector(((u + p / 2) * s, 0, 0))
                    for v in tv:
                        v.co = base @ v.co + cc
                    vs |= tv
                tv, _, _ = w.tower([(-tl / 2, 0.2, 0.06, 0.14), (tl / 2, 0.26, 0.07, 0.17)], w.rng.choice(mats),
                                   rot=(-90 + w.rand(4, 7), w.rand(-3, 3), w.rand(-3, 3)))     # fat cap
                cc = Vector((0, 0, H)) + d * (v_pos - 0.03) + n * 0.15 + Vector((u * s, 0, 0))
                for v in tv:
                    v.co = base @ v.co + cc
                vs |= tv
            v_pos -= tl * 0.72
    if ridge:
        vs |= w.box((0, 0, H + 0.1), (length + 0.06, 0.5, 0.14), "Cream", chamfer=0.05,
                    segments=round(length / 0.4))                                                 # mortar bed
        u = -L2 - 0.03
        while u < L2:
            tw = 0.7 * w.rand(0.92, 1.05)
            tv, _, _ = w.tower([(-tw / 2, 0.24, 0.07, 0.4), (tw / 2, 0.27, 0.08, 0.45)], w.rng.choice(mats),
                               rot=(w.rand(-3, 3), 90 + w.rand(-4, 4), 0), pos=(u + tw / 2, 0, H + 0.26))
            vs |= tv
            u += tw * 0.85
    else:                                                            # lean-to: mortar flashing against the wall
        vs |= w.box((0, 0, H + 0.08), (length + 0.04, 0.4, 0.18), "Cream", chamfer=0.05,
                    segments=round(length / 0.4))
    return vs


def rafter(w, x, y0, y1, ztop, tan, section=(0.07, 0.1), mat="DarkWood"):
    """Segmented rafter under a slope going down from y0 to y1 (rafter top at ztop(y)); it bends with the tiles."""
    ang = math.atan(tan)
    lc = abs(y0 - y1) / math.cos(ang)
    v = w.box((0, 0, 0), (lc, section[0], section[1]), mat, chamfer=0.01, segments=8)
    s = 1 if y1 < y0 else -1
    w.move(v, (0, 0, -90 * s))
    ym = (y0 + y1) / 2
    return w.move(v, (math.degrees(ang) * s, w.rand(-1, 1), 0), (x, ym, ztop(ym) - section[1] / 2))


def hoop(w, center, r, thickness, mat, sides=8):
    """Upright hoop with a square section, facing -Y: 4 rings of n sides bridged all around."""
    m = w.mark()
    t = thickness
    loops = [rings.polygon(w.bm, -t / 2, r + t / 2, sides), rings.polygon(w.bm, t / 2, r + t / 2, sides),
             rings.polygon(w.bm, t / 2, r - t / 2, sides), rings.polygon(w.bm, -t / 2, r - t / 2, sides)]
    for X, Y in zip(loops, loops[1:] + loops[:1]):
        rings.bridge(w.bm, X, Y)
    vs, fs = w.since(m)
    w.paint(fs, mat)
    return w.move(vs, (90, 0, 0), center)


def round_frame(w, r_in, r_out, depth, chamfer, mat, sides=10):
    """Chunky round frame jutting out of the wall (round vent): chamfered outer edge and mouth; facing -Y, centered
    at the origin. Six rings of n sides bridged all around, like the window frames."""
    m = w.mark()
    loops = [rings.polygon(w.bm, 0.0, r_out, sides), rings.polygon(w.bm, depth - chamfer, r_out, sides),
             rings.polygon(w.bm, depth, r_out - chamfer, sides), rings.polygon(w.bm, depth, r_in + chamfer, sides),
             rings.polygon(w.bm, depth - chamfer, r_in, sides), rings.polygon(w.bm, 0.0, r_in, sides)]
    for X, Y in zip(loops, loops[1:] + loops[:1]):
        rings.bridge(w.bm, X, Y)
    vs, fs = w.since(m)
    w.paint(fs, mat)
    return w.move(vs, (90, 0, 0))


def yard_gate(w, width, height, mat="Iron"):
    """Stylized little yard gate: chunky frame, 3 thick bars that pass the frame as big spear tips, a middle rail
    with two hoops under it, a big latch (plane y = 0, base z = 0)."""
    vs = set()
    q = 0.08
    x0, x1 = -width / 2 + q / 2, width / 2 - q / 2
    for z in (q / 2 + 0.06, height - q / 2):
        vs |= w.bar((x0 + 0.006, 0, z), (x1 - 0.006, 0, z), (q, q), mat, chamfer=0.0)
    for x in (x0, x1):
        vs |= w.bar((x, 0, 0.0), (x, 0, height + 0.06), (q, q), mat, chamfer=0.0)
        vs |= w.lathe([(0, 0.07), (0.07, 0.07), (0.12, 0.0)], "Gold", sides=6, pos=(x, 0, height + 0.06))   # knob
    zm = height * 0.5
    vs |= w.bar((x0 + 0.006, 0, zm), (x1 - 0.006, 0, zm), (0.06, 0.06), mat, chamfer=0.0)
    for k in (1, 2, 3):
        x = x0 + k * (x1 - x0) / 4
        vs |= w.bar((x, 0, q + 0.06), (x, 0, height + 0.14), (0.06, 0.06), mat, chamfer=0.0)
        vs |= w.lathe([(0, 0.075), (0.06, 0.09), (0.2, 0.0)], mat, sides=4, ring_turn=45,
                      pos=(x, 0, height + 0.14))                                                 # spear tip
    for t in (0.375, 0.625):                                                                    # hoops
        vs |= hoop(w, (x0 + (x1 - x0) * t, -0.005, (q + 0.06 + zm) / 2), 0.09, 0.045, mat)
    vs |= w.box((x1 - 0.12, -0.07, zm + 0.12), (0.22, 0.05, 0.08), "Gold", chamfer=0.025)        # latch
    return vs


def column(w, hc):
    """Fat stylized round column: tall plinth with cut corners, stepped base, a bellied shaft tapering at the top, a
    thick collar, a flaring capital and a square abacus (base z = 0)."""
    vs = w.box((0, 0, 0.09), (0.5, 0.5, 0.18), "Cream", chamfer=0.06, rot=(0, 0, w.rand(-3, 3)))
    vs |= w.lathe([(0.18, 0.22), (0.27, 0.22), (0.27, 0.17), (0.9, 0.18), (hc - 0.38, 0.135),
                   (hc - 0.38, 0.17), (hc - 0.28, 0.17), (hc - 0.28, 0.13), (hc - 0.2, 0.2), (hc - 0.13, 0.23)],
                  "Cream", sides=8, ring_turn=w.rand(0, 40))
    vs |= w.box((0, 0, hc - 0.065), (0.5, 0.5, 0.13), "Cream", chamfer=0.06, rot=(0, 0, w.rand(-3, 3)))
    return vs


def rocking_chair(w):
    """Stylized rocking chair: thick wood, wide armrests that stick out at the front, a cushion-like woven seat and
    back (facing -Y, base z = 0)."""
    vs = set()
    for sx in (-1, 1):
        x = sx * 0.26
        vs |= w.tube([(x, y, 0.045 + 0.45 * (y - 0.02) ** 2) for y in (-0.46, -0.3, -0.15, 0.0, 0.15, 0.3, 0.46)], 0.04,
                     "DarkWood", sides=4)
        vs |= w.bar((x, -0.2, 0.06), (x, -0.18, 0.43), (0.065, 0.065), "DarkWood", chamfer=0.015)
        vs |= w.bar((x, 0.2, 0.06), (x, 0.22, 0.43), (0.065, 0.065), "DarkWood", chamfer=0.015)
        vs |= w.bar((x, 0.22, 0.43), (x * 0.92, 0.36, 1.06), (0.065, 0.065), "DarkWood", chamfer=0.015)
        vs |= w.box((x * 1.08, -0.04, 0.65), (0.12, 0.6, 0.06), "DarkWood", chamfer=0.03)              # armrest
        vs |= w.bar((x * 1.08, -0.24, 0.44), (x * 1.08, -0.24, 0.62), (0.05, 0.05), "DarkWood", chamfer=0.0)
    vs |= w.box((0, 0, 0.45), (0.5, 0.48, 0.08), "Gold", chamfer=0.04)
    vs |= w.box((0, 0.29, 0.76), (0.44, 0.06, 0.5), "Gold", chamfer=0.04, rot=(-12, 0, 0))
    vs |= w.box((0, 0.37, 1.06), (0.6, 0.09, 0.1), "DarkWood", chamfer=0.03, rot=(-12, 0, 0))
    return vs


def water_jar(w):
    """Clay water jar on a wooden tripod, with a lid and a mug."""
    vs = set()
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        vs |= w.bar((0.3 * math.cos(a), 0.3 * math.sin(a), 0), (0.17 * math.cos(a), 0.17 * math.sin(a), 0.75),
                    (0.045, 0.045), "DarkWood")
    vs |= w.cylinder((0, 0, 0.77), 0.25, 0.05, "DarkWood", sides=8)
    vs |= w.lathe([(0.0, 0.12), (0.12, 0.22), (0.28, 0.26), (0.42, 0.18), (0.48, 0.1), (0.52, 0.125),
                   (0.55, 0.12)], "Tile", sides=10, pos=(0, 0, 0.79))
    vs |= w.cylinder((0, 0, 1.36), 0.15, 0.04, "Wood", sides=8)
    vs |= w.lathe([(0, 0.05), (0.1, 0.055), (0.1, 0.0)], "Stone", sides=8, pos=(0.04, 0.02, 1.38))
    vs |= w.tube([(0.09, 0.02, 1.41), (0.13, 0.02, 1.43), (0.13, 0.02, 1.46), (0.09, 0.02, 1.47)], 0.01, "Stone",
                 sides=4)
    return vs


def hanging_fern(w):
    """Hanging fern pot, stylized and bigger than real: thick cords with a hook, a fat pot with a band and a fern of
    big leaves that rise and droop over the rim (top of the cord at z = 0)."""
    vs = set()
    zv = -0.66
    vs |= w.lathe([(-0.06, 0.0), (0.0, 0.05), (0.06, 0.0)], "Iron", sides=6)                        # hook
    for k in range(3):
        a = 2 * math.pi * k / 3
        vs |= w.tube([(0, 0, -0.03), (0.19 * math.cos(a), 0.19 * math.sin(a), zv + 0.22)], 0.016, "Cream", sides=4)
    vs |= w.lathe([(0, 0.1), (0.14, 0.19), (0.2, 0.21), (0.24, 0.21), (0.24, 0.18), (0.2, 0.17)],
                  "DarkWood", sides=8, pos=(0, 0, zv))
    vs |= w.lathe([(0.07, 0.143), (0.12, 0.177)], "Cream", sides=8, pos=(0, 0, zv))                 # band
    a0 = w.rand(0, 6.28)
    for k in range(7):
        heading = a0 + 2 * math.pi * k / 7 + w.rand(-0.2, 0.2)
        out = Vector((math.cos(heading), math.sin(heading), 0))
        b = Vector((0, 0, zv + 0.24)) + out * 0.08
        tall = k % 2 == 0
        vs |= arch.big_leaf(w, b, heading, math.radians(w.rand(35, 50) if tall else w.rand(5, 18)),
                            w.rand(0.42, 0.52), w.rand(0.15, 0.19), droop=w.rand(0.9, 1.2))
    return vs


def lantern(w, scale=1.3):
    """Hanging lantern, a caricature (bigger than real): thick rod, a rosette on the ceiling, a wide-brimmed hat, a
    bulging hexagonal glass that glows, thick ribs and a gold knob below (top of the rod at z = 0)."""
    vs = w.lathe([(-0.05, 0.0), (-0.03, 0.08), (0.0, 0.08)], "Iron", sides=6)                       # rosette
    vs |= w.bar((0, 0, -0.03), (0, 0, -0.32), (0.04, 0.04), "Iron", chamfer=0.01)
    vs |= w.lathe([(-0.49, 0.14), (-0.47, 0.2), (-0.43, 0.2), (-0.36, 0.06), (-0.32, 0.0)], "Iron", sides=6)
    vs |= w.lathe([(-0.72, 0.1), (-0.6, 0.155), (-0.49, 0.13)], "Lamp", sides=6)                    # glass
    for k in range(6):
        a = math.radians(30 + 60 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        pts = [tuple(d * r + Vector((0, 0, z))) for z, r in ((-0.49, 0.135), (-0.6, 0.162), (-0.72, 0.105))]
        vs |= w.tube(pts, 0.016, "Iron", sides=4)
    vs |= w.lathe([(-0.9, 0.0), (-0.82, 0.05), (-0.77, 0.12), (-0.72, 0.12)], "Iron", sides=6)
    vs |= w.lathe([(-0.98, 0.0), (-0.93, 0.045), (-0.88, 0.0)], "Gold", sides=6)                   # knob
    for v in vs:
        v.co *= scale
    return vs


def chicken(w):
    """Backyard chicken (facing +X, base z = 0)."""
    vs = w.lathe([(-0.17, 0.0), (-0.12, 0.09), (0.0, 0.125), (0.1, 0.1), (0.16, 0.0)], "Cream", sides=6,
                 rot=(0, 90, 0), pos=(0, 0, 0.22))
    vs |= w.box((-0.17, 0, 0.34), (0.07, 0.1, 0.2), "Cream", rot=(0, -25, 0), taper=0.6)                 # tail
    vs |= w.lathe([(-0.07, 0.0), (-0.04, 0.06), (0.03, 0.055), (0.06, 0.0)], "Cream", sides=6,
                  pos=(0.15, 0, 0.36))                                                                # head
    vs |= w.box((0.15, 0, 0.44), (0.08, 0.02, 0.05), "Flower", chamfer=0.008)                          # comb
    vs |= w.box((0.19, 0, 0.31), (0.02, 0.015, 0.045), "Flower")                                       # wattle
    vs |= w.lathe([(0, 0.022), (0.05, 0.0)], "Gold", sides=4, rot=(0, 90, 0), pos=(0.2, 0, 0.36))      # beak
    for sy in (-1, 1):
        vs |= w.bar((0.0, sy * 0.04, 0.0), (-0.01, sy * 0.04, 0.13), (0.016, 0.016), "Gold", chamfer=0.0)
        vs |= w.box((0.03, sy * 0.04, 0.005), (0.08, 0.04, 0.01), "Gold")
    return vs


def yard_tree(w, x, y):
    """Low, wide backcountry tree: crooked trunk, limbs and a crown of squashed blobs."""
    vs = w.tube([(x, y, 0.0), (x + 0.08, y, 0.6), (x - 0.08, y + 0.06, 1.2), (x + 0.04, y - 0.04, 1.55)], 0.17,
                "DarkWood", sides=7, smooth=2)
    crowns = [(x + 0.9, y + 0.3, 2.3, 0.85), (x - 0.85, y - 0.2, 2.25, 0.9), (x + 0.1, y - 0.7, 2.45, 0.8),
              (x - 0.1, y + 0.5, 2.4, 0.8), (x, y, 2.85, 0.95)]
    for cx, cy, cz, r in crowns:
        vs |= w.tube([(x + 0.04, y - 0.04, 1.5), ((x + cx) / 2, (y + cy) / 2, (1.5 + cz) / 2 + 0.1), (cx, cy, cz - 0.3)],
                     0.08, "DarkWood", sides=5, smooth=2)
        vs |= w.bush((cx, cy, cz - r * 0.5), r, squash=0.55, flowers=w.rng.choice((0, 0, 3)), flower_mat="Cream")
    return vs


def mount(w, vs, side, u, z, plane, wobble=1.6):
    """Sets a piece (built facing -Y) on a wall: F front, B back, R side +X, L side -X."""
    g = w.rand(-wobble, wobble)
    rot = {"F": (0, g, 0), "B": (0, g, 180), "R": (0, g, 90), "L": (0, g, -90)}[side]
    pos = (u, plane, z) if side in "FB" else (plane, u, z)
    return w.move(vs, rot, pos)


# ---- the house --------------------------------------------------------------------------------------------------------
def porch_house(name="Porch_House", pos=(0, 0, 0), seed=23):
    w = Workshop(MATS, seed)
    wall, roof, porch, kitchen, kitchen_roof, ground = set(), set(), set(), set(), set(), set()
    ZF, ZW = Z_FLOOR, Z_WALL

    # == body ==
    wall |= w.box((0, 0, (ZF + ZW) / 2 - 0.02), (2 * HX, 2 * HY, ZW - ZF + 0.04), "Plaster", chamfer=CHAMFER)
    for sx in (-1, 1):                                                     # corner pilasters
        for sy in (-1, 1):
            wall |= w.box((sx * (HX - 0.08), sy * (HY - 0.08), (ZF + ZW) / 2), (0.4, 0.4, ZW - ZF), "Cream",
                          chamfer=0.08, rot=(0, w.rand(-0.6, 0.6), 0))     # fat pilasters
    for s in (-1, 1):                                                      # dado band with a protruding cap
        for length, turn, (bx, by) in ((2 * HX, 0, (0, s * HY)), (2 * HY, -90, (s * HX, 0))):
            v = w.box((0, s * 0.02, ZF + 0.3), (length - 0.6, 0.05, 0.6), "Blue", segments=4)
            v |= w.box((0, s * 0.04, ZF + 0.635), (length - 0.62, 0.1, 0.07), "Blue", chamfer=0.035, segments=4)
            wall |= w.move(v, (0, 0, turn), (bx, by, 0))
    for s in (-1, 1):                                                      # eave course: 2 rows of big tiles
        for r in range(2):
            x = -HX + 0.2
            while x < HX - 0.45:
                tw = 0.44 * w.rand(0.95, 1.05)
                wall |= w.box((x + tw / 2, s * (HY + 0.13 - r * 0.07), ZW - 0.1 - r * 0.2),
                              (tw - 0.04, 0.26 - r * 0.08, 0.15), "Tile", chamfer=0.045,
                              rot=(w.rand(-3, 3), w.rand(-2, 2), 0))
                x += tw
    v = double_door(w, 1.3, 2.5, 0.45)
    wall |= mount(w, v, "F", 0.0, ZF, -HY, wobble=0.8)
    v = window(w, 1.1, 1.6, open_deg=72, curtain=True)
    wall |= mount(w, v, "F", -2.6, ZF + 1.0, -HY)
    v = window(w, 1.1, 1.6)
    wall |= mount(w, v, "F", 2.6, ZF + 1.0, -HY)
    v = window(w, 1.0, 1.5)
    wall |= mount(w, v, "R", 0.6, ZF + 1.05, HX)
    for y in (-0.9, 1.5):
        v = window(w, 1.0, 1.5, open_deg=(80 if y > 0 else 0))
        wall |= mount(w, v, "L", y, ZF + 1.05, -HX)
    v = window(w, 1.0, 1.4)
    wall |= mount(w, v, "B", -2.4, ZF + 1.1, HY)

    # == barrel-tile roof and gables ==
    L, W, H = ROOF
    a = math.atan2(H, W)
    deck = 0.08
    fy_top = PROFILE[-1][2]
    hy_mouth = HY * fy_top + 0.05
    z_e = ZW + deck / math.cos(a) - H * (1 - hy_mouth / W) + SAG * math.sin(math.pi * hy_mouth / W)
    plane = lambda y: z_e + H * (1 - abs(y) / W)                     # noqa: E731
    apex = plane(0) - deck / math.cos(a)
    t = barrel_tile_roof(w, L, W, H, TILE_MATS, deck=deck)
    roof |= w.move(t, pos=(0, 0, z_e))
    zb, nv = ZW - 0.02, 8
    yb = W * (1 - (ZW + deck / math.cos(a) - z_e) / H) / fy_top    # the profile widens y by fy_top: build narrower
    pts = [(-yb, zb), (yb, zb)] + [(yb * (1 - k / nv), zb + (apex - zb) * k / nv) for k in range(1, nv + 1)]
    pts += [(-yb * k / nv, zb + (apex - zb) * (1 - k / nv)) for k in range(1, nv)]
    for s in (-1, 1):
        x0, x1 = sorted((s * (HX - 0.14), s * HX))
        wall |= w.prism(pts, x0, x1, "Plaster")                            # gable
        xo = s * (HX + 0.01)
        zo = ZW + 0.8
        v = round_frame(w, 0.27, 0.47, 0.16, 0.05, "Cream")                # round vent: chunky chamfered frame
        v |= w.cylinder((0, -0.01, 0), 0.29, 0.04, "Navy", sides=10, rot=(90, 0, 0))
        v |= w.bar((-0.29, -0.06, 0), (0.29, -0.06, 0), (0.07, 0.07), "Blue", chamfer=0.015)
        v |= w.bar((0, -0.06, -0.29), (0, -0.06, -0.036), (0.07, 0.07), "Blue", chamfer=0.015)
        v |= w.bar((0, -0.06, 0.036), (0, -0.06, 0.29), (0.07, 0.07), "Blue", chamfer=0.015)
        wall |= w.move(v, (0, 0, 90 * s), (xo, 0, zo))
        xb = s * (L / 2 + 0.01)                                            # fat segmented fascia boards
        for sy in (-1, 1):
            p0, p1 = Vector((xb, sy * (W + 0.05), z_e - 0.14)), Vector((xb, 0, plane(0) + 0.03))
            for k in range(8):
                roof |= w.bar(p0.lerp(p1, k / 8), p0.lerp(p1, (k + 1) / 8), (0.1, 0.27), "Cream", chamfer=0.0,
                              extra=-0.004)

    # == porch ==
    zt = lambda y: PORCH_ZW - (-HY - y) * PORCH_TAN                      # noqa: E731  (top of the lean-to deck)
    porch_h = PORCH_W * PORCH_TAN
    t = barrel_tile_roof(w, PORCH_L, PORCH_W, porch_h, TILE_MATS, deck=deck, slopes=(-1,), ridge=False)
    porch |= w.move(t, pos=(0, -HY, PORCH_ZW - porch_h))
    for k in range(9):                                                     # rafters: few and fat
        x = -PORCH_L / 2 + 0.15 + k * (PORCH_L - 0.3) / 8
        porch |= rafter(w, x, -HY - 0.02, -HY - PORCH_W + 0.1, lambda y: zt(y) - deck, PORCH_TAN, section=(0.11, 0.15))
    zbeam = zt(PORCH_COL_Y) - deck - 0.15
    porch |= w.box((0, PORCH_COL_Y, zbeam), (PORCH_L - 0.1, 0.3, 0.3), "DarkWood", chamfer=0.06, segments=16,
                   rot=(0, w.rand(-0.5, 0.5), 0))                          # fat beam
    for x in PORCH_COLUMNS_X:
        v = column(w, zbeam - 0.15 - ZF)
        porch |= w.move(v, (w.rand(-1.2, 1.2), w.rand(-1.2, 1.2), 0), (x, PORCH_COL_Y, ZF))
    cols = PORCH_COLUMNS_X
    for x0, x1 in ((cols[0], cols[1]), (cols[2], cols[3])):              # low wall with a fat coping
        porch |= w.box(((x0 + x1) / 2, PORCH_COL_Y, ZF + 0.27), (x1 - x0 - 0.3, 0.24, 0.54), "Plaster", segments=4)
        porch |= w.box(((x0 + x1) / 2, PORCH_COL_Y, ZF + 0.59), (x1 - x0 - 0.22, 0.4, 0.1), "Concrete",
                       chamfer=0.045, segments=4, rot=(0, w.rand(-0.8, 0.8), 0))
    for s in (-1, 1):
        yc = (PORCH_COL_Y + 0.25 - HY) / 2
        porch |= w.box((s * 4.35, yc, ZF + 0.27), (0.24, -HY - PORCH_COL_Y - 0.25, 0.54), "Plaster")
        porch |= w.box((s * 4.35, yc, ZF + 0.59), (0.4, -HY - PORCH_COL_Y - 0.18, 0.1), "Concrete", chamfer=0.045)
    # floor of big checkered tiles with cut corners, each one a little crooked
    nx, ny = round(2 * 4.6 / FLOOR_TILE), round((-HY - PORCH_Y) / FLOOR_TILE)
    for i in range(nx):
        for j in range(ny):
            porch |= w.box((-4.6 + (i + 0.5) * 2 * 4.6 / nx, PORCH_Y + (j + 0.5) * (-HY - PORCH_Y) / ny, ZF + 0.015),
                           (2 * 4.6 / nx - 0.035, (-HY - PORCH_Y) / ny - 0.035, 0.035),
                           "Tile" if (i + j) % 2 else "Cream", chamfer=0.06, rot=(0, 0, w.rand(-1.5, 1.5)))
    # furniture and small things
    for (x, y, g) in ((1.9, -4.5, 8), (3.3, -4.35, -14)):
        porch |= w.move(rocking_chair(w), (0, 0, g), (x, y, ZF + 0.03))
    v = arch.bench(w, 1.5)
    porch |= w.move(v, (0, 0, w.rand(-3, 3)), (-2.6, -HY - 0.5, ZF + 0.03))
    v = water_jar(w)
    for p_ in v:
        p_.co *= 1.2                                                       # caricature: bigger than real
    porch |= w.move(v, (0, 0, w.rand(0, 60)), (-3.95, -3.55, ZF + 0.03))
    for x in (-2.8, 2.8):                                                  # two big hanging ferns
        v = hanging_fern(w)
        for p_ in v:
            p_.co *= 1.2
        porch |= w.move(v, (0, 0, w.rand(0, 90)), (x, PORCH_COL_Y, zbeam - 0.15))
    ly = -4.3                                                              # caricature lantern on the ceiling
    porch |= w.move(lantern(w), (0, 0, w.rand(0, 30)), (0.0, ly, zt(ly) - deck))

    # == kitchen lean-to ==
    px0, px1, py1, pz = KITCHEN
    pcx, pcy = (px0 + px1) / 2, (HY - 0.1 + py1) / 2
    kitchen |= w.box((pcx, pcy, (ZF + pz) / 2 - 0.02), (px1 - px0, py1 - HY + 0.1, pz - ZF + 0.04), "Plaster",
                     chamfer=0.05)
    kitchen |= w.box((pcx, py1 + 0.012, ZF + 0.3), (px1 - px0 - 0.3, 0.03, 0.6), "Blue")
    ztk = lambda y: KITCHEN_ZW - (y - HY) * KITCHEN_TAN                  # noqa: E731
    for x in (px0, px1):                                                   # lean-to side gables
        tri = [(HY - 0.1, pz - 0.02), (py1, pz - 0.02), (HY - 0.1, ztk(HY - 0.1) - deck - 0.01)]
        x0, x1 = sorted((x, x + (0.12 if x == px0 else -0.12)))
        kitchen |= w.prism(tri, x0, x1, "Plaster")
    v = arch.door(w, 0.85, 2.0, small_window=False)
    kitchen |= mount(w, v, "R", 4.4, ZF, px1, wobble=1.0)
    v = window(w, 0.7, 0.8)
    kitchen |= mount(w, v, "B", 1.6, ZF + 1.1, py1)
    t = barrel_tile_roof(w, px1 - px0 + 0.6, KITCHEN_W, KITCHEN_W * KITCHEN_TAN, TILE_MATS, deck=deck, slopes=(1,),
                         ridge=False)
    kitchen_roof |= w.move(t, pos=(pcx, HY, KITCHEN_ZW - KITCHEN_W * KITCHEN_TAN))
    v = arch.chimney(w, 0.62, 2.3, 4.35)
    kitchen_roof |= w.move(v, pos=(3.55, 4.75, 0))
    for k, (dx, dy, dz, r) in enumerate(((0.0, 0.0, 4.95, 0.2), (-0.2, -0.1, 5.35, 0.27), (-0.5, -0.25, 5.85, 0.34))):
        kitchen_roof |= w.bush((3.5 + dx, 4.7 + dy, dz), r, mat="Cream", squash=0.8)      # smoke
    kitchen |= w.box((px1 + 0.35, 4.4, 0.15), (0.5, 1.1, 0.3), "Concrete", chamfer=0.04)        # step

    # == ground: plinth, steps, yard, wall, gate, path, tree, chickens, clothesline ==
    ground |= w.box((0, (PORCH_Y + HY + 0.15) / 2, ZF / 2), (2 * 4.65, HY + 0.15 - PORCH_Y, ZF), "Concrete",
                    chamfer=0.06)
    ground |= w.box((pcx, (HY + py1 + 0.1) / 2, ZF / 2), (px1 - px0 + 0.1, py1 + 0.1 - HY, ZF), "Concrete",
                    chamfer=0.04)
    for k in range(2):
        ground |= w.box((0, PORCH_Y - 0.15 - 0.3 * k, (ZF - 0.15 * (k + 1)) / 2), (2.0 + 0.2 * k, 0.32,
                        ZF - 0.15 * (k + 1)), "Concrete", chamfer=0.04, rot=(0, 0, w.rand(-2, 2)))
    ground |= w.box((0, -1.1, 0.02), (12.0, 15.2, 0.04), "Dust", chamfer=0.2)
    ym = -8.4
    for x0, x1 in ((-5.9, -0.85), (0.85, 5.9)):                             # yard wall with a fat coping
        ground |= w.box(((x0 + x1) / 2, ym, 0.46), (x1 - x0, 0.22, 0.9), "Plaster", segments=6)
        ground |= w.box(((x0 + x1) / 2, ym, 0.96), (x1 - x0 + 0.04, 0.38, 0.12), "Concrete", chamfer=0.045,
                        segments=6, rot=(0, w.rand(-0.6, 0.6), 0))
    for s in (-1, 1):
        ground |= w.box((s * 5.9, (ym + -6.4) / 2, 0.46), (0.22, -6.4 - ym, 0.9), "Plaster")
        ground |= w.box((s * 5.9, (ym + -6.4) / 2, 0.96), (0.38, -6.4 - ym + 0.04, 0.12), "Concrete",
                        chamfer=0.045)
    for x in YARD_PILLARS_X:                                                # fat pillars with a wide cap
        ground |= w.box((x, ym, 0.62), (0.46, 0.46, 1.24), "Plaster", chamfer=0.06, rot=(0, 0, w.rand(-2, 2)))
        ground |= w.box((x, ym, 1.3), (0.6, 0.6, 0.12), "Concrete", chamfer=0.07, rot=(0, 0, w.rand(-3, 3)))
        if abs(x) < 1:                                                      # big finials at the gate
            ground |= w.lathe([(0, 0.1), (0.06, 0.18), (0.24, 0.19), (0.36, 0.09), (0.44, 0.0)], "Cream",
                              sides=8, pos=(x, ym, 1.36))
    v = yard_gate(w, 1.24, 0.95)
    ground |= w.move(v, (0, 0, 14), (0.0, ym, 0.04))
    y = ym + 0.45
    while y < PORCH_Y - 0.9:                                                 # path of a few big stones
        ground |= w.box((w.rand(-0.12, 0.12), y, 0.05), (0.72 * w.rand(0.85, 1.15), 0.44 * w.rand(0.85, 1.1), 0.07),
                        "Stone", chamfer=0.09, rot=(0, 0, w.rand(-15, 15)))
        y += 0.62
    ground |= yard_tree(w, -3.7, -7.4)
    for x, y, g in ((2.8, -7.2, 30), (3.7, -6.8, -60), (-2.2, 5.7, 120)):
        v = chicken(w)
        for p_ in v:
            p_.co *= 1.25                                                   # caricatures
        ground |= w.move(v, (0, 0, g), (x, y, 0.04))
    for x, y, r in ((5.2, -7.6, 0.35), (-5.2, -7.8, 0.3), (5.3, 2.0, 0.3), (-5.2, 4.8, 0.32)):
        ground |= w.bush((x, y, 0.04), r, flowers=w.rng.choice((0, 3)))
    for x in (-4.6, -1.0):                                                   # clothesline: fat forked posts
        xt = x + w.rand(-0.05, 0.05)
        ground |= w.bar((x, 5.6, 0.0), (xt, 5.6, 1.95), (0.12, 0.12), "DarkWood", chamfer=0.03)
        for sx in (-1, 1):
            ground |= w.bar((xt, 5.6, 1.9), (xt + sx * 0.12, 5.6, 2.12), (0.06, 0.06), "DarkWood", chamfer=0.0)
    line = [(-4.6 + 3.6 * k / 8, 5.6, 1.95 - 0.18 * 4 * (k / 8) * (1 - k / 8)) for k in range(9)]
    ground |= w.tube(line, 0.02, "Iron", sides=4)
    laundry = [(0.55, 0.6, "Flower"), (0.4, 0.5, "Blue"), (0.85, 0.7, "Cream"), (0.35, 0.45, "Gold"),
               (0.45, 0.55, "Sage")]
    x = -4.35
    for lw, lh, m in laundry:
        k = (x + lw / 2 + 4.6) / 3.6
        zf = 1.97 - 0.18 * 4 * k * (1 - k)
        ground |= w.box((x + lw / 2, 5.6, zf - lh / 2), (lw, 0.05, lh), m, chamfer=0.02,
                        rot=(w.rand(-4, 4), w.rand(-3, 3), w.rand(-4, 4)))
        x += lw + 0.12

    # 1) walls by floors
    wall = w.profile(wall, PROFILE)
    kitchen = w.profile(kitchen, KITCHEN_PROFILE, center=(pcx, pcy))
    # 2) drawn roof; the top of the wall follows the ridge and the ends; the sag only takes the gable
    w.bend_roof(roof, L, W, SAG, SADDLE, CURL)
    w.bend_roof(wall, L, W, 0.0, SADDLE, CURL, z0=z_e, ramp=ZW - z_e)
    w.bend_roof(wall, L, W, SAG, z0=ZW + 0.18, ramp=0.6)
    # 3) lean-to roofs: porch (beam and column tops follow) and kitchen
    w.bend_roof(porch, PORCH_L, PORCH_W, 0.08, 0.0, 0.1, z0=2.35, ramp=0.4, center=(0.0, -HY))
    w.bend_roof(kitchen_roof, px1 - px0 + 0.6, KITCHEN_W, 0.06, 0.0, 0.06, z0=2.6, ramp=0.3, center=(pcx, HY))
    # 4) the whole house leans
    everything = wall | roof | porch | kitchen | kitchen_roof | ground
    w.lean(everything, ZF, apex + 1.0, LEAN[0] * w.rng.choice((-1, 1)), LEAN[1] * w.rng.choice((-1, 1)))
    return w.build(name, COLLECTION, pos)


if __name__ == "__main__":
    obj, r = porch_house(globals().get("NAME", "Porch_House"))
    print(obj.name, r)
