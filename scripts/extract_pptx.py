# -*- coding: utf-8 -*-
"""CPS3440 课件提取器：把 .pptx 的全部文字（含表格、组合形状、备注）导出为 UTF-8 文本。

用法
----
    python extract_pptx.py                     # 提取 cps3440/ 下所有 pptx
    python extract_pptx.py 07-RBSTrees.pptx    # 只提取指定文件（可给多个）
    python extract_pptx.py --list              # 只列出 cps3440/ 里的课件，不提取

输出
----
    <COURSE>/课件提取文本/<课件名>.txt
每个文件长这样：

    # FILE: 07-RBSTrees.pptx
    slides=42

    ## Slide 1
    <这一页的文字，按段落缩进>
    --- NOTES: <备注文字>

末尾会打印每页字数，方便一眼发现「纯图片页」（字数 0~5 的页必须用
export_slides.py 导 PNG 肉眼看）。
"""
import argparse
import io
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

COURSE = r"F:\工作台\COURSE-3440"
PPTX_DIR = os.path.join(COURSE, "cps3440")
OUT_DIR = os.path.join(COURSE, "课件提取文本")

from pptx import Presentation  # noqa: E402


def shape_text(shape):
    """递归抽取形状文字；支持组合形状、表格、图表标题。"""
    lines = []
    try:
        if shape.shape_type == 6 or shape.__class__.__name__ == "GroupShape":
            for s in shape.shapes:
                lines.extend(shape_text(s))
            return lines
    except Exception:
        pass
    try:
        if shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                t = "".join(r.text for r in p.runs)
                if t.strip():
                    lines.append("  " * (p.level or 0) + t.strip())
    except Exception:
        pass
    try:
        if getattr(shape, "has_table", False) and shape.has_table:
            for row in shape.table.rows:
                cells = [c.text.strip().replace("\n", " / ") for c in row.cells]
                lines.append("| " + " | ".join(cells) + " |")
    except Exception:
        pass
    return lines


def extract(path, out_dir=OUT_DIR):
    name = os.path.basename(path)
    out = ["# FILE: %s" % name, ""]
    prs = Presentation(path)
    out.append("slides=%d" % len(prs.slides))
    per_slide = []
    for i, slide in enumerate(prs.slides, 1):
        out.append("")
        out.append("## Slide %d" % i)
        n_chars = 0
        for shape in slide.shapes:
            try:
                for ln in shape_text(shape):
                    out.append(ln)
                    n_chars += len(ln)
            except Exception as e:
                out.append("[shape error: %s]" % e)
        try:
            if slide.has_notes_slide:
                nt = slide.notes_slide.notes_text_frame.text.strip()
                if nt:
                    out.append("--- NOTES: " + nt.replace("\n", " "))
                    n_chars += len(nt)
        except Exception:
            pass
        per_slide.append(n_chars)

    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, name + ".txt")
    with io.open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))

    print("OK  %-34s %3d slides -> %s" % (name, len(prs.slides), dst))
    thin = [i + 1 for i, c in enumerate(per_slide) if c < 8]
    if thin:
        print("    ! 近空白页（可能纯图片，需导 PNG 看）: %s" % thin)
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*", help="pptx 文件名或绝对路径；留空=提取全部")
    ap.add_argument("--list", action="store_true", help="只列出课件")
    ap.add_argument("--dir", default=PPTX_DIR, help="课件目录")
    ap.add_argument("--out", default=OUT_DIR, help="输出目录")
    a = ap.parse_args()

    all_pptx = sorted(
        f for f in os.listdir(a.dir) if f.lower().endswith(".pptx") and not f.startswith("~$")
    )
    if a.list or not a.files:
        if a.list:
            for f in all_pptx:
                print(f)
            return
        targets = [os.path.join(a.dir, f) for f in all_pptx]
    else:
        targets = [
            f if os.path.isabs(f) else os.path.join(a.dir, f) for f in a.files
        ]

    fails = 0
    for p in targets:
        try:
            extract(p, a.out)
        except Exception as e:
            print("FAIL %s: %r" % (os.path.basename(p), e))
            fails += 1
    print("\n完成：%d 个文件，%d 个失败" % (len(targets), fails))


if __name__ == "__main__":
    main()
