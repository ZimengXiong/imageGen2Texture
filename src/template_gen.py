from pathlib import Path
from PIL import Image, ImageDraw

def parse_uv_edges(path: Path):
    uvs, edges = [], set()
    with path.open("r", errors="ignore") as f:
        for line in f:
            if line.startswith("vt "):
                p = line.split()
                uvs.append((float(p[1]), float(p[2])))
            elif line.startswith("f "):
                tokens = line.split()[1:]
                face = []
                for t in tokens:
                    p = t.split("/")
                    if len(p) > 1 and p[1]:
                        idx = int(p[1])
                        face.append(idx - 1 if idx > 0 else len(uvs) + idx)
                for i in range(len(face)):
                    a, b = face[i], face[(i+1)%len(face)]
                    if a != b: edges.add(tuple(sorted((a, b))))
    return uvs, edges

def draw_template(uvs, edges, res, line_width):
    img = Image.new("RGBA", (res, res), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    m = res - 1
    for a, b in edges:
        if a < len(uvs) and b < len(uvs):
            ua, va = uvs[a]; ub, vb = uvs[b]
            draw.line((ua*m, (1-va)*m, ub*m, (1-vb)*m), fill=(0,0,0,255), width=line_width)
    return img

def save_image(img, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() in [".jpg", ".jpeg"]:
        rgb = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "RGBA": rgb.paste(img, mask=img.split()[3])
        else: rgb.paste(img)
        rgb.save(path, quality=95)
    else:
        img.save(path)

def main(inp, out, res=4096, lw=1):
    uvs, edges = parse_uv_edges(Path(inp))
    img = draw_template(uvs, edges, res, lw)
    save_image(img, out)
    print(f"Template saved to {out}")
