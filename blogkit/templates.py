from __future__ import annotations

import hashlib
import html
import re
from datetime import date

from .config import (
    earliest_date,
    ASSETS_DIR,
    AUTHOR,
    COUNT_NS,
    GISCUS,
    NAV,
    SITE_BIO,
    SITE_DESC,
    SITE_NAME,
    SITE_SUB,
    SITE_TITLE,
    SITE_URL,
    START_DATE,
)
from .content import Post, SiteStats, by_category, by_tag, by_year, related_posts

e = html.escape

# 中文断行：在标点后给浏览器一个优先断点，避免把「改名」「段位」这类双字词劈开
_BREAK_AFTER = re.compile(r"([：、，。！？；·—])")


def tt(title: str) -> str:
    """转义 + 在标点后插入 <wbr>，浏览器会优先在那里断行。"""
    return _BREAK_AFTER.sub(r"\1<wbr>", e(title))


def asset_version(name: str) -> str:
    path = ASSETS_DIR / name
    if not path.exists():
        return "0"
    return hashlib.sha1(path.read_bytes()).hexdigest()[:8]


# 每篇文章一个稳定的"光谱"，按标题哈希取色相。
# 色相限制在暖色区间（朱红→橙→赭），保证全站是一个调子，不会冒蓝绿。
def split_chars(text: str) -> str:
    """把站名拆成单字 span，好让 CSS 逐字浮现。"""
    out = []
    for i, ch in enumerate(text):
        out.append(f'<span class="ch" style="--i:{i}">{e(ch)}</span>')
    return "".join(out)


def spectrum(seed: str) -> tuple[str, str, str]:
    digest = hashlib.sha1(seed.encode("utf-8")).hexdigest()
    hue = 2 + int(digest[:4], 16) % 20
    second = (hue + 14) % 360
    return (
        f"hsl({hue} 66% 52%)",
        f"hsl({second} 60% 34%)",
        f"hsl({(hue + 350) % 360} 30% 12%)",
    )


def spectrum_css(seed: str) -> str:
    a, b, c = spectrum(seed)
    return f"radial-gradient(120% 120% at 20% 15%,{a} 0%,{b} 42%,{c} 100%)"


_ICON = {
    "search": '<circle cx="11" cy="11" r="6.4"/><path d="m15.8 15.8 3.9 3.9"/>',
    "close": '<path d="m6.8 6.8 10.4 10.4M17.2 6.8 6.8 17.2"/>',
    "menu": '<path d="M4 8h16M4 16h16"/>',
    "sun": (
        '<circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2'
        'M5.6 5.6l1.4 1.4M17 17l1.4 1.4M18.4 5.6 17 7M7 17l-1.4 1.4"/>'
    ),
    "moon": '<path d="M20 14.4A8.4 8.4 0 0 1 9.6 4 8.6 8.6 0 1 0 20 14.4Z"/>',
    "arrow-down": '<path d="M12 4v15M6 13l6 6 6-6"/>',
    "arrow-up": '<path d="M12 20V5M6 11l6-6 6 6"/>',
    "arrow-right": '<path d="M4 12h15M13 6l6 6-6 6"/>',
    "arrow-left": '<path d="M20 12H5M11 6l-6 6 6 6"/>',
    "rss": '<path d="M5 18.5a1.2 1.2 0 1 0 0-.1Z"/><path d="M5 11a8 8 0 0 1 8 8M5 5a14 14 0 0 1 14 14"/>',
    "dot": '<circle cx="12" cy="12" r="3.4"/>',
}


def icon(name: str) -> str:
    return (
        f'<svg class="i" viewBox="0 0 24 24" fill="none" aria-hidden="true" '
        f'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
        f'stroke-linejoin="round">{_ICON.get(name, "")}</svg>'
    )


def nav_html(prefix: str, active: str, cls: str = "") -> str:
    parts = []
    for label, href, key in NAV:
        on = ' is-on' if key == active else ""
        cur = ' aria-current="page"' if key == active else ""
        parts.append(f'<a class="{cls}{on}" href="{prefix}{href}"{cur}>{label}</a>')
    return "".join(parts)


def banner(prefix: str, active: str, *, overlay: bool = False) -> str:
    cls = "bar bar-overlay" if overlay else "bar"
    drawer_links = "".join(
        f'<a href="{prefix}{href}"{" class=is-on aria-current=page" if key == active else ""}>{label}</a>'
        for label, href, key in NAV
    )
    return f"""<header class="{cls}" id="bar">
  <div class="bar-in">
    <a class="brand" href="{prefix}index.html">{e(SITE_NAME)}<span>的大窝</span></a>
    <nav class="bar-nav" aria-label="主导航">{nav_html(prefix, active)}</nav>
    <div class="bar-tools">
      <button class="tool" id="search-open" type="button" aria-label="搜索">{icon("search")}</button>
      <button class="tool tool-theme" id="theme-toggle" type="button" aria-label="切换明暗" aria-pressed="false">
        <span class="t-icon t-sun">{icon("sun")}</span>
        <span class="t-icon t-moon">{icon("moon")}</span>
      </button>
      <button class="tool burger" id="menu-open" type="button" aria-label="打开菜单" aria-expanded="false" aria-controls="drawer">{icon("menu")}</button>
    </div>
  </div>
</header>
<div class="drawer" id="drawer" hidden>
  <button class="drawer-close" id="menu-close" type="button" aria-label="关闭菜单">{icon("close")}</button>
  <nav aria-label="全站导航">{drawer_links}</nav>
  <div class="drawer-foot">
    <a href="{prefix}feed.xml">RSS</a>
    <a href="{prefix}index.html">回到首页</a>
  </div>
</div>"""


def shell(
    title: str,
    body: str,
    *,
    prefix: str = "",
    active: str = "",
    description: str = "",
    canonical: str = "",
    og_image: str = "",
    body_class: str = "",
    overlay_bar: bool = False,
) -> str:
    page_title = SITE_TITLE if title == SITE_TITLE else f"{title} · {SITE_NAME}"
    description = description or SITE_DESC
    canonical_url = f"{SITE_URL}/{canonical.lstrip('/')}" if canonical else f"{SITE_URL}/"
    og_path = og_image or "assets/avatar.jpg"
    og_url = og_path if og_path.startswith("http") else f"{SITE_URL}/{og_path.lstrip('../')}"
    css_v = asset_version("style.css")
    js_v = asset_version("app.js")

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(page_title)}</title>
<meta name="description" content="{e(description)}">
<meta name="author" content="{AUTHOR}">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#08090a">
<link rel="canonical" href="{e(canonical_url)}">
<meta property="og:title" content="{e(page_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{e(canonical_url)}">
<meta property="og:image" content="{e(og_url)}">
<meta name="twitter:card" content="summary">
<link rel="alternate" type="application/rss+xml" title="{e(SITE_NAME)}" href="{prefix}feed.xml">
<link rel="icon" href="{prefix}assets/avatar.jpg" type="image/jpeg">
<link rel="preload" href="{prefix}assets/fonts/noto-serif-sc-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}assets/fonts/fonts.css">
<link rel="stylesheet" href="{prefix}assets/style.css?v={css_v}">
<script>
document.documentElement.classList.add('js');
try {{
  var t = localStorage.getItem('theme') || 'light';
  if (t === 'light') document.documentElement.classList.add('light');
}} catch (err) {{}}
</script>
</head>
<body class="{body_class}" data-count-ns="{COUNT_NS}">
<a class="skip" href="#main">跳到正文</a>
<div class="cursor-glow" id="cursor-glow" aria-hidden="true"></div>
<div class="rail-progress" id="progress" aria-hidden="true"></div>
{banner(prefix, active, overlay=overlay_bar)}
{body}
<button class="to-top" id="to-top" type="button" aria-label="回到顶部">
  <svg class="tt-svg" viewBox="0 0 44 44" aria-hidden="true">
    <circle class="tt-track" cx="22" cy="22" r="19"></circle>
    <circle class="tt-ring" id="tt-ring" cx="22" cy="22" r="19"></circle>
  </svg>
  <span class="tt-arrow">{icon("arrow-up")}</span>
</button>

<footer class="foot">
  <div class="foot-in">
    <p class="foot-name">{e(SITE_NAME)}的大窝</p>
    <p class="foot-line">{e(SITE_SUB)}</p>
    <nav class="foot-nav" aria-label="页脚">
      <a href="{prefix}archive.html">归档</a>
      <a href="{prefix}categories.html">分类</a>
      <a href="{prefix}projects.html">项目</a>
      <a href="{prefix}about.html">关于</a>
      <a href="{prefix}feed.xml">{icon("rss")} RSS</a>
    </nav>
    <p class="foot-copy">© {date.today().year} {e(SITE_NAME)} · 最后构建于 {date.today().strftime("%Y-%m-%d %H:%M")}</p>
  </div>
</footer>

<div class="search" id="search-modal" hidden>
  <button class="search-veil" type="button" data-search-close aria-label="关闭"></button>
  <section class="search-box" role="dialog" aria-modal="true" aria-labelledby="search-title">
    <h2 id="search-title" class="sr-only">搜索</h2>
    <div class="search-field">
      {icon("search")}
      <label class="sr-only" for="search-input">关键词</label>
      <input id="search-input" type="search" placeholder="找一段记录" autocomplete="off" spellcheck="false">
      <button class="search-esc" type="button" data-search-close>ESC</button>
    </div>
    <div class="search-hits" id="search-results" role="listbox" aria-label="结果"></div>
  </section>
</div>
<script src="{prefix}assets/app.js?v={js_v}" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- 首页

def hero_block(posts: list[Post], stats: SiteStats) -> str:
    latest = posts[0] if posts else None
    latest_line = (
        f'<a class="hero-cta" href="posts/{e(latest.slug)}.html">'
        f'<span>最近一件</span><strong>{e(latest.title)}</strong>{icon("arrow-down")}</a>'
        if latest
        else ""
    )
    return f"""<section class="hero" id="top">
  <canvas class="hero-canvas" id="ink" aria-hidden="true"></canvas>
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="hero-in">
    <div class="hero-top" data-enter>
      <img class="hero-face" src="assets/avatar.jpg" alt="" width="56" height="56">
      <p class="hero-kicker">PERSONAL LOG · SINCE {origin.replace("-", ".")}</p>
    </div>
    <h1 class="hero-title" data-enter>
      <span class="hero-name">{split_chars(SITE_TITLE)}</span>
      <span class="hero-rule" aria-hidden="true"></span>
    </h1>
    <p class="hero-sub" data-enter>
      <span class="typed" data-typed="{e(SITE_SUB)}"></span><span class="caret" aria-hidden="true"></span>
    </p>
    <p class="hero-intro" data-enter>{e(SITE_BIO)}</p>
    <div class="hero-lower" data-enter>
      <dl class="hero-stats">
        <div><dt>记录</dt><dd data-count="{stats.posts}">{stats.posts}</dd></div>
        <div><dt>天</dt><dd id="days" data-start="{origin}">—</dd></div>
        <div><dt>分类</dt><dd data-count="{stats.categories}">{stats.categories}</dd></div>
        <div><dt>字</dt><dd data-count="{stats.words}">{stats.words}</dd></div>
      </dl>
      {latest_line}
    </div>
  </div>
</section>"""


def stream_item(post: Post, index: int, total: int = 0) -> str:
    mm = post.date[5:7] if len(post.date) >= 7 else ""
    dd = post.date[8:10] if len(post.date) >= 10 else ""
    year = post.date[:4]
    tags = "".join(f"<span>{e(t)}</span>" for t in post.tags[:2])
    counter = ""
    if total:
        counter = (
            f'<div class="beat-index" aria-hidden="true">'
            f'<span class="bi-now">{index + 1:02d}</span>'
            f'<span class="bi-line"></span>'
            f'<span class="bi-all">{total:02d}</span>'
            f"</div>"
        )
    return f"""<article class="beat" data-beat data-index="{index}">
  <div class="beat-grid">
    <div class="beat-date" aria-hidden="true">
      <span class="beat-mm">{e(mm)}</span>
      <span class="beat-dd">{e(dd)}</span>
      <span class="beat-yy">{e(year)}</span>
    </div>
    <div class="beat-body">
      <p class="beat-tags">{tags}<span>{e(post.category)}</span><span>{post.minutes} 分钟</span></p>
      <h2><a href="posts/{e(post.slug)}.html">{tt(post.title)}</a></h2>
      <p class="beat-sum">{e(post.summary)}</p>
      <span class="beat-more" aria-hidden="true">读这一篇{icon("arrow-right")}</span>
    </div>
    {counter}
  </div>
</article>"""


def heatmap(posts: list[Post], weeks: int = 18) -> str:
    """最近 N 周的写作热力图，一格一天。"""
    from datetime import date as _date, timedelta

    counts: dict[str, int] = {}
    for post in posts:
        if post.date:
            counts[post.date] = counts.get(post.date, 0) + 1

    today = _date.today()
    # 从今天往回对齐到周一
    start_day = today - timedelta(days=today.weekday() + (weeks - 1) * 7)
    cells = []
    for w in range(weeks):
        col = []
        for d in range(7):
            day = start_day + timedelta(days=w * 7 + d)
            key = day.strftime("%Y-%m-%d")
            n = counts.get(key, 0)
            level = 0 if n == 0 else 1 if n == 1 else 2
            future = day > today
            cls = "hm-cell" + (f" lv{level}" if not future else " is-future")
            title = f"{key} 写了 {n} 篇" if n else key
            col.append(f'<span class="{cls}" title="{title}"></span>')
        cells.append('<span class="hm-col">' + "".join(col) + "</span>")
    return '<div class="hm">' + "".join(cells) + "</div>"


def about_card(stats: SiteStats, prefix: str = "") -> str:
    return f"""<section class="widget">
  <div class="wg-about">
    <img src="{prefix}assets/avatar.jpg" alt="" width="52" height="52">
    <div>
      <strong>{e(SITE_NAME)}</strong>
      <span>16 岁 · 打瓦 · 写点东西</span>
    </div>
  </div>
  <p class="wg-text">{e(SITE_BIO)}</p>
  <div class="wg-links">
    <a href="{prefix}about.html">关于</a>
    <a href="{prefix}projects.html">项目</a>
    <a href="{prefix}feed.xml">RSS</a>
  </div>
</section>"""


def stats_widget(stats: SiteStats, origin: str = "", prefix: str = "") -> str:
    origin = origin or START_DATE
    return f"""<section class="widget">
  <h3 class="wg-h">这一站</h3>
  <dl class="wg-stats">
    <div><dt>文章</dt><dd data-count="{stats.posts}">{stats.posts}</dd></div>
    <div><dt>天</dt><dd id="run-days" data-start="{origin}">—</dd></div>
    <div><dt>字</dt><dd data-count="{stats.words}">{stats.words}</dd></div>
    <div><dt>标签</dt><dd data-count="{stats.tags}">{stats.tags}</dd></div>
  </dl>
</section>"""


def heat_widget(posts: list[Post]) -> str:
    return f"""<section class="widget">
  <h3 class="wg-h">最近写了</h3>
  {heatmap(posts)}
  <p class="wg-note">一格一天，越深写得多</p>
</section>"""


def tag_widget(posts: list[Post], prefix: str = "") -> str:
    groups = by_tag(posts)
    chips = "".join(
        f'<a class="wg-tag" href="{prefix}categories.html#tag-{e(tag)}">{e(tag)}'
        f"<sup>{len(items)}</sup></a>"
        for tag, items in list(groups.items())[:10]
    )
    return f"""<section class="widget">
  <h3 class="wg-h">标签</h3>
  <div class="wg-tags">{chips}</div>
</section>"""


def latest_widget(posts: list[Post], prefix: str = "") -> str:
    rows = "".join(
        f'<li><a href="{prefix}posts/{e(p.slug)}.html">'
        f'<span class="wg-date">{e(p.date[5:])}</span>{tt(p.title)}</a></li>'
        for p in posts[1:5]
    )
    return f"""<section class="widget">
  <h3 class="wg-h">往前翻</h3>
  <ul class="wg-list">{rows}</ul>
</section>"""


def post_card(post: Post, index: int) -> str:
    tags = "".join(f"<span>{e(t)}</span>" for t in post.tags[:3])
    return f"""<article class="post-card">
  <div class="pc-date" aria-hidden="true">
    <span class="pc-mm">{e(post.date[5:7])}</span>
    <span class="pc-dd">{e(post.date[8:10])}</span>
  </div>
  <div class="pc-body">
    <p class="pc-tags">{tags}<span>{e(post.category)}</span></p>
    <h2><a href="posts/{e(post.slug)}.html">{tt(post.title)}</a></h2>
    <p class="pc-sum">{e(post.summary)}</p>
    <p class="pc-meta">{post.minutes} 分钟 · {post.words} 字</p>
  </div>
</article>"""


def home_page(posts: list[Post], stats: SiteStats) -> str:
    if not posts:
        return shell(
            "还没有文章",
            '<main id="main" class="page"><h1 class="h1">还没有文章</h1>'
            '<p class="lede">把第一篇 Markdown 放进 posts/ 就会出现在这里。</p></main>',
            active="home",
        )

    # 首页只放最近 10 篇；全部在时间轴和归档里
    shown = posts[:10]
    cards = "".join(post_card(p, i) for i, p in enumerate(shown))
    more_count = max(0, len(posts) - len(shown))
    origin = earliest_date(posts)
    body = f"""<div class="home">
  <main id="main" class="home-main">
    <header class="home-head">
      <div class="hh-top" data-enter>
        <img class="hh-face" src="assets/avatar.jpg" alt="" width="48" height="48">
        <p class="hh-kicker">PERSONAL LOG · SINCE {origin.replace("-", ".")}</p>
      </div>
      <h1 class="hh-title" data-enter><span>{e(SITE_TITLE)}</span></h1>
      <p class="hh-sub" data-enter>{e(SITE_SUB)}</p>
    </header>

    <div class="post-list">
      {cards}
    </div>

    <a class="home-more" href="archive.html">
      {f"还有 {more_count} 篇，看全部" if more_count else "看时间轴"} {icon("arrow-right")}
    </a>
  </main>

  <aside class="home-side" aria-label="站点信息">
    {about_card(stats)}
{stats_widget(stats, origin)}
    {heat_widget(posts)}
    {tag_widget(posts)}
    {latest_widget(posts)}
  </aside>
</div>"""
    return shell(SITE_TITLE, body, active="home", description=SITE_DESC, canonical="",
                 overlay_bar=False)


# ---------------------------------------------------------------- 归档（时间轴）

def archive_page(posts: list[Post], stats: SiteStats) -> str:
    blocks = []
    for year, items in by_year(posts).items():
        rows = "".join(
            f"""<li class="node">
  <span class="node-dot" aria-hidden="true"></span>
  <span class="node-date">{e(p.date[5:])}</span>
  <a class="node-link" href="posts/{e(p.slug)}.html">{tt(p.title)}</a>
</li>"""
            for p in items
        )
        blocks.append(
            f'<section class="year"><h2 class="year-label">{e(year)}</h2>'
            f'<ol class="nodes">{rows}</ol></section>'
        )
    axis_body = ''.join(blocks)
    body = f"""<main id="main" class="page axis-page">
  <header class="page-head">
    <p class="kicker">TIMELINE</p>
    <h1 class="h1">时间轴</h1>
    <p class="lede">{stats.posts} 件事，从 {earliest_date(posts)} 到现在。</p>
  </header>
  <div class="axis" data-axis><span class="axis-dot" id="axis-dot" aria-hidden="true"></span>{axis_body}</div>
</main>"""
    return shell("时间轴", body, active="archive", canonical="archive.html",
                 description="归舸的大窝全部记录，按时间排列。")


# ---------------------------------------------------------------- 分类 / 标签

def categories_page(posts: list[Post]) -> str:
    cats = by_category(posts)
    tags = by_tag(posts)
    def cat_span(items) -> str:
        if not items:
            return ""
        lo = min(p.date for p in items)[:7].replace("-", ".")
        hi = max(p.date for p in items)[:7].replace("-", ".")
        return lo if lo == hi else f"{lo} — {hi}"

    cat_html = "".join(
        f"""<section class="cat"><h2 class="cat-name">{e(name)}<sup>{len(items)}</sup>"""
        f"""<span class="cat-span">{cat_span(items)}</span></h2>
<ol class="cat-list">{''.join(
    f'<li><a href="posts/{e(p.slug)}.html">'
    f'<span class="cat-date">{e(p.date[5:])}</span>'
    f'<span class="cat-title">{e(p.title)}</span></a></li>'
    for p in items)}</ol></section>"""
        for name, items in cats.items()
    )
    tag_html = "".join(
        f'<a class="tag" href="#tag-{e(name)}">{e(name)}<sup>{len(items)}</sup></a>'
        for name, items in tags.items()
    )
    tag_sections = "".join(
        f"""<section class="cat" id="tag-{e(name)}"><h2 class="cat-name">{e(name)}<sup>{len(items)}</sup></h2>
<ol class="cat-list">{''.join(
    f'<li><a href="posts/{e(p.slug)}.html">'
    f'<span class="cat-date">{e(p.date[5:])}</span>'
    f'<span class="cat-title">{e(p.title)}</span></a></li>'
    for p in items)}</ol></section>"""
        for name, items in tags.items()
    )
    body = f"""<main id="main" class="page">
  <header class="page-head">
    <p class="kicker">INDEX</p>
    <h1 class="h1">分类和标签</h1>
    <p class="lede">{len(cats)} 个分类，{len(tags)} 个标签。</p>
  </header>
  <div class="switch" role="tablist">
    <button class="switch-btn is-on" role="tab" aria-selected="true" data-pane="cat">分类</button>
    <button class="switch-btn" role="tab" aria-selected="false" data-pane="tag">标签</button>
  </div>
  <div class="pane" id="pane-cat">{cat_html}</div>
  <div class="pane" id="pane-tag" hidden>{'<div class="tag-cloud">' + tag_html + '</div>' + tag_sections}</div>
</main>"""
    return shell("分类", body, active="categories", canonical="categories.html",
                 description="按分类和标签浏览归舸的大窝。")


def tags_page(posts: list[Post]) -> str:
    """标签页已并入分类页；这里给旧地址一个跳转页。"""
    groups = by_tag(posts)
    links = "".join(
        f'<li><a class="cat-list-item" href="categories.html#tag-{e(tag)}">'
        f'<span class="cat-date">{len(items):02d}</span>{e(tag)}</a></li>'
        for tag, items in groups.items()
    )
    body = f"""<main id="main" class="page doc">
  <header class="page-head">
    <p class="kicker">REDIRECT</p>
    <h1 class="h1">标签</h1>
    <p class="lede">标签已经并进分类页了。这里留一个旧地址的入口。</p>
  </header>
  <ol class="cat-list">{links}</ol>
</main>
<meta http-equiv="refresh" content="2;url=categories.html">"""
    return shell("标签", body, active="categories", canonical="tags.html",
                 description="标签已合并到分类页。")


# ---------------------------------------------------------------- 关于 / 项目 / 404

def static_page(title: str, kicker: str, description: str, content: str, active: str) -> str:
    face = ""
    if active == "about":
        face = '<figure class="face"><img src="assets/avatar.jpg" alt="归舸的头像" width="96" height="96"></figure>'
    body = f"""<main id="main" class="page doc">
  {face}
  <header class="page-head">
    <p class="kicker">{e(kicker)}</p>
    <h1 class="h1 shine">{e(title)}</h1>
    <p class="lede">{e(description)}</p>
  </header>
  <article class="prose">{content}</article>
</main>"""
    return shell(title, body, active=active, canonical=f"{active}.html", description=description)


# ---------------------------------------------------------------- 文章

def comments() -> str:
    return f"""<section class="talk">
  <h2 class="talk-h">留言</h2>
  <p class="talk-note">用 GitHub 账号登录就能写。</p>
  <script src="https://giscus.app/client.js"
    data-repo="{GISCUS['repo']}" data-repo-id="{GISCUS['repo_id']}"
    data-category="{GISCUS['category']}" data-category-id="{GISCUS['category_id']}"
    data-mapping="pathname" data-strict="0" data-reactions-enabled="1"
    data-emit-metadata="0" data-input-position="top" data-theme="preferred_color_scheme"
    data-lang="zh-CN" crossorigin="anonymous" async></script>
</section>"""


def toc_html(post: Post, mobile: bool = False) -> str:
    if not post.headings:
        return ""
    links = "".join(
        f'<a class="toc-a toc-l{h.level}" href="#{h.anchor}">{e(h.title)}</a>'
        for h in post.headings
    )
    if mobile:
        return (f'<details class="toc-m"><summary>目录<span>{len(post.headings)}</span></summary>'
                f'<nav class="toc"><span class="toc-cursor" aria-hidden="true"></span>'
                f'{links}</nav></details>')
    return (f'<nav class="toc" aria-label="本文目录">'
            f'<span class="toc-cursor" aria-hidden="true"></span>{links}</nav>')


def article_page(post: Post, posts: list[Post]) -> str:
    if post.headings:
        rail = (
            '<aside class="read-rail" aria-label="目录">'
            '<p class="rail-title">这一页</p>'
            + toc_html(post)
            + "</aside>"
        )
    else:
        rail = ""
    tags = "".join(
        f'<a class="tag" href="../categories.html#tag-{e(t)}">{e(t)}</a>' for t in post.tags
    )
    related = related_posts(post, posts, 3)
    related_html = "".join(
        f"""<a class="next-card" href="{e(p.slug)}.html">
  <span class="next-body"><span class="next-date">{e(p.date)}</span><strong>{e(p.title)}</strong></span>
</a>"""
        for p in related
    )

    ordered = sorted(posts, key=lambda p: (p.date, p.slug), reverse=True)
    idx = [p.slug for p in ordered].index(post.slug)
    older = ordered[idx + 1] if idx + 1 < len(ordered) else None
    newer = ordered[idx - 1] if idx > 0 else None
    prev_link = (f'<a class="page-prev" href="{e(older.slug)}.html">'
                 f'<span>前一件</span><strong>{e(older.title)}</strong></a>'
                 if older else "<span></span>")
    next_link = (f'<a class="page-next" href="{e(newer.slug)}.html">'
                 f'<span>后一件</span><strong>{e(newer.title)}</strong></a>'
                 if newer else "<span></span>")

    body = f"""<main id="main" class="read">
  <div class="read-glow" aria-hidden="true" style="--spectrum:{spectrum_css(post.slug)}"></div>
  <div class="read-main">
    <header class="read-head">
      <p class="read-meta">
        <a class="read-cat" href="../categories.html">{e(post.category)}</a>
        <time datetime="{e(post.date)}">{e(post.date)}</time>
        <span>{post.words} 字 · {post.minutes} 分钟</span>
      </p>
      <h1 class="read-title shine">{tt(post.title)}</h1>
      <p class="read-deck">{e(post.summary)}</p>
    </header>
    {toc_html(post, mobile=True)}
    <article class="prose prose-read">{post.html}</article>
    <footer class="read-foot">
      <div class="tag-row">{tags}</div>
      <nav class="page-nav">{prev_link}{next_link}</nav>
    </footer>
    <section class="next">
      <h2 class="next-h">接着看</h2>
      <div class="next-grid">{related_html}</div>
    </section>
    {comments()}
  </div>
  {rail}
</main>"""
    body_class = "is-read" if post.headings else "is-read no-rail"
    return shell(post.title, body, prefix="../", active="", description=post.summary,
                 canonical=post.url, og_image="assets/avatar.jpg", body_class=body_class)


def not_found_page() -> str:
    body = """<main id="main" class="lost">
  <p class="lost-code">404</p>
  <h1 class="lost-h">这页不在时间线上</h1>
  <p class="lede">可能被删了，也可能我当初就写错了链接。</p>
  <div class="lost-acts">
    <a class="btn btn-solid" href="index.html">回首页</a>
    <a class="btn" href="archive.html">看时间轴</a>
  </div>
</main>"""
    return shell("页面不存在", body, description="页面不存在。")
