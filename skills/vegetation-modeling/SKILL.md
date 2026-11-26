---
name: vegetation-modeling
description: Model trees, bushes, cacti, grass and ground cover in Blender in a toy low-poly style, as Python generator scripts driven live through the Blender MCP. Faceted trunks and arched limbs (few sides, never smooth), canopies of real diamond leaves lit like a ball (or anchors for an engine foliage system), fruit clusters, a separate ground object with fallen leaves, grass tufts and rocks, baked leaf pivots for in-engine wind, and a reference shader for wind, see-through near the player and stippled shadows. Built in stages, each reviewed with renders. Use when the user asks for a tree, plant, bush, grass, flowers or any vegetation. For objects and buildings use object-modeling.
---

# Vegetation modeling in a toy low-poly style

A method proven in practice on a dry-forest shade tree that went through many rounds until approved. It works for any
plant: shade tree, palm, cactus, bush, flowers, grass, a fallen log.

The result is a **Python script** that builds the plant from scratch. The script is the source; the mesh is output.

**Project first:** if the project has its own conventions (a `CLAUDE.md`, a docs page about art, a palette, material
names the engine looks for, existing trees to match, an export tool), read them before starting and follow them on
top of this skill. Existing trees in the project are the most important reference: a new tree must look like it
belongs with them.

## Files in this skill
- `scripts/plants.py`: the plant tools (curves, faceted tubes, arched branches, leaves, leaf clouds, fruits, grass,
  rocks, leaf pivots, canopy anchors, preview ground).
- `scripts/workshop.py` + `scripts/rings.py`: the `Workshop` (one bmesh, a material per face, a seeded random) and the
  ring tools under it. `workshop.material(name, hex)` makes a flat-color material.
- `scripts/measure.py`: `render(...)` for review images (also reference import and measuring, if there is a model to
  match).
- `examples/shade_tree.py`: a whole tree in 5 stages. The model to copy.
- `engine/plant_wind.hlsl`: reference shader code for the engine (wind with per-leaf flap, see-through dither near the
  player, stippled shadow). Copy what the project needs; adapt to its shader.

## Prerequisites
- **Blender** 4.2 or newer (tested on 5.2).
- **Blender MCP** connected to Claude Code (the `blender-mcp` add-on running inside Blender plus its MCP server), so
  the scripts run live with `execute_blender_code` and you can call `get_scene_info` and `get_viewport_screenshot`.
  Without the MCP, run the same scripts in the background: `blender -b --factory-startup -P <script.py>`.
- Nothing else: only Blender's bundled Python (`bpy`, `bmesh`, `mathutils`).

## Starting a session
1. **Look at the open Blender (MCP):** `get_scene_info`. Each plant lives in its own collection; hide the rest.
2. **Load the libraries** from this skill's folder (the skill base directory is given when the skill loads). Reload
   whenever you edit them:
   ```python
   import sys, importlib; sys.path.insert(0, r"<skill base directory>/scripts")
   import rings as R, workshop as W, plants as P, measure as M
   for m in (R, W, P, M): importlib.reload(m)
   ```
3. **Look at what exists:** the project's current trees (run their generators live, or import their models) and any
   reference images the user gave. Several plants of a set go **side by side in a row**, each with its ground.
4. **Work in a scratch file** copied from `examples/shade_tree.py`. It only goes into the project when the user
   approves.

## Library quick reference
| Function | Purpose |
|---|---|
| `P.tube_radii(w, pts, radii, mat, sides=7)` | **The toy trunk/branch:** one ring per given point, a radius per point, flat faces. Trunk 7 sides, limb 6, twig 5. |
| `P.branch_arc(w, base, tip, curl, steps)` | Points of a limb: straight with one soft sine arc sideways and up. Feed them to `tube_radii`. |
| `P.grooved_tube(w, ctrl, radius(t), mat, sides, lobes, amp(t), twist, ...)` | Smooth curve by floors with optional grooves: stalks, blades, cords, a seedling. Too realistic for a toy trunk. |
| `P.curve(ctrl, step)` / `P.frames(pts)` / `P.point_at(samples, t)` | Catmull-Rom samples `[(point, t)]`, twist-free frames, point at t. |
| `P.leaf(w, c, normal, length, width, fold, mat, turn)` | Diamond leaf with a folded midrib and thickness (8 verts, closed). |
| `P.leaf_cloud(w, center, r, n, length, squash, dry, mats)` | A canopy blob of n leaves near the skin, normals pulled outward, colored by light (shadow/mid/lit). |
| `P.light_color(normal, height, mats)` | Picks shadow / mid / lit material from the normal against the sun and the height. |
| `P.fruit(w, c, r, mat)` / `P.fruit_cluster(w, base, outward, r, n, mats)` | 8-sided fruit with a crown; a hanging cluster on a curved stalk. |
| `P.grass_blade` / `P.grass_tuft(w, pos, n, height, mats)` / `P.rock(w, pos, size, mat)` | Ground cover. |
| `P.bake_leaf_pivots(w)` | Stores each leaf center in UV maps `Pivot`/`PivotZ` for per-leaf wind in the engine. Call after `lean`, before `build`. |
| `P.canopy_anchors(tree, [(center, radius)], lean)` | Empties `<tree>_Canopy<n>` (local position, scale = radius) for an engine that grows its own foliage. |
| `P.preview_ground(x0, x1)` | A flat ground plane only for renders. |
| `w.lathe` / `w.cylinder` / `w.tube` / `w.lean` / `w.build` | From the Workshop (see object-modeling for the full list). |
| `M.render(png, target, distance, elevation, azimuth, res=(w, h))` | Workbench render, 85 mm lens. |

## The style

**Do:**
- **Toy, playful, simple.** A real species, told in the toy language: recognizable silhouette (a wide umbrella crown,
  a thick short trunk, fruits of the right color), simple shapes, exaggerated proportions.
- **Faceted, never round.** Trunks and limbs are tubes with **few sides (5 to 8) and flat shading**, through a few
  points (4 to 6), with one soft arc. Fruits 8 sides. If the render looks smooth, there are too many sides or
  smooth shading is on.
- **Detail where it reads:** a canopy made of many real leaves (big, toy-sized: 25 to 35 cm), fruits hanging in
  clusters, fallen leaves and fruits on the ground, grass tufts, half-buried rocks, a seedling, a toy hollow in the
  trunk. Each detail added slowly and polished: the detail matters as much in plants as in buildings.
- **Light in the colors:** three leaf tones (shadow, mid, lit) chosen per leaf by its normal against the sun: the blob
  reads as a ball even with flat shading. A few dry leaves (3 to 5 %).
- **Crooked:** the whole tree leans a little at the end (`w.lean`, ~3 % of the height), limbs with random arcs.
- **A separate ground object** (fallen leaves, fruits, grass, rocks) at the same position: it stays still in the wind
  and needs no collider.

**Don't:**
- **Too realistic:** curvy trunks with grooves, roots like an octopus, knots and thorns everywhere. It loses the toy
  simplicity. (Grooves and roots are available in `grooved_tube`; use them only if the project's trees have them.)
- **Smooth, round, many sides.** "Low poly, remember?"
- **Blobs instead of leaves:** a canopy of green spheres has no detail. If the engine has its own foliage system,
  leave the canopy to it (`canopy_anchors`) rather than modeling a ball.
- **A dark inner blob** inside the canopy (`core=True`): only if the leaves let too much light through; usually not.

## The method

### 1. Read the species, then the project
- What makes it recognizable: silhouette (umbrella, column, fan, ball), trunk (short and thick, tall and thin,
  forked), leaf size and color, fruits, what is on the ground under it.
- Compare with the trees the project already has: trunk thickness, number of sides, limb curves, canopy size and
  technique. **Match them.** A new tree that is more detailed or more realistic than its neighbors looks wrong.

### 2. Build in stages, render each one
Copy `examples/shade_tree.py`. Its `STAGE` global builds up to a stage, so each one can be reviewed:
1. **Trunk:** `tube_radii` through 4 to 6 points, short and thick for a shade tree; a flared foot (a 7-sided cone);
   the top closes inside the limbs.
2. **Limbs:** 4 or 5 limbs with `branch_arc` + `tube_radii` (6 sides), opening early and wide; one side branch each
   (5 sides). **Each limb tip is the center of a canopy blob.**
3. **Canopy:** a `leaf_cloud` at every limb tip, plus fill blobs between tips that are close; or `canopy_anchors`
   when the engine builds the foliage.
4. **Fruits:** `fruit_cluster` at the edge of the canopy (sides and below, never buried inside).
5. **Ground:** fallen leaves (dry colors), fallen fruits, grass tufts, half-buried rocks, a seedling.

Render after each stage (`M.render`, front 3/4, elevation 8 to 15°), with `P.preview_ground` so the buried foot and
rocks disappear like in game. **Open the PNG and look at it** before showing.

### 3. Close, lean, pivots, build
- Order: all stages → `w.lean(vs, z0, z1, dx, dy)` → `P.bake_leaf_pivots(w)` → `w.build(...)` →
  `P.canopy_anchors(tree, anchors, lean)` (with the same lean) → ground `g.build(...)`.
- `w.build` prints the check: **open 0, non_manifold 0, extra 0**. Fix any non-manifold before showing.

### 4. Show and iterate
- Do the whole round (geometry + check + renders) and only then show: what changed, the PNG paths, the check, and the
  plant visible in the viewport next to its neighbors.
- On feedback, change a number at the top of the script and rebuild from scratch; never edit the mesh by hand.

### 5. Colors
- Leaves: three tones (shadow / mid / lit) plus dry and fallen; trunk: the same material as the project's other trees.
  If the engine recolors materials by name, keep the project's names and let the engine palette decide.
- A palette that works: Bark `#B36D45`, BarkDark `#5E2F3C`, Leaf `#6FCF9A`, LeafShadow `#58B585`, LeafLight
  `#8FDDB1`, LeafDry `#E0B35A`, Fruit `#FFD166`, FruitRipe `#F79A3E`, Grass `#D9C36A`, Stone `#7C7691`.

### 6. Into the engine (only when the user asks)
- Export the plant and its ground together; the canopy anchors are children of the tree.
- **Wind:** leaf materials get the wind shader (`engine/plant_wind.hlsl`): each leaf flaps around its baked center on
  a lying axis; the whole plant sways with the same gust field as the grass; grass trembles along the normal.
  Fruits painted with a leaf material must not tremble (use their own material).
- **See-through:** the whole tree (trunk too) dissolves in a stipple between the camera and the player.
- **Stippled shadow:** the shadow edge as a stipple instead of a blur suits the toy look.
- Check in the engine that the canopy sits on the limbs (anchors in local position) and that the leaves move.

## Pitfalls that happened
- **Canopy meters away from the limbs in the engine:** the anchors were placed with `matrix_world` right after moving
  the parent (stale matrix, offset counted twice). Use the local `e.location` (`canopy_anchors` does).
- **Leaves spinning like propellers:** the flap axis was the leaf normal. Flap around a lying axis tangent to the
  canopy.
- **Fruits inflating and deflating:** fruit vertices in a leaf material got the grass tremble. Give fruits their own
  material, or no tremble when the material is a leaf (tilt > 0).
- **Trunk visible through the see-through fade:** only the leaves had it. Apply it to the whole tree.
- **Non-manifold stalks:** several fruit stems starting at the exact same point weld together. Start each 1 to 2 cm
  apart (`fruit_cluster` does).
- **Too realistic, then too round:** a grooved curvy trunk with roots lost the toy look; the simple version with
  smooth shading and many sides looked like a balloon. The answer was the project's own trees: few points, few sides,
  flat faces.

## Checklist before saying "done"
- [ ] Species readable in the silhouette; looks like it belongs with the project's trees.
- [ ] Trunk and limbs faceted (5 to 8 sides, flat), a soft arc, the whole tree leaning a little.
- [ ] Canopy of leaves lit like a ball (or anchors for the engine), fruits at the edge, ground as a separate object.
- [ ] Check: open 0, non_manifold 0, extra 0 (tree and ground).
- [ ] Renders of each stage opened and reviewed; the plant left visible in the viewport.
- [ ] Not exported without being asked.
