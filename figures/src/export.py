"""导出指南正文的配图。改了 *.html 之后运行：python3 figures/src/export.py [图名 ...]
  images/figures/<图名>.png    全尺寸 2160 宽，网页点开看的大图（小图 -lite.jpg 在生成网站时自动做）
  images/figures/text.json     图上的字，给网站搜索和读屏用
加 --masters <目录>：另存一套 <中文名>.png / .psd（分图层）/ -lite.jpg。
需要 node + playwright、Pillow、psd-tools、思源黑体（Noto Sans SC）。
"""
import glob, importlib.util, json, os, re, shutil, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "images", "figures")
_spec = importlib.util.spec_from_file_location("tips_export", os.path.join(ROOT, "tips", "src", "export.py"))
_tips = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_tips)   # 和一图流共用存图的函数
save_layers = _tips.save_set


def main():
    args = sys.argv[1:]
    masters = None
    if "--masters" in args:
        i = args.index("--masters"); masters = os.path.abspath(args[i + 1]); del args[i:i + 2]
        os.makedirs(masters, exist_ok=True)
    names = args or sorted(os.path.basename(p)[:-5] for p in glob.glob(f"{HERE}/*.html"))
    os.makedirs(OUT, exist_ok=True)
    sys.path.insert(0, ROOT)
    from build_site import IMAGES
    label = {v: k for k, v in IMAGES.items()}
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["node", f"{HERE}/render.js", tmp, *names], check=True)
        for n in names:
            layers = [(os.path.basename(p)[3:-4], Image.open(p).convert("RGBA")) for p in sorted(glob.glob(f"{tmp}/{n}/*.png"))]
            stem = label.get(f"figures/{n}.png", n)
            save_layers(layers, tmp, stem)
            shutil.copyfile(f"{tmp}/{stem}.png", f"{OUT}/{n}.png")
            if masters:
                for e in (".png", ".psd", "-lite.jpg"):
                    shutil.copyfile(f"{tmp}/{stem}{e}", f"{masters}/{stem}{e}")
        path = f"{OUT}/text.json"
        texts = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
        texts.update(json.load(open(f"{tmp}/text.json", encoding="utf-8")))
    texts = {k: re.sub(r"\s+", " ", texts[k]) for k in sorted(texts) if os.path.exists(f"{HERE}/{k}.html")}
    json.dump(texts, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
