"""Run an example generator in a clean scene and render it (Workbench, 85 mm lens, framed to the result).

    blender -b --factory-startup -P tools/render_example.py -- <example.py> <out.png> [azimuth] [elevation]

azimuth 0 = from the front (-Y), positive turns the camera towards +X. Defaults: 40 and 12 degrees (a 3/4 view).
Prints the mesh check of every object the example builds.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "skills", "object-modeling", "scripts"))
import measure  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(args) < 2:
    raise SystemExit(__doc__)
script, out = os.path.abspath(args[0]), os.path.abspath(args[1])
azimuth = float(args[2]) if len(args) > 2 else 40.0
elevation = float(args[3]) if len(args) > 3 else 12.0

for o in list(bpy.data.objects):                      # the factory scene comes with a cube
    if o.type == "MESH":
        bpy.data.objects.remove(o)

exec(compile(open(script, encoding="utf-8").read(), script, "exec"), {"__file__": script, "__name__": "__main__"})
bpy.context.view_layer.update()                       # world matrices of objects placed by the script

pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == "MESH" and o.visible_get()
       for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)])
hi = Vector([max(p[i] for p in pts) for i in range(3)])
size = max((hi - lo).x, (hi - lo).y, (hi - lo).z)
distance = size / 2 / math.tan(math.atan(18 / 85)) * 1.3
measure.render(out, (lo + hi) / 2, distance, elevation, azimuth, res=(1200, 1200))
print("rendered", out, "size", tuple(round(v, 2) for v in hi - lo))
