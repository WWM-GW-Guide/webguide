"""把 chapters/ 下的各章生成多页网站（GitHub Pages 用）。

用法（在仓库根目录）：python build_site.py
输出：_site/ 目录（首页 index.html、每章一页 ch0.html … ch10.html、appendix.html、图片、样式和搜索索引）。
推送到 main 分支后，GitHub Actions 会自动运行本脚本并发布，平时不需要在本地运行。

规则（和原来的单文件版一致）：
- 章节文件是唯一的编辑源：改内容请改 chapters/*.md。_site/ 是生成的，不要提交、不要手改。
- 按文件名排序（00 导读 … 10 设置，99 附录）；文件名开头的数字决定网址：00 → ch0.html，99 → appendix.html。
- 去掉每章末尾的「## 待补充（编写组用，发布前删除）」一节。
- 「🖼️ 【附图：名称】」一行换成图片（名称 → 文件的对照表见 IMAGES；新增配图时把图片放进 images/ 并在这里加一行）。
  连续几张配图合成一组可切换的标签页（例如战场地图「自家在左 / 自家在右」）。
- 正文里的「第X章」自动变成跳转链接；标题前的 🟢🟡🔴 决定该小节的「新手 / 进阶 / 指挥」层级筛选。
- 装了 Pillow（pip install pillow）时，配图会另存一份较小的 WebP 用于网页显示，点开大图时看原图；没有 Pillow 就直接用原图。
- 环境变量 SITE_URL：网站地址，用于 Discord 链接预览图；GitHub Actions 里自动填写。
"""
import os, re, sys, html, json, shutil, datetime, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CH_DIR = os.path.join(HERE, "chapters")
IMG_DIR = os.path.join(HERE, "images")
SITE_SRC = os.path.join(HERE, "site")
OUT = os.path.join(HERE, "_site")

TITLE = "燕云十六声 · 百业战指南"
VERSION = "v1.0"
DESCRIPTION = "燕云十六声（国际服 Where Winds Meet）百业战指南：地图与目标、流程、分工、流派配装、指挥、游戏设置。新手到指挥都能用。"
IMG_MAX_W = 1600      # 网页里显示的 WebP 最大宽度（像素）；点开大图时用原图
IMG_QUALITY = 80
SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")
OG_IMAGE = "images/maps/gvg-map-original-light-marked.jpg"

IMAGES = {  # 配图名称 → 相对 images/ 的路径
    "战场地图 · 自家在左": "maps/gvg-map-original-light-marked.jpg",
    "战场地图 · 自家在右": "maps/gvg-map-original-light-marked-mirror.jpg",
    "拆塔分路与站位": "tactics/gvg-tactic-1-towers.jpg",
    "打鹅站位": "tactics/gvg-tactic-2-goose.jpg",
    "搬树路线与护树阵型": "tactics/gvg-tactic-3-tree.jpg",
    "防守站位": "tactics/gvg-tactic-4-defense.jpg",
    "野区与首领": "tactics/gvg-tactic-5-jungle.jpg",
    "清人组合（3-2-1）": "tactics/gvg-tactic-6-wipe.jpg",
    "百业战性能设置": "screenshots/settings-gvg-performance.jpg",
    "画面设置（止戈场景）": "screenshots/settings-graphics-zhige.jpg",
}
CN_NUM = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}
INTERNAL = re.compile(r"^## 待补充（编写组用，发布前删除）")
EMOJI = re.compile(r"^[\U0001F000-\U0001FAFF☀-➿️\s]+")
FIG = re.compile(r"^🖼️\s*【附图：(.+?)】\s*$")
LEVELS = {"🟢": "g", "🟡": "y", "🔴": "r"}
LIST = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
CH_REF = re.compile(r"第(十[一二三四五六七八九]?|[零一二三四五六七八九])章")


def cn_num(s):
    if len(s) == 2:
        return 10 + CN_NUM[s[1]]
    return CN_NUM[s]


def chapter_id(fn):
    n = fn.split("-", 1)[0]
    return "appendix" if n == "99" else f"ch{int(n)}"


def strip_internal(lines):
    out, skip = [], False
    for l in lines:
        if INTERNAL.match(l):
            skip = True; continue
        if skip and (l.startswith("## ") or l.startswith("# ")):
            skip = False
        if not skip:
            out.append(l)
    while out and out[-1].strip() in ("", "---"):  # 去掉章尾多余的分隔线
        out.pop()
    return out


def load_chapters():
    files = sorted(f for f in os.listdir(CH_DIR) if re.match(r"\d\d-.*\.md$", f))
    chs = [(chapter_id(f), f, strip_internal(open(os.path.join(CH_DIR, f), encoding="utf-8").read().splitlines()))
           for f in files]
    missing = [f"{fn}: {m.group(1)}" for _, fn, ls in chs for l in ls
               if (m := FIG.match(l)) and m.group(1) not in IMAGES]
    if missing:
        sys.exit("未知配图名称（请在 build_site.py 的 IMAGES 里补上）：\n" + "\n".join(missing))
    return chs


# ---------------------------------------------------------------- 图片
def prepare_images():
    """把 images/ 整个复制到 _site/images/；有 Pillow 时为配图另存 WebP。返回 名称 → (显示用, 原图, 宽, 高)。"""
    shutil.copytree(IMG_DIR, os.path.join(OUT, "images"))
    try:
        from PIL import Image
    except ImportError:
        Image = None
        print("没有 Pillow：配图直接用原图（pip install pillow 可以生成更小的 WebP）")
    out = {}
    for name, rel in IMAGES.items():
        src = os.path.join(IMG_DIR, rel)
        if not os.path.exists(src):
            sys.exit(f"找不到配图文件：images/{rel}（{name}）")
        full = "images/" + rel
        if Image is None:
            out[name] = (full, full, None, None)
            continue
        im = Image.open(src).convert("RGB")
        if im.width > IMG_MAX_W:
            im = im.resize((IMG_MAX_W, round(im.height * IMG_MAX_W / im.width)), Image.LANCZOS)
        web_rel = os.path.splitext(rel)[0] + ".webp"
        im.save(os.path.join(OUT, "images", web_rel), "WEBP", quality=IMG_QUALITY, method=6)
        out[name] = ("images/" + web_rel, full, im.width, im.height)
    return out


def figure_html(names, imgs):
    figs = []
    for n in names:
        src, full, w, h = imgs[n]
        size = f' width="{w}" height="{h}"' if w else ""
        figs.append(f'<figure><img src="{src}" data-full="{full}"{size} alt="{html.escape(n)}" loading="lazy" decoding="async">'
                    f'<figcaption>图：{html.escape(n)} · <a href="{full}" target="_blank" rel="noopener">看原图</a></figcaption></figure>')
    if len(names) == 1:
        return figs[0]
    labels = [n.split(" · ", 1)[-1] for n in names]
    tabs = "".join(f'<button type="button">{html.escape(t)}</button>' for t in labels)
    return f'<div class="figtabs"><div class="tabs">{tabs}</div>{"".join(figs)}</div>'


# ---------------------------------------------------------------- Markdown → HTML
def inline(s, ids, link=True):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*(?=\S)(.+?)(?<=\S)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', s)
    if link:
        def rep(m):
            cid = f"ch{cn_num(m.group(1))}"
            return f'<a href="{cid}.html">{m.group(0)}</a>' if cid in ids else m.group(0)
        s = CH_REF.sub(rep, s)
    return s


def render_blocks(lines, ids):
    """Discord 风格 Markdown 的块级转换：换行即换行；支持列表（可嵌套）、引用、分隔线、粗体等。"""
    out, para, stack = [], [], []  # stack: [(indent, tag)]

    def flush_para():
        if not para: return
        if len(para) == 1 and re.fullmatch(r"\*\*[^*]+\*\*[：:]?", para[0].strip()):
            out.append(f'<p class="label">{inline(para[0].strip(), ids)}</p>')
        else:
            out.append("<p>" + "<br>".join(inline(p.strip(), ids) for p in para) + "</p>")
        para.clear()

    def close_lists(indent=-1):
        while stack and stack[-1][0] > indent:
            out.append(f"</li></{stack.pop()[1]}>")

    i = 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("\x00"):              # 预先渲染好的块（配图）
            flush_para(); close_lists(); out.append(l[1:]); i += 1; continue
        if not l.strip():
            flush_para(); close_lists(); i += 1; continue
        if re.fullmatch(r"\s*(-{3,}|\*{3,})\s*", l):
            flush_para(); close_lists(); out.append("<hr>"); i += 1; continue
        if l.lstrip().startswith(">"):
            flush_para(); close_lists()
            q = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                q.append(re.sub(r"^\s*>\s?", "", lines[i])); i += 1
            out.append("<blockquote>" + render_blocks(q, ids) + "</blockquote>")
            continue
        m = LIST.match(l)
        if m:
            flush_para()
            ind = len(m.group(1).expandtabs(4))
            tag = "ol" if m.group(2)[0].isdigit() else "ul"
            text = m.group(3)
            close_lists(ind)
            if stack and stack[-1][0] == ind and stack[-1][1] != tag:
                close_lists(ind - 1)
            if stack and stack[-1][0] == ind:
                out.append("</li>")
            else:
                start = int(m.group(2)[:-1]) if tag == "ol" else 1
                out.append(f"<{tag}{f' start={start}' if start != 1 else ''}>")
                stack.append((ind, tag))
            cls = ""
            t = re.match(r"\[( |x|X)\]\s+(.*)", text)
            if t:
                text = ("☑ " if t.group(1).lower() == "x" else "☐ ") + t.group(2); cls = ' class="task"'
            out.append(f"<li{cls}>{inline(text, ids)}")
            i += 1; continue
        if stack and l.startswith(" "):        # 列表项的续行
            out.append("<br>" + inline(l.strip(), ids)); i += 1; continue
        close_lists()
        para.append(l); i += 1
    flush_para(); close_lists()
    return "\n".join(out)


def preprocess(lines, imgs):
    """配图占位行 → 预渲染块（连续的配图合成一组）；紧挨着下一个标题的分隔线去掉（小节本身有分隔）。"""
    pre, i = [], 0
    while i < len(lines):
        if FIG.match(lines[i]):
            names = []
            while i < len(lines) and (FIG.match(lines[i]) or (not lines[i].strip() and i + 1 < len(lines) and FIG.match(lines[i + 1]))):
                if FIG.match(lines[i]): names.append(FIG.match(lines[i]).group(1))
                i += 1
            pre.append("\x00" + figure_html(names, imgs)); continue
        if re.fullmatch(r"\s*-{3,}\s*", lines[i]):
            j = i + 1
            while j < len(lines) and not lines[j].strip(): j += 1
            if j >= len(lines) or lines[j].startswith("#"):
                i += 1; continue
        pre.append(lines[i]); i += 1
    return pre


def to_text(fragment):
    t = re.sub(r"<figure.*?</figure>", " ", fragment, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def build_chapter(cid, lines, ids, imgs):
    """返回 (正文 HTML, 本章小节目录项, 搜索索引条目)。"""
    page = f"{cid}.html"
    parts, buf, toc_items, index = [], [], [], []
    sec = sub = 0
    intro_open = open_l2 = open_l3 = False
    ch_title = next((l[2:].strip() for l in lines if l.startswith("# ")), cid)
    cur = None      # 当前搜索条目
    l2_title = ""

    def flush():
        if buf:
            h = render_blocks(buf, ids)
            parts.append(h)
            if cur is not None: cur["h"].append(h)
            buf.clear()

    def new_entry(hid, title):
        e = {"u": f"{page}#{hid}", "t": title, "c": ch_title, "h": []}
        index.append(e)
        return e

    for l in preprocess(lines, imgs):
        if l.startswith("# "):
            flush()
            parts.append(f'<h1 id="{cid}">{inline(l[2:].strip(), ids, False)}<a class="anchor" href="#{cid}">#</a></h1><div class="intro">')
            intro_open = True
            cur = new_entry(cid, ch_title)
            continue
        if l.startswith("## ") or l.startswith("### "):
            flush()
            lvl3 = l.startswith("### ")
            text = l[4:].strip() if lvl3 else l[3:].strip()
            lv = LEVELS.get(text[:1])
            attr = f' data-lv="{lv}"' if lv else ""
            plain = EMOJI.sub("", text).strip()
            if intro_open: parts.append("</div>"); intro_open = False
            if open_l3: parts.append("</section>"); open_l3 = False
            if lvl3:
                sub += 1; hid = f"{cid}-{sec}-{sub}"
                parts.append(f'<section class="sec l3"{attr}><h3 id="{hid}">{inline(text, ids, False)}<a class="anchor" href="#{hid}">#</a></h3>')
                open_l3 = True
                cur = new_entry(hid, f"{l2_title} › {plain}" if l2_title else plain)
            else:
                if open_l2: parts.append("</section>")
                sec += 1; sub = 0; hid = f"{cid}-{sec}"
                parts.append(f'<section class="sec l2"{attr}><h2 id="{hid}">{inline(text, ids, False)}<a class="anchor" href="#{hid}">#</a></h2>')
                open_l2 = True
                l2_title = plain
                cur = new_entry(hid, plain)
                toc_items.append(f'<li{attr}><a href="{page}#{hid}"><span class="dot {lv or "n"}"></span>{html.escape(plain)}</a></li>')
            continue
        buf.append(l)
    flush()
    if intro_open: parts.append("</div>")
    if open_l3: parts.append("</section>")
    if open_l2: parts.append("</section>")
    for e in index:
        e["x"] = to_text("\n".join(e.pop("h")))
    index = [e for e in index if e["x"] or e["u"] != f"{page}#{cid}"]  # 去掉没有导语的章首条目
    return "\n".join(parts), toc_items, index


# ---------------------------------------------------------------- 页面
def build_date():
    try:
        d = subprocess.run(["git", "log", "-1", "--format=%cs"], cwd=HERE, capture_output=True, text=True).stdout.strip()
        if d: return d
    except FileNotFoundError:
        pass
    return datetime.date.today().isoformat()


def og_tags(title, desc, page):
    tags = [f'<meta property="og:type" content="website">',
            f'<meta property="og:site_name" content="{html.escape(TITLE)}">',
            f'<meta property="og:title" content="{html.escape(title)}">',
            f'<meta property="og:description" content="{html.escape(desc)}">']
    if SITE_URL:
        tags += [f'<meta property="og:url" content="{SITE_URL}/{"" if page == "index.html" else page}">',
                 f'<meta property="og:image" content="{SITE_URL}/{OG_IMAGE}">',
                 '<meta name="twitter:card" content="summary_large_image">']
    return "\n".join(tags)


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets"))
    today = build_date()
    stamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    chs = load_chapters()
    imgs = prepare_images()
    ids = {c[0] for c in chs}
    titles = {cid: next((l[2:].strip() for l in ls if l.startswith("# ")), fn) for cid, fn, ls in chs}
    order = [c[0] for c in chs]

    built, index = {}, []
    for cid, fn, lines in chs:
        body, items, idx = build_chapter(cid, lines, ids, imgs)
        built[cid] = (body, items)
        index += idx

    def toc_html(current):
        lis = []
        for cid in order:
            cls = "ch open" if cid == current else "ch"
            cur = ' aria-current="page"' if cid == current else ""
            lis.append(f'<li class="{cls}"><a href="{cid}.html"{cur}>{html.escape(titles[cid])}</a><ol>{"".join(built[cid][1])}</ol></li>')
        return "<ol>" + "".join(lis) + "</ol>"

    tpl = open(os.path.join(SITE_SRC, "page.html"), encoding="utf-8").read()

    def write_page(fname, page_title, desc, content, cid=""):
        page = (tpl.replace("{{PAGE_TITLE}}", html.escape(page_title))
                   .replace("{{DESC}}", html.escape(desc))
                   .replace("{{OG}}", og_tags(page_title, desc, fname))
                   .replace("{{SITE_TITLE}}", TITLE)
                   .replace("{{VERSION}}", VERSION).replace("{{DATE}}", today)
                   .replace("{{STAMP}}", stamp).replace("{{PAGE}}", fname).replace("{{CID}}", cid)
                   .replace("{{TOC}}", toc_html(cid))
                   .replace("{{CONTENT}}", content))
        open(os.path.join(OUT, fname), "w", encoding="utf-8").write(page)

    # 各章
    for n, cid in enumerate(order):
        body, items = built[cid]
        nav = '<nav class="chnav">'
        nav += f'<a class="pv" href="{order[n-1]}.html">← {html.escape(titles[order[n-1]])}</a>' if n > 0 else '<a class="pv" href="index.html">← 首页</a>'
        if n + 1 < len(order):
            nav += f'<a class="nx" href="{order[n+1]}.html">{html.escape(titles[order[n+1]])} →</a>'
        nav += "</nav>"
        secs = [re.sub(r"<[^>]+>", "", i) for i in items][:6]
        desc = f"{titles[cid]}：" + "、".join(html.unescape(s) for s in secs) if secs else DESCRIPTION
        write_page(f"{cid}.html", f"{titles[cid]} | {TITLE}", desc,
                   f'<article class="chapter">\n{body}\n{nav}</article>', cid)

    # 首页
    cards = []
    for cid in order:
        secs = [html.unescape(re.sub(r"<[^>]+>", "", i)) for i in built[cid][1]]
        brief = " · ".join(secs[:4]) + (" …" if len(secs) > 4 else "")
        cards.append(f'<a class="card" href="{cid}.html"><b>{html.escape(titles[cid])}</b><span>{html.escape(brief)}</span></a>')
    home = f"""<div class="cover" id="top">
  <h1>{TITLE}</h1>
  <div class="meta">{VERSION} · 更新于 {today} · 国际服（Where Winds Meet）简体中文客户端</div>
  <ul>
    <li>时间、数值以游戏内为准；标 ⚠️ 的内容待游戏内核实。</li>
    <li>左边（手机点左上角「☰ 目录」）是目录，最上面的搜索框可以搜全文；勾选「新手 / 进阶 / 指挥」只看对应层级的小节。</li>
    <li>点图片可以看大图；地图和示意图都可以放大看细节。</li>
  </ul>
  <a class="start" href="{order[0]}.html">第一次来？先读「{html.escape(titles[order[0]])}」→</a>
</div>
<h2 class="cards-h">全部章节</h2>
<div class="cards">{"".join(cards)}</div>"""
    write_page("index.html", TITLE, DESCRIPTION, home)

    # 404
    write_page("404.html", f"页面不存在 | {TITLE}", DESCRIPTION,
               '<div class="cover"><h1>页面不存在</h1><p>链接可能已经变了。<a href="index.html">回到首页</a>，或者用左边的搜索框找一找。</p></div>')

    # 样式、脚本、搜索索引
    for f in ("style.css", "app.js"):
        shutil.copyfile(os.path.join(SITE_SRC, f), os.path.join(OUT, "assets", f))
    with open(os.path.join(OUT, "assets", "search-index.js"), "w", encoding="utf-8") as f:
        f.write("window.GUIDE_INDEX=" + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()

    print(f"wrote {OUT}: {len(order)} 章 + 首页，{len(index)} 条搜索索引，{len(imgs)} 张配图")


if __name__ == "__main__":
    main()
