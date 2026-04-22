import argparse
import os
import sys
import bpy

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

def import_obj(filepath):
    existing = set(bpy.data.objects)
    if hasattr(bpy.ops.wm, "obj_import"):
        bpy.ops.wm.obj_import(filepath=filepath)
    else:
        bpy.ops.import_scene.obj(filepath=filepath)
    return [obj for obj in bpy.data.objects if obj not in existing and obj.type == "MESH"]

def ensure_single_mesh(objects):
    if not objects: raise RuntimeError("No mesh found.")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects: obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1: bpy.ops.object.join()
    return bpy.context.view_layer.objects.active

def unwrap(obj):
    if not obj.data.uv_layers: obj.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.03, area_weight=0.0, correct_aspect=True, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode="OBJECT")

def export_obj(path):
    if hasattr(bpy.ops.wm, "obj_export"):
        bpy.ops.wm.obj_export(filepath=path)
    else:
        bpy.ops.export_scene.obj(filepath=path, use_uvs=True, use_materials=False)

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    clear_scene()
    obj = ensure_single_mesh(import_obj(os.path.abspath(args.input)))
    unwrap(obj)
    export_obj(os.path.abspath(args.output))

if __name__ == "__main__":
    main()
