# -*- coding: utf-8 -*-
"""全量逻辑审查：日期、时区、排序、边界。"""
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(".").resolve()))

from blogkit.config import POSTS_DIR, START_DATE, SITE_URL, ROOT
from blogkit.content import load_posts, by_year, site_stats

problems = []
notes = []

# ---------- 1. 文章日期格式 ----------
print("=" * 60)
print("1. 文章日期")
for path in sorted(POSTS_DIR.glob("*.md")):
    text = path.read_text(encoding="utf-8")
    m = re.search(r"(?m)^date:\s*(.+)$", text)
    if not m:
        problems.append(f"{path.name}: 没有 date 字段")
        continue
    val = m.group(1).strip()
    ok = re.fullmatch(r"\d{4}-\d{2}-\d{2}", val)
    if not ok:
        problems.append(f"{path.name}: date 格式不是 YYYY-MM-DD -> {val!r}")
        continue
    try:
        d = datetime.strptime(val, "%Y-%m-%d").date()
    except ValueError as exc:
        problems.append(f"{path.name}: 日期非法 -> {val} ({exc})")
        continue
    stem_date = path.stem[:10]
    if stem_date != val:
        notes.append(f"{path.name}: 文件名日期 {stem_date} 与 front matter {val} 不一致")
    if d > date.today():
        problems.append(f"{path.name}: 日期在未来 -> {val}")

# ---------- 2. 运行天数 ----------
print("=" * 60)
print("2. 运行天数")
begun = datetime.strptime(START_DATE, "%Y-%m-%d")
today = date.today()
days_local = (today - begun.date()).days + 1
print(f"   建站 {START_DATE}，今天 {today}，天数 = {days_local}")
if days_local <= 0:
    problems.append(f"运行天数算出 {days_local}，不合理")

# ---------- 3. 排序 ----------
print("=" * 60)
print("3. 排序")
posts = load_posts()
print(f"   共 {len(posts)} 篇")
dates = [p.date for p in posts]
if dates != sorted(dates, reverse=True):
    problems.append("文章没有按日期倒序")
dups = {d for d in dates if dates.count(d) > 1}
if dups:
    notes.append(f"有同一天的多篇：{sorted(dups)}")

# ---------- 4. 统计 ----------
print("=" * 60)
print("4. 统计")
stats = site_stats(posts)
print(f"   文章 {stats.posts} / 分类 {stats.categories} / 标签 {stats.tags} / 字数 {stats.words}")
for p in posts:
    if p.minutes <= 0:
        problems.append(f"{p.slug}: 阅读时长 <= 0")
    if p.words <= 0:
        problems.append(f"{p.slug}: 字数 <= 0")

# ---------- 5. 热力图边界 ----------
print("=" * 60)
print("5. 热力图")
counts = {}
for p in posts:
    counts[p.date] = counts.get(p.date, 0) + 1
weeks = 18
start_day = today - timedelta(days=today.weekday() + (weeks - 1) * 7)
print(f"   起始 {start_day}，列数 {weeks}，格子 {weeks * 7}")
covered = [d for d in counts if d >= start_day.isoformat()]
print(f"   落在窗口内的写作日 {len(covered)} 天")
outside = [d for d in counts if d < start_day.isoformat()]
if outside:
    notes.append(f"有 {len(outside)} 天在热力图窗口外（正常，只显示最近 18 周）：{sorted(outside)}")

# ---------- 6. 未来格子 ----------
if (start_day + timedelta(days=weeks * 7 - 1)) > today:
    notes.append("热力图末尾包含未来日期（已用 is-future 标记）")

# ---------- 7. 站点 URL ----------
print("=" * 60)
print("7. 链接")
print(f"   SITE_URL = {SITE_URL}")
for p in posts:
    if p.url.startswith("http"):
        problems.append(f"{p.slug}: url 是绝对地址")

# ---------- 输出 ----------
print("=" * 60)
if problems:
    print(f"发现 {len(problems)} 个问题：")
    for x in problems:
        print("  [!]", x)
else:
    print("没有发现逻辑错误")

if notes:
    print(f"\n{len(notes)} 条提示：")
    for x in notes:
        print("  [-]", x)
