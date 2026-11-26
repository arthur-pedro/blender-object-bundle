# Examples

Finished pieces made with the skills for a road-trip game set in Brazil. Each folder has the generator script and
a 3/4 render. Every script is standalone: it only imports the skills' `scripts/` folders from this repository and
Blender's bundled Python.

The scripts are the real result of the method, not tutorials: all numbers at the top, the piece built from blocks and
floors, walls bent by `profile`, roofs drawn by `bend_roof`, everything leaning at the end, the mesh checked closed.
Read them to see how a reference becomes a stylized piece; do not paste them into your own buildings (the skills ask
for your reference and model *that* piece).

| | Piece | What to look at |
|---|---|---|
| ![](half_timbered_house/half_timbered_house.png) | [`half_timbered_house`](half_timbered_house/half_timbered_house.py) | Modeled from a single 3/4 illustration. A ground floor that flares like a skirt, an upper floor jutting over fat corbels, chunky half-timbering, diamond-lattice windows, an arched door in a few fat stones, a very steep shingle roof whose gable tip flicks up, dormers, a mushroom-capped chimney, ivy. |
| ![](sertao_townhouse/sertao_townhouse.png) | [`sertao_townhouse`](sertao_townhouse/sertao_townhouse.py) | A two-storey town house from the Brazilian backcountry ("sertão"): garage with grille gates, a tiled balcony under big roof plates, a hammock, a flat roof with a water tank; protruding window frames, an oversized sconce, a big-leaf potted plant. |
| ![](porch_house/porch_house.png) | [`porch_house`](porch_house/porch_house.py) | A single-storey house with a front porch: barrel tiles as big pieces, 4 fat columns, a tiled porch floor, rocking chairs, hanging ferns, a caricature lantern; a kitchen lean-to with a wood-stove chimney; a yard wall with a spear gate, a tree, chickens and a clothesline. |
| ![](northeast_house/northeast_house.png) | [`northeast_house`](northeast_house/northeast_house.py) | A Brazilian northeast house with a gabled parapet front, barrel-tile roof, a raised sidewalk, string chairs, mandacaru cacti and a cistern. |
| ![](corner_store/corner_store.png) | [`corner_store`](corner_store/corner_store.py) | A corner store ("bodega", the sign spells its name) with a chamfered corner, a block-letter sign, roll-up doors, an awning, shelves inside, a family house at the back and a water tower. |
| ![](street_pole/street_pole.png) | [`street_pole`](street_pole/street_pole.py) | A concrete street light pole that tapers, with a swan-neck arm, a luminaire with an amber lens (separate objects for the housing, lens and bulb) and insulators. |
| ![](toy_hatchback/toy_hatchback.png) | [`toy_hatchback`](../skills/vehicle-modeling/examples/toy_hatchback.py) | Made with `vehicle-modeling` from a four-view sheet: a boxy 4-door toy hatchback built bottom up (platform, axles and knuckles, springs, wheels, a hollow shell carved by cutters, doors/hood/hatch on hinges, recessed glass, few-vertex flares, lights, interior, camera and cargo slots). The generator lives in the skill's `examples/`; this folder has the renders ([rear](toy_hatchback/toy_hatchback_rear.png)) and the car driving at night in a Unity game, headlights on ([in game](toy_hatchback/toy_hatchback_in_game.png)). |
| ![](juazeiro_tree/juazeiro_tree.png) | [`juazeiro_tree`](juazeiro_tree/juazeiro_tree.py) | A juazeiro (*Ziziphus joazeiro*), a backcountry tree, made with `vegetation-modeling`: faceted trunk and limbs, fruit clusters, a separate ground with fallen leaves, grass and rocks. The canopy is a set of anchor empties for an engine foliage system, so the render shows the bare structure. |

## Run one
```bash
# build it and print the mesh check (open / non_manifold / extra must be 0)
blender -b --factory-startup -P examples/porch_house/porch_house.py

# build it in a clean scene and render a framed 3/4 view
blender -b --factory-startup -P tools/render_example.py -- examples/porch_house/porch_house.py porch_house.png
```

Live, in an open Blender (Text Editor or the Blender MCP):
```python
p = r"/path/to/blender-object-bundle/examples/porch_house/porch_house.py"
exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__file__": p, "__name__": "__main__"})
```
Each piece goes into its own collection. Run it again after changing a number: the piece is rebuilt from scratch, and
the same seed always gives the same crooked look.

Colors are placeholders for the renders (a small toy palette); in a game the engine usually repaints by material name.
