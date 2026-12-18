# 预览页组件配方（原样复制，不要自创样式）

所有页面共用 `assets/preview.css`。下面每个组件的 HTML 都是**从已验收页面（L01–L06）里抽出来的原样**，直接复制改字即可。
不要引入新的 CSS 类、不要改颜色变量、不要用 emoji 当图标（`📝 ⚠️ 🎉 💡` 这四个例外，历史页已在用）。

---

## 0. 整页骨架顺序

```
.top（进度条）→ .wrap → .hero → [.part → N×section.sec] → #doneBanner → .others → </div> → <script>
```

- `#doneBanner`、`.others` 必须在 `.wrap` **里面**，`</div>`（关闭 `.wrap`）在 script 之前。
- `.others` 只放**下一篇**（1–2 张卡），不要列出全部课次。

---

## 1. section 外壳（PART 1 / PART 2 通用）

```html
<section class="sec" id="s3">
  <div class="sechead"><span class="num">3</span><div class="secheadtext"><h2>中文标题<span class="en-t">English Title</span></h2><span class="slides">Slides 7–9</span></div><label class="tick"><input type="checkbox" data-sec="s3">完成</label></div>
  ... 正文 ...
</section>
```

- `id` 必须与 `.num` 里的编号、quicknav 的 `#sN` 一一对应。
- PART 1 用 `s1…sN`，PART 2 接着编号（不重新从 1 开始），PART 3 用 `e1…eN`，PART 4 用 `f1…fN`。
- `data-sec` 必须等于 `id`。
- `<span class="slides">` 里的页码**必须核对真实 PPT 页码**（用 `scripts/extract_pptx.py` 输出的 `## Slide N` 对着数）。

---

## 2. 英文原文块（每节必写，这是本课程的核心要求）

```html
<div class="en"><b>EN</b> · "Informally, an algorithm is any <b>well-defined computational procedure</b> that takes some value ... as <b>input</b> and produces some value ... as <b>output</b>."</div>
```

- 引号内是**课件/教材英文原句**，`<b>` 只圈关键词。
- 中文讲解放后面的 `.pts` / `.tip`，**不要把中文塞进 `.en`**。

---

## 3. 小标签 + 要点列表

```html
<span class="label">要点</span>
<ul class="pts">
  <li>中文解释，<b>关键词加粗</b>，英文术语括注（e.g. 增长速度（order of growth））。</li>
</ul>
```

`.label` 文字可选：「要点」「关键定义」「考试写法」「三问」「对比」……

---

## 4. 通俗理解 / 易错点（每节至少一个）

```html
<div class="tip"><b>通俗理解 ·</b> 用大白话把这一页讲一遍，并点出"考试怎么问、你怎么答"。</div>
```

`<b>` 前缀固定三选一：`通俗理解 ·` / `易错点 ·` / `老师讲解：...`。

---

## 5. 折叠自测（每节至少一个，PART 2 用「随堂练 ·」）

```html
<details class="q"><summary>自测 · 用英文说出"为什么学算法"的 3 个理由？</summary><div class="ans"><b>EN:</b> (1) ... <b>中文：</b>...</div></details>
```

- `<summary>` 用「自测 · 」开头（PART 1、PART 3）或「随堂练 · 」开头（PART 2）。
- `.ans` 里**先给英文答案再给中文**，用 `<br>` 换行，`<b>EN:</b>` / `<b>中文：</b>` 起头。

---

## 6. 伪代码块（考试必背的代码都这样放）

```html
<pre class="pseudo">INSERTION-SORT(A, n)              <span class="cm">// 代价</span>
1  for i = 2 to n                  <span class="cm">// c₁  n 次</span>
2      key = A[i]                  <span class="cm">// c₂  n−1 次</span></pre>
```

- 行首写**行号**（1 起），`<span class="cm">` 放注释/代价。
- HTML 里 `<` `>` `&` 必须转义成 `&lt;` `&gt;` `&amp;`。
- 缩进用**空格**。下算符上标用 `<sub>` `<sup>`。

---

## 7. 对比表

```html
<table class="cmp">
  <tr><th>方式</th><th>英文</th><th>特点</th></tr>
  <tr><td>伪代码</td><td><b>pseudo code</b></td><td>考试主力</td></tr>
</table>
```

---

## 8. 数据示例 / 数组演化（等宽小胶囊）

```html
<p><span class="arr">5 3 17 10</span> → <span class="arr">3 5 10 17</span></p>
```

---

## 9. 难度徽标（PART 3 原题用）

```html
<span class="badge">easy</span>  <span class="badge together">可组队</span>
<span class="badge hard">hard</span>  <span class="badge solo">独立完成</span>
```

---

## 10. 关键词高亮（PART 2 术语块）

```html
<div class="kw"><span>amortized</span><span>摊还</span></div>
```

---

## 11. PART 2「精讲」段落写法（这是全页最有价值的部分）

一小节 = 一个「老师从零推导」的完整链条。固定五件套：

1. `.en` 引一句 CLRS/课件原话当锚点
2. `<span class="label">老师讲解：完整推导（考试要默的级别）</span>` + `.pts` 用 **Step 1 / Step 2 / …** 逐步推
3. `<div class="tip"><b>易错点 ·</b> …</div>` 写 3 条最容易挂的地方
4. `<details class="q">` 用「随堂练 · 」出一道**指数字**的小题并给答案
5. 涉及结构演化的，配一个**内联 SVG 示意图**（见 §12）

---

## 12. 内联 SVG 示意图（PART 2 可选，L04/L05 已用过）

```html
<svg viewBox="0 0 680 190" width="100%" style="max-width:680px;display:block;margin:12px auto">
  <rect x="20" y="40" width="60" height="34" rx="6" fill="#e8effd" stroke="#2563eb"/>
  <text x="50" y="62" text-anchor="middle" font-size="14" fill="#1e293b" font-family="Consolas,monospace">5</text>
  <line x1="80" y1="57" x2="120" y2="57" stroke="#94a3b8" stroke-width="2"/>
</svg>
```

- `viewBox` 必须 `0 0 680 H`。
- 每个 `<text>` / `<rect>` 都要**显式写 fill 和 stroke**（浅色主题：底 `#e8effd`/`#f8fafc`，边 `#2563eb`/`#94a3b8`，字 `#1e293b`）。
- 外面套的 `table.cmp` 表格用来做「对照式」说明比 SVG 更省事，优先用表格，SVG 只在真的需要画结构时用。

---

## 13. PART 3「课后 CLRS 原题」段落写法

```html
<div class="part" id="part3"><span>PART 3 · 课后 After-class（CLRS 4e 原题）</span><small>教材原题实战 · 每题给完整解答 · 约 40 分钟</small></div>

<section class="sec" id="e1">
  <div class="sechead"><span class="num">16</span><div class="secheadtext"><h2>CLRS 2.1-3：线性查找的最好/最坏情况<span class="en-t">CLRS 2.1-3 Linear Search</span></h2><span class="slides">CLRS 4e p.22 <span class="badge">easy</span></span></div><label class="tick"><input type="checkbox" data-sec="e1">完成</label></div>
  <div class="en"><b>原题(EN)</b> · "Consider the searching problem ... Write pseudocode for linear search ..."</div>
  <span class="label">参考答案（点开）</span>
  <details class="q"><summary>📝 参考答案（点开）</summary><div class="ans">
    <pre class="pseudo">LINEAR-SEARCH(A, n, v)
1 for i = 1 to n
2     if A[i] == v
3         return i
4 return NIL</pre>
    <b>(a)</b> ...<br><b>(b)</b> ...<br>
    <span style="color:#b45309;">⚠️ 踩分点：...</span>
  </div></details>
  <div class="tip"><b>课后任务 ·</b> 手写题号 + 页码交给自己检查。</div>
</section>
```

铁律：

- **原题英文必须逐字抄 CLRS 4e**（用 `scripts/extract_clrs.py` 抓原文，不要凭记忆改写）。
- 每题都要给**分小问 (a)(b)(c)** 的完整答案，不是只给结论。
- 有坑的题用 `<span style="color:#b45309;">⚠️ ...</span>` 标出踩分点。
- 每节末尾 `.tip` 写「课后任务 ·」，布置下一步动作。

---

## 14. PART 4「老师练习册 + 加练」

来源：`cps3440/*_exercises.doc(x)`（老师发的练习单，英文原句）。
写法同 PART 3，但 `.en` 里的题目写成 **老师英文原句**，另加一个 `.tip` 说明和 CLRS 第几节的对应关系。
`id` 用 `f1…fN`，`.slides` 写 `老师练习册 EX1`。

---

## 15. 导航卡片

```html
<div class="others">
  <a class="oc" href="preview-L08-greedy.html"><b>下一篇 · L08 贪心算法（完整学习）</b><span>活动选择、Huffman、拟阵 + CLRS 第 16 章原题</span></a>
</div>
```

跨页跳转用**同目录相对路径**（都在 `preview/` 下）。

---

## 16. 字数与规模基准

| 项 | 参考值（L01–L06 实测） |
|---|---|
| 总 section 数 | 13–16（含 PART 3/4） |
| 文件大小 | 48–70 KB（UTF-8） |
| PART 1 | 8–10 节 |
| PART 2 | 3–5 节 |
| PART 3 | 5–8 题 |
| PART 4 | 2–4 节（有练习册时才有） |
| 每节字数 | 中文正文 250–600 字 + 至少 1 个 `.en` + 1 个 `.tip` + 1 个 `<details>` |
