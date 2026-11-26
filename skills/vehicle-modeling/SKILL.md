---
name: vehicle-modeling
description: Model a car, van, truck or any wheeled vehicle in Blender in a toy low-poly style, caricature but detailed, as a Python generator script driven live through the Blender MCP. An assembly line built bottom up, one stage at a time with the user's approval (platform, axles and knuckles, springs, wheels, hollow body shell carved by cutters, doors/hood/hatch that open on hinges, recessed glass with frames, flares, lights, details, interior, camera and cargo slots), every piece a separate object with its pivot so it can become a mechanic in the game, and a flat FBX export the engine can read by name. Use when the user asks for a vehicle (from a reference sheet or photos), to change one, or to take one to a game. For props and buildings use object-modeling; for plants use vegetation-modeling.
---

# Vehicle modeling in a toy low-poly style

A method proven in practice on a boxy 4-door hatchback that went from a four-view reference sheet to a drivable game
car, one approved stage at a time. It works for any wheeled vehicle: hatchback, van, pickup, bus, truck, kart.

The result is a **Python script** that builds the vehicle from scratch. The script is the source; the meshes are
output. The same principles as `object-modeling` apply (read its style section if it is installed): toy, chubby,
caricature, detailed but chunky, no bevel, flat shading, numbers at the top, rebuild on every change.

**What is different about vehicles:** they become mechanics. Wheels spin and steer, suspension moves, doors, hood and
hatch open, lights turn on, the body dents, items ride in slots. So a vehicle is **not one mass**: it is an assembly
of separate pieces, each with its pivot where it turns, built bottom up like a real assembly line.

**Project first:** read the project's conventions before starting (a `CLAUDE.md`, an art doc, the names the engine
looks for, the axis and side conventions, the export tool, existing vehicles to match). Follow them on top of this
skill. The suffix convention below is a default; the project's wins.

## Files in this skill
- `scripts/vehicle.py`: the vehicle tools (section lofts, hollow shell, boolean cutters, opening panels, paint by face
  rule, mesh check per object, parenting that keeps the pose, empties, flattening and FBX export).
- `scripts/workshop.py` + `scripts/rings.py`: the `Workshop` (one bmesh, a material per face, a seeded random: box,
  cylinder, lathe, tube, bar, prism) and the ring tools under it. `workshop.material(name, hex)` makes a flat color.
- `scripts/measure.py`: `render(...)` for review images (Workbench, long lens).
- `examples/toy_hatchback.py`: a whole 4-door hatchback in 7 stages plus export. The model to copy (the method and
  the order of the stages, never the look: every vehicle starts from its own reference).

## Prerequisites
- **Blender** 4.2 or newer (tested on 5.2).
- **Blender MCP** connected to Claude Code, so the generator runs live with `execute_blender_code` and you can call
  `get_scene_info` and `get_viewport_screenshot`. Without it, run the same script in the background:
  `blender -b --factory-startup -P <script.py>`.
- Nothing else: only Blender's bundled Python (`bpy`, `bmesh`, `mathutils`).

## Starting a session
1. **Ask for the reference, always.** Best: a **four-view sheet** (side, front, rear, top) or photos from those
   angles, and the vehicle's real length. Ask what it is for (exact proportions or only the character) and how
   caricature to go. Without a reference, ask for one; do not model a "typical car" from memory.
2. **No brands.** The vehicle gets its own invented name and object prefix (3 letters, e.g. `TH_`). No maker names,
   logos, badges or model names in objects, materials, comments, docs or textures, even when the reference is a real
   car. The reference images stay local to the conversation: never commit, publish or ship them; publish renders of
   **your** finished model instead.
3. **Look at the open Blender (MCP):** `get_scene_info`. The vehicle lives in its own collection; hide the rest.
4. **Load the libraries** from this skill's folder (the skill base directory is given when the skill loads); reload
   them whenever you edit them:
   ```python
   import sys, importlib; sys.path.insert(0, r"<skill base directory>/scripts")
   import rings as R, workshop as W, vehicle as V, measure as M
   for m in (R, W, V, M): importlib.reload(m)
   ```
5. **Work in a scratch file** copied from `examples/toy_hatchback.py`, with a `STAGE` global (run up to that stage).
   It only goes into the project when the user approves the whole vehicle.

## The assembly line (one stage per turn)
Say the anatomy out loud, then build **one stage, render it, show it, wait for "yes"**. Never several stages at once:
the user directs the look, and a wrong platform makes every later piece wrong.

| Stage | Pieces | Pivot (origin) |
|---|---|---|
| 0. Gauge | The reference images as empties in real scale behind the model (side, front, rear), a wire box of the overall size and ghost wheels. Measure pixels per meter from the known length. Local only. | – |
| 1. Platform | Floor pan and chassis rails. | Vehicle origin |
| 2. Axles | Front axle with a **knuckle per side** (it steers), rear axle or beam (it moves with the suspension). | Knuckle at the kingpin; rear beam at its pivot |
| 3. Suspension | Springs (few fat coils) and dampers, one per corner. | Top mount |
| 4. Wheels | Rim, hubcap and tire per corner, front ones children of the knuckles, rear ones of the rear axle. | Wheel center |
| 5. Body | The hollow shell carved by cutters; then doors, hood and hatch cut from the same shell with a gap. | Shell at the vehicle origin; each panel at its hinge |
| 6. Finish | Glass (recessed) and frames, bumpers, flares and side skirt, lights, grille, mirrors, handles, wipers, plates, trim, the black parts. | Bumpers and lights at their mount |
| 7. Interior | Seats, dash with gauges, steering wheel and its axis, the driver camera and the cargo slots. | Steering wheel at its hub |
| 8. Colors and export | Palette by material name, root empty, names checked, export (only when asked). | – |

Render at every stage from the angles that show it (3/4 front, side, rear, top for the platform, an open-pose render
for hinges) and open the PNGs before showing them.

## Proportions: caricature, not realistic
- Start from the measured reference, then exaggerate: **bigger wheels** (+10–15 % diameter), a **taller cabin**,
  **shorter overhangs**, a slightly **shorter wheelbase**, a **wider track** so the wheels sit at the corners. The
  vehicle should read as a toy at game-camera distance.
- Check the overall box (length, width, height) and the wheel positions with numbers; check the silhouette from the
  side against the gauge.
- Keep what identifies the vehicle (the window line, the roof break, the hood length, the lamp shapes, a signature
  fender or grille) and drop the noise (thin chrome strips, emblems, small vents).

## Building the body (the core technique)
**Lofts by stations, then hollow, then cut.** Never model the body as boxes glued together.
- **Two lofts:** the lower body ("skirt": bumpers to belt line, the full length) and the cabin ("blouse": belt line to
  roof). Each is a list of **stations** along the length (y), and each station is a half-section `[(x, z)]` from the
  bottom center up the +X side to the top center, mirrored. A station with a tiny height closes an end.
- **Toy sections:** few points per section (6 to 10), a straight chamfer at the corners, the cabin narrower at the
  roof (tumblehome), the roof edge chamfered once. Flat shading.
- **Unite** the two lofts, then **hollow** them inward (wall 3–4 cm). The hollow shell is what makes cut doors and
  see-through windows possible.
- **Cutters:** every opening (doors, hood, hatch, windshield, windows, wheel arches) is a hidden prism or box,
  **subtracted with the MANIFOLD boolean solver.** EXACT gets lost where the hollow wall self-intersects; FLOAT leaves
  holes. Reassign the material of the cut faces to the body paint (they inherit the cutter's).
- **Opening panels from the same shell:** a door = shell ∩ the door cutter **shrunk by the gap** (about 1.2 cm), as
  its own object, with the origin moved to the hinge (front edge for side doors, top edge for hood and hatch). The
  shut lines come out for free. Render an open pose (rotate each panel 30–60° on its hinge) once to check the
  pivots, then close them again.
- **Windows:** the windshield cutter follows the pillars (a trapezoid wider at the bottom), not a rectangle. Glass is a
  thin plate (≈ 1 cm) cut from a thin shell with the same cutter and **pushed in** 3–5 cm; a black frame thickens the
  shell inward around every opening (a 5 cm band, 3 cm thicker), so the glass sits *inside* the body, not flush. Each
  glass and frame is a child of the piece it belongs to (a door's glass goes with the door).
- **Wheel arches and flares:** cut the arch, then add a black flare as a band of **few vertices** (5–7 points along
  the arch, not dozens of small boxes), its feet closing exactly on the black side skirt under the doors.
- **Black and color by rule, not by hand:** paint faces with a rule on the world center and normal (e.g. the side
  faces above the belt line between two y values), so it survives every rebuild. Ask before painting large areas;
  users often want only one detail black (a quarter-window strip, not the whole upper side; never a pillar they did
  not ask for).

Gotchas seen in practice:
- Loft stations that are too thin (≈ 3 cm) self-intersect after hollowing: make closing stations ≥ 10 cm tall.
- A cutter reused under the same name assigns the modifier to itself: give every cutter a unique name
  (`<prefix>_Cutter_<what>_<size>`), delete it after applying.
- The rear overhang must leave room for the wheel arch: check the arch against the body end in numbers.
- Keep inner parts (wheel tubs, firewall, spring towers) clear of the suspension travel; render from below.

## Lights, details and the black parts
- Every light is its own piece with a lens (slightly bulging, chamfered) and a clear name suffix: headlight,
  taillight, indicator (front indicators can live on the bumper corners, as children of the bumper). The engine
  finds them by name and makes them glow.
- Details are few, fat and readable: oversized mirrors on a stalk, chunky handles, two wipers, plates with a frame,
  a side molding. Cut small or thin things (antennas, badges, thin chrome) unless the user wants them.
- Bumpers are separate objects (they can fall off in a crash), black or body color as the reference says.

## Interior and mechanics hooks
- Seats as a few chamfered boxes, a dash with 2–3 round gauges, a steering wheel ring (section square, 12–16 sides)
  on a column; the wheel is its own object with an empty marking its axis.
- Empties for the engine: the **driver camera** at eye height in the driver seat, and **cargo slots** by area
  (glovebox, front seat, back seat, trunk, roof rack) numbered in order.
- **Sides:** agree on which side is "left" (the driver side). Default here: front = −Y, base at z = 0, **left (L) =
  +X**. Every L/R suffix (wheels, doors, mirrors, lights) must follow it; check it in a top render with labels before
  stage 6, because swapping later touches dozens of pieces.

## Naming (default convention)
Prefix + piece + suffix the engine reads. Adapt to the project:

| Suffix | Meaning |
|---|---|
| `_Body` | The shell: the dentable body and the source of the collider size. |
| `_Wheel_FL` `_FR` `_RL` `_RR` | Wheels (front/rear, left/right), origin at the center. |
| `_Glass` | Glass (the engine makes the material transparent). |
| `_Headlight` `_Taillight` `_Indicator` | Lights (also used as material names, which is what the engine matches). |
| `_BumperFront` `_BumperRear` | Bumpers that can come off. |
| `_SteeringWheel` `_SteeringAxis` | Steering wheel and an empty on its axis. |
| `Cam_Driver`, `Slot_<Area>_<n>` | Driver camera; cargo slots. |

Paint the body with **one material** (e.g. `<prefix>_Paint`) so the game can repaint it; trim black in another.

## Export (only when the user asks)
- Exporting is taking the vehicle into the game: do it only on request, then follow the project's export tool.
- **Flatten the hierarchy for FBX.** Blender's FBX exporter with `bake_space_transform` converts the axes twice on
  any object that has a grandparent: doors' glass, wheels under knuckles and hubcaps under wheels come out tipped
  90°. Before exporting, make every piece a direct child of the root empty, keeping its world pose (and clearing the
  parent inverse). Join what must move as one (hubcap and tire into the wheel). The parent relations ("this glass
  belongs to that door") are rebuilt in the engine by name when the pieces become mechanics.
- Reimport the FBX in a clean scene and render it before saying it works.
- Triangles: a detailed toy car lands around 15–20k; fine for a player vehicle. Traffic vehicles should be simpler.

## In the engine (what to check after export)
- Wheels found by suffix and spinning about their own axis; the front pair steering.
- Collider sized from `_Body`, its bottom above the wheel centers (the wheels do the ground contact).
- Glass transparent, lights glowing (including at night), the paint material repaintable.
- A raycast/"toy" vehicle physics needs the per-wheel brake divided by the wheels on the ground (otherwise a parked
  car spins by itself) and the lateral grip served before the engine in the friction circle (otherwise strong
  acceleration takes the steering away at speed). Worth knowing when the model "drives wrong".

## Library quick reference
| Function | Purpose |
|---|---|
| `V.collection(name)` / `V.clean(collection, prefixes, local_prefixes)` | The vehicle's own collection; remove its objects (by prefix, and generic names like `Cam_`/`Slot_` only inside its collection) so a re-run starts clean. |
| `V.loft(bm, stations, mat)` | **The body:** a closed solid through `[(y, [(x, z) half-section from bottom center up the +X side])]`; returns rings, rows and the two caps. |
| `V.full_ring(half)` / `V.interp(points, x)` | Mirror a half-section into a ring; piecewise-linear value (a station's height along the length). |
| `V.hollow(ob, thickness)` | Solidify inward with even thickness, applied: the hollow shell. |
| `V.boolean(target, cutter, op, keep_cutter=False)` | MANIFOLD boolean (EXACT fails where the hollow walls cross), then deletes the cutter. |
| `V.cutter_workshop()` / `V.finish_cutter(w, name, collection)` / `V.box_cutter(...)` | Hidden, non-rendered cutters built from boxes and prisms. Unique names. |
| `V.inset(pts, d)` / `V.offset_open(pts, d, z_foot)` | Shrink/grow a closed outline (door cutter minus the gap, window frame band); offset an open line and cut it at the ground (the flare). |
| `V.opening_panel(shell, cutter, name, hinge, collection, window=None, mat=None)` | **Door, hood, hatch:** shell ∩ cutter (minus the window), one material, origin at the hinge. |
| `V.copy(ob, collection)` / `V.single_material(ob, mat)` / `V.set_origin(ob, point)` | Copy with its own mesh; one material on every face (cut faces inherit the cutter's); move the origin without moving the mesh. |
| `V.paint_faces(ob, mat, cond)` | Paint by rule: `cond(world_center, world_normal)` (the black side trim, a window strip). |
| `V.dissolve_extra(ob)` / `V.check_object(ob)` | Remove vertices left in line by the booleans; the mesh check (open, non_manifold, extra). |
| `V.join(target, others)` / `V.parent_keep(ob, parent)` / `V.empty(name, pos, parent, collection)` | Join pieces; parent keeping the pose; camera and slot empties. |
| `V.flatten_for_export(root, objects)` / `V.export_fbx(path, objects)` / `V.tris(objects)` | Everything a direct child of the root (the FBX grandparent axis bug), export with the bundle's options, triangle count. |
| `w = W.Workshop(MATS, seed)` | The pieces themselves: `box`, `cylinder`, `lathe`, `tube`, `bar`, `prism`, `tower`; `w.build(name, collection, pos)` closes, checks and creates the object. |
| `M.render(png, target, distance, elevation, azimuth)` | Workbench render with a long lens, for every stage. |

Lengths in meters, front = −Y, left = +X, base at z = 0.

## Checklist before saying "done"
- [ ] Reference asked for (ideally a four-view sheet) and kept local; no brand in any name, material, comment or doc.
- [ ] Built bottom up, one stage per turn, each rendered, looked at and approved.
- [ ] Every moving piece separate with its pivot (knuckles, wheels, springs, doors, hood, hatch, steering wheel).
- [ ] Body from lofts, hollowed, cut with MANIFOLD cutters; panels cut from the same shell with a gap; open-pose
  render checked.
- [ ] Glass recessed with frames; windshield following the pillars; flares with few vertices closing on the skirt.
- [ ] Sides checked (L = the agreed side) on every suffix; names follow the convention.
- [ ] Every mesh closed (open 0, non_manifold 0, extra 0); no leftover cutters or temporary objects.
- [ ] Renders from the front, side, rear and 3/4 opened; PNG paths in the answer.
- [ ] Export only when asked: flattened, reimported and rendered.
