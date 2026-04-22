#!/usr/bin/env python3
import argparse, os, subprocess, sys, shutil
from pathlib import Path
sys.path.append(str(Path(__file__).parent / "src"))

def run_unwrap(args):
    script = Path(__file__).parent / "src" / "blender_core.py"
    subprocess.run(["blender", "--background", "--python", str(script), "--", "--input", args.input, "--output", args.output], check=True)

def run_template(args):
    from template_gen import main
    main(args.input, args.output, args.resolution, args.line_width)

def run_align(args):
    from align_tool import run_gui, run_headless
    if args.no_gui: run_headless(args.template, args.texture, args.output, args.scale, args.offset_x, args.offset_y, args.fit)
    else: run_gui(args.template, args.texture, args.output, args.fit)

def run_bake(args):
    od = Path(args.output_dir); od.mkdir(parents=True, exist_ok=True)
    m_p = Path(args.model); t_p = Path(args.texture)
    shutil.copy(m_p, od/m_p.name); shutil.copy(t_p, od/t_p.name)
    mtl = od / (m_p.stem + ".mtl")
    with mtl.open("w") as f:
        f.write(f"newmtl Mat\nmap_Kd {t_p.name}\n")
    with (od/m_p.name).open("r") as f: lines = f.readlines()
    with (od/m_p.name).open("w") as f:
        f.write(f"mtllib {mtl.name}\n")
        for l in lines:
            f.write(l)
            if l.startswith("o ") or l.startswith("g "): f.write("usemtl Mat\n")
    print(f"Baked to {od}")

def run_render(args):
    script = Path(__file__).parent / "src" / "render_node.py"
    subprocess.run(["blender", "--background", "--python", str(script), "--", "--model", args.model, "--texture", args.texture, "--output", args.output], check=True)

def main():
    p = argparse.ArgumentParser(prog="wrap")
    sub = p.add_subparsers(dest="cmd", required=True)
    
    un = sub.add_parser("unwrap")
    un.add_argument("input"); un.add_argument("-o", "--output", default="output/model_uv.obj")
    
    tm = sub.add_parser("template")
    tm.add_argument("input"); tm.add_argument("-o", "--output", default="output/template.png")
    tm.add_argument("-r", "--resolution", type=int, default=4096); tm.add_argument("-w", "--line-width", type=int, default=1)
    
    m2t = sub.add_parser("mesh-to-template")
    m2t.add_argument("input"); m2t.add_argument("-o", "--output", default="output/template.png")
    
    al = sub.add_parser("align")
    al.add_argument("--template", required=True); al.add_argument("--texture", required=True)
    al.add_argument("-o", "--output", default="output/aligned.png")
    al.add_argument("--no-gui", action="store_true"); al.add_argument("--scale", type=float, default=1.0)
    al.add_argument("--offset-x", type=int, default=0); al.add_argument("--offset-y", type=int, default=0)
    al.add_argument("--fit", default="contain")
    
    bk = sub.add_parser("bake")
    bk.add_argument("--model", required=True); bk.add_argument("--texture", required=True)
    bk.add_argument("-o", "--output-dir", default="final_package")
    
    rd = sub.add_parser("render")
    rd.add_argument("--model", required=True); rd.add_argument("--texture", required=True)
    rd.add_argument("-o", "--output", default="output/render.png")
    
    args = p.parse_args()
    if args.cmd == "unwrap": run_unwrap(args)
    elif args.cmd == "template": run_template(args)
    elif args.cmd == "mesh-to-template":
        args.output = "output/model_uv.obj"
        run_unwrap(args)
        args.input = "output/model_uv.obj"
        args.output = "output/template.png"
        args.resolution = 4096; args.line_width = 1
        run_template(args)
    elif args.cmd == "align": run_align(args)
    elif args.cmd == "bake": run_bake(args)
    elif args.cmd == "render": run_render(args)

if __name__ == "__main__": main()
