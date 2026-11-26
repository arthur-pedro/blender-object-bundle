# vehicle-modeling

A [Claude Code](https://claude.com/claude-code) skill to model **cars, vans, trucks and other wheeled vehicles in a
toy low-poly style** in Blender: caricature proportions, chunky readable details, and every moving part a separate
object with its pivot, ready to become a mechanic in a game.

![Toy hatchback](../../examples/toy_hatchback/toy_hatchback.png)

Claude writes a Python generator script and builds the vehicle **like an assembly line, bottom up, one stage at a
time**, rendering each stage for your approval:

1. platform and chassis;
2. axles and steering knuckles (pivot at the kingpin);
3. springs and dampers;
4. wheels (rim, hubcap, tire);
5. a hollow body shell carved by boolean cutters, with doors, hood and hatch cut from it with a real gap and a hinge
   pivot;
6. recessed glass with thick frames, bumpers, few-vertex fender flares, lights, mirrors, handles, wipers, plates and
   trim;
7. interior, steering wheel, a driver camera and cargo slots;
8. colors and, only when you ask, a flat FBX export the engine reads by name.

It never uses brand names or logos: the vehicle gets its own name, and reference images stay on your machine.

## What is inside
| Path | What it is |
|---|---|
| `SKILL.md` | The instructions Claude follows. |
| `scripts/vehicle.py` | Section lofts, hollow shell, boolean cutters (MANIFOLD), opening panels, paint by face rule, per-object mesh check, empties, flattening for FBX and export. |
| `scripts/workshop.py`, `scripts/rings.py` | The `Workshop` (one mesh, a material per face, seeded random: box, cylinder, lathe, tube, bar, prism) and ring tools. |
| `scripts/measure.py` | Renders for review. |
| `examples/toy_hatchback.py` | A whole boxy 4-door hatchback in 7 stages, plus the export. |

Try the example without Claude: `blender -b --factory-startup -P examples/toy_hatchback.py` builds it and prints the
mesh check of every piece; open Blender and run it from the Text Editor (set `STAGE = 4` in its globals to see only
the running gear).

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
Part of the [blender-object-bundle](../../README.md) plugin: install the bundle to get all the skills. To use only
this one, copy this folder into a skills folder:
- for every project: `~/.claude/skills/vehicle-modeling/` (Windows: `%USERPROFILE%\.claude\skills\vehicle-modeling\`);
- for one project: `<project>/.claude/skills/vehicle-modeling/`.

Then ask Claude Code naturally ("model this little van, the reference sheet is in `refs/`", "make the pickup's doors
open"), or call it directly with `/vehicle-modeling`.

## Make it yours
The skill is generic on purpose. Put your project's rules in the project's `CLAUDE.md` (or a docs page it points to):
the name suffixes your engine looks for, which side is "left", the axis convention, the palette and material names,
where generators live and how to export. Claude reads them first and applies the skill on top.

## License
MIT: use it, change it, ship it in commercial projects. See `LICENSE`.
