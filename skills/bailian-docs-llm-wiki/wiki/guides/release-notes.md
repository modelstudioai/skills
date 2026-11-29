# release notes

本页汇总百炼平台近期关键功能更新、模型变更、API 调整及平台能力演进，面向开发者提供可操作的版本演进概览。所有变更均以生产环境实际生效为准，建议结合具体模型文档与 API 参考进行集成验证。

## 支持的模型/功能

- **新增模型**：`qwen4-max`（2026-11-16 上线，[Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)）、`decision-model`（2026-11-25 上线）、`Xing/Xing4.1-Preview`（2026-11-23 上线）、`pixverse/pixverse-v6-max-t2v` 与 `it2v`（2026-11-18）、`qwen-audio-3.1-live`（实时语音对话）、`qwen-audio-3.1-captioner`（音频打标）等。  
- **新增模态与场景支持**：语音识别（`qwen-audio-3.1-asr-flash-*` 系列）、语音合成（`qwen-audio-3.1-tts-plus` / `flash` / `next`）、3D 生成（Tripo 全系列 9 项能力）、多模态翻译（`qwen-mt-uni`）、世界模型（`happyoyster-1.0-adventure`）。  
- **Agent 平台增强**：Managed Agent 新增沙箱持久化（2026-11-08）、记忆库（Memory Store，2026-09-17）、网页搜索与读取工具（`web_search`/`web_fetch`，2026-09-18）、多智能体协作（2026-08-18）；知识库新增 Wiki 与本体知识图谱（2026-11-24）。  
- **平台级能力**：模型调优新增视频生成、图像生成、视觉理解模型类型支持（[模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)）；异步任务支持事件总线 HTTP 回调与 RocketMQ（2026-04-23）；Responses API 新增异步调用模式（2026-06-01）。

> **注意**：文档 1 与文档 2 均提及 `qwen4-max-preview` 下线时间（2026-11-25），但文档 1 明确其“原模型 ID 仍可正常调用，请求自动路由至 qwen4-max”，而文档 2 仅说明“该模型已于 2026 年 11 月 25 日下线”，未提路由逻辑。实际行为以文档 1 的自动路由机制为准，开发者无需立即修改模型 ID，但应尽快迁移至 `qwen4-max` 以确保长期兼容性与计费一致性。

## 关键参数

- `max_tokens` 行为自 2026-11-02 起调整：对 `qwen4-max-preview` 及之后的新模型（含 `qwen4-max`），`max_tokens` 等效于 `max_completion_tokens`，统一限制思考内容与最终回答的 Token 总量；开启思考时，思考内容占用同一输出预算（[API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)）。  
- Managed Agent 创建会话时支持 `sandbox`（沙箱持久化开关）、`environment_variables`（环境变量注入）、`mcp_configs`（MCP 请求头定制）等新参数（[Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)）。  
- 模型部署支持按模型单元（MU）时长计费（2026-01-23），并新增长输入与前缀缓存能力（2026-06-15）。

## 使用方式

- **模型调用**：Qwen 系列新模型（如 `qwen4-max`）兼容 OpenAI 与 Anthropic API 协议；语音、视频、3D 等专用模型需参考对应 [接入指南](../../model-user-guide/get-started-with-models/model-studio-model-list/) 或 [最佳实践](../../token-plan-user-guide/token-plan-best-practice/) 文档。  
- **Agent 开发**：Managed Agent 支持通过控制台、API（如 `/sessions/{session_id}/events`）或 CLI（`bl managed-agent`）管理资源；用户消息已支持多模态内容块（`image`/`video`/`file`，2026-09-07）。  
- **模型调优与部署**：支持 SFT、DPO、强化学习（RL，邀约制）等多种训练方式；图像、视频、VL 模型均支持微调；模型压缩模块可用于量化部署（[模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)）。

## 限制和注意事项

- **模型下线规则**：预览版模型（含 `preview`/`beta` 标识）启动下线后 14 天即停止服务（EoS），正式版为 3 个月；通知不晚于 EoS 前 14 天（预览版）或 3 个月（正式版）发出（[模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)）。  
- **Token Plan 计费变更**：`qwen4-max-preview` 预览期折扣（2 折+夜间 4 折）已于 2026-11-25 终止，后续调用按 `qwen4-max` 标准价格计费；`deepseek-v4.1-flash-1017` 等模型限时夜间五折，需关注有效期。  
- **功能依赖与兼容性**：Wiki 与本体知识图谱抽取模型（如 `qwen3.8-max`）按实际 Token 独立计费，不包含在知识库规格费用内；`download_file` 工具已下线，须改用 `mark_artifacts`（2026-09-09）；部分老旧模型（如 `qwen-turbo` 资源包）已启动退市（2026-06-28）。

## 来源文档

- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)


