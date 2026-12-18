# -*- coding: utf-8 -*-
"""CLRS 4e 教材抓取器：按「书页页码」或「关键词」定位并导出原题英文原文。

关键事实（已实证）
------------------
    这个 PDF 的         pdf_index(0-based) = 印刷书页页码 + 21
    例：书 p.312（第 12 章开头）在 pdf_index 333。偏移量已用 100~420 页区间
    自动统计验证（151 页一致）。换教材/换版本必须重跑 --calibrate。

用法
----
    # 1) 先找某个原题在哪一页（输出 pdf 索引 + 书页码 + 原文片段）
    python extract_clrs.py --find "12.1 What is a binary search tree"

    # 2) 抓一整章（书页 312~331 = 第 12 章二叉搜索树）
    python extract_clrs.py --book-pages 312 331 --tag ch12

    # 3) 按 pdf 索引抓（不常用）
    python extract_clrs.py --pdf 333 352 --tag ch12

    # 4) 重新校准偏移量
    python extract_clrs.py --calibrate

    # 5) 某页含图/树需肉眼核对时，追加 --pages 出 PNG
    python extract_clrs.py --book-pages 331 359 --tag ch13 --pages

输出
----
    <COURSE>/CLRS提取文本/clrs_<tag>_raw.txt          （默认只出这个）
    <COURSE>/CLRS提取文本/pages_<tag>/pNNN.png         （仅当加 --pages）

默认**不**渲染页面 PNG（工作区保持精简）；只有当某页有图/树/表需要肉眼核对
时才加 `--pages`。每个页面块以 `===== PDF 333 | book p.312 =====` 开头，方便在
SKILL 流程里直接引用页码、核对 4e 与 3e 的题号差异。
"""
import argparse
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

COURSE = r"F:\工作台\COURSE-3440"
PDF_DEFAULT = os.path.join(COURSE, "cps3440", "Introduction to Algorithms_4th.pdf")
OUT_DIR = os.path.join(COURSE, "CLRS提取文本")
PNG_DIR = OUT_DIR  # 教材页扫描图跟原文放一组
OFFSET = 21  # pdf_index = book_page + OFFSET

import pymupdf  # noqa: E402


def printed_page(doc, i):
    """从页眉/页脚里抠出印刷页码。"""
    try:
        lines = [l.strip() for l in doc[i].get_text().split("\n") if l.strip()]
    except Exception:
        return None
    for l in lines[:1] + lines[-3:]:
        if re.fullmatch(r"\d{1,4}", l):
            n = int(l)
            if 1 <= n <= 1500:
                return n
    return None


def calibrate(doc, lo=100, hi=420):
    from collections import Counter

    c = Counter()
    for i in range(lo, min(hi, len(doc))):
        p = printed_page(doc, i)
        if p:
            c[i - p] += 1
    if not c:
        return None
    return c.most_common(1)[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf-file", default=PDF_DEFAULT)
    ap.add_argument("--find", help="关键词，定位原题所在页（不区分大小写）")
    ap.add_argument("--book-pages", nargs=2, type=int, metavar=("FROM", "TO"))
    ap.add_argument("--pdf", nargs=2, type=int, metavar=("FROM", "TO"))
    ap.add_argument("--tag", default="raw", help="输出文件名标记")
    ap.add_argument("--out", default=OUT_DIR)
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--pages", action="store_true", help="额外渲染教材页 PNG（默认不出图）")
    ap.add_argument("--limit", type=int, default=5, help="--find 最多显示几个命中")
    a = ap.parse_args()

    doc = pymupdf.open(a.pdf_file)
    print("PDF: %s (%d 页)" % (os.path.basename(a.pdf_file), len(doc)))

    if a.calibrate:
        print("偏移量统计:", calibrate(doc))
        return

    if a.find:
        pat = a.find.lower().replace(" ", "")
        hits = []
        for i in range(len(doc)):
            t = doc[i].get_text().lower().replace("\n", "").replace(" ", "")
            if pat in t:
                hits.append(i)
                if len(hits) >= a.limit:
                    break
        if not hits:
            print("未找到:", a.find)
            return
        for i in hits:
            pp = printed_page(doc, i)
            body = re.sub(r"\s+", " ", doc[i].get_text())
            k = body.lower().replace(" ", "").find(pat)
            print(
                "\n--- pdf_index %d | book p.%s | book->pdf = %s"
                % (i, pp if pp else "?", (pp + OFFSET) if pp else "?")
            )
            print("   ", body[max(0, k - 90): k + 260])
        return

    if a.book_pages:
        lo_i, hi_i = a.book_pages[0] + OFFSET, a.book_pages[1] + OFFSET
    elif a.pdf:
        lo_i, hi_i = a.pdf
    else:
        ap.error("需要 --find / --book-pages / --pdf / --calibrate 之一")

    chunks = []
    for i in range(lo_i, min(hi_i + 1, len(doc))):
        try:
            t = doc[i].get_text()
        except Exception as e:
            t = "[err %s]" % e
        chunks.append(
            "===== PDF %d | book p.%s =====\n%s"
            % (i, printed_page(doc, i) or "?", t)
        )
    os.makedirs(a.out, exist_ok=True)
    dst = os.path.join(a.out, "clrs_%s_raw.txt" % a.tag)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(chunks))
    print("OK  pdf_index %d..%d -> %s (%d 字符)" % (lo_i, hi_i, dst, sum(len(c) for c in chunks)))

    # 仅当显式 --pages 时才渲染页面 PNG（避免工作区堆积派生图片）
    if a.pages:
        imgdir = os.path.join(PNG_DIR, "pages_" + a.tag)
        os.makedirs(imgdir, exist_ok=True)
        for i in range(lo_i, min(hi_i + 1, len(doc))):
            doc[i].get_pixmap(dpi=110).save(os.path.join(imgdir, "p%03d.png" % i))
        print("    页面 PNG ->", imgdir)


if __name__ == "__main__":
    main()
