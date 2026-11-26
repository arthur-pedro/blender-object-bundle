# blender-object-bundle

Three [Claude Code](https://claude.com/claude-code) skills to model **toy low-poly game art in Blender**, packaged as a
Claude Code plugin:

| Skill | Use it for |
|---|---|
| [`object-modeling`](skills/object-modeling/README.md) | Props, furniture, street pieces, houses, shops: anything built. |
| [`vegetation-modeling`](skills/vegetation-modeling/README.md) | Trees, bushes, cacti, grass, flowers and the ground under them. |
| [`vehicle-modeling`](skills/vehicle-modeling/README.md) | Cars, vans, trucks: built bottom up like an assembly line, every moving part a separate piece with its pivot. |

Claude does not push vertices by hand. It writes a **Python generator script** (the script is the source, the mesh is
output), runs it in Blender, checks the mesh is closed, renders it next to your reference and changes numbers until
it matches. Every change rebuilds the piece from scratch, so it stays clean and repeatable.

![Half-timbered house](examples/half_timbered_house/half_timbered_house.png)

## The style in one paragraph
Simple chubby shapes with exaggerated proportions; sharp corners or a single straight chamfer, never a bevel or smooth
shading; details as recesses with straight walls; walls that bend once at the waist; drawn roofs (concave slopes, a
dipped ridge, curled ends); accessories thickened, fewer and oversized (fat protruding frames, few thick bars, big roof
plates, oversized lanterns, big-leaf plants); and everything a little crooked at the end, so nothing looks like CAD.
Trees get faceted trunks, arched limbs and canopies of real diamond leaves. Vehicles get caricature proportions
(big wheels, tall cabin, short overhangs), a hollow body carved by cutters, doors that open on hinges and glass set
inside thick frames. Every skill starts from **your reference** (ideally images in 3 or 4 views) and models *that*
piece in the style; they teach principles, not templates. No brand names or logos, ever.

## Requirements
- [Claude Code](https://claude.com/claude-code).
- [Blender](https://www.blender.org/download/) 4.2 or newer (tested on 5.2). The scripts only use Blender's bundled
  Python (`bpy`, `bmesh`, `mathutils`): nothing to pip install.
- Recommended: the [Blender MCP](https://github.com/ahujasid/blender-mcp) server, so Claude drives your open Blender
  live, sees the scene and takes screenshots:
  1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) (`uvx` comes with it).
  2. In Blender: Edit > Preferences > Add-ons > Install from Disk, pick the `addon.py` from the blender-mcp repository,
     enable it, then in the 3D view sidebar (N) open the BlenderMCP tab and click "Connect".
  3. Register the server in Claude Code: `claude mcp add blender -- uvx blender-mcp`.

  Without the MCP, Claude still runs every script in the background with `blender -b --factory-startup -P <script.py>`
  (put Blender on your PATH or use its full path) and shows you the rendered PNGs.

## Install

### As a plugin (recommended)
Inside Claude Code:
```
/plugin marketplace add arthur-pedro/blender-object-bundle
/plugin install blender-object-bundle@blender-object-bundle
```
All the skills become available in every project. Update later with `/plugin marketplace update blender-object-bundle`.

### By hand
Clone the repository and copy (or symlink) the skill folders into a skills folder:
- for every project: `~/.claude/skills/` (Windows: `%USERPROFILE%\.claude\skills\`);
- for one project: `<project>/.claude/skills/`.

```bash
git clone https://github.com/arthur-pedro/blender-object-bundle.git
cp -r blender-object-bundle/skills/object-modeling blender-object-bundle/skills/vegetation-modeling \n      blender-object-bundle/skills/vehicle-modeling ~/.claude/skills/
```

## How to use
Ask in plain words; Claude picks the right skill:

- "Model this mailbox. The reference is in `refs/mailbox_front.png` and `refs/mailbox_side.png`."
- "Make a small bakery with a striped awning, like this photo."
- "I want a palm tree for the beach level."
- "Model a toy delivery van from this four-view sheet, one stage at a time."
- "Teach me to model this bench by hand in Blender, step by step."

Or call a skill directly: `/object-modeling`, `/vegetation-modeling` or `/vehicle-modeling` (as a plugin:
`/blender-object-bundle:object-modeling`).

What happens next:
1. **Reference first.** Claude asks for your reference (best: front, side and 3/4 or top views; a FBX/GLB also works)
   and whether it is an exact match or only mood. It lists the 3 to 6 traits that define the piece and how each one
   becomes stylized, so you can correct it before any modeling.
2. **Measure.** With a model file, it imports it next to the piece, locked, and measures sections by height. With an
   image, it estimates sizes from something known (a 2.1 m door) and tells you.
3. **Generate.** It writes the generator in a scratch folder, with all numbers at the top, and builds the piece in its
   own collection.
4. **Check and show.** The mesh must come out closed (`open 0, non_manifold 0, extra 0`); it renders the same views as
   your reference, opens the PNGs itself and only then shows you the result, with the paths.
5. **Iterate.** You point at what to change ("the roof is too flat", "fewer bars"); it changes numbers and rebuilds.
   Nothing is exported until you ask.

### Make it yours
The skills are generic on purpose. Put your project's rules in its `CLAUDE.md` (or a docs page it points to): palette
and material names, object name prefixes, where generators live, how and when to export, the look you like. Claude
reads them first and applies the skills on top.

## Examples
[`examples/`](examples/README.md) has finished pieces made with these skills, each a standalone generator plus a
render. Run any of them without Claude:

```bash
blender -b --factory-startup -P examples/half_timbered_house/half_timbered_house.py
```

It prints the mesh check. To see it, open Blender, load the script in the Text Editor and press Run Script, or render a
PNG with the helper:

```bash
blender -b --factory-startup -P tools/render_example.py -- examples/half_timbered_house/half_timbered_house.py out.png
```

Each skill also ships its own small teaching examples: `skills/object-modeling/examples/street_lamp.py`,
`skills/object-modeling/examples/cottage.py`, `skills/vegetation-modeling/examples/shade_tree.py` and
`skills/vehicle-modeling/examples/toy_hatchback.py`.

## Repository layout
| Path | What it is |
|---|---|
| `.claude-plugin/` | Plugin and marketplace manifests. |
| `skills/object-modeling/` | `SKILL.md` (the instructions) and `scripts/`: `rings.py` (rings, recesses, bend, mesh check), `workshop.py` (the `Workshop`: crooked boxes, lathe, tubes, tiles, planks, stones; walls by floors, drawn roofs, lean), `architecture.py` (windows, doors, frames, lanterns, roof plates...), `measure.py` (reference import, sections, compare, render). |
| `skills/vegetation-modeling/` | `SKILL.md`, `scripts/plants.py` (faceted tubes, arched branches, leaves, fruit, grass, rocks, leaf pivots, canopy anchors) and `engine/plant_wind.hlsl` (reference shader: per-leaf wind, see-through dither, stippled shadow). |
| `skills/vehicle-modeling/` | `SKILL.md`, `scripts/vehicle.py` (section lofts, hollow shell, MANIFOLD cutters, opening panels with hinge pivots, paint by face rule, flattening for FBX) and `examples/toy_hatchback.py` (a 4-door hatchback in 7 stages). |
| `examples/` | Finished pieces: generator + render each. |
| `tools/render_example.py` | Runs a generator in a clean scene and renders a framed 3/4 view. |

## License
MIT: use it, change it, ship it in commercial projects. See [`LICENSE`](LICENSE).
