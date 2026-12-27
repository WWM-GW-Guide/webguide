"""把 chapters/ 下的各页生成网站（GitHub Pages 用）。

用法（在仓库根目录）：python build_site.py
输出：_site/ 目录（首页 index.html、每页一个 html、图片、样式和搜索索引）。
推送到 main 分支后，GitHub Actions 会自动运行本脚本并发布，平时不需要在本地运行。

规则：
- 改内容请改 chapters/*.md。_site/ 是生成的，不要提交、不要手改。
- 文件名「序号-网址名-标题.md」：序号决定先后，网址名决定网址（03-basics-基本打法.md → basics.html）。
  下划线开头的文件（如 _待办.md）不会发布。每页属于哪一组见 GROUPS。
- 标题后面的 {#名字} 是固定锚点，网址就是 basics.html#名字。发到 Discord 的链接靠它，标题可以改，名字不要改。
  {#名字 fold} 的小节默认折叠。
- 站内链接写 [文字](网址名#锚点)，例如 [拆塔](advanced#tower)。指向不存在的小节时，脚本会报错。
- 「🖼️ 【附图：名称】」一行换成图片（名称 → 文件的对照表见 IMAGES）。紧挨着的几张合成一组可切换的标签页，中间空一行就分开显示。
- 旧网址（ch0.html … appendix.html）会自动跳到新位置，对照表见 REDIRECTS。
- 装了 Pillow（pip install pillow）时，配图会另存一份较小的 WebP 用于网页显示，点开大图时看原图。
- 环境变量 SITE_URL：网站地址，用于 Discord 链接预览图；GitHub Actions 里自动填写。
"""
import os, re, sys, html, json, shutil, datetime, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CH_DIR = os.path.join(HERE, "chapters")
IMG_DIR = os.path.join(HERE, "images")
SITE_SRC = os.path.join(HERE, "site")
OUT = os.path.join(HERE, "_site")

TITLE = "燕云十六声 · 百业战指南"
VERSION = "v2.0"
OWNER = "雪钰儿"  # 署名：页脚、首页和网页信息都用这两个
GUILD = "乱世尘湮"
DESCRIPTION = "北美百业「乱世尘湮」的燕云十六声（国际服 Where Winds Meet）百业战指南：规则和地图、战前准备、基本打法、进阶打法、各流派怎么打、指挥。"
IMG_MAX_W = 1600      # 网页里显示的小图（JPG，手机长按就能存）最大宽度；点开大图时用原图
IMG_QUALITY = 80
SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")
OG_IMAGE = "images/maps/gvg-map-marked.jpg"

IMAGES = {  # 配图名称 → 相对 images/ 的路径
    "战场地图 · 自家在左": "maps/gvg-map-marked.jpg",
    "战场地图 · 自家在右": "maps/gvg-map-marked-mirror.jpg",
    "怎么守塔": "../tips/out/tip-07-shouta.png",
    "怎么打鹅": "../tips/out/tip-08-dae.png",
    "怎么守鹅": "../tips/out/tip-09-shoue.png",
    "怎么搬树": "../tips/out/tip-10-banshu.png",
    "怎么挡树": "../tips/out/tip-11-dangshu.png",
    "看懂屏幕": "screenshots/hud-guide.jpg",
    "百业战性能设置": "screenshots/settings-gvg-performance.jpg",
    "画面设置（止戈场景）": "screenshots/settings-graphics-zhige.jpg",
    # 画好的配图：源文件在 figures/src/，用 figures/src/export.py 导出
    "怎么算赢": "figures/win.png",
    "几点干什么": "figures/time.png",
    "30 个人怎么分": "figures/teams.png",
    "开局怎么进攻": "figures/plan-attack.png",
    "开局怎么防守": "figures/plan-defend.png",
    "拆塔站哪": "../tips/out/tip-03-chaita.png",
    "塔什么时候打不动": "figures/towerdr.png",
    "八方枪轮流嘲讽": "figures/taunt.png",
    "野怪和首领在哪": "figures/jungle.png",
    "野怪和首领给什么": "figures/bosses.png",
    "轰炸鸡抢首领": "figures/chicken.png",
    "中场赢了拿什么": "figures/halftime.png",
    "逗币从哪来": "figures/coins.png",
    "倒了怎么办": "figures/revive.png",
    "设置照着改": "figures/settings.png",
    "止戈定音配哪条": "figures/affix.png",
    "被大吸了怎么办": "figures/pull.png",
    "中了招怎么办": "figures/counter.png",
    "奶妈碰到什么放什么": "figures/healer.png",
    "各流派干什么": "figures/classes.png",
    "无名蓄力节奏": "figures/wuming.png",
    "奶阵轮流和大抬": "figures/heal.png",
    "指挥技能": "figures/skills.png",
    "鼓舞士气": "figures/morale.png",
    "到点前先喊人": "figures/calls.png",
    "看到什么做什么": "figures/see.png",
}
GROUPS = [  # 目录分组：组名 → 网址名
    ("上场前", ["rules", "prep"]),
    ("打法", ["basics", "tips", "advanced", "classes"]),
    ("查阅", ["command", "glossary"]),
]
ENTRIES = [  # 首页的大按钮：文字、说明、链接
    ("第一次打", "看这一页就能上场", "basics"),
    ("看图就懂", "每件事一张图，能存能转发", "tips"),
    ("今晚要开打", "照着清单准备", "prep#checklist"),
    ("查我的流派", "带什么、怎么打", "classes"),
    ("今晚我指挥", "技能、逗币、喊人", "command"),
]
REDIRECTS = {  # 旧网址 → 新位置；键 "" 是整页，其他是旧锚点里的小节序号
    "ch0": {"": "index"},
    "ch1": {"": "rules", 1: "rules#win", 2: "rules#schedule", 3: "rules#schedule", 4: "rules#schedule", 5: "rules#time",
            6: "rules#win", 7: "basics", 8: "prep#affix"},
    "ch2": {"": "rules", 1: "rules#map", 2: "rules#map", 3: "rules#tower", 4: "rules#goose", 5: "rules#tree", 6: "rules#home",
            7: "rules#boss", 8: "rules#boss", 9: "rules#outpost", 10: "rules#halftime", 11: "rules#coin", 12: "rules#time"},
    "ch3": {"": "basics", 1: "prep#five", 2: "basics#move", 3: "basics#attack", 4: "advanced#goose", 5: "advanced#hucheng",
            6: "advanced#halftime", 7: "advanced#carry", 8: "advanced#hold", 9: "rules#revive", 10: "advanced#tricks", 11: "rules#boss"},
    "ch4": {"": "advanced", 1: "basics#survive", 2: "advanced#counter", 3: "advanced#fudi", 4: "advanced#counter", 5: "basics#teams"},
    "ch5": {"": "classes", 2: "classes#find", 3: "classes#wuming", 4: "classes#modao", 5: "classes#jiujian", 6: "classes#naima",
            7: "classes#shuangjian", 8: "classes#shuangdao", 9: "classes#qiansi", 10: "classes#chenchen", 11: "classes#other"},
    "ch6": {"": "prep#arts", 4: "advanced#arts", 5: "classes", 6: "advanced#arts"},
    "ch7": {"": "prep#affix", 4: "prep#buff", 5: "classes"},
    "ch8": {"": "command", 2: "command#check", 4: "command#skills", 5: "command#heal", 6: "command#calls", 7: "command#lineup",
            8: "command#halftime", 9: "command#voice"},
    "ch9": {"": "index"},
    "ch10": {"": "prep#settings"},
    "appendix": {"": "glossary", 2: "basics#see", 3: "index"},
}
PAGE_FILE = re.compile(r"^(\d\d)-([a-z]+)-(.+)\.md$")
HEAD_ID = re.compile(r"\s*\{#([a-z][a-z0-9-]*)(\s+fold)?\}\s*$")
FIG = re.compile(r"^🖼️\s*【附图：(.+?)】\s*$")
LIST = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")


def page_href(ref):
    """站内链接 basics#tower → basics.html#tower。"""
    page, _, anchor = ref.partition("#")
    return f"{page}.html" + (f"#{anchor}" if anchor else "")


def load_chapters():
    files = sorted(f for f in os.listdir(CH_DIR) if PAGE_FILE.match(f))
    chs = [(PAGE_FILE.match(f).group(2), f, open(os.path.join(CH_DIR, f), encoding="utf-8").read().splitlines())
           for f in files]
    grouped = [cid for _, cids in GROUPS for cid in cids]
    if sorted(grouped) != sorted(c[0] for c in chs):
        sys.exit("chapters/ 里的页面和 build_site.py 的 GROUPS 对不上：" + "、".join(sorted(set(grouped) ^ {c[0] for c in chs})))
    chs.sort(key=lambda c: grouped.index(c[0]))
    missing = [f"{fn}: {m.group(1)}" for _, fn, ls in chs for l in ls
               if (m := FIG.match(l)) and m.group(1) not in IMAGES]
    if missing:
        sys.exit("未知配图名称（请在 build_site.py 的 IMAGES 里补上）：\n" + "\n".join(missing))
    check_links(chs)
    return chs


def check_links(chs):
    """检查站内链接、首页按钮和旧网址跳转指向的小节都存在，锚点不重名。"""
    known, bad = {"index"}, []
    for cid, fn, ls in chs:
        known.add(cid)
        for l in ls:
            if re.match(r"#{2,3} ", l) and (m := HEAD_ID.search(l)):
                if f"{cid}#{m.group(1)}" in known: bad.append(f"{fn}: 锚点重名 {m.group(1)}")
                known.add(f"{cid}#{m.group(1)}")
            elif l.startswith("## "):
                bad.append(f"{fn}: 小节缺少固定锚点 {{#名字}}：{l}")
    refs = [(fn, r) for _, fn, ls in chs for l in ls for r in re.findall(r"\]\(([^)\s]+)\)", l) if not re.match(r"https?:", r)]
    refs += [("ENTRIES", e[2]) for e in ENTRIES] + [("REDIRECTS", r) for m in REDIRECTS.values() for r in m.values()]
    bad += [f"{where}: 链接指向不存在的小节 {r}" for where, r in refs if r not in known]
    if bad: sys.exit("\n".join(bad))


# ---------------------------------------------------------------- 图片
def prepare_images():
    """把 images/ 整个复制到 _site/images/；有 Pillow 时为配图另存小图 JPG。返回 名称 → (显示用, 原图, 宽, 高)。"""
    shutil.copytree(IMG_DIR, os.path.join(OUT, "images"))
    try:
        from PIL import Image
    except ImportError:
        Image = None
        print("没有 Pillow：配图直接用原图（pip install pillow 可以生成更小的 JPG）")
    out = {}
    for name, rel in IMAGES.items():
        src = os.path.join(IMG_DIR, rel)
        if not os.path.exists(src):
            sys.exit(f"找不到配图文件：images/{rel}（{name}）")
        if rel.startswith("../"):                    # 放在别处的图（一图流），复制进 images/ 再用
            rel = "tips/" + os.path.basename(rel)
            os.makedirs(os.path.join(OUT, "images", "tips"), exist_ok=True)
            shutil.copyfile(src, os.path.join(OUT, "images", rel))
        full = "images/" + rel
        if Image is None:
            out[name] = (full, full, None, None)
            continue
        im = Image.open(src).convert("RGB")
        if im.width > IMG_MAX_W:
            im = im.resize((IMG_MAX_W, round(im.height * IMG_MAX_W / im.width)), Image.LANCZOS)
        web_rel = os.path.splitext(rel)[0] + "-lite.jpg"
        im.save(os.path.join(OUT, "images", web_rel), "JPEG", quality=IMG_QUALITY, optimize=True)
        out[name] = ("images/" + web_rel, full, im.width, im.height)
    return out


def figure_texts():
    """图上的字（figures/src/export.py 导出），用来做搜索和图片说明。名称 → 文字。"""
    path = os.path.join(IMG_DIR, "figures", "text.json")
    texts = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    return {n: texts.get(os.path.splitext(os.path.basename(rel))[0], "") for n, rel in IMAGES.items()}


FIG_TEXT = figure_texts()


def figure_html(names, imgs):
    figs = []
    for n in names:
        src, full, w, h = imgs[n]
        cls = ' class="tall"' if IMAGES[n].startswith(("figures/", "../tips/")) else ""
        alt = html.escape(f"{n}：{FIG_TEXT[n]}" if FIG_TEXT[n] else n)
        size = f' width="{w}" height="{h}"' if w else ""
        figs.append(f'<figure{cls}><img src="{src}" data-full="{full}"{size} alt="{alt}" loading="lazy" decoding="async">'
                    f'<figcaption>图：{html.escape(n)} · <a href="{full}" target="_blank" rel="noopener">看原图</a></figcaption></figure>')
    if len(names) == 1:
        return figs[0]
    labels = [n.split(" · ", 1)[-1] for n in names]
    tabs = "".join(f'<button type="button">{html.escape(t)}</button>' for t in labels)
    return f'<div class="figtabs"><div class="tabs">{tabs}</div>{"".join(figs)}</div>'


# ---------------------------------------------------------------- Markdown → HTML
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*(?=\S)(.+?)(?<=\S)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2) if "://" in m.group(2) else page_href(m.group(2)))}">{m.group(1)}</a>', s)
    return s


def render_blocks(lines):
    """Discord 风格 Markdown 的块级转换：换行即换行；支持列表（可嵌套）、引用、分隔线、粗体等。"""
    out, para, stack = [], [], []  # stack: [(indent, tag)]

    def flush_para():
        if not para: return
        if len(para) == 1 and re.fullmatch(r"\*\*[^*]+\*\*[：:]?", para[0].strip()):
            out.append(f'<p class="label">{inline(para[0].strip())}</p>')
        else:
            out.append("<p>" + "<br>".join(inline(p.strip()) for p in para) + "</p>")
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
            out.append("<blockquote>" + render_blocks(q) + "</blockquote>")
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
            out.append(f"<li{cls}>{inline(text)}")
            i += 1; continue
        if stack and l.startswith(" "):        # 列表项的续行
            out.append("<br>" + inline(l.strip())); i += 1; continue
        close_lists()
        para.append(l); i += 1
    flush_para(); close_lists()
    return "\n".join(out)


def preprocess(lines, imgs):
    """配图占位行 → 预渲染块（紧挨着的配图合成一组，空一行就分开）；紧挨着下一个标题的分隔线去掉（小节本身有分隔）。"""
    pre, i = [], 0
    while i < len(lines):
        if FIG.match(lines[i]):
            names = []
            while i < len(lines) and FIG.match(lines[i]):
                names.append(FIG.match(lines[i]).group(1)); i += 1
            pre.append("\x00" + figure_html(names, imgs)); continue
        if re.fullmatch(r"\s*-{3,}\s*", lines[i]):
            j = i + 1
            while j < len(lines) and not lines[j].strip(): j += 1
            if j >= len(lines) or lines[j].startswith("#"):
                i += 1; continue
        pre.append(lines[i]); i += 1
    return pre


def to_text(fragment):
    t = re.sub(r'<figure.*? alt="(.*?)".*?</figure>', r" \1 ", fragment, flags=re.S)   # 图上的字也能搜到
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def build_chapter(cid, lines, imgs):
    """返回 (正文 HTML, 本章小节目录项, 搜索索引条目)。"""
    page = f"{cid}.html"
    parts, buf, toc_items, index = [], [], [], []
    sec = sub = 0
    intro_open = False
    closers = []    # 还没关闭的小节：[(级别, 结束标签)]
    ch_title = next((l[2:].strip() for l in lines if l.startswith("# ")), cid)
    cur = None      # 当前搜索条目
    l2_title = ""

    def flush():
        if buf:
            h = render_blocks(buf)
            parts.append(h)
            if cur is not None: cur["h"].append(h)
            buf.clear()

    def new_entry(hid, title):
        e = {"u": f"{page}#{hid}", "t": title, "c": ch_title, "h": []}
        index.append(e)
        return e

    def close(level):
        while closers and closers[-1][0] >= level:
            parts.append(closers.pop()[1])

    for l in preprocess(lines, imgs):
        if l.startswith("# "):
            flush()
            parts.append(f'<h1 id="{cid}">{inline(l[2:].strip())}</h1><div class="intro">')
            intro_open = True
            cur = new_entry(cid, ch_title)
            continue
        if l.startswith("## ") or l.startswith("### "):
            flush()
            if intro_open: parts.append("</div>\x01"); intro_open = False
            level = 3 if l.startswith("### ") else 2
            text = l[level + 1:].strip()
            m = HEAD_ID.search(text)
            text = HEAD_ID.sub("", text)
            close(level)
            if level == 2:
                sec += 1; sub = 0
                hid = m.group(1)
                l2_title = text
                toc_items.append((f"{page}#{hid}", text))
            else:
                sub += 1
                hid = m.group(1) if m else f"{toc_items[-1][0].split('#')[1]}-{sub}"
            head = f'<h{level} id="{hid}">{inline(text)}<a class="anchor" href="#{hid}" title="复制这一节的链接">🔗</a></h{level}>'
            if m and m.group(2):
                parts.append(f'<section class="sec l{level}"><details><summary>{head}</summary>')
                closers.append((level, "</details></section>"))
            else:
                parts.append(f'<section class="sec l{level}">{head}')
                closers.append((level, "</section>"))
            cur = new_entry(hid, text if level == 2 else f"{l2_title} › {text}")
            continue
        buf.append(l)
    flush()
    if intro_open: parts.append("</div>\x01")
    close(2)
    for e in index:
        e["x"] = to_text("\n".join(e.pop("h")))
    index = [e for e in index if e["x"] or e["u"] != f"{page}#{cid}"]  # 去掉没有导语的章首条目
    jump = '<nav class="jump" aria-label="本页内容">' + "".join(
        f'<a href="#{u.split("#")[1]}">{html.escape(t)}</a>' for u, t in toc_items) + "</nav>"
    return "\n".join(parts).replace("\x01", jump, 1), toc_items, index


# ---------------------------------------------------------------- 页面
def build_date():
    try:
        d = subprocess.run(["git", "log", "-1", "--format=%cs"], cwd=HERE, capture_output=True, text=True).stdout.strip()
        if d: return d
    except FileNotFoundError:
        pass
    return datetime.date.today().isoformat()


def og_tags(title, desc, page):
    tags = [f'<meta name="author" content="{OWNER}">',
            f'<meta property="og:type" content="website">',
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
    titles = {cid: next((l[2:].strip() for l in ls if l.startswith("# ")), fn) for cid, fn, ls in chs}
    order = [c[0] for c in chs]

    built, index = {}, []
    for cid, fn, lines in chs:
        body, items, idx = build_chapter(cid, lines, imgs)
        built[cid] = (body, items)
        index += idx

    def toc_html(current):
        out = []
        for name, cids in GROUPS:
            lis = []
            for cid in cids:
                cls = "ch open" if cid == current else "ch"
                cur = ' aria-current="page"' if cid == current else ""
                subs = "".join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for u, t in built[cid][1])
                lis.append(f'<li class="{cls}"><a href="{cid}.html"{cur}>{html.escape(titles[cid])}</a><ol>{subs}</ol></li>')
            out.append(f'<p class="grp">{name}</p><ol>{"".join(lis)}</ol>')
        return "".join(out)

    tpl = open(os.path.join(SITE_SRC, "page.html"), encoding="utf-8").read()

    def write_page(fname, page_title, desc, content, cid=""):
        page = (tpl.replace("{{PAGE_TITLE}}", html.escape(page_title))
                   .replace("{{DESC}}", html.escape(desc))
                   .replace("{{OG}}", og_tags(page_title, desc, fname))
                   .replace("{{SITE_TITLE}}", TITLE).replace("{{OWNER}}", OWNER).replace("{{GUILD}}", GUILD)
                   .replace("{{VERSION}}", VERSION).replace("{{DATE}}", today).replace("{{YEAR}}", today[:4])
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
        desc = f"{titles[cid]}：" + "、".join(t for _, t in items[:6]) if items else DESCRIPTION
        write_page(f"{cid}.html", f"{titles[cid]} | {TITLE}", desc,
                   f'<article class="chapter">\n{body}\n{nav}</article>', cid)

    # 首页
    entries = "".join(f'<a class="entry" href="{page_href(ref)}"><b>{t}</b><span>{d}</span></a>' for t, d, ref in ENTRIES)
    groups = ""
    for name, cids in GROUPS:
        cards = "".join(f'<a class="card" href="{cid}.html"><b>{html.escape(titles[cid])}</b>'
                        f'<span>{html.escape(" · ".join(t for _, t in built[cid][1][:5]))}</span></a>' for cid in cids)
        groups += f'<h2 class="cards-h">{name}</h2>\n<div class="cards">{cards}</div>\n'
    home = f"""<div class="cover" id="top">
  <h1>{TITLE}</h1>
  <p>拆塔，打鹅，把对面的树搬回家。你现在要找什么？</p>
  <div class="entries">{entries}</div>
</div>
{groups}<div class="guild"><b>北美百业「{GUILD}」</b><p>这份指南是{OWNER}为「{GUILD}」写的。我们在北美打百业战，欢迎来游戏里找我们。</p></div>
<p class="home-note">国际服简体中文客户端。时间和数值以游戏内为准，标 ⚠️ 的还没在游戏里确认。写错了，在频道里说一声。</p>"""
    write_page("index.html", TITLE, DESCRIPTION, home)

    # 404
    write_page("404.html", f"页面不存在 | {TITLE}", DESCRIPTION,
               '<div class="cover"><h1>页面不存在</h1><p>链接可能已经变了。<a href="index.html">回到首页</a>，或者用左边的搜索框找一找。</p></div>')

    # 旧网址跳转：ch3.html#ch3-7 → advanced.html#carry
    for old, m in REDIRECTS.items():
        table = json.dumps({str(k): page_href(v) for k, v in m.items()}, ensure_ascii=False)
        first = page_href(m[""])
        open(os.path.join(OUT, f"{old}.html"), "w", encoding="utf-8").write(
            f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>{TITLE}</title><meta name="robots" content="noindex">'
            f'<script>var m={table},k=(location.hash.match(/-(\\d+)/)||[])[1];location.replace(m[k]||m[""])</script>'
            f'<noscript><meta http-equiv="refresh" content="0;url={first}"></noscript></head>'
            f'<body><a href="{first}">这一页搬家了，点这里</a></body></html>')

    # 样式、脚本、搜索索引
    for f in ("style.css", "app.js"):
        shutil.copyfile(os.path.join(SITE_SRC, f), os.path.join(OUT, "assets", f))
    with open(os.path.join(OUT, "assets", "search-index.js"), "w", encoding="utf-8") as f:
        f.write("window.GUIDE_INDEX=" + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()

    print(f"wrote {OUT}: {len(order)} 页 + 首页，{len(index)} 条搜索索引，{len(imgs)} 张配图")


if __name__ == "__main__":
    main()
