---
type: schema
title: <库名> 规则书
description: 本库的写入/命名/frontmatter/归档规则(库自治,与其它库互不干涉)
---

# <库名> · SCHEMA

## 写入铁律
- 所有写入走 ingest 流程,不直接写文件;来源不明的先落 `inbox/`。
- 原档与精华 .md 同目录共用 slug,不删原档;媒体二进制不进 git(见 .gitignore)。

## frontmatter(每个 wiki/sources 文档必带)
```
---
title: <标题>
description: <一行摘要,召回判断用>
source: <原始出处 URL/路径>
source_task: </tasks/<x>/  — 若来自 Cockpit 任务沉淀,记来源任务(双向索引)>
tags: [<按 tags-vocabulary.md>]
---
```

## 命名
- slug 小写连字符,NFKD 去空格;日期前缀 `YYYY-MM-DD-` 用于时序资料。

## 归档与删除
- 删除前先 `mv` 到 `_archive_<date>/`,30 天后清理;去重归档同理。
