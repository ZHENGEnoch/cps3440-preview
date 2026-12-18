---
name: cps3440-preview
description: CPS3440（设计与分析算法，WKU）课程预习页自动生成器。用户给出新课件（.pptx / .pdf）或说"生成 LXX 预习页 / 把这份课件做成学习页 / 结合教材生成预习 HTML"时使用。把课件文字 + CLRS 4e 教材原题 +（若有）老师练习册，装配成固定四段式的双语可交互学习页 preview-LXX-*.html（PART 1 预习 / PART 2 精讲 / PART 3 CLRS 原题 / PART 4 专题），含 localStorage 进度追踪、内联 SVG 示意图、导航卡片自动串联。
---

# CPS3440 预习页生成器

把一份新课件变成一页"上课第三遍"级别的中英双语学习页。

## 这套东西的前提

工作区固定为 `F:\工作台\COURSE-3440`，目录约定：

| 目录 | 内容 |
|---|---|
| `cps3440/` | 课件原件（.pptx / .pdf）+ CLRS 4e 教材 PDF + 老师练习册 .doc(x) |
| `preview/` | **交付物**：`preview-L{XX}-{slug}.html` |
| `CLRS提取文本/` | 教材原文提取（`clrs_ch{N}_raw.txt`）；教材页图 `pages_ch{N}/` 仅在 `--pages` 时生成 |
| `课件提取文本/` | 课件文字提取（`{课件名}.pptx.txt`） |
| `幻灯片PNG/` | 课件逐页 PNG，**按需**生成（`export_slides.py`，纯图片页才跑） |

> 工作区习惯：**派生图片不留**（用户会定期清理）。默认只落文本；确实要看图才加 `--pages` / 跑 `export_slides.py`。

Python 必须用这个（已装 python-pptx / pypdf / pymupdf / pywin32）：

```
C:\Users\PC\.workbuddy\binaries\python\envs\default\Scripts\python.exe
```

**本机坑**：Bash 工具的 PATH 残缺（`ls`、`mkdir`、`head` 都不能用）。
路径一律写绝对路径；列目录用 Python `os.listdir`，找文件用 Glob 工具。
不要用 `cd xxx && ...` 串联多条命令（沙箱会报 decisionRecord 错误），一条一条跑。

## 触发后按这 8 步走

### 1. 对齐课次号与范围

先看 `assets/lessons.json`（课次注册表），确认新课件对应哪个 LXX、有没有已注册的名字。
如果用户只说"这是新课件"，就按 `lessons.json` 里 `"done": false` 的第一条去对。
新增课次时**先在 `lessons.json` 里加一条**（`no / file / key / title / en / pptx / clrs / done`），
后面的导航同步会自动串联。

### 2. 提取课件文字

```bash
PY="C:/Users/PC/.workbuddy/binaries/python/envs/default/Scripts/python.exe"
SK="C:/Users/PC/.workbuddy/skills/cps3440-preview/scripts"
"$PY" "$SK/extract_pptx.py" --list                 # 看有哪些课件
"$PY" "$SK/extract_pptx.py" 7-RBSTrees.pptx        # 提取指定课件
```

输出 `课件提取文本/<名>.txt`，按 `## Slide N` 分页，**末尾会报"近空白页"清单**。
有近空白页（纯图片/纯图示）时跑下一步补图：

```bash
"$PY" "$SK/export_slides.py" 7-RBSTrees.pptx       # PowerPoint COM 导 PNG
```

**逐页读提取文本**，把 62 页（或 47/70 页）切成 PART 1 的 8–10 个小节。
`<span class="slides">` 里的页码必须对着 `## Slide N` 数，不能凭印象写。

### 3. 定位并抓取教材原文

```bash
"$PY" "$SK/extract_clrs.py" --find "13.1 Red-black trees"   # 先定位
"$PY" "$SK/extract_clrs.py" --book-pages 331 359 --tag ch13 # 再抓整章
"$PY" "$SK/extract_clrs.py" --book-pages 331 359 --tag ch13 --pages  # 只有要看图时才加
```

- **`--book-pages` 用的是 CLRS 4e 的印刷页码**，不是 PDF 索引。换算已实证：
  `pdf_index = book_page + 21`。
- `references/course-map.md` 里有已查好的课次↔章节↔页码对照表，优先直接查表。
- 抓下来的 `CLRS提取文本/clrs_ch{N}_raw.txt` 每页以
  `===== PDF 333 | book p.312 =====` 开头，方便核对。

### 4. ⚠️ 清洗教材文本（这一步绝对不能省）

CLRS 4e 的 PDF 文字层有**系统性字形替换**，直接抄会抄错。映射表见
`references/course-map.md`，最常见的是：

```
f1; 2; : : : ; 15g   →   {1, 2, ..., 15}      集合的括号被替换成 f / g
‚.n/   O.lg n/   T.h/   →   Θ(n)   O(lg n)   T(h)    函数用 .x/ 表示
û   ü   ﬀ   ﬂ        →   fi  fl  ff  fl        连字被替换
I NSERT  D ELETE  T REE  →  INSERT  DELETE  TREE   小型大写字母被拆开
4                    →   — 或 =  （破折号/等号）
හ                    →   ≤  或  ≥
```

**引 CLRS 原题前，必须把清洗后的题目原文肉眼过一遍**；原题是"逐字引用"，
写错会被发现。清洗用 Python 正则，不要手改。

### 5. 读内容规范

- `assets/section-recipes.md` —— 每个组件的**原样 HTML**（section 外壳、`.en` 英文原文块、
  `.tips`、`<details class="q">` 自测折叠、`pre.pseudo` 伪代码、`table.cmp` 对比表、
  `.badge` 难度标、内联 SVG 规则、PART 2 精讲五件套、PART 3 原题写法、导航卡片）。
- `assets/preview.css` —— 规范样式（**不要改**，由装配脚本自动注入）。
- `assets/template.html` —— 页面骨架 + 尾部 localStorage 脚本（**不要手抄**，用装配脚本）。

### 6. 写正文片段

先写一个 `_lXX_spec.json`（元数据）+ 一个 `_lXX_body.html`（正文）。

正文结构固定为四段：

| PART | id | 节 id | 内容 | 规模 |
|---|---|---|---|---|
| PART 1 预习 Preview | `part1` | `s1…sN` | 对照 slides 逐页建框架 | 8–10 节 |
| PART 2 精讲 Learn | `part2` | 接续编号 | 老师视角从零推导证明、SVG 示意 | 3–5 节 |
| PART 3 课后 After-class | `part3` | `e1…eN` | **CLRS 4e 原题**，每题给完整解答 | 5–8 题 |
| PART 4 专题 / 练习册 | `part4` | `f1…fN` | 老师练习册原题 或 课件压轴开放题 | 0–4 节 |

**每节硬性要求**（PART 1/2）：`.en` 英文原文块 + `.label` + `.pts` 要点 + `.tip` 通俗理解/易错点
+ `<details class="q">` 自测（给英文答案再给中文）。
PART 3/4 的 `e*`/`f*` 节至少要有 `<details class="q">` 放参考答案。

内容口味（用户明确要求过，别改）：
- **英文原文 + 中文讲解**双边给，英文句子要能背下来上课直接用；
- 中文解释要"大白话 + 考试怎么问、你怎么答"；
- 易错点用 `<span style="color:#b45309;">⚠️ …</span>` 标；
- PART 3 每题的答案要**分 (a)(b)(c) 小问**给全，不是只给结论；
- 计算类原题的答案（如"依次插入 41,38,31,12,19,8"）**必须自己手推验证**，
  用文字画树（`<pre class="pseudo">` + `├└│─`），并做性质 5 的验算。

### 7. 装配

```bash
"$PY" "$SK/assemble_preview.py" \
  --spec "F:/工作台/COURSE-3440/_lXX_spec.json" \
  --body "F:/工作台/COURSE-3440/_lXX_body.html" \
  --out  "F:/工作台/COURSE-3440/preview/preview-LXX-slug.html"
```

装配脚本负责：注入 `assets/preview.css`、填模板占位符、写 localStorage KEY、
自检 section 数与占位符残留。**不要手写 `<style>` 或尾部 `<script>`。**

### 8. 质量门（必过）

```bash
"$PY" "$SK/check_preview.py" preview-LXX-slug.html --strict   # 必须 0 错误
"$PY" "$SK/sync_nav.py" --apply                              # 串联全套导航卡片
"$PY" "$SK/check_preview.py" --all --quiet                    # 全套体检
```

`--strict` 会把"提醒"升级成"错误"，**新写的页面必须 0 错误**。
`--all` 会带出 L01–L06 的历史遗留提醒（那些老页缺 `.en`/`<details>`/进度条总数），
属已知技术债，不用顺手改。

然后清理临时文件：`_lXX_spec.json`、`_lXX_body*.html` 用完删掉（工作区不要留 `_` 开头的脚手架）。

## 完成后必须做的两件事

1. 用 `present_files` 把新的 `preview-LXX-*.html` 呈现给用户；
2. 把这次生成的课次写进 `.workbuddy/memory/YYYY-MM-DD.md`（课次、对应课件页数、
   CLRS 章节、section 数、原题清单）。

## 常见故障

| 现象 | 原因 / 处理 |
|---|---|
| `PackageNotFoundError` | 课件文件名写错了，先跑 `extract_pptx.py --list` 看真实文件名（例如实际叫 `7-RBSTrees.pptx` 而不是 `07-RBSTrees.pptx`） |
| Bash 里命令找不到 | PATH 残缺，用绝对路径调 Python |
| `cd A && cmd` 报错 | 沙箱限制，拆成两条命令 |
| 抓错章节页 | 用 `--find "关键词"` 先定位；页码换算别忘了 +21 |
| 原题抄错字 | 走第 4 步的字形清洗 + 肉眼核对 |
| 校验报 `.others 指向未登记的课件` | 把新课次加进 `lessons.json`，或先删掉那张卡 |
| 校验报 `尚未生成的课次` | 正常（`[--]` 提示），等课件到齐再生成即可 |

## 已生成的课次

见 `assets/lessons.json`。L01–L07 已完成；L08 贪心算法、L09 动态规划课件已就位待生成。
