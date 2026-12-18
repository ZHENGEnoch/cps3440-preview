# -*- coding: utf-8 -*-
"""预习页装配器：把「内容片段 + 元数据」套进 assets/template.html，生成最终 HTML。

为什么要有这个脚本
------------------
预习页的 CSS（6.8KB）和尾部 JS（localStorage 进度）必须**逐字一致**，否则
进度条、勾选、清空按钮在不同课次就会表现不一。手抄模板迟早抄错，所以统一
由本脚本注入。

用法
----
    python assemble_preview.py --spec spec.json --body body.html --out <目标路径>

spec.json 字段
--------------
    lesson        "L07"
    title_zh      "平衡搜索树与红黑树"
    title_en      "Balanced Search Trees & Red-Black Trees"
    pptx          "7-RBSTrees.pptx"
    slide_count   62
    clrs_ch       "13（+ 第 12 章回顾）"
    part_count    4
    storage_key   "cps3440_L07_preview"（留空则按 lesson 自动生成）
    goals         ["...", "..."]            → .goals 的 <li>
    quicknav      "<a href=\"#part1\">...</a> ..."  → 原样注入
    done_banner   "🎉 本课全部完成！..."       → #doneBanner 的文本
    others        "<a class=\"oc\" ...>...</a>"  → .others 的卡片

body.html 里放的是 `<div class="part" id="part1">` 开始的全部正文，
一直到最后一个 `</section>`（不含 #doneBanner 和 .others）。

脚本会做三件事：
 1  读 assets/preview.css 注入 <style>
 2  填模板占位符
 3  自检：section 数 vs spec.total_sections、CSS 是否完整、占位符是否残留
"""
import argparse
import io
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(SKILL_DIR, "assets", "template.html")
CSS = os.path.join(SKILL_DIR, "assets", "preview.css")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--body", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--checked", action="store_true", help="已人工核对 CLRS 原文（只影响提示）")
    a = ap.parse_args()

    spec = json.load(io.open(a.spec, encoding="utf-8"))
    body = io.open(a.body, encoding="utf-8").read()
    css = io.open(CSS, encoding="utf-8").read()
    tpl = io.open(TEMPLATE, encoding="utf-8").read()

    lesson = spec["lesson"]
    storage_key = spec.get("storage_key") or "cps3440_%s_preview" % lesson
    goals = "\n".join("    <li>%s</li>" % g for g in spec.get("goals", []))
    quicknav = spec.get("quicknav", "").strip()
    others = spec.get("others", "").strip()

    body = body.strip()
    secs = re.findall(r'<section class="sec"', body)
    total = len(secs)
    if spec.get("total_sections") and spec["total_sections"] != total:
        print("!! spec.total_sections=%s 但 body 里有 %d 个 section"
              % (spec["total_sections"], total))

    out = (tpl
           .replace("{{LESSON_NO}}", lesson)
           .replace("{{TITLE_ZH}}", spec["title_zh"])
           .replace("{{TITLE_EN}}", spec["title_en"])
           .replace("{{PPTX_NAME}}", spec["pptx"])
           .replace("{{SLIDE_COUNT}}", str(spec["slide_count"]))
           .replace("{{CLRS_CH}}", str(spec["clrs_ch"]))
           .replace("{{PART_COUNT}}", str(spec["part_count"]))
           .replace("{{TOTAL}}", str(total))
           .replace("{{STORAGE_KEY}}", storage_key)
           .replace("{{CSS}}", css)
           .replace("{{GOALS}}", goals)
           .replace("{{QUICKNAV}}", quicknav)
           .replace("{{BODY}}", body)
           .replace("{{DONE_BANNER}}", spec.get("done_banner", "%s 全部完成！" % lesson))
           .replace("{{OTHERS}}", others))

    left = sorted(set(re.findall(r"\{\{[A-Z_]+\}\}", out)))
    if left:
        print("!! 仍有未替换占位符:", left)
    if ":root{--bg:#f5f7fb" not in out:
        print("!! CSS 没注入成功（找不到 :root 变量）")
    if "var KEY='" not in out:
        print("!! 进度脚本缺失")

    d = os.path.dirname(os.path.abspath(a.out))
    os.makedirs(d, exist_ok=True)
    io.open(a.out, "w", encoding="utf-8", newline="\n").write(out)
    kb = round(len(out.encode("utf-8")) / 1024)
    print("OK  %s -> %s（%d 节 / %d KB / key=%s）" % (lesson, a.out, total, kb, storage_key))
    if not a.checked:
        print("    提示: 引用的 CLRS 原题请先人工核对（见 assets/section-recipes.md §13）")


if __name__ == "__main__":
    main()
