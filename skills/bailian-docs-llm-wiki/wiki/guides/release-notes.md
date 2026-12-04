# release notes

百炼平台的发布记录按主题拆分为模型上架、平台功能、Agent 模块、Token Plan 权益、模型下线与 API 兼容性六条线。本页汇总各条线的关键变更、影响范围与开发者需要采取的动作，便于快速判断某次更新是否会影响现有集成。完整逐日清单请查阅对应的原始文档。

## 发布记录的组成

| 主题 | 内容范围 | 原始文档 |
| --- | --- | --- |
| 模型上架与更新 | 按地域/服务部署范围记录新模型的上线日期与能力摘要 | [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) |
| 模型平台功能更新 | 调优、部署、评测、观测、API 目录等平台侧能力 | [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) |
| Agent 平台功能更新 | Managed Agent、Harness Agent、知识库、Evolution、Security | [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) |
| Token Plan 功能更新 | 套餐支持的模型、工具接入、Credits 计费与权益调整 | [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) |
| 模型下线机制 | 下线节点、通知机制、计划下线与已下线清单 | [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) |
| API 兼容性升级 | 请求参数、响应结构与接口行为的破坏性/语义变更 | [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) |

## 近期上架的模型

以下为华北2（北京）地域的部分记录，其他地域与服务部署范围以原文为准。

### 文本生成 / 多模态理解

| 上线日期 | 模型 ID | 关键规格 |
| --- | --- | --- |
| 2026-12-04 | `MiniMax/MiniMax-M4` | 2.74T 总参 / 66B 激活，1M 上下文，文本+图片+视频输入，思考常开（五档），支持结构化输出 |
| 2026-12-04 | `qwen4-35b-a3b` | 稀疏 MoE，35B 总参 / ~3B 激活，1M 上下文，开源版本 |
| 2026-12-02 | `ZHIPU/GLM-5.4` | Loop Transformer，1M 上下文 / 128K 输出，图像、视频、文件输入 |
| 2026-11-23 | `Xing/Xing4.1-Preview` | 285B 总参 / 17B 激活，1M 上下文，昇腾算力训练 |
| 2026-11-16 | `qwen4-max` | 旗舰多模态，联网搜索、工具调用、结构化输出，兼容 OpenAI 与 Anthropic API |
| 2026-11-05 | `kimi-k3.1-pro` | 3T 级开放权重，1M 上下文，文本+图片输入 |
| 2026-10-17 | `deepseek-v4.1-flash-1017` | 552B MoE，1M 上下文 / 384K 最大输出，原生视觉理解 |

高速版本（同等能力、更高吞吐）：`kimi/kimi-k3.1-pro-highspeed`（约 2–3 倍）、`kimi-k3.1-pro-prime`、`xiaomi/mimo-v2.6-pro-ultraspeed`（约 10 倍）、`ZHIPU/GLM-5.3-FlashX`（约 200 tokens/s）、`MiniMax/MiniMax-M3.1-Flash`（约 170 tokens/s）。对延迟敏感的 Agent 链路可优先评估这些型号。

### 图像 / 视频 / 3D

- 图像：`kling/kling-v4-image-generation`（2K/4K/8K）、`kling/kling-v4-long-image-generation`（长图，1K/2K）、`qwen-image-2.1-pro`（最多 10 张参考图、RGBA 透明输出、局部蒙版编辑）、`qwen-image-2.1-turbo`、`vidu/vidu-i2.5-*_reference2image`（按输入/输出 Token 积分计费）。
- 视频：`vidu/viduq4-preview_img2video` 与 `_reference2video`（3–16 秒，最高 4K，参考图 1–15 张）、`pixverse/pixverse-v6-max-t2v` / `-it2v`（最长 15 秒，360P–1080P，支持有声）。
- 3D：Tripo 系列覆盖 Splat 生成、贴图、分割、补全、重拓扑、格式转换、绑骨与动画重定向，可按工作流串联调用。

### 语音与决策

- 实时对话：`qwen-audio-3.1-live`（前后台并行，任务完成后播报）、`qwen-audio-3.1-realtime-flash`（262,144 Token 上下文，工具调用、联网搜索、声音复刻）、`qwen3.8-omni-flash-realtime`（WebSocket / WebRTC / AOQ 接入，远程 MCP）。
- 识别与合成：`qwen-audio-3.1-asr-flash` 及 `-streaming` / `-filetrans` / `-message` 变体；`qwen-audio-3.1-tts-plus`、`qwen-audio-3.1-tts-next`（统一音频生成，含音效与环境音）；`qwen-audio-3.1-captioner`（说话人、时间戳、环境音打标）。
- 决策：`decision-model`（2026-11-25）支持文本/图片输入，并行完成分类、是非判断与评分，返回概率分布与置信度。

> **注意**：`decision-model-preview`（2026-09-24 上线，仅文本输入）已列入 2026 年 12 月 14 日下线计划，请迁移至 `decision-model`。两者输入模态不同，迁移时需同步调整请求构造。

## 关键参数与 API 行为变更

### max_tokens 语义对齐 OpenAI

自 `qwen4-max-preview` / `qwen4-max` 起，Qwen 系列新模型的 `max_tokens` 等效于 `max_completion_tokens`，**限制思考内容与最终回答的 Token 总量**；开启思考时思考内容占用同一输出预算。该变更同时作用于 OpenAI Chat Completions API 与 DashScope API，存量模型行为不变。详见 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)。

迁移要点：从旧模型切换到 Qwen4 系列时，若沿用原先只覆盖回答长度的 `max_tokens`，开启思考后极易出现回答被截断。建议显式设置 `thinking_budget` 并预留思考预算，或改用 `max_completion_tokens` 明确语义。

### 其他接口能力

- Responses API 支持异步调用：`background=true` 提交长耗时任务后轮询结果（2026-06-01）。
- 异步任务支持 EventBridge HTTP 回调与 RocketMQ 推送，免轮询（2026-04-23）。
- 文本生成 API 入口聚合 OpenAI Chat Completions、OpenAI Responses、Anthropic Messages、DashScope 四类接口（2026-05-15）。
- 新增临时 API Key 生成能力，用于不可信环境，避免永久 Key 泄露（2026-06-03）。

## 使用方式与接入路径

- **按量付费**：直接以模型 ID 调用，注意地域与服务部署范围（如 `qwen4-max`、`qwen4-35b-a3b` 标注为中国内地）。
- **Token Plan**：个人版/团队版按 Credits 抵扣。`qwen4-max`（2026-11-16）、`decision-model`（2026-12-02）、`wan3.0-video`（2026-10-10）、`deepseek-v4.1-flash-1017`（2026-10-19）陆续纳入；语音识别与实时语音对话通过 Agent 工具接入。Standard/Pro 套餐附赠 Harness 权益，不占用套餐 Credits。
- **客户端与编程工具**：Codex（2026-06-24）、Kilo CLI（2026-02-22）等支持 Token Plan / Coding Plan / 按量计费三种接入方式。
- **Managed Agent**：会话级 `agent` 覆盖系统提示词与工具、`mcp_configs` 注入请求头、`environment_variables`、多模态 `content` 块（`image` / `video` / `file`）、`event_deltas[]` 增量流式；`model.id` 支持 `auto` / `performance` / `balanced` / `economy` 四档路由。沙箱持久化默认关闭，快照保留 1–30 天（默认 3 天）并按存在时长计费；挂载 Git 仓库需开启持久化。
- **预置吞吐与部署**：PTU 新增长输入与前缀缓存（2026-06-15）；模型部署 API 支持预置模型与按模型单元（MU）时长计费。

## 模型下线机制与迁移

下线以公告日 T 为基准，各服务形态节点不同：

| 服务形态 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- |
| 模型 API（公池按量付费） | T+30 天 | — | T+3 个月 |
| PTU / TPM 预留 | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 | T+3 个月 | — | T+6 个月 |
| 专属部署 | T+3 个月 | T+4 个月 | T+6 个月 |

正式版模型不晚于 EoS 前 3 个月通知，预览版不晚于 EoS 前 14 天通知。**自启动下线之日起即停止新用户接入并逐步下调 QPM/TPM**，扩容过的模型会先恢复默认限流再缩减——这意味着即使尚未到 EoS，压测与线上流量也可能提前受限。

近期需要关注的节点：

- 2026-12-14：`decision-model-preview` 下线。
- 2027-01-19：`qwen3.5-plus` 系列、`qwen3.5-397b-a17b` 下线（2026-11-18 停止新购）。
- 2027-03-01：大批历史模型下线，含 `qwen-plus`、`qwen-max`、`qwen-flash`、`qwen-long`、`glm-5`、`kimi-k2.5`、`MiniMax-M2.5`、`wan2.x` / `wanx*` 系列、`text-embedding-v1/v2` 等（2026-12-30 停止新购）。

操作建议：先在模型监控页确认账号是否仍在调用待下线模型，再测试替代模型效果后切换。完整清单见 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)。

> **注意**：`qwen4-max-preview` 已于 2026-11-25 10:00（UTC+8）下线，但原模型 ID 的请求会自动路由至 `qwen4-max`，Credits 抵扣与用量统计均按 `qwen4-max` 计算，预览期折扣不再适用，费用可能上升。这属于下线公告中的特例，不要据此认为所有下线模型都会自动路由——默认行为是 EoS 后调用失败。建议直接把配置中的模型 ID 改为 `qwen4-max`。

> **注意**：Token Plan 在 2026-10-22 / 10-29 接入的是 `qwen-audio-3.0-realtime-plus` 与 `qwen-audio-3.0-asr-flash`，而模型上架记录中同期主推 3.1 系列。套餐支持范围与平台上架范围并不等同，接入前请以 Token Plan 个人版/团队版的模型表为准。

## 限制与注意事项

- **地域差异**：模型上架按地域和服务部署范围分别记录，同一模型 ID 在不同地域的可用性与下线时间可能不同（例如 `qwen3.6-flash`、`wan2.6-i2v` 仅在美东（弗吉尼亚）的美国部署模式下线）。
- **预览版风险**：预览版通知期仅 14 天，且可能被正式版替换并改变计费口径，不建议用于生产链路。
- **计费独立项**：知识库 Wiki 抽取模型按实际输入/输出 Token 独立计费，不含在知识库规格费用或免费额度内；沙箱持久化按快照存在时长计费；`web_search` 0.03 元/次。
- **工具替换**：Managed Agent 内置工具 `download_file` 已下线，由 `mark_artifacts` 替代；Sandbox 更名为 Harness Agent，API 与计费保持不变，但文档与控制台命名已调整。
- **公告可能变更**：下线计划可能暂停、延期或中止，公告更新会附加"变更说明"。做长期规划时应复核最新公告而非缓存旧日期。

## 来源文档

- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)
- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)


