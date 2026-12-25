"""一图流导出：每张存三个文件。
usage: python3 export.py <输出目录> [图名 ...]      例：python3 export.py ../out tip-03-chaita
  <图名>.png        全尺寸 2160×2820
  <图名>.psd        同样大小，分图层（图层名就是网页里 layer('…') 的名字）
  <图名>-lite.jpg   1080 宽，手机上复制、贴 Discord 用
需要 node + playwright、Pillow、psd-tools。
"""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageChops
from psd_tools import PSDImage

HERE = os.path.dirname(os.path.abspath(__file__))


def save_set(layers, out, stem, lite_w=1080, quality=85):
    """layers：[(图层名, RGBA 图)]，从下到上。存 PNG、PSD、小图 JPG，并核对 PSD 合起来和 PNG 一样。"""
    flat = Image.new("RGBA", layers[0][1].size, (255, 255, 255, 255))
    for _, im in layers:
        flat = Image.alpha_composite(flat, im)
    flat = flat.convert("RGB")
    flat.save(f"{out}/{stem}.png")
    psd = PSDImage.frompil(flat.convert("RGBA"))   # RGBA 才能存图层透明；这也是文件自带的合成预览图
    for l in list(psd):
        psd.remove(l)
    for name, im in layers:
        box = im.getchannel("A").getbbox()
        psd.create_pixel_layer(im.crop(box), name=name, top=box[1], left=box[0])
    psd.save(f"{out}/{stem}.psd")
    lite = flat.resize((lite_w, round(flat.height * lite_w / flat.width)), Image.LANCZOS) if flat.width > lite_w else flat
    lite.save(f"{out}/{stem}-lite.jpg", quality=quality, optimize=True, progressive=False)
    # 核对
    back = PSDImage.open(f"{out}/{stem}.psd")
    names = [l.name for l in back]
    assert names == [n for n, _ in layers], names
    comp = Image.new("RGBA", flat.size, (255, 255, 255, 255))
    for l in back:
        full = Image.new("RGBA", flat.size, (0, 0, 0, 0)); full.paste(l.topil().convert("RGBA"), l.offset)
        comp = Image.alpha_composite(comp, full)
    worst = max(hi for _, hi in ImageChops.difference(comp.convert("RGB"), flat).getextrema())
    assert worst <= 2, (stem, worst)
    print(stem, flat.size, "图层：" + "、".join(names),
          *(f"{e} {os.path.getsize(f'{out}/{stem}{e}') / 1e6:.1f}MB" for e in (".png", ".psd", "-lite.jpg")))


if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or [os.path.basename(p)[:-5] for p in sorted(glob.glob(f"{HERE}/tip-*.html"))]
    for n in names:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["node", f"{HERE}/render.js", f"{HERE}/{n}.html", tmp, "layers"], check=True)
            layers = []
            for p in sorted(glob.glob(f"{tmp}/*.png")):
                layers.append((os.path.basename(p)[3:-4], Image.open(p).convert("RGBA")))
            save_set(layers, out, n)
