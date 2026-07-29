# Agent Cockpit v0.3.0：可安装的 Worktree CLI

Agent Cockpit v0.3.0 把原先依附在单个仓库里的 Worktree 流程，升级成可以安装、
诊断和恢复的 `cockpit` 命令。

## 主要变化

- 支持用 `pipx` 或 `uv tool` 从固定 GitHub tag 安装。
- 使用 `cockpit init` 创建最小私有工作区。
- 使用 `cockpit doctor` 检查 Git、配置、GitHub CLI 和状态文件。
- 用 `repos`、`start`、`status`、`prepare`、`finish`、`repair`、`abort`、
  `cleanup` 和 `launch` 完成整个任务生命周期。
- 用 `snapshot` 和 `audit-worktrees` 无副作用盘点全部任务。
- 旧仓库政策可先预览迁移，不会直接覆盖配置。
- runtime 命令、确认词、提交说明规则和各仓库集成政策都可以配置。

## 安装

Agent Cockpit 需要 Python 3.10+ 和 Git，支持 macOS、Linux 和 WSL。CLI
从 GitHub 分发，暂不发布到 PyPI。

```bash
pipx install git+https://github.com/cyuanxv/agent-cockpit.git@v0.3.0
# 或
uv tool install git+https://github.com/cyuanxv/agent-cockpit.git@v0.3.0
```

创建并检查一个新的私有工作区：

```bash
cockpit init --runtime codex ~/my-agent-cockpit
cockpit --root ~/my-agent-cockpit doctor
```

## 安全边界

- 新工作区默认只有一个本地仓库，集成方式为人工处理，不配置 remote。
- `finish` 必须先展示 dry-run 计划，再收到配置确认词才执行集成。
- `cleanup` 有独立确认，并拒绝 dirty、等待 review、需要恢复、等待人工集成或
  尚未保全提交的任务。
- 嵌套仓库的挂载路径必须先被工作区根仓忽略。
- snapshot 和 audit 不 fetch、不切分支，也不修改任务状态。
- 初始化遇到冲突文件或父 Git 仓子目录时零写入退出。

## 从 v0.2 升级

v0.2 工作区可以直接安装 CLI，不需要替换现有 Markdown 方法和私有内容。先预览
旧政策迁移：

```bash
cockpit --root ~/my-agent-cockpit migrate --dry-run
```

确认迁移前先审阅生成配置。不要把私人工作区反向复制到公开仓。

## 已知边界

- v0.3.0 支持 state schema version 1。
- 只有使用 pull-request 集成政策时才需要 GitHub CLI。
- Taskboard、MCP、Plugin、Web、Node 和私有 Agent writes 不在本版范围内。
- 维护者已在 macOS clean-room 环境验收；CI 在 macOS/Ubuntu 和 Python
  3.10/3.12 验证安装与测试。外部首次使用反馈继续通过仓库 issue 表单收集。
