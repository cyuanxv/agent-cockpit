# 故障恢复

先运行：

```bash
cockpit --root <workspace-root> status <task-id>
cockpit --root <workspace-root> repair <task-id>
```

不要仅凭目录外观猜状态，也不要强推、强制删除 Worktree 或重写共享分支。

| 情况 | 安全处理 |
|---|---|
| `start` 创建到一半失败 | 保留现场；修正路径或基线后运行 `repair --restore-worktrees` |
| Worktree 被手工删除 | 分支仍在时运行 `repair --restore-worktrees` |
| `prepare` 检出敏感或超大文件 | 工具会撤销本次暂存；移除敏感内容或拆分后重试 |
| 基线在任务期间前进 | 在任务分支合并或 rebase 最新基线，解决冲突并复测 |
| 一个仓库已推送，后续仓失败 | 不回滚已推分支；修复后用 `repair --resume-finish --confirm <phrase>` |
| PR 已合并但状态仍为 `waiting_review` | 刷新本地基线后运行 `repair --reconcile-integrated` |
| PR 被保护规则阻止 | 保持 `waiting_review`，等待审批或检查 |
| `cleanup` 拒绝 | 先处理 dirty、未集成提交、人工门禁或恢复状态；没有强制参数 |
| 错误已进入共享主分支 | 创建修复提交或 `git revert <bad-commit>`，不重写历史 |

恢复缺失 Worktree：

```bash
cockpit --root <workspace-root> repair <task-id> --restore-worktrees
```

继续中断的集成：

```bash
cockpit --root <workspace-root> repair <task-id> \
  --resume-finish --confirm <phrase>
```

只对账已经进入本地基线的分支：

```bash
cockpit --root <workspace-root> repair <task-id> --reconcile-integrated
```

终止任务会保留文件、Worktree、分支和状态：

```bash
cockpit --root <workspace-root> abort <task-id>
```
