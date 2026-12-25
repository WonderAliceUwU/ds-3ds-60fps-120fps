"""python rows.py <name> ...  first row of each out/poky/sheet_<name>.png, stacked in out/poky/m.png"""
import os, sys; from PIL import Image
O = os.path.abspath(__file__ + "/../../../../out/poky"); o = Image.new("RGB", (1600, 240 * len(sys.argv[1:])))
for k, n in enumerate(sys.argv[1:]): o.paste(Image.open(f"{O}/sheet_{n}.png").crop((0, 0, 1600, 240)), (0, 240 * k))
o.save(O + "/m.png")
