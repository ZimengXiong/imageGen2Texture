import argparse, os, sys, bpy

def setup_render(model, tex, out):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    if hasattr(bpy.ops.wm, "obj_import"): bpy.ops.wm.obj_import(filepath=model)
    else: bpy.ops.import_scene.obj(filepath=model)
    obj = bpy.context.selected_objects[0]
    mat = bpy.data.materials.new(name="Mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    t_node = nodes.new("ShaderNodeTexImage")
    t_node.image = bpy.data.images.load(tex)
    mat.node_tree.links.new(t_node.outputs["Color"], bsdf.inputs["Base Color"])
    obj.data.materials.append(mat)
    bpy.ops.object.light_add(type="SUN", location=(5,5,10))
    bpy.ops.object.camera_add(location=(5,-5,5))
    cam = bpy.context.object
    cam.rotation_euler = (1.1, 0, 0.78)
    bpy.context.scene.camera = cam
    bpy.context.scene.render.filepath = out
    bpy.context.scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--model"); parser.add_argument("--texture"); parser.add_argument("--output")
    args = parser.parse_args(argv)
    setup_render(os.path.abspath(args.model), os.path.abspath(args.texture), os.path.abspath(args.output))
