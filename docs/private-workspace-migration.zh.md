# 从 Public 模板迁移到私人工作区

公开版 Agent Cockpit 是一套脱敏脚手架。它提供方法、任务模板、安全示例和初始化脚本，但不包含真正让 agent 理解你和你的项目的私人上下文。

这篇文档说明如何把 public 模板变成自己的私人驾驶舱。

## 1. 初始化私人工作区

在 public 仓里运行：

```bash
bash scripts/init-cockpit.sh ~/my-agent-cockpit
```

脚本会把 method、profiles、adapters、examples 和起步私有文件复制到目标目录。默认不会覆盖已有文件。

## 2. 写用户画像

从 `user-profile.md` 开始。

只写长期稳定的协作规则：

- 你常让 agent 做什么类型的工作；
- 你希望回答如何组织；
- 什么验证才算够；
- 哪些动作必须先获得明确授权；
- 哪些内容绝不能进入 public 仓。

不要粘贴原始聊天记录、凭证、私人联系方式、客户数据或公司秘密。需要引导时，看 `method/user-profile-quickstart.md`。

## 3. 填项目状态

编辑 `project-state.md`，把它当作当前工作区地图。保持短、准、当前：

- 这个工作区用来做什么；
- 哪些组件已经存在；
- 任务目录和知识库在哪里；
- 什么正在进行、什么暂停、什么明确不做。

它是地图，不是日记。历史放进任务目录、日记录和决策记录。

## 4. 创建真实任务目录

参考 `tasks/` 里的示例。一个可用任务目录通常有：

- `facts.md`：用户原话、已确认事实、来源笔记、开放问题；
- `brief.md`：目标、范围、验收标准和交付形态；
- `ledger.md`：OPEN / CLOSED / BLOCKED 状态和完成门禁；
- `deliverable.md`：脱离聊天窗口也能阅读的最终产物。

任务目录越朴素越好。它的价值是让 agent 工作可恢复、可验收、可交接。

## 5. 搭建知识库

先建一个个人知识库：

```bash
mkdir -p kbs
cp -R method/kb-scaffold kbs/personal-kb
mv kbs/personal-kb/gitignore.template kbs/personal-kb/.gitignore
```

然后编辑：

- `kbs/personal-kb/INDEX.md`
- `kbs/personal-kb/SCHEMA.md`
- `kbs/personal-kb/tags-vocabulary.md`

只把稳定、可复用的知识放进知识库。原始过程历史留在任务目录。

## 6. 增加台账

用 `repo-config/` 记录本地结构：

- `kb-registry.example.md`：记录知识库和写入规则；
- `projects-registry.example.md`：记录工作区知道的项目。

等你真的要用时，再把 example 改成正式文件。

## 7. 增加日记录和决策记录

用 `journal/` 记录轻量每日记忆，用 `decision-records/` 记录重要决策。不要把历史都塞进用户画像。

一个好分工是：

- 用户画像保存长期偏好；
- 项目状态保存当前地图；
- 任务目录保存过程；
- 知识库保存可复用知识；
- 决策记录保存重要选择的原因。

## 8. 接入 agent runtime

用 `adapters/` 里的文件接入你偏好的客户端，例如 Codex、Claude Code、Gemini 或 Kimi Code。

如果 runtime 的私有启动文件包含本机路径、内部项目名或账号信息，不要提交进 public 仓。

## 9. 谨慎增加私有工具

私有工具会显著增强 cockpit，但也会增加风险。建议遵守：

- 凭证放环境变量或密码管理器，不写进 Markdown；
- 会花钱、发布数据或联系外部系统的 API 调用，必须先获得用户明确授权；
- 删除、覆盖、批量提交等危险动作要有门禁；
- 脚本要小、可读、可停用。

## 10. 保持 public 和 private 分层

public 仓应该始终是干净模板。私人工作区可以有真实上下文，但这些上下文不能回流进 public 文件。

发布前做一遍脱敏检查：

- 没有私人用户画像；
- 没有真实任务历史；
- 没有客户或公司数据；
- 没有凭证；
- 没有本机绝对路径；
- 没有私有知识库内容。

## 最小迁移清单

- [ ] 运行 `scripts/init-cockpit.sh`。
- [ ] 编辑 `user-profile.md`。
- [ ] 编辑 `project-state.md`。
- [ ] 把一个示例任务改成真实任务跑通。
- [ ] 创建一个个人知识库。
- [ ] 台账等真的有用时再正式启用。
- [ ] 不把私人数据提交进 public 仓。
