"""Juazeiro, a toy low-poly tree of the Brazilian backcountry (Ziziphus joazeiro): the evergreen shade of the dry
forest. Short, thick trunk that opens low into twisted limbs, a wide closed crown, and clusters of small yellow fruits.

Built with the vegetation-modeling skill. Each tree is a function that builds the piece around the origin; build() lays
every tree of TREES side by side (x growing) in the collection COLLECTION. Each tree becomes two objects: the tree
(Tree_<Name>, sways in the wind) and its ground (Ground_<Name>: fallen leaves, fruits, grass, rocks; stays still).

Built in stages (STAGE): 1 trunk, 2 limbs, 3 crown, 4 fruit clusters, 5 ground. The crown is, by default, a set of
canopy anchors (empties <tree>_Canopy<n>: position = blob center, scale = blob radius) that an engine foliage system can
fill; CANOPY = "leaves" models the leaf blobs instead.

Live (Blender MCP):  p = r"<repo>/examples/juazeiro_tree/juazeiro_tree.py"
                     exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
                          {"__file__": p, "__name__": "__main__", "STAGE": 3})
Background:          blender -b --factory-startup -P examples/juazeiro_tree/juazeiro_tree.py
"""
import importlib
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "vegetation-modeling",
                                "scripts"))
import rings as R  # noqa: E402
import workshop as W  # noqa: E402
import plants as P  # noqa: E402

importlib.reload(R)
importlib.reload(W)
importlib.reload(P)

COLLECTION = globals().get("COLLECTION", "Backcountry Trees")
STAGE = globals().get("STAGE", 5)                 # build up to this stage (1..5)
PREVIEW = globals().get("PREVIEW", False)         # True: adds a flat preview ground under the row (renders only)
MATS = [("Bark", "#B36D45"),
        ("BarkLight", "#B07B5B"), ("BarkDark", "#5E3A2E"),
        ("LeafShadow", "#3B6447"), ("Leaf", "#5F8F4E"), ("LeafLight", "#93B850"), ("LeafDry", "#D6B350"),
        ("LeafFallen", "#B9773F"), ("Fruit", "#FFD166"), ("FruitRipe", "#F59A3C"), ("FruitGreen", "#A9C45A"),
        ("Stone", "#7C7691"), ("StoneLight", "#A39DB5"), ("Hole", "#1B1F3A"), ("Grass", "#D9B95B"),
        ("GrassGreen", "#9DB04A")]
SPACING = 4.0                                     # gap between trees in the row (meters)


# ---- juazeiro -----------------------------------------------------------------------------------------------------------
# Green all year. A short, thick trunk that opens low into twisted limbs; a wide, closed crown of small glossy leaves;
# hanging clusters of yellow fruits.
JUA_TRUNK = ([(0.0, 0.0, 0.0), (0.06, 0.02, 0.75), (0.0, 0.07, 1.35), (-0.04, 0.03, 1.62), (-0.05, 0.03, 1.9)],
             [0.36, 0.31, 0.29, 0.27, 0.08])      # low and thick; the top closes inside the limbs
# limbs: (from, to, radius at foot, radius at tip, side branch (turn degrees, reach, rise) or None); they open early
JUA_LIMBS = [((0.0, 0.05, 1.55), (2.3, 0.3, 3.2), 0.17, 0.07, (-40, 1.1, 0.5)),
             ((0.0, 0.05, 1.6), (-2.1, 0.6, 3.3), 0.17, 0.07, (40, 1.0, 0.5)),
             ((0.0, 0.05, 1.5), (0.4, -2.2, 3.1), 0.16, 0.06, (45, 1.0, 0.6)),
             ((0.0, 0.05, 1.55), (-0.5, 2.1, 3.25), 0.15, 0.06, (-45, 1.0, 0.5)),
             ((-0.04, 0.03, 1.65), (0.1, 0.2, 4.3), 0.16, 0.07, None)]
JUA_BLOB_RADIUS = (1.1, 1.4)                      # crown blobs
JUA_LEAVES = 380                                  # leaves in a 1.1 m blob (grows with the area)
JUA_LEAF = 0.3                                    # leaf length (toy: big)
JUA_FRUIT = 0.075
JUA_CORE = False                                  # dark inner blob inside each leaf blob (CANOPY = "leaves" only)
CANOPY = globals().get("CANOPY", "anchors")       # "anchors" = empties for an engine foliage system; "leaves" = modeled


def juazeiro(w, g=None):
    """w = the tree workshop, g = the ground workshop. Returns (tree vertices, ground vertices)."""
    vs = set()
    # 1) trunk: a 7-sided tube through 5 points, flat faces (low poly, never smooth); a cone at the foot; a toy hollow
    #    in front. No grooves, roots or knots: simple reads better.
    pts, radii = JUA_TRUNK
    vs |= P.tube_radii(w, pts, radii, "Bark", sides=7)
    vs |= w.cylinder((0, 0, 0.12), radii[0] * 1.35, 0.24, "Bark", sides=7, top_radius=radii[0])
    hole = w.cylinder((0.04, -0.29, 0.9), 0.12, 0.06, "BarkLight", sides=8, rot=(90, 0, 0))
    hole |= w.cylinder((0.04, -0.315, 0.9), 0.085, 0.04, "Hole", sides=8, rot=(90, 0, 0))
    for v in hole:                                                         # oval, taller than wide
        v.co.z = 0.9 + (v.co.z - 0.9) * 1.45
    vs |= hole
    if STAGE < 2:
        return vs, set()

    # 2) limbs: 6-sided tubes (side branch: 5) in 5 steps with a soft arc, each with one side branch. The tip of every
    #    branch is the center of a crown blob.
    crown = []
    for a, b, r0, r1, side in JUA_LIMBS:
        lp = P.branch_arc(w, a, b, curl=0.25, steps=5)
        vs |= P.tube_radii(w, lp, [r0 + (r1 - r0) * k / 5 for k in range(6)], "Bark", sides=6)
        d = Vector(b) - Vector(a)
        flat = Vector((d.x, d.y, 0))
        flat = flat.normalized() if flat.length > 0.3 else Vector((0, 1, 0))
        crown.append((Vector(b), w.rand(*JUA_BLOB_RADIUS) * (1.1 if side is None else 1.0), flat))
        if side:
            turn, reach, rise = side
            ang = math.atan2(flat.y, flat.x) + math.radians(turn)
            dl = Vector((math.cos(ang), math.sin(ang), 0))
            start = lp[3]
            end = start + dl * reach + Vector((0, 0, rise))
            sp = P.branch_arc(w, start - dl * 0.04, end, curl=0.15, steps=4)
            rr = r0 + (r1 - r0) * 0.6
            vs |= P.tube_radii(w, sp, [rr * 0.7 * (1 - 0.5 * k / 4) for k in range(5)], "Bark", sides=5)
            crown.append((end, w.rand(*JUA_BLOB_RADIUS), dl))
    if STAGE < 3:
        return vs, set()

    # 3) crown: fill blobs between tips that are close, then an anchor (or a leaf blob) at every blob
    extra = []
    for i in range(len(crown)):
        for j in range(i + 1, len(crown)):
            ci, cj = crown[i][0], crown[j][0]
            if 0.8 < (ci - cj).length < 2.4:
                m = ci.lerp(cj, 0.5) + Vector((0, 0, 0.35))
                if all((m - e[0]).length > 0.9 for e in extra):
                    extra.append((m, w.rand(0.85, 1.05), (cj - ci).normalized()))
    crown_all = crown + extra
    w.anchors = []
    for c, r, _ in crown_all:
        if CANOPY == "anchors":
            w.anchors.append((Vector((c.x, c.y, c.z + r * 0.25)), r))
        else:
            vs |= P.leaf_cloud(w, (c.x, c.y, c.z + r * 0.25), r, int(JUA_LEAVES * (r / 1.1) ** 2), length=JUA_LEAF,
                               squash=0.85, dry=0.04, core=JUA_CORE, dry_mat="LeafDry")
    if STAGE < 4:
        return vs, set()

    # 4) fruit clusters at the edge of the crown (sides and below)
    for c, r, flat in crown_all:
        for _ in range(w.rng.choice((2, 3, 3))):
            az = math.atan2(flat.y, flat.x) + w.rand(-1.6, 1.6)
            el = w.rand(-0.5, 0.2) if CANOPY == "anchors" else w.rand(-0.35, 0.5)
            f = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            base = Vector((c.x, c.y, c.z + r * 0.25)) + Vector((f.x, f.y, f.z * 0.85)) * r * (
                0.8 if CANOPY == "anchors" else 0.86)
            vs |= P.fruit_cluster(w, base, f, JUA_FRUIT, w.rng.choice((2, 3, 3, 4)),
                                  ["Fruit", "Fruit", "Fruit", "FruitRipe", "FruitGreen"], stalk_mat="BarkDark")
    if STAGE < 5:
        return vs, set()

    # 5) ground (another object, still): fallen leaves, fallen fruits, grass tufts, half-buried rocks, a seedling
    g = g or w
    ground = set()
    for _ in range(46):
        a, dd = g.rand(0, 2 * math.pi), 0.6 + 2.6 * g.rand(0, 1) ** 0.7
        p = Vector((math.cos(a) * dd, math.sin(a) * dd, 0.018))
        ground |= P.leaf(g, p, (g.rand(-0.15, 0.15), g.rand(-0.15, 0.15), 1), JUA_LEAF * g.rand(0.8, 1.1),
                         JUA_LEAF * 0.5, 0.02, g.rng.choice(("LeafFallen", "LeafDry", "LeafFallen", "Leaf")))
    for _ in range(7):
        a, dd = g.rand(0, 2 * math.pi), g.rand(0.8, 2.6)
        ground |= P.fruit(g, (math.cos(a) * dd, math.sin(a) * dd, JUA_FRUIT * 0.8), JUA_FRUIT,
                          g.rng.choice(("Fruit", "FruitRipe")), crown_mat="BarkDark")
    for k in range(7):
        a, dd = 2 * math.pi * k / 7 + g.rand(-0.3, 0.3), g.rand(1.3, 2.9)
        ground |= P.grass_tuft(g, (math.cos(a) * dd, math.sin(a) * dd, 0), g.rng.choice((9, 12, 14)), g.rand(0.35, 0.6),
                               ["Grass", "Grass", "GrassGreen"])
    for k in range(6):
        a, dd = g.rand(0, 2 * math.pi), g.rand(0.9, 2.4)
        ground |= P.rock(g, (math.cos(a) * dd, math.sin(a) * dd, -0.03), g.rand(0.18, 0.4),
                         g.rng.choice(("Stone", "StoneLight")))
    stem, _ = P.grooved_tube(g, [(1.9, -1.2, 0), (1.92, -1.18, 0.18), (1.88, -1.2, 0.32)], lambda t: 0.018, "Bark",
                             sides=4, step=0.08, bark=0.0)
    ground |= stem
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.5
        ground |= P.leaf(g, (1.88 + math.cos(a) * 0.08, -1.2 + math.sin(a) * 0.08, 0.3 - 0.03 * k),
                         (math.cos(a) * 0.5, math.sin(a) * 0.5, 1), 0.16, 0.09, 0.02, "LeafLight", turn=a)
    return vs, ground


# ---- the row: every new tree goes here ----------------------------------------------------------------------------------
TREES = [("Tree_Juazeiro", "Ground_Juazeiro", juazeiro, 41)]     # (tree name, ground name, function, seed)
LEAN = {"Tree_Juazeiro": (0.18, 0.1, 0.3, 5.5)}                  # the whole tree leans: dx, dy, from z0 to z1


def build():
    """Builds the row: each tree with its ground at the same place. Returns [(tree, ground, (check, ground check),
    width)]."""
    import bpy
    names = [n for t in TREES for n in t[:2]]
    for ob in [ob for ob in bpy.data.objects if ob.name.split(".")[0].split("_Canopy")[0] in names]:
        bpy.data.objects.remove(ob, do_unlink=True)
    x = 0.0
    made = []
    for name, ground_name, fn, seed in TREES:
        w, g = W.Workshop(MATS, seed), W.Workshop(MATS, seed + 1000)
        vs, ground = fn(w, g)
        dx, dy, z0, z1 = LEAN.get(name, (0, 0, 0, 1))
        w.lean(vs, z0, z1, dx, dy)
        xs = [v.co.x for v in vs] + [v.co.x for v in ground]
        width = max(xs) - min(xs)
        pos = (x - min(xs), 0, 0)
        P.bake_leaf_pivots(w)                      # after the lean: the leaf centers moved with it
        tree, r = w.build(name, COLLECTION, pos)
        P.canopy_anchors(tree, getattr(w, "anchors", []), (dx, dy, z0, z1))
        if ground:
            gr, rg = g.build(ground_name, COLLECTION, pos)
        else:
            g.bm.free()
            gr, rg = None, None
        made.append((tree, gr, (r, rg), width))
        x += width + SPACING
    if PREVIEW:
        P.preview_ground(-4.0, x)
    bpy.context.view_layer.update()                # world matrices follow the new locations right away
    return made


if __name__ == "__main__":
    for tree, ground, (r, rg), width in build():
        print(f"[juazeiro_tree] {tree.name}: stage {STAGE}, canopy {CANOPY}, {round(width, 2)} m, "
              f"{len(tree.children)} anchors; tree {r}; ground {rg}")
