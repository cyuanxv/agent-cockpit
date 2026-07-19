---
type: method
title: Knowledge Base Quickstart
description: How to create and use local knowledge-base repositories with Agent Cockpit.
---

# 知识库快速上手

Agent Cockpit 里的知识库不是“把所有聊天记录都塞进去”，而是一个经过筛选的长期记忆层。任务目录负责记录过程，知识库负责保存以后还值得反复召回的结论、方法、素材和索引。

## 一、推荐目录结构

```text
kbs/
└── personal-kb/
    ├── INDEX.md
    ├── SCHEMA.md
    ├── tags-vocabulary.md
    ├── inbox/
    ├── sources/
    ├── wiki/
    └── sandbox/
```

- `inbox/`：临时收集区，放还没整理的材料。
- `sources/`：原始来源或经过轻整理的来源材料。
- `wiki/`：稳定知识条目，给 agent 长期读取。
- `sandbox/`：实验稿、候选稿、未决定是否入库的内容。
- `INDEX.md`：知识库入口。
- `SCHEMA.md`：本库的写法规则。
- `tags-vocabulary.md`：标签表。

## 二、新建一个知识库

在工作区根目录执行：

```bash
mkdir -p kbs
cp -R method/kb-scaffold kbs/personal-kb
mv kbs/personal-kb/gitignore.template kbs/personal-kb/.gitignore
```

然后改三处：

1. `kbs/personal-kb/INDEX.md`：写这个库保存什么。
2. `kbs/personal-kb/SCHEMA.md`：写条目格式、frontmatter、命名规则。
3. `kbs/personal-kb/tags-vocabulary.md`：写常用标签。

## 三、静库和活库怎么选

大多数个人知识库用“静库”就够了。

| 类型 | 适合什么 | Git 建议 |
|---|---|---|
| 静库 | 人工整理、偶尔由 agent 写入的长期知识 | 可以跟随主工作区提交 |
| 活库 | 有定时任务、爬虫、机器人持续写入 | 独立 Git 仓，主工作区忽略它 |
| 团队活库 | 团队成员也会读写，或有独立 remote | 独立 Git 仓，提交和 push 必须在库目录内做 |

如果不确定，先按静库建。等出现自动写入、独立发布、团队协作，再迁成活库。

## 四、从任务沉淀到知识库

每个任务收尾时问三件事：

1. 这次产出以后还会不会被反复用到？
2. 它应该作为稳定知识、原始来源，还是只是候选稿？
3. 放进哪个库、哪个目录、用什么标题最好找？

建议规则：

- 稳定方法论和结论放 `wiki/`。
- 原文、网页摘录、访谈记录放 `sources/`。
- 还没定稿但以后可能有用的东西放 `sandbox/`。
- 不值得复用的任务过程留在任务目录，不进知识库。

## 五、知识条目建议格式

```markdown
---
type: kb-note
title: <清晰标题>
description: <一句话摘要，方便 agent 先扫索引>
tags: [<tag-a>, <tag-b>]
source_task: /tasks/<task-id>/
---

# <清晰标题>

## 结论

## 事实来源

## 使用方式

## 注意事项
```

`description` 很重要。它是给 agent 快速判断“要不要继续读全文”的一行摘要。

## 六、使用知识库

让 agent 做任务时，不要一上来把整个知识库塞给它。推荐顺序：

1. 先读 `kbs/<kb>/INDEX.md`。
2. 再读相关目录的索引或标签表。
3. 最后只打开和当前任务相关的少量条目。

这样能减少上下文浪费，也能避免旧材料干扰当前判断。

## 七、安全边界

- 不要把凭证、cookie、私密聊天、合同、未脱敏客户数据放进 public 知识库。
- 团队库和个人库分开，不要从主工作区跨库 `git add -A`。
- 不确定能不能公开的内容先进 `sandbox/`，人工确认后再移动到 `wiki/`。
- 每次把任务产出沉淀进知识库，都保留 `source_task`，方便以后追溯。

## 八、最小闭环

第一次使用时，只做这四步就够了：

1. 用 `method/kb-scaffold` 建一个 `kbs/personal-kb`。
2. 写一个 `INDEX.md`，说明这个库保存什么。
3. 从一个真实任务里挑一条稳定结论，写进 `wiki/`。
4. 下一次相似任务开始前，让 agent 先读这条 wiki。

能跑通这一圈，知识库就开始产生复利了。
