# -*- coding: utf-8 -*-
"""课程导航同步器：按 assets/lessons.json 的课次表，统一重写每个预习页的「上一篇 / 下一篇」卡片。

用法
----
    python sync_nav.py --check        # 只体检：报告哪些页面的导航与课次表不一致（默认，只读）
    python sync_nav.py --apply        # 真的改写 .others 区块
    python sync_nav.py --list         # 打印课次表

行为
----
- 只替换 `<div class="others">...</div>` 这一段，文件的其它部分一个字都不动。
- 每页只放「上一篇」「下一篇」两张卡（第一篇只有下一篇，最后一篇只有上一篇）。
- 卡片文案: <b>上一篇 · L06 排序算法总览（完整学习）</b><span>Sorting Algorithms</span>
- 会写一份 .others.bak 备份，再改；怀疑改错就用备份还原。

加了新课次之后：先把 lessons.json 里加一条，再 --apply 一次，全套页面导航就齐了。
"""
import argparse
import io
import json
import os
import re
import shutil
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(SKILL_DIR, "assets", "lessons.json")


def esc(t):
    """把裸 & 转成 &amp;（已经转义过的不再动）。"""
    return re.sub(r"&(?!(amp|lt|gt|quot|#\d+);)", "&amp;", t)


def build_block(lessons, i):
    cards = []
    if i > 0:
        p = lessons[i - 1]
        cards.append(
            '  <a class="oc" href="%s"><b>上一篇 · %s %s（完整学习）</b><span>%s</span></a>'
            % (p["file"], p["no"], esc(p["title"]), esc(p["en"]))
        )
    if i < len(lessons) - 1:
        n = lessons[i + 1]
        cards.append(
            '  <a class="oc" href="%s"><b>下一篇 · %s %s（完整学习）</b><span>%s</span></a>'
            % (n["file"], n["no"], esc(n["title"]), esc(n["en"]))
        )
    return '<div class="others">\n' + "\n".join(cards) + "\n</div>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--check", action="store_true", help="只体检（默认行为）")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--registry", default=REGISTRY)
    a = ap.parse_args()

    reg = json.load(io.open(a.registry, encoding="utf-8"))
    lessons = reg["lessons"]
    if a.list:
        for i, L in enumerate(lessons):
            print("%-4s %-38s %s" % (L["no"], L["file"], L["title"]))
        return

    d = reg["preview_dir"]
    changed = stale = missing = 0
    for i, L in enumerate(lessons):
        path = os.path.join(d, L["file"])
        if not os.path.exists(path):
            print("  [--] 缺文件: %s" % L["file"])
            missing += 1
            continue
        s = io.open(path, encoding="utf-8").read()
        want = build_block(lessons, i)
        m = re.search(r'<div class="others">.*?</div>', s, re.S)
        if not m:
            print("  [!!] %s 里找不到 <div class=\"others\">" % L["file"])
            stale += 1
            continue
        cur = m.group(0)
        if cur.strip() == want.strip():
            continue
        if a.apply:
            shutil.copy2(path, path + ".others.bak")
            io.open(path, "w", encoding="utf-8", newline="\n").write(
                s[: m.start()] + want + s[m.end():]
            )
            print("  [ok] 已同步导航: %s" % L["file"])
            changed += 1
        else:
            print("  [!!] 导航待同步: %s（当前 %d 张卡）" % (L["file"], cur.count('class="oc"')))
            stale += 1

    print(
        "\n%s：%d 篇课件 · %d 个缺文件 · %d 个待同步%s"
        % ("已应用" if a.apply else "体检", len(lessons), missing, stale if not a.apply else changed,
           "" if not a.apply else " 个已改写")
    )


if __name__ == "__main__":
    main()
