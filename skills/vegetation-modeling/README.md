# vegetation-modeling

A [Claude Code](https://claude.com/claude-code) skill to model **trees, bushes, cacti, grass and ground cover in a toy
low-poly style** in Blender. Claude writes a Python generator script and builds the plant in stages (trunk, limbs,
canopy, fruits, ground), rendering each one for review.

The look: faceted trunks and limbs (few sides, flat shading, one soft arc), canopies of real diamond leaves colored by
light, fruit clusters, a separate ground object with fallen leaves, grass tufts and rocks. Leaf centers are baked into
UVs so an engine can flap every leaf in the wind; `engine/plant_wind.hlsl` has reference shader code for wind,
see-through near the player and a stippled shadow.

## What is inside
| Path | What it is |
|---|---|
| `SKILL.md` | The instructions Claude follows. |
| `scripts/plants.py` | Curves, faceted tubes, arched branches, leaves, leaf clouds, fruits, grass, rocks, leaf pivots, canopy anchors. |
| `scripts/workshop.py`, `scripts/rings.py` | The `Workshop` (one mesh, a material per face, seeded random) and ring tools. |
| `scripts/measure.py` | Renders for review (and reference measuring). |
| `examples/shade_tree.py` | A whole shade tree in 5 stages, with its ground. |
| `engine/plant_wind.hlsl` | Engine-side reference: per-leaf wind, see-through dither, stippled shadow. |

Try the example without Claude: `blender -b --factory-startup -P examples/shade_tree.py` prints the mesh check; open
Blender and run it from the Text Editor to see it.

## Requirements
- [Claude Code](https://claude.com/claude-code).
- [Blender](https://www.blender.org/download/) 4.2 or newer (tested on 5.2). Nothing else: the scripts only use
  Blender's bundled Python.
- Recommended: the [Blender MCP](https://github.com/ahujasid/blender-mcp) server, so Claude drives your open Blender
  live and sees the result:
  1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) (`uvx` comes with it).
  2. In Blender: Edit > Preferences > Add-ons > Install from Disk, pick the `addon.py` from the blender-mcp repository,
     enable it, then in the 3D view sidebar (N) open the BlenderMCP tab and click "Connect".
  3. Register the server in Claude Code: `claude mcp add blender -- uvx blender-mcp`.

  Without the MCP, Claude can still run every script in the background:
  `blender -b --factory-startup -P <script.py>` (add Blender to your PATH or use its full path).

## Install
Part of the [blender-object-bundle](../../README.md) plugin: install the bundle to get both skills. To use only
this one, copy this folder into a skills folder:
- for every project: `~/.claude/skills/vegetation-modeling/` (Windows: `%USERPROFILE%\.claude\skills\vegetation-modeling\`);
- for one project: `<project>/.claude/skills/vegetation-modeling/`.

Then ask Claude Code naturally ("model a palm tree", "add a bush with flowers"), or call it directly with `/vegetation-modeling`.

## Make it yours
The skill is generic on purpose. Put your project's rules in the project's `CLAUDE.md` (or a docs page it points to):
palette and material names, object name prefixes, where generators live, how to export, the look you like. Claude
reads them first and applies the skill on top.

## License
MIT: use it, change it, ship it in commercial projects. See `LICENSE`.
