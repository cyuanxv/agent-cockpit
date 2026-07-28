---
type: public-i18n
title: 管理任务 Worktree
description: Agent Cockpit 可安装 Worktree 生命周期 Skill 的中文 companion。
source: /skills/manage-task-workspaces/SKILL.md
language: zh
---

# 管理任务 Worktree

本文件的完整中文流程以 [SKILL.md](SKILL.md) 为准。核心顺序是：

```bash
cockpit --root <workspace-root> doctor
cockpit --root <workspace-root> start <task-id> --repo <repo-key>
cockpit --root <workspace-root> status <task-id>
cockpit --root <workspace-root> prepare <task-id> \
  --repo <repo-key> --path <relative-path> --message "<commit message>"
cockpit --root <workspace-root> finish <task-id> --dry-run
```

外部集成只能在用户明确授权后使用配置的 `--confirm` 短语。清理必须再次
`--dry-run`，再传 `--confirm cleanup`；dirty、等待 review、待修复、人工门禁
或尚未集成的任务不会被清理。中断时读取
[recovery.zh.md](references/recovery.zh.md)。
