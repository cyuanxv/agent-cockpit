---
name: manage-task-workspaces
description: 为 Cockpit 中可能写文件的任务创建、检查、提交、收尾、修复和清理 Git Worktree 隔离空间。用户提到多会话并行、多个 Agent 同时改文件、任务分支、Worktree、跨仓库任务、避免提交混杂、恢复失败任务、回滚或合并任务分支时使用；适用于 Codex、Claude Code、Gemini CLI、Kimi Code。
---

# 多会话任务工作区

## 核心规则

只读任务不建空间；第一次写文件前必须建。始终通过仓根 `tools/cockpit-task` 操作，不手工拼接多仓 Worktree。

完整协议读 `../../method/task-workspaces.md`。遇到失败、冲突、已部分推送或清理拒绝时读 [references/recovery.md](references/recovery.md)。

## 工作流

1. 先确认任务 ID 和会写入的独立仓库：

   ```bash
   tools/cockpit-task repos
   tools/cockpit-task start <task-id> --repo <repo-key>
   ```

   根仓自动加入。不要把原 dirty 目录中的未提交文件搬入新空间。

2. 切换到命令输出的 `workspace` 后再写文件。运行时不会自动切换已有会话；需要新开客户端时使用：

   ```bash
   tools/cockpit-task launch <task-id> --runtime <codex-app|codex|claude|gemini|kimi>
   ```

3. 每个仓库分开提交，只传显式路径和中文提交说明：

   ```bash
   tools/cockpit-task prepare <task-id> \
     --repo cockpit \
     --path <relative-path> \
     --message "<中文提交说明>"
   ```

4. 完成后先给用户看无副作用计划：

   ```bash
   tools/cockpit-task finish <task-id> --dry-run
   ```

5. 只有用户明确授权“完成并合并”或同等外部写操作后，才执行：

   ```bash
   tools/cockpit-task finish <task-id> --confirm 完成并合并
   ```

   逐仓遵守 `repo-config/git-repo-policies.json`；不得把 `manual` 或 `pull_request` 改成直推主分支。

6. 出错先保留现场：

   ```bash
   tools/cockpit-task status <task-id>
   tools/cockpit-task repair <task-id>
   ```

   不执行强制移除、强推、reset 共享分支。清理必须最后单独运行 `cleanup`。

## 输出要求

向用户报告：

- 任务工作区绝对路径和任务分支。
- 每个仓库当前阶段：本地提交、已推分支、草稿 PR、等待审批、已合并、人工门禁或恢复需要。
- 实际验证和未验证边界。
- 下一步；若没有下一步，明确说“任务完结了”。
