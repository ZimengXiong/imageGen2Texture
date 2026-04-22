# image gen (uv) wrapping

single-shot texture generation for the GPU poor, inspired by today's (Apr 21/26) launch of image-2

the idea is to use an imageGen model to create an UV texture map to texture a 3d model from a single (or multiple) source images.s

e.g.
![](flow.png)
[view in Excalidraw](https://excalidash.alpacawebservices.com/shared/f5b5dfde-1ab5-4a3b-bad7-f619d094bb49)

The artifacts from this flow^ are included in this repository.

I originally wanted to do this bc of the image-2 announcment today, but I actually realized that NB is still a lot better at this task, and the textures (and meshes) that image-2 gives out are demonstrably worse:


| Image 2 | NB |
|-|-|
|![](image2v1.png)|![](nanobanana.png)|
|![](image2v2.png)||

And if you are wondering why I did not give Image 2 the same prompt, it's because Image 2 would start talking to me about how it can't generate one for me:

![](image2-refusal.png)

And even after such back and forth, it still could not do it:
![](image2-backnforth.png)

But hey, atleast it generates panoramas of Googleplex pretty nicely!
![](image2-googleplex.png)

If you're wondering, "doesn't Hunyuan3D have a `-paint` model specifically for texture gen?", yes, it does, but like all great texture generation models, it doesn't work on M{PS, LX}, and I have decided to take a break trying to [port that over](https://blog.zimengxiong.com/#post/porting-hunyuan3d-2-texture-generation-to-apple-silicon-mps), every great texture generation model seems to be reliant on `spconv` or `nvdiffrast`, for good reason.

# Usage
0. Install blender and uv

1. Convert a raw 3D mesh into a UV-mapped OBJ and a 2D wireframe template.

```bash
python3 wrap.py mesh-to-template assets/model.obj -o output/template.png
```

2. Generate the texture

3. Once you have your aligned texture, apply it to the model for final use.

```bash
python3 wrap.py bake --model output/model_uv.obj --texture output/aligned.png -o final_release/
```
