---
type: public-i18n
title: Worktree 故障恢复
description: Agent Cockpit 任务生命周期中断后的中文恢复指南。
source: /skills/manage-task-workspaces/references/recovery.md
language: zh
---

# Worktree 故障恢复

完整中文恢复矩阵和命令见 [recovery.md](recovery.md)。先运行
`cockpit status <task-id>` 和 `cockpit repair <task-id>`，保留现场，不强制删除
Worktree、不强推、不重写共享历史。

PR 已合并但仍显示 `waiting_review` 时，先刷新配置的本地基线，再运行
`repair --reconcile-integrated`。清理被拒绝时，先处理 dirty 文件、未集成提交、
review 等待、人工门禁或恢复状态；CLI 不提供强制清理参数。
