# -*- coding: utf-8 -*-
"""生成站点自托管字体子集。

正文和标题用思源宋体（书感），界面小字用思源黑体。
字符集 = 站点实际用字 + GB2312 一级，保证写新文章时不缺字。
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "fonts"
WINDOWS_FONTS = Path("C:/Windows/Fonts")

SERIF = WINDOWS_FONTS / "NotoSerifSC-VF.ttf"
SANS = WINDOWS_FONTS / "NotoSansSC-VF.ttf"

# (源字体, 字重, 输出文件名, 描述)
JOBS = [
    (SERIF, 400, "noto-serif-sc-400.woff2", "正文宋"),
    (SERIF, 700, "noto-serif-sc-700.woff2", "标题宋"),
    (SANS, 400, "noto-sans-sc-400.woff2", "正文黑"),
    (SANS, 700, "noto-sans-sc-700.woff2", "加粗黑"),
]


def charset() -> str:
    chars: set[str] = set()
    sources = list((ROOT / "posts").glob("*.md"))
    sources += [ROOT / "about.md", ROOT / "projects.md", ROOT / "build.py"]
    sources += list((ROOT / "blogkit").glob("*.py"))
    sources += list((ROOT / "tools").glob("*.py"))
    for path in sources:
        if path.exists():
            chars.update(path.read_text(encoding="utf-8"))
    # GB2312 一级常用字，兜住以后新写的文章
    for high in range(0xB0, 0xD8):
        for low in range(0xA1, 0xFF):
            try:
                chars.add(bytes([high, low]).decode("gb2312"))
            except UnicodeDecodeError:
                pass
    chars.update(chr(c) for c in range(0x20, 0x7F))
    chars.update("·—–…‘’“”「」『』《》〈〉〔〕％＋－／＝×÷℃≈≤≥←→↑↓§¶•№")
    return "".join(sorted(chars))


FONTS_CSS = """/* 自托管子集：宋体承担阅读，黑体承担界面
   苹果设备有苹方/Songti 时优先用系统字体 */
@font-face {{
  font-family: "Noto Serif SC";
  src: url("noto-serif-sc-400.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}}
@font-face {{
  font-family: "Noto Serif SC";
  src: url("noto-serif-sc-700.woff2") format("woff2");
  font-weight: 500 900;
  font-style: normal;
  font-display: swap;
}}
@font-face {{
  font-family: "Noto Sans SC";
  src: url("noto-sans-sc-400.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}}
@font-face {{
  font-family: "Noto Sans SC";
  src: url("noto-sans-sc-700.woff2") format("woff2");
  font-weight: 500 900;
  font-style: normal;
  font-display: swap;
}}
"""


def main() -> None:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    text = charset()
    print("charset:", len(text), "chars", flush=True)

    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    seen: set[str] = set()

    for source, weight, filename, label in JOBS:
        if not source.exists():
            raise SystemExit(f"缺少源字体：{source}")
        if filename in seen:
            continue
        seen.add(filename)

        font = TTFont(str(source))
        if "fvar" in font:
            axes = {axis.axisTag for axis in font["fvar"].axes}
            if "wght" in axes:
                font = instantiateVariableFont(font, {"wght": weight}, inplace=False)
        font["OS/2"].usWeightClass = weight

        options = subset.Options()
        options.flavor = "woff2"
        options.layout_features = ["kern", "liga", "locl", "ccmp", "vert", "vrt2"]
        options.name_IDs = ["*"]
        options.notdef_outline = True
        options.hinting = False
        options.desubroutinize = True

        subsetter = subset.Subsetter(options=options)
        subsetter.populate(text=text)
        subsetter.subset(font)

        destination = OUT / filename
        font.flavor = "woff2"
        font.save(str(destination))
        size = destination.stat().st_size
        total += size
        print(f"  {label:6} {weight}  {filename:<26} {size / 1024:5.0f} KB", flush=True)

    (OUT / "fonts.css").write_text(FONTS_CSS, encoding="utf-8")
    print(f"total: {total / 1024 / 1024:.2f} MB", flush=True)


if __name__ == "__main__":
    main()
