# Agent Cockpit

Agent Cockpit 是一套模型无关、Markdown 优先的个人 agent 工作控制台。它不是一个新的 agent runtime，也不负责替代 Codex、Claude Code、Gemini CLI 这类工具；它提供的是一层方法论骨架，用来把反复出现的 AI 工作变成可拆解、可验收、可交接、可复盘的任务流程。

简单说：runtime 负责“让模型调用工具干活”，Agent Cockpit 负责“让这件活有边界、有事实记录、有完成标准、有收尾动作”。

## 适合什么场景

- 经常让 coding agent / research agent 做调研、方案、demo、脚本、交接文档。
- 希望每个任务都有明确的事实层、brief、ledger 和 deliverable。
- 希望危险动作、外部发布、删除数据、批量提交等操作有显式授权门禁。
- 希望 agent 每次任务都从最新画像和 Markdown 记忆判断：直接执行、声明假设、主动澄清，还是等待授权。
- 希望把反复出现的工作沉淀成 profile、skill 和可复用方法。

## 不适合什么场景

- 想找一个开箱即用的完整 agent runtime。
- 想要内置模型调用、沙箱、浏览器控制或云端执行服务。
- 想要直接复用某个人的私有任务、知识库或工作记忆。

## 目录说明

- `method/`：稳定内核，包括动态任务画像、四级澄清策略、工作纪律、准备度卡、完成门禁、闭环账本、恢复规则和任务工作区隔离等。
- `profiles/`：任务模板，包括调研、方案、demo、工具制作、澄清交接。
- `skills/`：可公开的通用 skill 样例。
- `adapters/`：不同 agent 客户端接入这套方法时的路由说明。
- `scripts/`：初始化脚本，帮助把 public 模板复制成自己的私有工作区。
- `examples/`：安全示例模板，帮助你搭自己的用户画像、状态总览、任务目录、台账、日记忆、决策记录和知识库。

## 语言约定

- `README.md` 默认使用英文，适合 GitHub 首页展示。
- 中文入口是 `README.zh.md`。
- 已完成双语化的文档使用 `.en.md` / `.zh.md` 后缀。不要用复制文件伪装成翻译；尚未翻译的历史文档先保留原文件名。

## 10 分钟上手

1. Fork 或复制这个仓库，作为自己的私有工作区模板。
2. 新建一个不会公开的用户画像文件，写清自己的协作偏好、风险边界和常用项目。可以按 `method/user-profile-quickstart.md` 从 Claude Code、Codex、ChatGPT、Gemini、Gemini Code、Kimi Code 等 agent 半自动整理初稿。
3. 先只选一个任务类型试跑，例如 `profiles/research.md` 或 `profiles/handoff.md`。
4. 为这个任务建一个目录，最少放三份文件：`facts.md`、`brief.md`、`ledger.md`。
5. 执行前填 `method/readiness.md`，确认目标和完成标准够清楚。
6. 执行中按 `method/loop-ledger.md` 记录 OPEN / CLOSED / BLOCKED。
7. 收尾时按 `method/completion-gates.md` 自查，不要只凭感觉结束。
8. 如果产出值得长期复用，再沉淀进自己的知识库。知识库搭建见 `method/kb-quickstart.md`。

最小可用版本不需要一次性照搬全部目录。先让一个真实任务闭环，再逐步补齐 profile、skill、知识库和自动化。

## 私有目录怎么补

公开版不会包含任何真实 `用户画像文档`、`项目状态文档`、`tasks/`、`repo-config/`、`journal/`、`decision-records/` 或 `kbs/` 数据。你需要在自己的私有工作区里按 `examples/` 自建：

- `examples/user-profile.example.md` → 复制成你的用户画像文档。
- `examples/project-state.example.md` → 复制成你的项目状态总览。
- `examples/tasks/example-research-task/` → 参考它创建真实任务目录。
- `examples/repo-config/` → 参考它创建项目台账和知识库台账。
- `examples/journal.example.md` → 参考它写每日记忆。
- `examples/decision-record.example.md` → 参考它记录关键决策。
- `examples/kbs/personal-kb-example/` → 参考它搭建自己的知识库。

完整迁移路径见 `docs/private-workspace-migration.zh.md`。英文版见 `docs/private-workspace-migration.en.md`。

## 用户画像怎么来

如果不知道怎么写用户画像，先看 `method/user-profile-quickstart.md`。推荐做法是：让你常用的几个 agent 各自总结一版“我如何协作”，再由你人工删掉隐私、合并重复项、确认哪些规则真的长期有效，最后落到自己的私有用户画像文件里。

## 基于画像的主动澄清

`method/profile-context.md` 定义 agent 如何在每个任务开始时，从基础画像、用户指定的 Markdown 文件或目录、当前对话中生成临时任务画像。`method/clarification-policy.md` 再用这份画像做四级判断：

1. 信息足够且低风险：直接执行。
2. 只缺可逆的小细节：声明关键假设后执行。
3. 存在会改变方向的分叉或用户可能没意识到的隐藏条件：主动问 1-3 个问题。
4. 涉及外部写入、公开发布、删除、付费、权限、私密数据或不可逆动作：等待明确授权。

初始化后，把 `examples/repo-config/profile-sources.example.md` 和 `examples/repo-config/clarification-policy.example.md` 改成自己的私有配置。所有策略都可配置，但降低安全等级时必须逐条确认、显示警告，并且不能绕过 runtime 或仓库的硬门禁。

## 初始化脚本

可以用脚本把公开模板复制成自己的私有工作区：

```bash
bash scripts/init-cockpit.sh ~/my-agent-cockpit
```

脚本默认不会覆盖已有文件。它只复制模板和示例，不会写入任何真实私人内容。

## 为什么需要 Agent Cockpit

如果想先理解这个项目解决什么问题，读 `docs/why-agent-cockpit.zh.md`。英文版见 `docs/why-agent-cockpit.en.md`。

如果需要更适合对外发布的文章版本，读 `docs/launch-article.zh.md`。英文版见 `docs/launch-article.en.md`。

## 发布说明

首个公开预览版发布说明见 `docs/release-v0.1.0-public-preview.zh.md`。英文版见 `docs/release-v0.1.0-public-preview.en.md`。

## 不包含什么

这个公开包刻意不包含个人画像、私有任务历史、日报、项目台账、知识库、决策记录、设计归档、凭证和真实工作数据。它是脱敏后的方法论骨架，不是任何人的私有工作区备份。

## 基本用法

1. 先判断任务类型，选择一个 `profiles/` 模板。
2. 动手前记录事实来源，不把猜测当事实。
3. 用准备度卡确认目标、完成标准和材料是否足够。
4. 执行过程中按完成门禁推进，而不是只凭感觉说“差不多了”。
5. 收尾时写清 ledger、deliverable、验证结果和下一步。

## 隐私边界

公开版只保留通用方法，不保留真实项目背景。使用时请把示例路径、项目名、知识库台账和工作区约定替换成你自己的版本。任何涉及真实用户数据、商业数据、账号凭证、公司内部信息的内容，都应该留在你的私有工作区里，不要进入 public 仓。

## 许可证

Agent Cockpit 采用 [MIT License](LICENSE)。
