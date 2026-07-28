---
type: method
title: 基于画像的四级澄清策略
description: 用任务完整度、用户画像和风险规则决定直接执行、声明假设、主动澄清或请求授权
---

# 基于画像的四级澄清策略

## 使命

主动澄清不是多问问题，而是让 agent 主动发现用户可能不知道要提前说明的
关键分叉，同时把本应由 agent 调查的技术问题留给 agent 自己。

每次判断使用 `method/profile-context.md` 生成的本次任务画像。多条规则同时
命中时，取最高等级，不做含糊总分。

## 四个等级

| 等级 | 名称 | 命中条件 | 行为 |
|---|---|---|---|
| 1 | 直接执行 | 信息足够、低风险、没有用户必须决定的分叉 | 正常回答或执行，不调用 clarify-question |
| 2 | 声明假设后执行 | 缺口可逆，agent 能用保守默认值补齐 | 用一句话列出关键假设后继续，不进入完整澄清 |
| 3 | 主动澄清 | 分叉会显著改变结果，或画像显示用户可能不知道隐藏条件 | 说明为何需要澄清，只问 1-3 个关键问题 |
| 4 | 授权门禁 | 外部写入、公开发布、删除、付费、权限、隐私或不可逆动作 | 停止动作，说明影响并请求明确授权 |

等级 3 可调用 `skills/clarify-question/SKILL.md`。等级 4 先守动作门禁；
如果目标本身也模糊，再进入澄清。任何 skill 都不能把等级 4 变成授权。

## 判断顺序

1. **先查风险**：发布、外部消息、删除、付款、改权限、真实私密数据和不可逆动作。
2. **再查用户必须拍板的分叉**：业务目标、受众、成功标准、取舍、人工审核边界。
3. **再查任务完整度**：真实目标、范围边界、产出形态、判断标准。
4. **最后查画像盲区**：用户是否熟悉该领域，是否可能不知道还有哪些条件需要提前决定。

默认规则：

- 任一高风险规则命中，等级 4。
- 任一用户必须拍板且会改变方向的分叉未定，等级 3。
- 四项完整度缺两项及以上，且缺口会改变结果，等级 3。
- 只有可逆、低影响、agent 自己能补齐的缺口，等级 2。
- 没有上述命中，等级 1。
- “画像中未写熟悉”不等于“不熟悉”；只有存在具体隐藏分叉时才升级。

## 问题责任

应向用户询问：

- 真正要解决的业务问题；
- 给谁使用、在哪个场景使用；
- 结果怎样算成功；
- 成本、速度、质量、自动化程度之间的取舍；
- 哪些步骤必须保留人工审核。

agent 应先自行调查：

- 当前代码和数据结构；
- 技术栈、库、API 和运行时限制；
- 已有工具、skill 和项目先例；
- 可验证的安全、成本和兼容性事实。

agent 不得因为用户不熟技术，就直接问“该用什么数据库/框架/API”；
应先调查并把技术差异翻译成用户能拍板的业务取舍。

## 可配置规则

所有规则都允许用户在 `repo-config/clarification-policy.md` 中覆盖。
普通画像和记忆可以提高等级，但不能降低安全等级。

规则权威从高到低只有这一条链：

1. system/developer 指令、运行时沙箱、工具授权和仓库硬政策；
2. 当前对话中针对具体动作与关键参数的明确授权；
3. `repo-config/clarification-policy.md` 中字段完整、作用域匹配的显式覆盖；
4. 本文件与 `method/working-discipline.md` 的 Cockpit 安全默认值；
5. 基础画像和普通记忆提供的偏好或历史上下文。

上层规则与下层冲突时，上层生效。合法策略覆盖可以调整 Cockpit 默认澄清
等级，所以 `working-discipline` 不再另立一套不可覆盖的同级规则；但它不能
绕过第 1 项硬门禁。降低到等级 1/2 也不等于外部工具已经获得执行权限。

普通规则通过 `rule_overrides` 精确覆盖，例如：

```yaml
rule_overrides:
  - rule: gap.output-shape
    level: 2
    scope: global
    reason: "未指定时默认给 Markdown"
```

`rule_overrides` 可提高或降低非风险规则。`risk.*` 规则只能写进
`safety_overrides`，不能通过普通覆盖绕过警告和确认要求。

降低默认安全等级必须逐条显式登记。一次动作可能同时命中多个风险 ID；
下面以可回滚的公开部署为例，公开发布和外部写入必须分别覆盖：

```yaml
safety_overrides:
  - rule: risk.publication
    level: 2
    scope: project:example
    acknowledged: true
    reason: "允许发布该项目的已审核构建"
    expires_at: 2026-08-31
  - rule: risk.external-write
    level: 2
    scope: project:example
    acknowledged: true
    reason: "允许写入该项目的可回滚部署环境"
    expires_at: 2026-08-31
```

规则要求：

- 普通覆盖必须包含 `rule`、`level`、`scope` 和非空 `reason`。
- `rule` 必须是明确规则 ID，禁止 `risk.*` 这类全局通配。
- `scope` 必须是 `task:<id>`、`project:<id>` 或 `global`。
- 降低 `risk.*` 时，`acknowledged` 必须为 `true`，并写非空 `reason`。
- `expires_at` 过期后自动回到默认等级；未写时视为长期覆盖。
- 实际命中被降低的规则时，agent 必须先显示：
  `安全提醒：配置已把 <rule> 从等级 <old> 降到 <new>，作用域 <scope>。`
- 配置缺字段、互相冲突或无法解析时，采用更高等级。

## 多风险命中

风险规则是可叠加集合，不存在“更具体的一条自动吃掉通用规则”：

1. 先列出当前动作命中的全部风险 ID。
2. 对每个 ID 分别应用有效策略覆盖。
3. 取所有有效等级中的最高值作为最终等级。

因此，要把一次动作降到等级 1/2，必须显式覆盖所有仍高于目标等级的命中
风险 ID。不得用通配符，也不得只覆盖 `risk.publication` 就顺带跳过
`risk.external-write`。

风险边界：

- `risk.external-write`：向仓库外的服务、系统或账号写入。
- `risk.publication`：让内容或构建物对目标受众公开可见。
- `risk.permission`：新增、撤销或改变访问权、角色、可见性或授权范围；
  仅仅使用已有凭证不命中本规则。
- `risk.irreversible`：动作本身无法可靠回滚；“生产环境”这个标签不自动
  等于不可逆。

## 稳定规则 ID

第一期使用这些 ID：

```text
gap.real-goal
gap.scope
gap.output-shape
gap.success-criteria
profile.hidden-choice
profile.unfamiliar-domain
ownership.user-decision
risk.external-write
risk.publication
risk.destructive
risk.payment
risk.permission
risk.private-data
risk.irreversible
```

新增 ID 必须同步示例配置和回归案例，不得复用旧 ID 改变原含义。

## 无画像时

没有画像不等于用户不懂，也不等于可以降低门禁。此时：

- 按四项完整度和公共安全默认值判断；
- 不猜身份、专业程度或表达偏好；
- 只在具体分叉确实影响结果时提问；
- 高风险动作保持等级 4。
