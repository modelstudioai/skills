# release notes

百炼平台的 release notes 汇总了模型上架、功能迭代、API 变更及平台策略调整等关键更新，帮助开发者及时掌握能力演进与兼容性影响。所有变更均按发布周期归档，建议集成方定期查阅以保障服务稳定性。变更详情请严格以各子文档为准，避免依赖过时摘要。

## 支持的模型/功能

- 新增支持 Qwen2.5-VL-7B、Qwen2.5-14B-Instruct 等多模态与大语言模型，详见 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)  
- Agent 平台新增「状态持久化」和「多轮上下文自动裁剪」能力，显著提升长流程任务可靠性，具体接口与配置见 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)  
- Token Plan 功能正式开放按量计费与配额包组合购买，支持细粒度用量监控，说明见 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)

## 关键参数

- `model` 字段需严格匹配平台当前可用模型 ID（如 `qwen2.5-vl-7b`），不支持别名或旧版 ID；模型列表以 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) 为准  
- `max_tokens` 在视觉模型中默认上限为 2048，超出将触发截断；该限制在 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) 中明确声明  
- Agent 调用新增 `session_id` 必填参数，用于关联会话状态；若未提供，系统将返回 `400 Bad Request`，该要求自 v2024.09.15 起生效（参见 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)）

## 使用方式

- 所有模型调用统一通过 `/v1/chat/completions` 接口，但视觉模型需在 `messages` 中包含 `image_url` 字段，格式与字段校验逻辑详见 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)  
- Token Plan 配额需在控制台开通后，通过请求头 `X-Quota-Id: <quota_id>` 显式指定，否则按默认计费策略执行  
- API 兼容性升级后，`/v1/models` 接口返回结构已变更（移除 `deprecated` 字段，新增 `lifecycle_status`），迁移指南见 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)

## 限制和注意事项

> **注意**：[模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) 中标注“提前 90 天公告”的策略，与 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) 中“重大变更提前 30 天通知”的时限存在不一致。实际执行以各变更类型对应的 SLA 为准：模型下线严格遵循 90 天窗口，而接口级 breaking change 按 30 天执行。  
- 已下线模型（如 `qwen-vl-plus`）仍可在历史请求日志中查询，但无法发起新调用；完整下线清单以 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) 为准  
- 视觉模型暂不支持流式响应（`stream: true`），设置后将被忽略并静默降级为非流式，该限制未在 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) 中明确说明，属隐式约束

## 来源文档

- [产品动态](../../raw/product-updates/release-notes.md)


