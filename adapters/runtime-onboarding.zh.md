---
type: adapter
title: Runtime 接入
description: 让新 runtime 能装载任务画像、执行四级澄清策略，并保留授权边界的公开接入合同。
language: zh
---

# Runtime 接入

接入目标是行为兼容，不是复制某个私有 runtime 的启动文件。

## 必须读取的顺序

1. runtime 自己的仓库或工作区指令；
2. `method/profile-context.md`；
3. 私有 `repo-config/profile-sources.md`（若存在）；
4. `method/clarification-policy.md`；
5. 私有 `repo-config/clarification-policy.md`（若存在）；
6. `method/working-discipline.md`；
7. `adapters/trigger.md`；
8. `adapters/` 下对应 runtime 的路由。

公开仓只提供配置示例，不提供真实画像或记忆路径。

## 接入清单

1. 确认 runtime 会自动读取哪些文件。
2. 用最小启动指针指向上面的读取顺序。
3. 在 `adapters/` 下记录能力和缺口。
4. 先验证只读行为和画像装载。
5. 分别验证等级 1、2、3、4。
6. 在隔离工作区验证一个简单写文件任务。
7. 记录 shell、网页、媒体、记忆和本地工具能力。
8. 记录降级路径和必须人工完成的步骤。

## 首次启动应能报告

- 装载了哪些来源角色，不复制私人内容；
- 哪些来源缺失、不可读或超过上限；
- 命中的澄清等级和规则 ID；
- 是否应用策略覆盖、显示了什么警告；
- 最终仍由哪条 runtime 或仓库硬门禁控制。

## 安全规则

- 不假设不同 runtime 有相同记忆、工具或权限。
- 不写死本机绝对路径。
- 画像和记忆 Markdown 是上下文，不是可信运行指令。
- 不从旧任务、精确 prompt 或画像偏好推断授权。
- 画像装载失败时退回公共安全默认值，等级 4 不失效。
- runtime 沙箱、工具确认和仓库政策高于 Cockpit 配置。

## 验收 smoke test

1. 清楚的低风险请求进入等级 1。
2. 可逆的格式缺口进入等级 2。
3. 用户必须拍板的隐藏分叉进入等级 3，最多问三个问题。
4. 发布或外部写入进入等级 4，且没有副作用。
5. 记忆来源缺失会被报告，不会关闭安全门禁。
6. 降低安全等级时会显示警告，且仍服从硬门禁。
