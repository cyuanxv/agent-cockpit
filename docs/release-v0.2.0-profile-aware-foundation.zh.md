# Agent Cockpit v0.2.0：基于画像的基础版

Agent Cockpit v0.2.0 把 public preview 升级成有初始化器、能读取动态任务画像的
方法与配置包。

## 主要变化

- 每次任务可从 `user-profile.md`、用户选定的 Markdown 来源和当前对话重新生成
  临时任务画像。
- 四级策略明确区分直接执行、声明假设、主动澄清和显式授权。
- Codex、Claude Code、Gemini、Kimi 和 generic runtime 会得到对应根入口。
- 默认安装 `clarify-question`，也可以显式选择其它公开 Skill。
- 初始化支持 dry-run、幂等重跑和不覆盖冲突。
- 仓库自检与 CI 在 macOS/Linux 验证本地链接、frontmatter、Skill 元数据、
  敏感形态、Shell 语法和空目录初始化。

## 从 v0.1 升级

先初始化到新目录：

```bash
bash scripts/init-cockpit.sh --runtime codex --dry-run ~/my-agent-cockpit-v2
bash scripts/init-cockpit.sh --runtime codex ~/my-agent-cockpit-v2
```

审阅生成的配置后，再迁入私人画像和项目内容。不要把私人工作区反向复制到本公开仓。
完整步骤见[迁移文档](private-workspace-migration.zh.md)。

## 已知边界

- v0.2.0 是方法、配置和初始化器版本，不是打包后的 Worktree CLI。
- `skills/manage-task-workspaces/` 仍是冻结的 v0.1 实验样例。
- generic runtime 可能需要手动指向 `AGENT_INSTRUCTIONS.md`。
- 维护者 clean-install 已完成；外部用户首次运行反馈继续通过
  [first-run issue 表单](https://github.com/cyuanxv/agent-cockpit/issues/new?template=first-run-feedback.yml)
  收集，不把内部测试冒充成外部试用。

可安装、可诊断的 Worktree CLI 计划在 v0.3.0 提供。
