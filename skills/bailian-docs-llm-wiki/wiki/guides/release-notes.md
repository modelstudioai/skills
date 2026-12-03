# release notes

本文档汇总百炼平台近期重要功能更新、模型上架与下线、API 兼容性调整等关键变更，面向开发者提供可操作的版本演进概览。所有变更均以生产环境生效时间为准，建议定期查阅以确保集成稳定性与成本优化。

## 支持的模型/功能

- **新增模型**：`qwen4-max`（2026-11-16 上线）、`decision-model`（2026-11-25 上线）、`ZHIPU/GLM-5.4`（2026-12-02 上线）、`qwen-audio-3.1-live` 与 `qwen-audio-3.1-captioner`（2026-11-23 上线）、`Xing/Xing4.1-Preview`（2026-11-23）、`pixverse/pixverse-v6-max-t2v` 及 `it2v`（2026-11-18）、`deepseek-v4.1-flash-1017`（2026-10-19）、`wan3.0-video`（2026-10-10）等。完整列表详见 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)。
- **Token Plan 新增支持**：`decision-model`（文本生成、视觉理解）、`qwen-audio-3.0-asr-flash`（语音识别）、`qwen-audio-3.0-realtime-plus`（实时语音对话）[原文标题](../../raw/product-updates/release-notes/token-plan-product-updates.md)。
- **Agent 平台增强**：Managed Agent 新增 `todo_write` 工具、`web_search`/`web_fetch` 网页工具；Sandbox 支持文件挂载与云端隔离沙箱；Harness Agent（原 Sandbox）新增 DeepSeek Harness 等四类托管模版 [原文标题](../../raw/product-updates/release-notes/application-release-notes.md)。

## 关键参数

- `max_tokens` 行为自 2026-11-02 起统一为输出总 Token 预算（含思考与回答），适用于 `qwen4-max-preview` 及之后所有 Qwen 新模型；存量模型（如 `qwen3.8-max`）保持原有行为不变。该调整对齐 OpenAI 最新协议，影响 `OpenAI Chat Completions API` 与 `DashScope API` [原文标题](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)。
- 模型调用中 `thinking_budget` 参数仍控制推理深度，但其消耗的 Token 现计入 `max_tokens` 总量，需同步调整预算配置。
- 实时语音模型（如 `qwen-audio-3.1-realtime-plus`）上下文长度为 262,144 Token，`qwen-audio-3.1-realtime-flash` 同样适用该规格。

## 使用方式

- **模型接入**：所有新上线模型均通过标准 `/v1/chat/completions`（OpenAI 兼容）或 `/api/v1/services/aigc/text-generation/generation`（DashScope）接口调用，无需额外 SDK 升级。语音、视频、3D 等多模态模型需按对应文档构造 `messages` 或 `input` 结构（如音频 URL、图片 base64、视频帧采样等）。
- **Token Plan 用户**：`decision-model` 接入方法参见 [接入决策模型](../../token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)，模型范围见 [个人版](../../token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md#tppo-h-models) 和 [团队版](../../token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md#tpto-h-models) 模型表。
- **Agent 开发者**：Managed Agent 新增会话级配置覆盖能力（`agent` 对象）、MCP 请求头注入（`mcp_configs`）、多模态用户消息（`image`/`video`/`file` 块）及环境变量传入，详见 [发起会话](https://help.aliyun.com/zh/model-studio/session-create) 和 [发送 Event](https://help.aliyun.com/zh/model-studio/event-post) 文档。

## 限制和注意事项

> **注意**：文档 1 与文档 2 对 `qwen4-max-preview` 下线时间存在表述差异——文档 1 明确标注“2026 年 11 月 25 日 10:00（UTC+8）下线”，而文档 2 在描述中称“该模型已于 2026 年 11 月 25 日下线”，但未注明具体时刻。实际执行以文档 1 的精确时间为准，且路由逻辑（自动切换至 `qwen4-max`）与计费规则（按 `qwen4-max` 标准价）均按此时间点生效。

- **预览版模型下线策略**：依据 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)，预览版模型（含 `preview`/`beta` 标识）停止服务（EoS）前仅提前 14 天通知，且不设“停止新购”节点。`qwen4-max-preview` 即属此类，其下线后所有请求自动路由，但开发者应主动将代码中模型 ID 更新为 `qwen4-max`，避免依赖隐式兼容。
- **模型地域限制**：部分新模型（如 `ZHIPU/GLM-5.4`、`Xing/Xing4.1-Preview`）当前仅部署于华北2（北京）地域，调用时需确认 endpoint 匹配，跨地域调用将返回 `404 Not Found`。
- **语音模型区分**：`qwen-audio-3.1-asr-flash` 系列包含 `message`（短语音）、`streaming`（实时会议）、`filetrans`（离线长音频）和 `flash`（通用高效）四个子型号，功能与性能侧重点不同，不可互换使用；同理，`qwen-audio-3.1-tts-flash`（低延迟交互）与 `qwen-audio-3.1-tts-plus`（高保真创作）亦需按场景选型。

## 来源文档

- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)


