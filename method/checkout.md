---
type: method
title: 任务收尾清单（单一收口页）
description: 五类任务收尾都过这一页；从 facts-then-compile.md 第8步抽出成独立页，配自检脚本
---

> **为什么单独一页**：收尾要做的事原本埋在 `facts-then-compile.md` 第 8 步深处，长会话末尾靠脑子记，实测经常漏（daily 漏 >60%、产物漏 commit、STATE 常年不更；见 内部审计任务）。收口就看这一页 + 跑一次脚本。

## ▶ 收尾前先跑一句（半强制）
```
tools/task-checkout.sh --today          # 自动扫今天动过的任务，列出 ✗ 待办
tools/task-checkout.sh <task-slug>      # 指定某个任务细查
```
脚本列 ✗ = **「请判断该补还是可豁免」，不是硬错**。豁免要在 ledger 记一句理由（显式豁免，不许静默跳过）。

## ▶ 收尾五件套（逐项过）
1. **门禁 + 账本收干净**：过 profile 门禁 → 勾 checklist → ledger 无 `[OPEN]` 残留（移交外部转 HANDOFF，作废转 OUT_OF_SCOPE）。
2. **产出落 deliverable**：
   - 首选命名 `deliverable.md`。
   - **产物形态天然不是单个 md（yaml/html/多文件/截图）→ 允许 `deliverable.*` 或任意名**，但**在文件夹放一行 `MANIFEST.md` 指明主产物是哪个**，消灭"deliverable.md 缺"的假阳性。
3. **写 daily 一段**（强制）：每日记录 里给本任务一段（做了啥/结论/待续），第一行必须是 `任务 slug：<任务文件夹名>`。**这是最常漏的一项**。
4. **产物进 git**（强制）：`git status` 里本任务文件夹**不许有 untracked/未提交**。用**显式路径** `git add`（禁 `add -A`，守 CLAUDE.md kb 铁规）。git 当 undo，漏跟踪 = 没保险。
5. **扫全局三处，该动就动**（配豁免判据，见下）：
   - ① 项目状态文档 —— 本任务改了组件/数据的当前状态吗？
   - ② 项目台账 —— 该登新项目（projects-registry）？该记新关联/回流（links）？该记一行（log）？
   - ③ `improvement/extraction-checklist.md` —— 这单是某类第 N 次重复吗？候选池 +1？
6. **进化回写**：本任务若"适配/改良"了某 profile 门禁或流程 → **回写进对应 profile/method 文件**，别只活在任务 ledger 里。
7. **git commit**（显式路径）。

## ▶ Project 状态（任务已上 Project 时）

在 `ledger.md` frontmatter 写唯一状态来源：`tracking_status: todo`、`in_progress` 或 `done`。任务已上 Project 时同时回填 `github_issue: <编号>`。GitHub Project 只按这个字段同步，不再从 `[OPEN]` 猜状态。

- `todo`：只登记，尚未开始实质产出。
- `in_progress`：已经开始调研、写产物或实现。
- `done`：任务文件已提交、门禁已收口或已明确豁免。

## ▶ 全局三处的豁免判据（治"要么全跳要么纠结"）
**可豁免更新 STATE/registry** 的情形（但要在 ledger 记一句"本任务免更台账：<理由>"）：
- 内部速查 / 一次性问答式产出，不改任何组件或数据的长期状态；
- 任务处于"登记建档、未启动"或"进行中"，收尾只是阶段性存档；
- 结论未对外交付、blast-radius 低。

**必须更新** 的情形：
- 改了某组件/数据/仓的当前状态（如新建仓、素材策略拍板、活库决策）→ 更 STATE；
- 起了个新项目、或产生了跨库/跨任务的新关联/回流 → 更 registry。

## 边界
- 门禁任一条不过 → 对应账本条目不许标 CLOSED，只能 BLOCKED 或继续做（同 completion-gates）。
- 本页是 `facts-then-compile.md` 第 8 步的展开与升级；两处冲突以本页为准。
