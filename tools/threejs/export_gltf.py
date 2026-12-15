"""Builds a segment's scene exactly like bounce/render/blender_render.py, then exports a GLB plus a per-frame
camera/visibility track (cam.json) for the three.js renderer, instead of rendering in Blender.

    blender -b --python export_gltf.py -- <bake.json> <outdir> --res 1080x1920
"""
import json
import os
import sys
import time

import bpy

T0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:]
STUDIO = os.environ["STUDIO"]
src_path = os.path.join(STUDIO, "bounce", "render", "blender_render.py")
src = open(src_path, encoding="utf8").read()
marker = "bpy.ops.render.render(animation=True)"
assert marker in src
src = src.replace(marker, "pass  # export instead of render")
src = src.replace('print("RENDERED"', 'print("BUILT"')
g = {"__file__": src_path, "__name__": "__main__"}
exec(compile(src, src_path, "exec"), g)

outdir = os.path.abspath(argv[1])
os.makedirs(outdir, exist_ok=True)
scene = bpy.context.scene
cam = scene.camera

# per-frame camera + visibility (handlers drive hide_render, which glTF cannot carry)
objs = [o for o in bpy.data.objects if o.type in ("MESH", "EMPTY", "CURVE")]
track, hidden_sets = [], []
toggling = set()
first_hidden = None
for f in range(scene.frame_start, scene.frame_end + 1):
    scene.frame_set(f)
    m = cam.matrix_world
    loc = m.to_translation()
    q = m.to_quaternion()
    track.append({"p": [loc.x, loc.y, loc.z], "q": [q.w, q.x, q.y, q.z],
                  "fov": cam.data.angle_y if cam.data.sensor_fit != "HORIZONTAL" else None,
                  "lens": cam.data.lens, "sw": cam.data.sensor_width, "sh": cam.data.sensor_height,
                  "fit": cam.data.sensor_fit})
    hid = {o.name for o in objs if o.hide_render}
    hidden_sets.append(hid)
    if first_hidden is None:
        first_hidden = hid
    toggling |= hid ^ first_hidden
for i, hid in enumerate(hidden_sets):
    track[i]["hide"] = sorted(hid & (toggling | first_hidden))

# faces: the head material mixes skin colour + face decal (glTF drops that), so ship the parts for three.js
import shutil
fdir = os.path.join(outdir, "faces")
os.makedirs(fdir, exist_ok=True)
heads = {}
for name, (node, orig) in g["face_nodes"].items():
    mat = node.id_data
    matname = next((m.name for m in bpy.data.materials if m.node_tree == mat), None)
    mix = next((n for n in mat.nodes if n.type == "MIX"), None)
    skin = list(mix.inputs[6].default_value)[:3] if mix else [1, 0.8, 0.6]
    own = None
    if orig and orig.filepath:
        own = "own_%s.png" % name
        shutil.copyfile(bpy.path.abspath(orig.filepath), os.path.join(fdir, own))
    per = [fr["actors"].get(name, {}).get("face") for fr in g["frames"]]
    for fn in set(p for p in per if p):
        p = os.path.join(g["FACES"], fn + ".png")
        if os.path.exists(p):
            shutil.copyfile(p, os.path.join(fdir, fn + ".png"))
    heads[name] = {"mat": matname, "skin": skin, "own": own, "per": per}
for i, fr in enumerate(track):
    fr["faces"] = {n: h["per"][i] for n, h in heads.items()}
heads = {n: {k: v for k, v in h.items() if k != "per"} for n, h in heads.items()}
w = bpy.data.worlds[0] if bpy.data.worlds else None
json.dump({"fps": scene.render.fps, "res": [scene.render.resolution_x, scene.render.resolution_y],
           "frames": track, "heads": heads, "look": g.get("LOOK", {}).get("name") if isinstance(g.get("LOOK"), dict) else None},
          open(os.path.join(outdir, "cam.json"), "w"))

# glTF: hidden-at-render objects must still export (visibility is driven from cam.json)
for o in objs:
    o.hide_viewport = False
    o.hide_set(False)
scene.frame_set(scene.frame_start)


# glTF only carries a plain colour or a direct image: procedural set materials (brick, noise, tinted tiles) would
# export as white. Bake each one down to its average colour so castles, villages and lawns keep their look.
def _avg_image(img):
    try:
        import numpy as np
        px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)[::97]
        return tuple(px[:, :3].mean(axis=0))
    except Exception:
        return None


def _flat_colour(node, seen):
    cols = []
    if node in seen:
        return cols
    seen.add(node)
    if node.type == "TEX_IMAGE" and node.image:
        c = _avg_image(node.image)
        if c:
            cols.append(c)
    if node.type == "VALTORGB":
        cols += [tuple(e.color[:3]) for e in node.color_ramp.elements]
    for inp in node.inputs:
        if inp.is_linked:
            for l in inp.links:
                cols += _flat_colour(l.from_node, seen)
        elif inp.type == "RGBA":
            cols.append(tuple(inp.default_value[:3]))
    return cols


for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    for n in m.node_tree.nodes:
        if n.type != "BSDF_PRINCIPLED":
            continue
        bc = n.inputs["Base Color"]
        if not bc.is_linked or bc.links[0].from_node.type == "TEX_IMAGE":
            continue
        cols = _flat_colour(bc.links[0].from_node, set())
        cols = [c for c in cols if 0.02 < sum(c) / 3 < 0.98] or cols
        if not cols:
            continue
        avg = [sum(c[k] for c in cols) / len(cols) for k in range(3)]
        for l in list(bc.links):
            m.node_tree.links.remove(l)
        bc.default_value = (avg[0], avg[1], avg[2], 1.0)
bpy.ops.export_scene.gltf(filepath=os.path.join(outdir, "scene.glb"), export_format="GLB",
                          export_animations=True, export_force_sampling=True, export_frame_range=True,
                          export_animation_mode="SCENE", export_cameras=False, export_lights=False,
                          export_apply=False, use_visible=False, export_extras=False)
print("EXPORTED", scene.frame_start, scene.frame_end, "in %.1fs" % (time.time() - T0), "->", outdir)
