---
type: method
title: 多会话任务工作区协议
description: 写入任务如何创建多仓 Worktree、显式提交、按仓库政策收尾，以及出错后恢复。
---

# 多会话任务工作区协议

## 结论

隔离单位是“可能写文件的任务”，不是每一段聊天。纯问答、只读盘点和临时解释不建 Worktree；一旦任务可能写入，必须先进入独立任务工作区，再改文件。

一个任务工作区包含：

1. 根仓控制 Worktree：`.worktrees/tasks/<task-id>/workspace/`。
2. 本任务选中的每个独立 Git 仓库 Worktree，挂在控制 Worktree 内原本的相对路径，例如 `workspace/kbs/team-kb/`。
3. 仓外持久状态：`.cockpit-runs/task-workspaces/<task-id>/state.json`。任务 Worktree 损坏后仍可读。
4. 每个独立仓库自己的 `task/<task-id>` 分支。不同仓库分支同名不表示它们是同一个 Git 提交。

## 什么时候必须启动

满足任一项就先运行 `tools/cockpit-task start`：

- 会创建、修改、移动或删除仓内文件。
- 会生成任务档、报告、代码、配置或知识库候选。
- 一个会话需要跨根仓和任一独立 `kbs/` 仓库写入。
- 当前目录已有其它任务或其它 Agent 的未提交文件。

只读任务转为写入任务时，在第一次写入前启动，不在原 dirty 目录继续改。

## 启动

先列仓库键：

```bash
tools/cockpit-task repos
```

启动根仓单仓任务：

```bash
tools/cockpit-task start <task-id>
```

启动跨仓任务：

```bash
tools/cockpit-task start <task-id> \
  --repo team-kb \
  --repo project-live-kb
```

根仓 `cockpit` 永远自动加入。启动默认对有远端的仓库执行 fetch，并从政策表声明的远端基线创建任务分支；离线时只有明确传 `--no-fetch` 才允许使用当前可解析基线。原工作目录的未提交和未跟踪文件不会被复制进新 Worktree。

启动成功后，所有运行时都在打印出的 `workspace` 路径内继续：

```bash
tools/cockpit-task launch <task-id> --runtime codex-app
tools/cockpit-task launch <task-id> --runtime codex
tools/cockpit-task launch <task-id> --runtime claude
tools/cockpit-task launch <task-id> --runtime gemini
tools/cockpit-task launch <task-id> --runtime kimi
```

`launch` 默认只打印可复制命令；加 `--execute` 才真正启动客户端。

## 工作和提交

每次只在一个仓库内提交，并明确列出路径：

```bash
tools/cockpit-task prepare <task-id> \
  --repo cockpit \
  --path method/task-workspaces.md \
  --path skills/manage-task-workspaces \
  --message "新增多会话任务工作区能力"
```

规则：

- 禁止 `git add -A`、`git add .` 和从根仓跨独立仓库暂存。
- 提交说明必须含中文。
- `prepare` 拒绝 `.env`、凭据形状文件、明显密钥和默认超过 5 MiB 的新增文件。
- 暂存范围必须完全落在本次 `--path` 声明内。
- 每次提交前后运行 `git diff --check`。

## 收尾

“代码完成”不等于“可以推送或合并”。Agent 先运行：

```bash
tools/cockpit-task finish <task-id> --dry-run
```

把逐仓计划给 用户。只有 用户在对话中明确说“完成并合并”或同等授权后，才运行：

```bash
tools/cockpit-task finish <task-id> --confirm 完成并合并
```

CLI 按 `repo-config/git-repo-policies.json` 推进到政策允许的最远位置：

- `pull_request`：推任务分支并创建草稿 PR；允许自动合并的仓再尝试合并，分支保护或审批未满足时停在等待态。
- `local_only`：只在干净的本地基线 Worktree 快进；没有安全基线 Worktree 时停下。
- `manual`：只完成本地任务提交，报告政策冲突或人工门禁。
- 任何仓库都不强推、不绕过分支保护。

收尾会重新读取当前政策表；任务期间若集成权限收紧，立即采用更严格的新政策。远端或基线分支本身发生变化时停止并要求人工复核，不沿用旧状态中的权限。

跨仓收尾不是原子事务。每完成一个仓库就原子更新状态；后续仓失败时，已经成功的仓库不会伪装回滚，`repair` 会从未完成步骤继续。

## 恢复、终止和清理

查看实际状态：

```bash
tools/cockpit-task status <task-id>
tools/cockpit-task repair <task-id>
```

`repair` 默认只校验并给出下一步；`--resume-finish --confirm 完成并合并` 才继续外部写操作。

放弃任务：

```bash
tools/cockpit-task abort <task-id>
```

这只把状态标记为 aborted，不删除文件。确认所有任务提交都已保全后再：

```bash
tools/cockpit-task cleanup <task-id>
```

`cleanup` 按最深嵌套仓到根仓的逆序移除 Worktree，并且：

- dirty Worktree 一律拒绝。
- 相对基线存在未保全提交时一律拒绝。
- 不使用 `git worktree remove --force`。
- 状态和日志默认保留，便于审计。

已推送的错误提交用新 commit 或 PR 修正；已经进入共享 `main` 的错误用 `git revert`，不重写历史。完整故障矩阵见 `skills/manage-task-workspaces/references/recovery.md`。
