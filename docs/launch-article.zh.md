# 为什么需要 Agent Cockpit

很多人开始使用 coding agent 或 research agent 时，第一反应是继续优化 prompt。prompt 当然重要，但当任务从一次性问答变成持续工作之后，真正的问题往往不是“怎么问得更好”，而是“这件事如何被可靠地推进、暂停、恢复、验收和复用”。

Agent Cockpit 解决的是这个问题。

它不是一个新的 agent runtime，不负责替代 Codex、Claude Code、Gemini CLI、Kimi Code 或其他工具。runtime 让模型调用工具、读写文件、跑命令、开浏览器；Agent Cockpit 则给这些工作加上一层轻量但明确的任务结构。

## 只靠聊天为什么会失控

一次简单问答不需要 cockpit。问一个事实、写一段短文、解释一段代码，开个新对话就够了。

但高频使用 agent 之后，任务很快会变成另一种形态：

- 原始需求在多轮对话后被改写，后来谁也说不清一开始到底要解决什么。
- agent 给出了结论，但事实来源、假设、证伪过程散在聊天里。
- 任务做到一半中断，下一轮只能重新解释上下文。
- 看起来完成了，但没有明确的完成门禁。
- 删除、发布、批量提交、外部消息这些高风险动作，靠临场记忆约束。
- 有价值的经验埋在聊天记录里，下次相似任务又从零开始。

这不是某个模型不够聪明，而是工作本身缺少结构。

## Cockpit 的核心想法

Agent Cockpit 把 agent 工作拆成几个稳定部件：

- `facts`：记录原始事实、用户原话、来源和不可更改的约束。
- `brief`：把目标、范围、验收标准收敛成可执行任务。
- `ledger`：记录当前状态、完成项、阻塞项、下一步和恢复点。
- `deliverable`：把最终结果保存成脱离聊天也能阅读的交付物。
- `profiles`：为调研、方案、demo、工具制作、交接等常见任务提供模板。
- `skills`：把反复出现的操作沉淀成可复用能力。
- `completion gates`：让危险动作、收尾动作和验收动作变成显式检查。

这些东西看起来像文档，其实是给 agent 工作加上可追溯性和恢复能力。

## 它和 prompt 模板有什么区别

prompt 模板通常解决“这一轮怎么问”。Agent Cockpit 更关心“一个任务如何活过多轮对话、多次中断、多个 agent runtime 和长期积累”。

它不会替你选择模型，也不会声称某个 prompt 能让所有任务自动完成。它提供的是工作台：

- 当前任务做到哪里了；
- 哪些事实已经确认；
- 哪些动作需要授权；
- 什么叫完成；
- 哪些经验应该沉淀；
- 下次从哪里继续。

这也是为什么它适合和不同 runtime 一起使用。Codex、Claude Code、Gemini CLI、Kimi Code 可以各自负责执行，Cockpit 负责让任务边界和状态不丢。

## 为什么需要 private workspace 和 public skeleton

真正好用的个人 agent 工作区一定会包含私人信息：协作偏好、项目背景、历史任务、知识库、路径约定、账号边界、业务上下文。它越完整，越有用，也越不适合公开。

所以 Agent Cockpit 分成两层：

- private workspace：真实生产环境，包含你的用户画像、项目状态、任务历史、知识库和私有工具。
- public skeleton：脱敏后的方法论骨架，帮助别人搭建自己的 private workspace。

公开仓不假装拥有私人仓的全部能力。它的价值是把可复制的方法、目录、模板、示例和初始化流程拿出来，让别人更快建立自己的工作系统。

## 适合谁

Agent Cockpit 适合已经在高频使用 agent 的个人用户和小团队，尤其是这些场景：

- 经常让 agent 做多步调研、方案、demo、脚本或交接文档。
- 需要把事实、假设、结论和验证边界分开。
- 同时使用多个 agent runtime，希望方法能跨工具复用。
- 关心误删、误推、误发布、凭证泄露等风险。
- 希望把经验沉淀成 profile、skill 和知识库，而不是只留聊天记录。

它不太适合只偶尔聊天问答的人，也不适合想要一个开箱即用自动化平台的人。它不会让模型本身突然变聪明，提升的是工作治理能力。

## 如何开始

最小上手不需要照搬所有目录。

1. Fork 或复制公开仓，作为自己的私有工作区模板。
2. 运行初始化脚本：

```bash
bash scripts/init-cockpit.sh ~/my-agent-cockpit
```

3. 用 `method/user-profile-quickstart.md` 让常用 agent 帮你整理用户画像初稿，再人工脱敏和合并。
4. 选择一个任务 profile，例如 `profiles/research.md` 或 `profiles/handoff.md`。
5. 为第一个真实任务创建 `facts.md`、`brief.md`、`ledger.md` 和 `deliverable.md`。
6. 做完后按 `method/completion-gates.md` 收尾。

先跑通一个真实任务，再补知识库、项目台账、更多 profile 和 skill。

## 客观评价

Agent Cockpit 的独特价值不在单个文件，也不在某个复杂技术。它的价值在组合：

- 任务结构；
- 完成门禁；
- 长期记忆；
- 安全边界；
- 跨 runtime 适配；
- 脱敏导出；
- 可复制示例。

如果只看一次任务，它可能显得偏重。  
如果看一百次任务，它节省的是混乱、返工、上下文丢失和不可追溯带来的成本。

这就是 Agent Cockpit 想解决的问题：不是让 agent 更会聊天，而是让 agent 工作更像可以长期运行的系统。
