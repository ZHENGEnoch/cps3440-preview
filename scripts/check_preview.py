# -*- coding: utf-8 -*-
"""预习页结构校验器：写完 HTML 后必须跑一遍，全绿才算交付。

用法
----
    python check_preview.py preview-L07-bst.html
    python check_preview.py --all              # 校验 preview/ 下全部页面
    python check_preview.py --all --quiet      # 只打印有问题的

检查项（[XX]=结构性问题，[!!]=完备度提醒/历史遗留，[--]=正常提示）
------
 1  文件头：DOCTYPE / lang="zh-CN" / <title> 含 "CPS3440 完整学习"        [!!]
 2  分段：存在 part1..partN（至少 part1、part2、part3），且 id 连续        [XX]
 3  小节：section.sec 的 id 唯一；tick input 的 data-sec == id             [XX]
 4  编号：.num 递增且总数 == section 数                                   [!!]
 5  每节三件套：.en（英文原文）/ .tip（通俗理解或易错点）/ details.q         [!!]
 6  进度条：cnt 里的 "0/N 节" 的 N == 实际 section 数（JS 会覆写，仅提醒） [!!]
 7  导航：quicknav 锚点全部可达；.others 指向的文件真实存在                [XX]
 8  存储键：脚本里的 KEY == cps3440_LXX_preview，且 LXX 与文件名一致       [XX]
 9  标签配平：section / details / table / ul / pre / div 开闭数量一致      [XX]
10  伪代码：pre.pseudo 里不允许出现未转义的裸 '<'                         [XX]
11  规模：文件 40~130KB、section 12~28 个                                  [!!]

`--strict` 会把所有 [!!] 升级成 [XX]。**新写的页面必须 `--strict` 全绿**；
`--all` 是历史文件体检，只当提醒看（L01–L06 有一批 stale 的技术债，见 references/）。
"""
import argparse
import glob
import io
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

COURSE = r"F:\工作台\COURSE-3440"
PREVIEW_DIR = os.path.join(COURSE, "preview")

OK, WARN, BAD, NOTE = "OK", "WARN", "BAD", "NOTE"


class Report:
    def __init__(self, name, strict=False):
        self.name = name
        self.strict = strict
        self.rows = []

    def add(self, level, msg):
        if level == WARN and self.strict:
            level = BAD
        self.rows.append((level, msg))

    @property
    def bad(self):
        return sum(1 for lv, _ in self.rows if lv == BAD)

    @property
    def warn(self):
        return sum(1 for lv, _ in self.rows if lv == WARN)


def check(path, quiet=False, strict=False):
    name = os.path.basename(path)
    if not os.path.exists(path):
        p = os.path.join(PREVIEW_DIR, name)
        if os.path.exists(p):
            path = p
    r = Report(name, strict)
    s = io.open(path, encoding="utf-8").read()
    size_kb = round(os.path.getsize(path) / 1024)

    # 1 head
    if not s.lstrip().startswith("<!DOCTYPE html>"):
        r.add(BAD, "缺少 <!DOCTYPE html>")
    if 'lang="zh-CN"' not in s:
        r.add(WARN, 'html lang 不是 "zh-CN"')
    if "CPS3440 完整学习" not in s:
        r.add(WARN, "<title> 未含「CPS3440 完整学习」")

    # 2 parts
    parts = re.findall(r'<div class="part" id="(part\d+)"', s)
    expect = ["part%d" % i for i in range(1, len(parts) + 1)]
    if len(parts) < 3:
        r.add(BAD, "只有 %d 个 PART（至少 PART 1/2/3）" % len(parts))
    elif parts != expect:
        r.add(BAD, "PART id 不连续: %s" % parts)
    else:
        r.add(OK, "%d 个 PART: %s" % (len(parts), ",".join(parts)))

    # 3 sections
    secs = re.findall(r'<section class="sec" id="([^"]+)">', s)
    if not secs:
        r.add(BAD, "找不到 <section class=\"sec\" id=\"...\">")
        return r
    if len(set(secs)) != len(secs):
        dup = sorted({x for x in secs if secs.count(x) > 1})
        r.add(BAD, "section id 重复: %s" % dup)
    nums = [int(x) for x in re.findall(r'<span class="num">(\d+)</span>', s)]
    if len(nums) != len(secs):
        r.add(WARN, ".num 有 %d 个，section 有 %d 个（有节缺编号）" % (len(nums), len(secs)))
    elif nums != sorted(nums):
        r.add(BAD, ".num 编号不是递增的: %s" % nums)
    elif nums and nums[-1] != len(secs):
        r.add(WARN, ".num 最大编号 %d ≠ section 数 %d" % (nums[-1], len(secs)))
    datasec = re.findall(r'<input type="checkbox" data-sec="([^"]+)">', s)
    if datasec != secs:
        miss = set(secs) ^ set(datasec)
        r.add(BAD, "data-sec 与 section id 不匹配（差异 %s）" % sorted(miss)[:6])
    if len(datasec) != len(secs):
        r.add(BAD, "勾选框 %d 个 ≠ section %d 个" % (len(datasec), len(secs)))

    # 4 三件套
    def block(id_):
        i = s.find('id="%s"' % id_)
        j = s.find('id="%s"' % secs[secs.index(id_) + 1]) if secs.index(id_) + 1 < len(secs) else -1
        return s[i: j if j > 0 else len(s)]

    missing = []
    for sid in secs:
        if sid[0] in ("e", "f"):
            need = ("details class=\"q\"",)
        else:
            need = ("class=\"en\"", "class=\"tip\"", "details class=\"q\"")
        b = block(sid)
        lack = [n for n in need if n not in b]
        if lack:
            missing.append("%s缺%s" % (sid, "/".join(lack)))
    if missing:
        r.add(WARN, "三件套不全: " + "; ".join(missing[:8]))
    else:
        r.add(OK, "每节均含必备组件")

    # 5 进度条总数
    m = re.search(r'id="cnt">0/(\d+) 节', s)
    if not m:
        r.add(BAD, "进度条 0/N 节 找不到")
    elif int(m.group(1)) != len(secs):
        r.add(WARN, "进度条写 0/%s 节，实际 %d 节（JS 会覆写，属遗留）" % (m.group(1), len(secs)))
    else:
        r.add(OK, "进度条总数 %s 与 section 数一致" % m.group(1))

    # 6 导航
    ids = set(re.findall(r'id="([^"]+)"', s))
    hrefs = re.findall(r'href="#([^"]+)"', s)
    dead = sorted({h for h in hrefs if h not in ids})
    if dead:
        r.add(BAD, "quicknav 死链（无对应 id）: %s" % dead)
    else:
        r.add(OK, "quicknav %d 个锚点全部可达" % len(hrefs))
    oc = re.findall(r'<a class="oc" href="([^"]+)"', s)
    known = set()
    reg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "assets", "lessons.json")
    try:
        known = {L["file"] for L in json.load(io.open(reg, encoding="utf-8"))["lessons"]}
    except Exception:
        pass
    miss_f = [h for h in oc if not os.path.exists(os.path.join(os.path.dirname(path), h))]
    pending = [h for h in miss_f if h in known]
    dead_f = [h for h in miss_f if h not in known]
    if not oc:
        r.add(WARN, "没有 .others 导航卡片")
    elif dead_f:
        r.add(BAD, ".others 指向未登记的课件: %s" % dead_f)
    elif pending:
        r.add(NOTE, ".others 里有尚未生成的课次（正常，等课件到齐再生成）: %s" % pending)
    else:
        r.add(OK, "导航卡片 %d 张，文件均存在" % len(oc))

    # 7 localStorage key
    km = re.search(r"var KEY='([^']+)'", s)
    fm = re.search(r"L(\d{2})", name)
    if not km:
        r.add(BAD, "脚本里找不到 var KEY='...'")
    elif not fm:
        r.add(WARN, "文件名里没有 LXX，无法核对 KEY")
    elif km.group(1) != "cps3440_L%s_preview" % fm.group(1):
        r.add(BAD, "KEY=%s，应为 cps3440_L%s_preview" % (km.group(1), fm.group(1)))
    else:
        r.add(OK, "localStorage KEY = %s" % km.group(1))

    # 8 标签配平
    for tag in ("section", "details", "table", "ul", "pre", "div", "script"):
        op = len(re.findall(r"<%s[\s>]" % tag, s))
        cl = len(re.findall(r"</%s>" % tag, s))
        if op != cl:
            r.add(BAD, "<%s> 开 %d 闭 %d 不配平" % (tag, op, cl))

    # 9 伪代码转义
    for blk in re.findall(r'<pre class="pseudo">(.*?)</pre>', s, re.S):
        txt = re.sub(r"</?span[^>]*>", "", blk)
        if re.search(r"<(?![a-zA-Z/])", txt):
            r.add(BAD, "pre.pseudo 里有未转义的裸 '<'（应为 &lt;）")
            break

    # 10 规模
    if not 40 <= size_kb <= 130:
        r.add(WARN, "文件 %d KB，超出 40~130KB 的常规区间" % size_kb)
    if not 12 <= len(secs) <= 28:
        r.add(WARN, "section %d 个，超出 12~28 的常规区间" % len(secs))
    r.add(OK, "%d KB · %d 节" % (size_kb, len(secs)))

    if not quiet:
        print("\n=== %s ===" % name)
        for lv, msg in r.rows:
            mark = {"OK": "  [ok] ", "WARN": "  [!!] ", "BAD": "  [XX] ", "NOTE": "  [--] "}[lv]
            print(mark + msg)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--strict", action="store_true", help="把提醒升级为错误（新页面必用）")
    a = ap.parse_args()

    if a.all:
        paths = sorted(glob.glob(os.path.join(PREVIEW_DIR, "preview-*.html")))
    else:
        paths = [f if os.path.isabs(f) else os.path.join(PREVIEW_DIR, f) for f in a.files]
    if not paths:
        ap.error("给文件名，或 --all")

    tot_bad = tot_warn = 0
    for p in paths:
        r = check(p, a.quiet, a.strict)
        if a.quiet and (r.bad or r.warn):
            print("=== %s === [%d 错误 / %d 提醒]" % (r.name, r.bad, r.warn))
            for lv, msg in r.rows:
                if lv not in (OK, NOTE):
                    print("  [%s] %s" % (lv, msg))
        tot_bad += r.bad
        tot_warn += r.warn
    print("\n合计：%d 个文件 · %d 处错误 · %d 处提醒%s" % (
        len(paths), tot_bad, tot_warn, "（strict）" if a.strict else ""))
    sys.exit(1 if tot_bad else 0)


if __name__ == "__main__":
    main()
