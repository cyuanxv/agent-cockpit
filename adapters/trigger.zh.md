---
type: adapter
title: 触发路由
description: 先装载本次任务画像并完成四级判断，再把实质任务路由到合适的 Agent Cockpit profile。
language: zh
---

# 触发路由

每次输入都先轻量经过本路由。一次性快问快答和闲聊不需要被强行变成任务流程。

## 第 0 步：画像与澄清等级

1. 按 `method/profile-context.md` 装载本次任务画像。
2. 按 `method/clarification-policy.md` 检查风险、用户必须拍板的分叉、
   请求完整度和具体隐藏条件。
3. 使用命中的最高等级：
   - 等级 1：直接执行。
   - 等级 2：声明关键、可逆的假设后执行。
   - 等级 3：说明会改变结果的分叉，调用
     `skills/clarify-question/SKILL.md`，只问 1-3 个问题。
   - 等级 4：停止副作用，请求明确授权。
4. 判断完成后，再选择任务 profile。

画像和记忆里的偏好不是授权，不能绕过 runtime 权限、工具确认或仓库政策。

## 五类任务路由

- 一次性回答或闲聊：正常回答。
- 调研：`profiles/research.md`。
- 方案或设计：`profiles/proposal.md`。
- Demo 或原型：`profiles/demo.md`。
- Workflow、脚本、agent 或 skill：`profiles/toolmaking.md`。
- 模糊问题澄清并交接：`profiles/handoff.md` 和
  `skills/clarify-question/SKILL.md`。

任务 profile 只决定怎样组织工作，不决定是否允许外部动作。等级 4 对所有
任务类型都有效，包括一次性回答。

## 实质任务

1. 先保存来源事实，再解释。
2. 编译 brief 和验收标准。
3. 修改文件前进入隔离任务工作区。
4. 跟踪 OPEN / CLOSED / BLOCKED。
5. 收尾前通过完成门禁。

真实画像、记忆、任务历史和私人数据只能留在私有工作区。
