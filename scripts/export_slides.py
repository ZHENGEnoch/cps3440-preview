# -*- coding: utf-8 -*-
"""把 .pptx 每页导出成 PNG（用本机 PowerPoint COM 渲染，保真度最高）。

什么时候必须用
--------------
- extract_pptx.py 报「近空白页」时（纯图片/纯图示页，文字提取不到）
- 要核对 PPT 上的图、树形结构、表格排版
- PART 2 要画 SVG 示意图前，先看一眼原图长什么样

用法
----
    python export_slides.py 07-RBSTrees.pptx 08-GreedyAlg.pptx
    python export_slides.py --list

输出
----
    <COURSE>/_slides_png/<课件名>/slide_01.png ...

依赖
----
    本机装了 PowerPoint + pywin32。COM 调用会真的把 PowerPoint 打开（无窗口），
    跑完自动退出。若报 pywin32 缺失，用 venv 的 Python 跑本脚本。
"""
import argparse
import os
import re
import shutil
import sys
import tempfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

COURSE = r"F:\工作台\COURSE-3440"
PPTX_DIR = os.path.join(COURSE, "cps3440")
OUT_DIR = os.path.join(COURSE, "幻灯片PNG")


def _keyf(s):
    m = re.search(r"(\d+)", s)
    return int(m.group(1)) if m else 0


def export(names, pptx_dir=PPTX_DIR, out_dir=OUT_DIR, w=1400, h=1050):
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    app = win32com.client.Dispatch("PowerPoint.Application")
    try:
        for name in names:
            src = name if os.path.isabs(name) else os.path.join(pptx_dir, name)
            tag = os.path.splitext(os.path.basename(src))[0]
            tmp = os.path.join(tempfile.gettempdir(), "pptexp_" + re.sub(r"\W+", "_", tag))
            shutil.rmtree(tmp, ignore_errors=True)
            os.makedirs(tmp, exist_ok=True)
            dst = os.path.join(out_dir, tag)
            os.makedirs(dst, exist_ok=True)
            pres = None
            try:
                pres = app.Presentations.Open(src, ReadOnly=True, WithWindow=False)
                pres.Export(tmp, "PNG", w, h)
                pres.Close()
                cnt = 0
                for f in sorted(os.listdir(tmp), key=_keyf):
                    if not f.lower().endswith(".png"):
                        continue
                    n = _keyf(f)
                    shutil.move(
                        os.path.join(tmp, f),
                        os.path.join(dst, "slide_%02d.png" % n),
                    )
                    cnt += 1
                print("OK  %-30s %3d slides -> %s" % (tag, cnt, dst))
            except Exception as e:
                try:
                    if pres:
                        pres.Close()
                except Exception:
                    pass
                print("FAIL %s: %r" % (tag, e))
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
    finally:
        try:
            app.Quit()
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--dir", default=PPTX_DIR)
    ap.add_argument("--out", default=OUT_DIR)
    a = ap.parse_args()

    allp = sorted(
        f for f in os.listdir(a.dir) if f.lower().endswith(".pptx") and not f.startswith("~$")
    )
    if a.list:
        for f in allp:
            print(f)
        return
    if not a.files:
        ap.error("给课件名，或 --list")
    export(a.files, a.dir, a.out)
    print("ALL DONE")


if __name__ == "__main__":
    main()
