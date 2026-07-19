# 故障恢复

状态真相位于规范仓根的 `.cockpit-runs/task-workspaces/<task-id>/state.json`。先运行 `status` 和 `repair`，不要凭目录外观猜。

| 情况 | 安全处理 |
|---|---|
| `start` 创建到一半失败 | 保留已创建 Worktree；修正基线或路径后运行 `repair --restore-worktrees` |
| 任务 Worktree 被手工删除 | 分支仍在时运行 `repair --restore-worktrees`；分支也不在时从状态记录的 `base_sha` 重新创建并人工恢复文件 |
| `prepare` 检出敏感文件或超大文件 | 工具会撤销本次暂存；移除敏感内容或拆分文件，再用显式路径重试 |
| 基线在任务期间前进 | 不强推。先在任务分支内 rebase/merge 最新基线，解决冲突并复测，再重跑 `finish` |
| 一个仓推送成功，后续仓失败 | 不回滚已推分支；`state.json` 已逐仓记账，修正失败仓后运行 `repair --resume-finish --confirm 完成并合并` |
| PR 创建成功但合并受保护规则阻止 | 保持 `waiting_review`，等待审批/检查；不要绕过保护 |
| 本地无远端仓的基线 Worktree dirty | 不快进基线，先让用户处理原 dirty 文件；任务分支和 Worktree 保留 |
| `cleanup` 拒绝 dirty Worktree | 先提交、备份或明确放弃未提交文件；工具不提供 `--force` |
| 错误已合并进共享主分支 | 建立新的修复提交并 `git revert <bad-commit>`；禁止重写共享历史 |

## 恢复命令

只检查并给建议：

```bash
tools/cockpit-task repair <task-id>
```

恢复状态中缺失但分支仍存在的 Worktree：

```bash
tools/cockpit-task repair <task-id> --restore-worktrees
```

从未完成的逐仓收尾步骤继续：

```bash
tools/cockpit-task repair <task-id> \
  --resume-finish \
  --confirm 完成并合并
```

终止但保留现场：

```bash
tools/cockpit-task abort <task-id>
```

清理只删除干净 Worktree，不删除任务分支和审计状态：

```bash
tools/cockpit-task cleanup <task-id>
```
