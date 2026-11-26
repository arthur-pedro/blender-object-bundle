"""Full example of a toy shade tree (a dry-forest tree with a wide crown and small yellow fruits), approved after many
rounds. Built in stages, so each stage can be rendered and reviewed before the next:

  1. trunk: a 7-sided faceted tube through 5 points (short and thick), a flared foot, a toy hollow;
  2. limbs: 5 arched limbs (6 sides) that open early and wide, each with one side branch (5 sides);
  3. crown: one blob of leaves at each branch tip, plus fill blobs between close tips;
     (or CANOPY = "anchors": no leaves, empties where an engine foliage system grows its own clouds)
  4. fruit clusters hanging at the edge of the crown;
  5. ground (a SEPARATE object that does not move in the wind): fallen leaves and fruits, grass tufts, half-buried
     rocks and a seedling.

Live (Blender MCP):  p = r"<skill folder>/examples/shade_tree.py"
                     exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
                          {"__file__": p, "__name__": "__main__", "STAGE": 3})
Batch:               blender -b --factory-startup -P examples/shade_tree.py
"""
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import plants as P  # noqa: E402
import workshop as W  # noqa: E402

NAME = globals().get("NAME", "Tree_Shade")
GROUND_NAME = globals().get("GROUND_NAME", NAME + "_Ground")
COLLECTION = globals().get("COLLECTION", "My Trees")
STAGE = globals().get("STAGE", 5)                 # build up to this stage (1..5)
CANOPY = globals().get("CANOPY", "leaves")        # "leaves" = modeled leaf blobs; "anchors" = empties for the engine
SEED = 41

MATS = [("Bark", "#B36D45"), ("BarkDark", "#5E2F3C"), ("BarkLight", "#A8606F"), ("Hole", "#1B1F3A"),
        ("Leaf", "#6FCF9A"), ("LeafShadow", "#58B585"), ("LeafLight", "#8FDDB1"), ("LeafDry", "#E0B35A"),
        ("LeafFallen", "#C98F4E"), ("Fruit", "#FFD166"), ("FruitRipe", "#F79A3E"), ("FruitGreen", "#B9D66A"),
        ("Grass", "#D9C36A"), ("GrassGreen", "#A9C46C"), ("Stone", "#7C7691"), ("StoneLight", "#A39CB8")]

# ---- numbers (meters) ---------------------------------------------------------------------------------------------------
TRUNK = ([(0.0, 0.0, 0.0), (0.06, 0.02, 0.75), (0.0, 0.07, 1.35), (-0.04, 0.03, 1.62), (-0.05, 0.03, 1.9)],
         [0.36, 0.31, 0.29, 0.27, 0.08])          # short and thick; the top closes inside the limbs
# limbs: (from, to, radius at foot, radius at tip, side branch (turn degrees, reach, rise) or None)
LIMBS = [((0.0, 0.05, 1.55), (2.3, 0.3, 3.2), 0.17, 0.07, (-40, 1.1, 0.5)),
         ((0.0, 0.05, 1.6), (-2.1, 0.6, 3.3), 0.17, 0.07, (40, 1.0, 0.5)),
         ((0.0, 0.05, 1.5), (0.4, -2.2, 3.1), 0.16, 0.06, (45, 1.0, 0.6)),
         ((0.0, 0.05, 1.55), (-0.5, 2.1, 3.25), 0.15, 0.06, (-45, 1.0, 0.5)),
         ((-0.04, 0.03, 1.65), (0.1, 0.2, 4.3), 0.16, 0.07, None)]
BLOB_RADIUS = (1.1, 1.4)                          # crown blobs
LEAVES = 380                                      # leaves in a 1.1 m blob (grows with the area)
LEAF = 0.3                                        # leaf length (toy: big)
FRUIT = 0.075
LEAN = (0.18, 0.1, 0.3, 5.5)                      # the whole tree leans: dx, dy, from z0 to z1


def shade_tree(w, g):
    """w = the tree workshop, g = the ground workshop. Returns (tree vertices, ground vertices)."""
    vs = set()
    # 1) trunk: few sides, flat shading, a cone at the foot, a hollow (oval, taller than wide)
    pts, radii = TRUNK
    vs |= P.tube_radii(w, pts, radii, "Bark", sides=7)
    vs |= w.cylinder((0, 0, 0.12), radii[0] * 1.35, 0.24, "Bark", sides=7, top_radius=radii[0])
    hole = w.cylinder((0.04, -0.29, 0.9), 0.12, 0.06, "BarkLight", sides=8, rot=(90, 0, 0))
    hole |= w.cylinder((0.04, -0.315, 0.9), 0.085, 0.04, "Hole", sides=8, rot=(90, 0, 0))
    for v in hole:
        v.co.z = 0.9 + (v.co.z - 0.9) * 1.45
    vs |= hole
    if STAGE < 2:
        return vs, set()

    # 2) limbs in a soft arc; each limb tip is the center of a crown blob
    crown = []
    for a, b, r0, r1, side in LIMBS:
        lp = P.branch_arc(w, a, b, curl=0.25, steps=5)
        vs |= P.tube_radii(w, lp, [r0 + (r1 - r0) * k / 5 for k in range(6)], "Bark", sides=6)
        d = Vector(b) - Vector(a)
        flat = Vector((d.x, d.y, 0))
        flat = flat.normalized() if flat.length > 0.3 else Vector((0, 1, 0))
        crown.append((Vector(b), w.rand(*BLOB_RADIUS) * (1.1 if side is None else 1.0), flat))
        if side:
            turn, reach, rise = side
            ang = math.atan2(flat.y, flat.x) + math.radians(turn)
            dl = Vector((math.cos(ang), math.sin(ang), 0))
            start = lp[3]
            end = start + dl * reach + Vector((0, 0, rise))
            sp = P.branch_arc(w, start - dl * 0.04, end, curl=0.15, steps=4)
            rr = r0 + (r1 - r0) * 0.6
            vs |= P.tube_radii(w, sp, [rr * 0.7 * (1 - 0.5 * k / 4) for k in range(5)], "Bark", sides=5)
            crown.append((end, w.rand(*BLOB_RADIUS), dl))
    if STAGE < 3:
        return vs, set()

    # 3) crown: fill blobs between tips that are close, then leaves (or anchors) at every blob
    extra = []
    for i in range(len(crown)):
        for j in range(i + 1, len(crown)):
            ci, cj = crown[i][0], crown[j][0]
            if 0.8 < (ci - cj).length < 2.4:
                m = ci.lerp(cj, 0.5) + Vector((0, 0, 0.35))
                if all((m - e[0]).length > 0.9 for e in extra):
                    extra.append((m, w.rand(0.85, 1.05), (cj - ci).normalized()))
    crown += extra
    w.anchors = []
    for c, r, _ in crown:
        center = (c.x, c.y, c.z + r * 0.25)
        if CANOPY == "anchors":
            w.anchors.append((Vector(center), r))
        else:
            vs |= P.leaf_cloud(w, center, r, int(LEAVES * (r / 1.1) ** 2), length=LEAF, dry_mat="LeafDry")
    if STAGE < 4:
        return vs, set()

    # 4) fruit clusters at the edge of the crown (sides and below)
    for c, r, flat in crown:
        for _ in range(w.rng.choice((2, 3, 3))):
            az = math.atan2(flat.y, flat.x) + w.rand(-1.6, 1.6)
            el = w.rand(-0.5, 0.2) if CANOPY == "anchors" else w.rand(-0.35, 0.5)
            f = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            base = Vector((c.x, c.y, c.z + r * 0.25)) + Vector((f.x, f.y, f.z * 0.85)) * r * 0.82
            vs |= P.fruit_cluster(w, base, f, FRUIT, w.rng.choice((2, 3, 3, 4)),
                                  ["Fruit", "Fruit", "Fruit", "FruitRipe", "FruitGreen"])
    if STAGE < 5:
        return vs, set()

    # 5) ground, in its own workshop/object: it stays still in the wind and has no collider in a game
    ground = set()
    for _ in range(46):
        a, dd = g.rand(0, 2 * math.pi), 0.6 + 2.6 * g.rand(0, 1) ** 0.7
        ground |= P.leaf(g, (math.cos(a) * dd, math.sin(a) * dd, 0.018), (g.rand(-0.15, 0.15), g.rand(-0.15, 0.15), 1),
                         LEAF * g.rand(0.8, 1.1), LEAF * 0.5, 0.02,
                         g.rng.choice(("LeafFallen", "LeafDry", "LeafFallen", "Leaf")))
    for _ in range(7):
        a, dd = g.rand(0, 2 * math.pi), g.rand(0.8, 2.6)
        ground |= P.fruit(g, (math.cos(a) * dd, math.sin(a) * dd, FRUIT * 0.8), FRUIT, g.rng.choice(("Fruit", "FruitRipe")))
    for k in range(7):
        a, dd = 2 * math.pi * k / 7 + g.rand(-0.3, 0.3), g.rand(1.3, 2.9)
        ground |= P.grass_tuft(g, (math.cos(a) * dd, math.sin(a) * dd, 0), g.rng.choice((9, 12, 14)), g.rand(0.35, 0.6),
                               ["Grass", "Grass", "GrassGreen"])
    for _ in range(6):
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


def build(pos=(0.0, 0.0, 0.0)):
    """Builds the tree (+ its ground at the same place). Returns (tree, ground or None, (check, ground check))."""
    import bpy
    for ob in [ob for ob in bpy.data.objects if ob.name.split(".")[0] in (NAME, GROUND_NAME)
               or ob.name.startswith(NAME + "_Canopy")]:
        bpy.data.objects.remove(ob, do_unlink=True)
    w, g = W.Workshop(MATS, SEED), W.Workshop(MATS, SEED + 1000)
    vs, ground = shade_tree(w, g)
    dx, dy, z0, z1 = LEAN
    w.lean(vs, z0, z1, dx, dy)
    P.bake_leaf_pivots(w)                          # after the lean: the leaf centers moved with it
    tree, r = w.build(NAME, COLLECTION, pos)
    if CANOPY == "anchors":
        P.canopy_anchors(tree, w.anchors, LEAN)
    gr, rg = g.build(GROUND_NAME, COLLECTION, pos) if ground else (None, None)
    if not ground:
        g.bm.free()
    return tree, gr, (r, rg)


if __name__ == "__main__":
    tree, ground, (r, rg) = build()
    print(f"[shade_tree] stage {STAGE}, canopy {CANOPY}: tree {len(tree.data.vertices)} verts {r}; ground {rg}")
