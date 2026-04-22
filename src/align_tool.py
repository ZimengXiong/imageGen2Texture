import io, tkinter as tk
from PIL import Image

def build_aligned(tex_rgba, out_size, mode, sx, sy, ox, oy):
    ow, oh = out_size; sw, sh = tex_rgba.size
    if mode == "stretch": bsx, bsy = ow/sw, oh/sh
    elif mode == "cover": s = max(ow/sw, oh/sh); bsx = bsy = s
    else: s = min(ow/sw, oh/sh); bsx = bsy = s
    fsx, fsy = max(1e-6, bsx*sx), max(1e-6, bsy*sy)
    nw, nh = max(1, int(sw*fsx)), max(1, int(sh*fsy))
    res = tex_rgba.resize((nw, nh), Image.Resampling.LANCZOS)
    aligned = Image.new("RGBA", (ow, oh), (0,0,0,0))
    aligned.alpha_composite(res, ((ow-nw)//2 + int(ox), (oh-nh)//2 + int(oy)))
    return aligned

def run_gui(temp_path, tex_path, out_path, mode="contain"):
    root = tk.Tk(); root.title("Aligner")
    temp = Image.open(temp_path).convert("RGBA")
    tex = Image.open(tex_path).convert("RGBA")
    ow, oh = temp.size; ds = min(1.0, 1000/max(ow, oh))
    canvas = tk.Label(root); canvas.pack(side="left")
    ctrl = tk.Frame(root); ctrl.pack(side="right", padx=10)
    sx = tk.DoubleVar(value=1.0); ox = tk.DoubleVar(value=0.0); oy = tk.DoubleVar(value=0.0)
    state = {"photo": None}
    def update(*_):
        aligned = build_aligned(tex, (ow, oh), mode, sx.get(), sx.get(), ox.get(), oy.get())
        prev = Image.new("RGBA", (ow, oh), (255,255,255,255))
        prev.alpha_composite(aligned)
        t_overlay = temp.copy(); a = t_overlay.split()[3].point(lambda p: int(p*0.8)); t_overlay.putalpha(a)
        prev.alpha_composite(t_overlay)
        if ds < 1.0: prev = prev.resize((int(ow*ds), int(oh*ds)), Image.Resampling.BILINEAR)
        buf = io.BytesIO(); prev.save(buf, format="PNG")
        state["photo"] = tk.PhotoImage(data=buf.getvalue())
        canvas.config(image=state["photo"])
    tk.Scale(ctrl, variable=sx, from_=0.1, to=3.0, resolution=0.01, label="Scale", orient="horizontal", command=update).pack()
    tk.Button(ctrl, text="Save", command=lambda: (build_aligned(tex, (ow, oh), mode, sx.get(), sx.get(), ox.get(), oy.get()).save(out_path), root.destroy())).pack()
    update(); root.mainloop()

def run_headless(temp_p, tex_p, out_p, sx=1.0, ox=0, oy=0, mode="contain"):
    temp = Image.open(temp_p)
    tex = Image.open(tex_p).convert("RGBA")
    build_aligned(tex, temp.size, mode, sx, sx, ox, oy).save(out_p)
    print(f"Saved to {out_p}")
