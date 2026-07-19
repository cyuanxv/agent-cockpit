# v0.1.0-public-preview 发布说明

Agent Cockpit 的第一个公开预览版。

这是一个脱敏后的方法论脚手架，用来帮助重度 agent 用户搭建自己的私有工作区。它不是 agent runtime，也不包含任何真实私人任务、知识库、账号、路径或业务数据。

## 包含内容

- `method/`：工作纪律、准备度卡、完成门禁、任务账本、恢复规则、知识库快速开始、工作区隔离。
- `profiles/`：调研、方案、demo、工具制作、交接等任务模板。
- `skills/`：可公开的通用 skill 样例。
- `adapters/`：跨 Codex、Claude Code、Gemini CLI、Kimi Code 等 runtime 的接入说明。
- `examples/`：用户画像、项目状态、任务目录、repo 配置、日记忆、决策记录和知识库示例。
- `scripts/init-cockpit.sh`：把 public skeleton 初始化成私人工作区的脚本。
- `docs/why-agent-cockpit.*.md` 和 `docs/launch-article.*.md`：项目定位和发布文章。

## 快速开始

```bash
git clone https://github.com/cyuanxv/agent-cockpit.git
cd agent-cockpit
bash scripts/init-cockpit.sh ~/my-agent-cockpit
```

然后从 `README.md` 或 `README.zh.md` 继续。

## 当前限制

- 不包含模型调用、沙箱、浏览器控制、云端执行或账号集成。
- 不包含私人仓的真实任务历史、知识库、项目台账和个人工作记忆。
- 文档和示例是公开安全版本，能力弱于真实私人工作区。
- 仍需要用户根据自己的项目、隐私边界和 agent runtime 进行本地改造。

## 后续路线

- 补充更多完整示例任务。
- 改进初始化脚本和 private workspace 迁移体验。
- 增加更多 agent runtime 的用户画像提取方法。
- 增加安全扫描和脱敏导出流程的公开说明。
- 收集外部用户试用反馈，压缩上手成本。
