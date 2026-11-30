# token plan team edition

Token Plan Team Edition 是面向企业团队的 AI 资源订阅服务，提供按席位（seat）计量的 Credits 额度、集中式成员与权限管理、SSO/钉钉身份集成，以及跨坐席共享用量包等能力。所有 API 调用均通过独立生成的 API Key 和 Base URL 进行，模型调用按实际消耗 Credits 结算。该服务当前仅支持华北2（北京）地域，详见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

## 支持的模型与功能

- **支持模型**：覆盖千问（qwen4-max、qwen3.8-flash 等）、万相（wan2.7-image、wan3.0-video）、DeepSeek（deepseek-v4.1-flash、deepseek-v4-pro-0813）、月之暗面（kimi-k2.7-code）、智谱 AI（glm-5.3）、MiniMax（MiniMax-M2.5）、HappyHorse（happyhorse-1.1-t2v）等主流厂商模型；`auto` 模型支持自动路由，但不支持 `tool_choice`、`thinking.budget_tokens` 和 `thinking_budget` 参数。
- **内置工具**：所有支持模型均可直接调用 `web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter` 等内置工具，按 Credits 抵扣，无需额外配置。
- **特殊规则**：
  - `qwen4-max-preview` 已下线，请求自动路由至 `qwen4-max`，计费与用量统计均按 `qwen4-max` 执行，原预览期折扣失效 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)；
  - `deepseek-v4-pro-0813` 等指定模型在每日 22:00–08:00 享 Credits 5 折优惠。

## 关键参数

| 参数 | 说明 | 来源 |
|------|------|------|
| `API Key` | 每个分配席位的成员独享，由系统自动生成，用于鉴权；可随时重置，旧 Key 立即失效 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) | [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) |
| `Base URL` | 成员调用模型必需的 endpoint，格式为 `https://dashscope.aliyuncs.com/api/v1/`（或控制台指定地址），需与 API Key 配套使用 | — |
| `shared_usage_package_quota` | 共享用量包额度上限（单位：Credits），由所有者/管理员为单个成员设置；启用后实际可用额度 = min(设置上限, 组织剩余共享包)；每 24 小时仅可修改一次 | [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md) |
| `seat_type` | 席位类型决定月度 Credits 额度：标准（25,000）、高级（100,000）、尊享（250,000）；额度按坐席独立计量，不跨席位共享 | [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md) |

> **注意**：文档 1 中“移出成员”条款指出“若该成员已使用 Credits，移出后席位不会回到资源池”，而文档 2 的“退订坐席”说明“已有用量消耗的坐席不可退订”。二者逻辑一致，但文档 1 未明确“已使用 Credits”是否包含部分消耗（如仅用 1 Credit），实践中以控制台实时状态为准；建议在移出前确认成员用量明细。

## 使用方式

1. **开通与配置**  
   - 主账号或已授权 RAM 用户登录 Token Plan 控制台 → **我的订阅** → **团队版**卡片点击**设置**，完成组织名称、SSO/钉钉接入配置，并获取**管理平台地址**。
   - SSO 需提前从企业 IdP 获取 IdP Entity ID、SSO URL、Certificate，并填入百炼侧 SP Entity ID 与 ACS URL；钉钉需在开发者后台创建应用并配置回调域名与通讯录权限 [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)。

2. **成员与席位管理**  
   - 手动添加成员（仅 API 调用）：填写用户名（英文字母/数字/下划线），分配席位后系统自动生成 API Key 与 Base URL。
   - SSO/钉钉加入成员：访问管理平台地址，选择对应入口登录即自动入组。
   - 分配/回收席位：在**成员管理**页面操作，回收后席位转为未分配，原 API Key 仍有效（如需更换请重置）。

3. **调用模型**  
   - 成员使用分配的 API Key + Base URL，按标准 DashScope SDK 或 REST API 格式调用（如 `POST /chat/completions`），模型 ID 指定为支持列表中的任一 ID（如 `qwen4-max`）。
   - 内置工具通过 `tool_choice` 或 `tools` 字段声明，响应中自动触发，Credits 按实际执行消耗。

## 限制和注意事项

- **地域限制**：仅支持华北2（北京）地域，海外调用需自行确保合规性 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。
- **席位与 API Key 绑定**：每个席位绑定唯一成员和 API Key，不可共享；手动添加成员无管理平台登录权限，仅能调用 API。
- **共享用量包**：有效期 1 个月，到期清零；抵扣顺序为“坐席额度 → 共享用量包”，具体见[用量与额度·抵扣顺序](../token-plan-guide/token-plan-usage-quota.md#tpuq-h-order)。
- **权限隔离**：所有者/管理员权限限于本团队组织内，不涉及跨阿里云账号操作；成员无法查看团队订阅、坐席额度或共享包余量。
- **升级与退订**：支持加购、升级、续费；**不支持降配**（如需低档席位，须等待当前订阅到期后重新购买）；退订坐席后 API Key 不可用，重新购买后自动恢复（无需重配），但建议重置以保障安全 [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

## 来源文档

- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)
- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)


