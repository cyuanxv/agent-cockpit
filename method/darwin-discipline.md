---
type: method
title: darwin 通用纪律（skill 打磨 + 可迁移到任何产出）
description: 像训练模型一样优化 skill；只进不退；这些纪律不止用于 skill
---

> 来源 darwin.skill（见 docs/darwin-skill-思维范式分析.md）。darwin 真跑要等某类任务重复到 3 次、有真 skill 草稿；本文件先沉淀"可直接用"的通用纪律。

## ▶ SOP：把一个复利候选打磨成合格 skill（走 darwin）
1. **成稿**：重复步骤写成 `skills/<slug>/SKILL.md` + scripts/references，配 `test-prompts.json`。
2. **评分**：darwin 9 维 rubric 结构分 + dim8 效果分（效果判据对齐 `completion-gates.md` 对应任务类）。
3. **一次只改一处**，重评。
4. **独立盲评**：spawn 没参与写作的子 agent 盲评（防自评偏差，darwin 自评仅 ~46%）。
5. **只进不退**：新分 > 旧分才留；退化 `git revert`（撤回改动但留历史，不是 reset），`results.tsv` 记一行。
6. **进真身前过 runtime 中立 gate**：红灯扫"在 Claude Code 里"等绑定措辞。

## 通用纪律（不止用于 skill，可进任何产出）
- 结构分 + 效果分**双重评估**。
- **独立盲评**防自评偏差。
- **失败模式显式编码 + 反例黑名单**（写清"哪些做法明确不要"）。
- **可执行具体性、禁软化措辞**（"尽量/酌情"这类词删掉，换成可核验判据）。
- 🔴 **显性视觉标记**关键约束。
- **见好就收**防过度工程。

## 局限（诚实标注）
darwin rubric 只识别"明显退化"、细粒度不可信、重要决策必人审；dim8 依赖 spawn 子 agent，dry_run>30% 分数不可信。→ 当"打磨助手"，不当"质量自动裁判"。
