# token plan team edition

[Token](../concepts/token.md) Plan 团队版是面向企业团队的 API 调用配额订阅服务，以“坐席”为最小计费与权限单元，提供独立 API Key、分成员额度管理及跨坐席共享用量包能力。该服务仅支持华北2（北京）地域，适用于需统一管控 AI 资源消耗、成员权限与成本分摊的开发团队。详细权益与运营规则参见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)。

## 支持的模型与内置工具

团队版支持调用百炼平台全部商用模型，包括千问（Qwen）、万相（WanXiang）、DeepSeek、月之暗面（Kimi）、智谱 AI（GLM）、MiniMax 和 HappyHorse 系列，覆盖文本生成、视觉理解、图片/视频生成、语音合成与识别等能力。其中 `auto` 模型可自动路由至最优底层模型，但**不支持** `tool_choice`、`thinking.budget_tokens` 和 `thinking_budget` 参数。

> **注意**：文档 1 明确指出 `qwen4-max-preview` 已下线，所有请求将自动路由至 `qwen4-max` 并按其标准价格计费；而文档 2 未涉及模型生命周期说明，应以[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)为准。

支持的模型内置工具（无需单独接入，调用即触发）包括：`web_search`（联网搜索）、`web_search_image`（文搜图）、`image_search`（图搜图）、`web_extractor`（网页抓取）、`code_interpreter`（代码解释器），均按实际消耗 Credits 计费。

## 关键参数

- **坐席（Seat）**：最小订阅单位，每个坐席绑定一名成员、一个独立 API Key，不可共享。坐席类型决定月度 Credits 额度（标准/高级/尊享分别为 25k/100k/250k Credits/坐席/月）。
- **共享用量包**：按个购买（¥5,000/个，625,000 Credits/个），有效期 1 个月，用于抵扣单个坐席超额消耗；抵扣顺序详见[用量与额度·抵扣顺序](../../raw/token-plan-guide/token-plan-usage-quota.md#tpuq-h-order)。
- **成员级共享用量包上限**：管理员可在[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)中为已分配坐席的成员设置共享用量包使用上限，控制单成员弹性额度消耗。

## 使用方式

1. **订阅与坐席分配**：主账号或已授权 RAM 账号在 [Token](../concepts/token.md) Plan 控制台「我的订阅」页面完成坐席加购、升级或续费；坐席需由所有者或管理员在「成员管理」中手动分配，分配后系统自动生成 API Key 与 Base URL。
2. **成员接入**：
   - 手动添加成员：填写用户名（仅限英文字母、数字、下划线）并分配坐席，API Key 通过管理员分发；
   - SSO 或钉钉接入：配置完成后，成员通过对应入口登录管理平台即自动加入组织，可自主管理 API Key（详见[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)）。
3. **调用模型**：使用分配的 API Key 及 Base URL，按标准 OpenAI/Anthropic 兼容接口发起请求；内置工具通过 `tool_choice` 或响应中自动触发（`auto` 模型除外）。

## 限制和注意事项

- **地域限制**：仅支持华北2（北京）地域，海外调用须自行确保合规性（见[团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)）。
- **坐席不可降配**：当前订阅周期内不支持将高级坐席降为标准坐席；如需调整，须待当前周期结束后重新订阅。
- **退订与移出**：已产生用量的坐席不可退订；成员被「移出组织」后，若已消耗 Credits，则该坐席不可回收至资源池（见[团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)）。
- **API Key 生命周期**：重置或移出成员将使原 API Key 立即失效；退订坐席后 API Key 变为不可用，但续订成功后自动恢复可用，无需重新配置。
- **共享用量包设置频率**：单成员共享用量包额度每 24 小时仅可修改一次。

## 来源文档

- [团队版订阅与权益](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)
- [团队管理](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-management.md)


