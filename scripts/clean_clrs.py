# -*- coding: utf-8 -*-
"""CLRS 4e 教材文本「字形清洗」器 —— 把 PDF 文字层的系统性替换还原回正常数学记号。

为什么需要
----------
CLRS 4e 这个 PDF 的文字层被字体子集化过，直接 get_text() 会得到一堆假字符：
    f1; 2; : : : ; 15g   ->  {1, 2, ..., 15}
    ‚.n/   O.lg n/       ->  Θ(n)   O(lg n)
    Deûne  Ofüine        ->  Define  Offline
    I NSERT  D ELETE     ->  INSERT  DELETE
抄「原题」时必须先过这一遍，否则等于抄错题目。

用法
----
    # 清洗整章，另存 clrs_ch15_clean.txt
    python clean_clrs.py clrs_ch15_raw.txt --out

    # 只看某一段（按原题号切片），直接打到屏幕
    python clean_clrs.py clrs_ch15_raw.txt --from "15.1-1" --to "15.2-1"

    # 只做体检：列出仍然可疑的片段（数字 4 / 字母 D 这类需要人工判断的）
    python clean_clrs.py clrs_ch15_raw.txt --lint

⚠️ 两条**不自动替换**（会误伤正常文字，必须人工判断，--lint 会列出来）：
    `4`  ->  `—` 破折号 或 `=`      （`4` 本身也是数字）
    `D`  ->  `=`                    （`D` 本身也是字母）
"""
import argparse
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE = r"F:\工作台\COURSE-3440"
CLRS_DIR = os.path.join(COURSE, "CLRS提取文本")

# ---- 1. 连字（Ligature）--------------------------------------------------
LIGATURES = {
    "û": "fi", "ü": "fl", "ﬀ": "ff", "ﬂ": "fl", "ﬃ": "ffi",
    "ﬁ": "fi", "ﬄ": "ffl", "ﬅ": "ft", "ﬆ": "st",
    "ª": "ffi",  # 少数位置
}

# ---- 2. 数学符号 ---------------------------------------------------------
SYMBOLS = {
    "‚": "Θ",   # ‚.n/ -> Θ(n)
    "හ": "≤",   # 上下文也可能是 ≥
    "¤": "≠",
    "‰": "≠",
}

# ---- 3. 小型大写字母（方法名）——实测自 ch14/15/16 原文，勿凭猜测新增 -------
SMALLCAPS = [
    "I NSERT", "I NCREMENT", "D ELETE", "S EARCH", "M INIMUM", "M AXIMUM",
    "T REE", "R ED", "B LACK", "S UCCESSOR", "P REDECESSOR", "J OIN", "M AKE",
    "S ET", "B UILD", "E XTRACT", "D ECREASE", "K EY", "R ANDOM", "L EFT",
    "R IGHT", "P ARENT", "C HILD", "S ORT", "M ERGE", "H EAP", "A CTIVITY",
    "S ELECT", "S ELECTOR", "C ODE", "H UFFMAN", "G REEDY", "R ECURSIVE",
    "P RINT", "T RANSPLANT", "C REATE", "A DJUST", "C OMPUTE", "C UT",
    "P OP", "F IXUP", "M ULTIPOP", "L OOKUP", "M EMOIZED", "E XTENDED",
    "O PTIMAL", "S OLUTION", "S TACK", "Q UEUE", "E NQUEUE", "D EQUEUE",
]

RE_ELLIPSIS = re.compile(r"[.:]\s*[.:]\s*[.:]\s*\.?")
RE_FUNC = re.compile(r"\.([A-Za-z][A-Za-z0-9]{0,12}(?: [A-Za-z0-9]{1,8}){0,3})\s*/")
# 集合：f1; 2; : : : ; 15g  /  fa1; a2; : : : ; ang
# 收紧：必须含 `;` 分隔（否则会误伤 "for some other choice, resulting" 这类普通英文），
# 每个元素必须是「数字 / 字母+1 个字符 / 省略号」。
_SET_TOKEN = r"(?:[0-9]+|[A-Za-z][A-Za-z0-9]?|\.\.\.)"
RE_SET = re.compile(
    r"(?<![A-Za-z])f(\s*%s(?:\s*;\s*%s)+\s*)g(?![A-Za-z.])" % (_SET_TOKEN, _SET_TOKEN)
)
# 方括号：cŒi; j c -> c[i, j]   （Œ 是 [，收尾单独一个 c 是 ]）
RE_BRACKET = re.compile(r"Œ([^Œ\n]{0,40}?)\sc(?![A-Za-z])")


def clean(text):
    """返回 (清洗后的文本, 处理计数 dict)。"""
    n = {}
    t = text

    # 省略号：`: : :` / `. . .` -> `...`  （先做，后面集合匹配要靠它）
    t, c = RE_ELLIPSIS.subn("...", t)
    n["省略号"] = c

    # 连字
    c = 0
    for k, v in LIGATURES.items():
        if k in t:
            c += t.count(k)
            t = t.replace(k, v)
    n["连字"] = c

    # 数学符号
    c = 0
    for k, v in SYMBOLS.items():
        if k in t:
            c += t.count(k)
            t = t.replace(k, v)
    n["符号"] = c

    # 函数记号 `.lg n/` -> `(lg n)`
    t, c = RE_FUNC.subn(r"(\1)", t)
    n["函数括号"] = c

    # 集合 `f1; 2; ...; 15g` -> `{1, 2, ..., 15}`
    def _set(m):
        inner = m.group(1).replace(";", ",")
        inner = re.sub(r"\s*,\s*", ", ", inner)
        return "{" + re.sub(r"\s+", " ", inner).strip() + "}"

    t, c = RE_SET.subn(_set, t)
    n["集合括号"] = c

    # 方括号 `cŒi; j c` -> `c[i, j]`
    def _br(m):
        inner = m.group(1).replace(";", ",")
        inner = re.sub(r"\s*,\s*", ", ", inner)
        return "[" + re.sub(r"\s+", " ", inner).strip() + "]"

    t, c = RE_BRACKET.subn(_br, t)
    n["方括号"] = c

    # 小型大写字母
    c = 0
    for w in SMALLCAPS:
        if w in t:
            c += t.count(w)
            t = t.replace(w, w.replace(" ", ""))
    n["小型大写"] = c

    return t, n


def lint(text, window=36):
    """列出仍需人工判断的可疑片段。"""
    out = []
    for pat, desc in [
        (r"4", "`4` 可能是破折号 — 或等号 ="),
        (r"(?<![A-Za-z])D(?![A-Za-z])", "孤立 `D` 可能是 ="),
        (r"[ÔÂÓÕ]", "可能丢失的希腊字母 α β γ δ"),
    ]:
        for m in list(re.finditer(pat, text))[:400]:
            i = m.start()
            out.append("  [%s] …%s…" % (desc, text[max(0, i - window): i + window].replace("\n", " ")))
    return out


def split_pages(raw):
    """按 `===== PDF n | book p.x =====` 拆页，返回 [(header, body)]。"""
    parts = re.split(r"(===== PDF \d+ \| book p\.[^=]*=====)", raw)
    pages = []
    i = 1
    while i + 1 < len(parts) + 1 and i < len(parts):
        pages.append((parts[i].strip(), parts[i + 1] if i + 1 < len(parts) else ""))
        i += 2
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", help="CLRS提取文本/clrs_chXX_raw.txt（可只给文件名）")
    ap.add_argument("--out", action="store_true", help="另存 <tag>_clean.txt")
    ap.add_argument("--from", dest="frm", help="切片起点（原文里出现的字符串，如 15.1-1）")
    ap.add_argument("--to", dest="to", help="切片终点（不含）")
    ap.add_argument("--lint", action="store_true", help="只列可疑片段")
    ap.add_argument("--limit", type=int, default=0, help="--from 模式最多输出多少字符")
    a = ap.parse_args()

    p = a.file
    if not os.path.exists(p):
        p = os.path.join(CLRS_DIR, a.file)
    if not os.path.exists(p):
        sys.exit("找不到文件: %s" % a.file)
    raw = open(p, encoding="utf-8").read()

    if a.lint:
        cleaned, _ = clean(raw)
        rows = lint(cleaned)
        print("可疑片段 %d 处：" % len(rows))
        for r in rows[:80]:
            print(r)
        return

    if a.frm:
        i = raw.find(a.frm)
        j = raw.find(a.to) if a.to else -1
        if i < 0:
            sys.exit("没找到起点: %s" % a.frm)
        seg = raw[i: j if j > i else len(raw)]
        cleaned, n = clean(seg)
        print(re.sub(r"\n{3,}", "\n\n", cleaned).strip()[: a.limit or 999999])
        print("\n--- 处理: %s ---" % n)
        return

    cleaned, n = clean(raw)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    if a.out:
        dst = os.path.join(os.path.dirname(p), os.path.basename(p).replace("_raw.txt", "_clean.txt"))
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(cleaned)
        print("OK -> %s" % dst)
    else:
        print(cleaned)
    print("\n--- 处理统计: %s ---" % n)


if __name__ == "__main__":
    main()
