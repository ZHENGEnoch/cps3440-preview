# CPS3440 × CLRS 4e 对照表

教材：`cps3440/Introduction to Algorithms_4th.pdf`，CLRS **第 4 版**（2022 MIT Press），1312 页 PDF。
⚠️ 课程用的课件内容与 **CLRS 4e** 对齐；4e 与 3e **题号、页码、部分题目内容都不同**，抄题必须用 4e。

---

## 1. 页码换算（已实证）

```
pdf_index (0-based)  =  书页印刷页码  +  21
书页印刷页码          =  pdf_index  -  21
```

验证方式：在 pdf_index 100–420 区间对 151 页逐页比对"页眉/页脚印刷页码"，偏移量稳定为 **21**。
- 例：第 12 章开头（书 p.312）在 pdf_index **333**；第 13 章开头（书 p.331）在 pdf_index **352**。
- 换教材/换版本后必须重跑 `extract_clrs.py --calibrate`。

抓取命令（`--book-pages` 用**印刷页码**）：

```bash
"$PY" "$SK/extract_clrs.py" --book-pages 331 359 --tag ch13
# → CLRS提取文本/clrs_ch13_raw.txt
# 若某页有图/树需肉眼核对，再追加 --pages → CLRS提取文本/pages_ch13/p352.png …
```

---

## 2. 课次 ↔ 课件 ↔ 教材章节

| 课次 | 课件 | CLRS 4e 章 | 书页 | 老师练习册 | 状态 |
|---|---|---|---|---|---|
| L01 | `01-Introduction-1.pptx`（30 页） | 1 & 2 | 5–48 | — | ✅ 已生成 |
| L02 | `01-GrowthFunctions.pptx` + `01-MergeSort-1.pptx` | 2 & 3 | 17–75 | `1_ch2_exercises.doc` `2_ch3_exercises.doc` | ✅ |
| L03 | `02_1-Recursion-1.pptx` + `02_2-DivideConquer-1.pptx` | 4 | 76–125 | `3_ch4_exercises.docx` | ✅ |
| L04 | `04-Quicksort.pptx`（33 页） | 5 & 7 | 126–155 / 182–204 | `4_ch7_quicksort_exercises.doc` | ✅ |
| L05 | `05-Heapsort.pptx` | 6 | 161–181 | `5_ch6_heap_exercises.doc` | ✅ |
| L06 | `06-SortingAlgs.pptx` | 8 | 205–226 | `6_ch8_sorting Algs_exercises.doc` | ✅ |
| **L07** | **`7-RBSTrees.pptx`（62 页）** | **12（回顾）+ 13** | **312–330 / 331–360** | 无 | ✅ 已生成 |
| L08 | `8_DynamicProgramming.pptx`（47 页）+ 5 份专题 PDF | 14（DP） | 362–416 | 无 | ✅ 已生成 |
| L09 | `9-GreedyAlg.pptx`（70 页） | 15（贪心；课件 slide 70 明写 Reading Assignment: Chapter 15） | 417–447 | 无 | ✅ 已生成 |

> ⚠️ **2026-10-19 课次互换**：老师把课件重新编号了——原 `8-GreedyAlg.pptx` → `9-GreedyAlg.pptx`，
> 原 `9_DynamicProgramming.pptx` → `8_DynamicProgramming.pptx`（5 份 PDF 同步改为 `8_DP_*.pdf`）。
> 文件内容逐字节相同，只是**讲课顺序变成 DP(8) → Greedy(9)**。页面已跟着换号：
> `preview-L08-dp.html` / `preview-L09-greedy.html`。
> **定案（用户 2026-10-19）**：以老师最新的文件编号为准。`00-syllabus-1.pptx` slide 9 的周次表（Week 8 = Greedy）是开课时的旧计划，
> 这类进度表会漂移，**不要拿大纲去覆盖文件名**。

L08 的 5 份配套专题 PDF（`cps3440/8_DP_*.pdf`）：
Climbing Stairs / Combinations of Coins / Edit Distance / Knapsack / LCS
—— 正好对应 CLRS 14.1 rod cutting、14.4 LCS、14.5 optimal BST + 经典 DP 题面，写 PART 3 时把这 5 份当**老师原题**用。
（这些 PDF 用 `pymupdf` 直接 `get_text()` 即可，**没有**教材那种字形替换问题，`extract_clrs.py` 不适用，单独抓。）

---

## 3. CLRS 4e 目录（本课程会用到的部分，页码 = 印刷页）

**I Foundations**
- 1 The Role of Algorithms in Computing **5** ｜1.1 Algorithms 5 ｜1.2 Algorithms as a technology 12
- 2 Getting Started **17** ｜2.1 Insertion sort 17 ｜2.2 Analyzing algorithms 25 ｜2.3 Designing algorithms 34
- 3 Characterizing Running Times **49** ｜3.1 O/Y/Θ-notation 50 ｜3.2 Formal definitions 53 ｜3.3 Standard notations and common functions 63
- 4 Divide-and-Conquer **76** ｜4.1 Multiplying square matrices 80 ｜4.2 Strassen 85 ｜4.3 Substitution method 90 ｜4.4 Recursion-tree method 95 ｜4.5 Master method 101 ｜?4.6 Proof of continuous master theorem 107 ｜?4.7 Akra-Bazzi 115
- 5 Probabilistic Analysis and Randomized Algorithms **126** ｜5.1 Hiring problem 126 ｜5.2 Indicator random variables 130 ｜5.3 Randomized algorithms 134 ｜?5.4 Further uses of indicator RVs 140

**II Sorting and Order Statistics**（Intro 157）
- 6 Heapsort **161** ｜6.1 Heaps 161 ｜6.2 Maintaining heap property 164 ｜6.3 Building a heap 167 ｜6.4 Heapsort 170 ｜6.5 Priority queues 172
- 7 Quicksort **182** ｜7.1 Description 183 ｜7.2 Performance 187 ｜7.3 Randomized version 191 ｜7.4 Analysis 193
- 8 Sorting in Linear Time **205** ｜8.1 Lower bounds 205 ｜8.2 Counting sort 208 ｜8.3 Radix sort 211 ｜8.4 Bucket sort 215
- 9 Medians and Order Statistics **227** ｜9.1 Min and max 228 ｜9.2 Selection in expected linear time 230 ｜9.3 Selection in worst-case linear time 236

**III Data Structures**（Intro 249）
- 10 Elementary Data Structures **252** ｜10.1 Arrays/matrices/stacks/queues 252 ｜10.2 Linked lists 258 ｜10.3 Representing rooted trees 265
- 11 Hash Tables **272** ｜11.1 Direct-address 273 ｜11.2 Hash tables 275 ｜11.3 Hash functions 282 ｜11.4 Open addressing 293 ｜11.5 Practical considerations 301
- 12 Binary Search Trees **312** ｜12.1 定义 312 ｜12.2 Querying 316 ｜12.3 Insertion and deletion 321 ｜**Problems for Chapter 12 → 327**
- 13 Red-Black Trees **331** ｜13.1 Properties 331 ｜13.2 Rotations 335 ｜13.3 Insertion 338 ｜13.4 Deletion 346 ｜**Problems for Chapter 13 → 355**（13-1 Persistent dynamic sets、13-2 Join operation、**13-3 AVL trees p.357–358**、13-4 Treaps）

**IV Advanced Design and Analysis Techniques**（Intro 361）
- 14 Dynamic Programming **362** ｜14.1 Rod cutting 363 ｜14.2 Matrix-chain 373 ｜14.3 Elements of DP 382 ｜14.4 LCS 393 ｜14.5 Optimal BST 400
- 15 Greedy Algorithms **417** ｜15.1 Activity selection 418 ｜15.2 Elements of greedy strategy 426 ｜15.3 Huffman codes 431 ｜15.4 Offline caching 440
- 16 Amortized Analysis **448** ｜16.1 Aggregate analysis 449 ｜16.2 Accounting method ｜16.3 Potential method

**V Advanced Data Structures**（Intro 477）
- 17 Augmenting Data Structures **480** ｜18 B-Trees **497** ｜19 Disjoint Sets **520**

**VI Graph Algorithms**（Intro 547）
- 20 Elementary Graph Algorithms **549**（BFS 554 / DFS 563 / Topological sort 573 / SCC 576）
- 21 Minimum Spanning Trees **585**（Kruskal & Prim 591）
- 22 Single-Source Shortest Paths **604**（Bellman-Ford 612 / DAG 616 / Dijkstra 620）
- 23 All-Pairs Shortest Paths **646** ｜24 Maximum Flow **670** ｜25 Matchings in Bipartite Graphs **704**

---

## 4. ⚠️ PDF 文字层字形替换表（抄原题前必查）

CLRS 4e 这个 PDF 的文字层有系统性替换，**直接复制会抄错**。清洗时按下面逐条替换：

| PDF 里长这样 | 实际含义 | 说明 |
|---|---|---|
| `f1; 2; : : : ; 15g` | `{1, 2, ..., 15}` | 集合花括号被换成了 `f` / `g`，分号当逗号 |
| `: : :` | `...` | 省略号 |
| `‚.n/` | `Θ(n)` | `‚` → `Θ` |
| `O.lg n/` `T.h/` `P.n/` | `O(lg n)` `T(h)` `P(n)` | 函数用 `.x/` 表示，实为 `(x)` |
| `û` `ü` `ﬀ` `ﬂ` `ﬃ` | `fi` `fl` `ff` `fl` `ffi` | 连字（`Deûne`→`Define`、`deûnition`→`definition`、`Ofüine`→`Offline`） |
| `I NSERT` `D ELETE` `T REE` `M INIMUM` `J OIN` `S EARCH` | `INSERT` `DELETE` `TREE` `MINIMUM` `JOIN` `SEARCH` | 小型大写字母被拆开（**只在方法名里出现，注意别误伤普通英文**） |
| `4` | `—`（破折号）或 `=` | 上下文判断 |
| `D` | `=` | 同上下文，如 `P.n/ D 2` → `P(n) = 2` |
| `හ` | `≤` 或 `≥` | 上下文判断 |
| `¤` `‰` | `≠` / 其他符号 | 按上下文 |
| `Ô` `Â` `Ó` …（希腊/数学符号） | `α β γ δ` | 图形字符丢失 |

**最低要求**：`extract_clrs.py --find` 出来的片段，以及任何要写进 HTML 的"原题(EN)"，
必须人工过一遍，把这些替换改回来。**原题是逐字引用，写错等于抄错题目。**

已知**不需要**清洗的来源：`cps3440/8_DP_*.pdf`（普通排版 PDF，`pymupdf` 直取即可），
课件 `.pptx`（`python-pptx` 取文字，无字形问题，但**公式常以图片形式存在**，
需要 `export_slides.py` 导 PNG 肉眼确认）。

---

## 5. 4e 与 3e 的差异（踩过的坑）

| 题号/内容（4e） | 说明 |
|---|---|
| 6.1-7「判断一个数组是不是 max-heap」 | 3e 对应位置题号不同 |
| 8.3-5「n² 个范围 O(n) 整数的排序」 | 同上 |
| 7.1-4「尾递归」 | 同上 |
| 13.1-6「black-height 为 k 的节点数上下界」 | **关键约定：bh 计入 NIL**（用 13.1-1 要求做出 bh = 4 反推验证）；bh **不含 x 自己** |
| 13.3-5「n > 1 时必存在红节点」 | 条件 n > 1 是必要的（n = 1 时唯一节点被第 28 行染黑） |
| Problem 13-3「AVL trees」 | 4e 有别名的 Fibonacci 提示：AVL 树高 h 至少 F_h 个节点；最小节点数 N(h) = F_{h+3} − 1 |

**PPT 与 CLRS 编号不一致**：`7-RBSTrees.pptx` slide 33 说 "Prop. 3. OK." / "Prop. 4. Violation if y.p and x are both red"，
这里的 PPT 编号把"红红相邻"记作**性质 3**（幻灯片第 6 页列的五条里它是第 4 条），
而 CLRS 里"红红相邻"是**性质 4**、性质 3 是"所有叶（NIL）是黑的"。
→ **答题一律用 CLRS 编号**，并在页面里显式提醒用户这个差异。

---

## 6. 其他数据源

| 用途 | 位置 |
|---|---|
| 课堂录音转写 | `录音/*.mp3` / `.wav` / `.m4a` + `transcript_*.txt` + `*_音频总结.md` |
| 课件中文翻译 | `cps3440/*-中文翻译.pptx`、根目录 `divideconquer_full_translation.html`、`recursion_full_translation.html` |
| Quiz 复习材料 | `QUIZ1review/`、`QUIZ2review/`（各 7–8 份 HTML，命名 `CPS3440-第N次Quiz-XX-*.html`） |
| 数学符号速查 | `math-symbols-reference/math-symbols-reference.html` |
