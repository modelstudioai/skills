# release notes

百炼平台的 release notes 汇总了模型上架、功能迭代、API 变更及平台策略调整等关键更新，帮助开发者及时掌握能力演进与兼容性影响。所有变更均按发布周期归档，建议在升级 SDK、切换模型或重构 Agent 流程前查阅对应条目。核心变更来源包括模型平台、Agent 平台及 API 层的独立发布记录。

## 支持的模型/功能

- 新增支持 Qwen3、Qwen2.5-VL、Qwen2-Audio 等多模态与语音模型，详见 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)  
- Agent 平台新增「状态持久化」和「跨会话上下文继承」能力，需配合 v2.3+ SDK 使用；具体接口定义见 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)  
- Token Plan 功能已全面启用配额动态分配与用量实时回填，但仅对新创建的 Token Plan 生效；旧计划需迁移，详情参见 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)

## 关键参数

- `model` 字段必须为平台当前在线模型 ID（如 `qwen3`），不可使用已下线模型别名（如 `qwen-max-2024`）；模型生命周期状态请以 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) 为准  
- `stream` 参数在 v1.2+ API 中默认为 `false`，若启用流式响应，需显式传入 `true` 且 `response_format` 不得为 `json_object`  
- Agent 调用中 `session_id` 若为空字符串或 `null`，将触发新会话创建（非复用），该行为自 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) v2.1 起生效

## 使用方式

- 所有模型调用统一通过 `/v1/chat/completions` 接口，无需额外鉴权路由；SDK 用户应升级至 `@alibaba/bailian-sdk@^2.4.0` 以兼容最新参数校验逻辑  
- Agent 能力需在控制台启用「Agent 模式」开关，并在请求头携带 `X-Bailian-Agent-Mode: enabled`  
- Token Plan 绑定模型时，须通过 `POST /v1/token-plans/{plan_id}/bind-models` 显式授权，不支持自动继承；该限制在 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) 中明确说明

## 限制和注意事项

- 已下线模型（如 `qwen-vl-plus`）仍可在历史 API 请求中解析，但返回 `410 Gone`；务必依据 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) 提前完成迁移  
- `max_tokens` 在多模态模型中实际受限于图像 token 占比，Qwen2.5-VL 的图像 token 计算方式与文本不同，详见 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) 附录  
> **注意**：[API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) 中声明 v1 接口将于 2024-Q4 废止，但 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) v2.2 文档仍包含 v1 示例代码，开发者应以 `api-compatibility-upgrade-notice.md` 的弃用时间表为准

## 来源文档

- [产品动态](../../raw/product-updates/release-notes.md)


