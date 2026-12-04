# release notes

本页汇总阿里云百炼平台的版本变更记录，覆盖模型上架与下线、模型平台与 Agent 平台功能迭代、Token Plan 权益调整以及 API 兼容性升级。原始记录按主题拆分为多个子页面（见 [产品动态](../../raw/product-updates/release-notes.md)），本页按开发者关注点重新组织，便于快速定位影响自身集成的变更。所有日期均为 UTC+8，具体生效时间以官网公告为准。

## 一、更新记录的分类入口

| 主题 | 内容范围 |
| --- | --- |
| [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) | 按地域/服务部署范围记录新模型上线 |
| [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) | 下线节点、通知机制、计划下线与已下线清单 |
| [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) | 调优、部署、评测、API 目录、计费公告 |
| [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) | Managed Agent、知识库、Evolution、Security |
| [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) | 套餐额度、模型支持、工具接入、Credits 权益 |
| [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) | 请求参数、响应结构、接口行为调整 |

## 二、模型上架与能力概览

### 文本生成 / 多模态理解

| 上线日期 | 模型 ID | 关键规格 |
| --- | --- | --- |
| 2026-12-04 | `MiniMax/MiniMax-M4` | 2.74T 总参 / 66B 激活，1M 上下文，思考常开、五档深度，支持结构化输出 |
| 2026-12-04 | `qwen4-35b-a3b` | 稀疏 MoE，35B 总参 / ~3B 激活，1M 上下文（中国内地部署） |
| 2026-12-02 | `ZHIPU/GLM-5.4` | Loop Transformer，1M 上下文 / 128K 输出，原生图像、视频、文件输入 |
| 2026-11-23 | `Xing/Xing4.1-Preview` | 285B / 17B 激活，昇腾算力，1M 上下文，长程 Agent 任务优化 |
| 2026-11-19 | `kimi-k3.1-pro-prime` | K3.1-Pro 的 Prime 模式，能力与限制同原版，输出更快 |
| 2026-11-16 | `qwen4-max` | 旗舰多模态，联网搜索、工具调用、结构化输出，兼容 OpenAI 与 Anthropic API |
| 2026-11-05 | `kimi-k3.1-pro` | 3T 级开放权重，1M 上下文，文本 + 图片输入 |
| 2026-10-29 | `antdigital/Ling-3.1-flash` | ~560B / ~25B 激活，1M 上下文，仅文本输入，默认开启思考 |
| 2026-10-24 | `kimi/kimi-k3.1-pro-highspeed` | 同等能力下输出速度约为原版 2–3 倍 |
| 2026-10-21 | `MiniMax/MiniMax-M3.1-Flash` | ~170 tokens/s，1M 上下文，五档思考深度 |
| 2026-10-19 | `xiaomi/mimo-v2.6-pro-ultraspeed` | 1T 参数检查点，输出提速约 10 倍，支持文本/图片/视频/音频输入 |
| 2026-10-17 | `deepseek-v4.1-flash-1017` | 552B MoE，1M 上下文 / 384K 最大输出，原生视觉理解 |
| 2026-09-21 | `stepfun/step-5-preview` | 600B / 27B 激活，1M 上下文，Agentic 任务基座 |

### 决策模型

`decision-model` 面向高频业务判断，可对文本、图片或业务状态并行完成分类、是非判断与评分，返回概率分布与置信度，适用于工单分流、内容审核、智能体路由与结果校验。预览版 `decision-model-preview` 于 2026-09-24 上线（仅文本/业务状态输入），正式版于 2026-11-25 在模型广场上架、2026-12-02 接入 Token Plan。

> **注意**：[模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) 中 `decision-model` 条目标注日期为 2026-11-25，但其锚点 ID 为 `decision-model-release-0-2026-11-18`；而 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) 记录其接入 Token Plan 的时间为 2026-12-02。两者分别指"模型广场上架"与"套餐接入"，不要混用。另据下线清单，`decision-model-preview` 将于 2026-12-14 下线，仍在使用预览版的集成需迁移至 `decision-model`。

### 语音与实时交互

- `qwen-audio-3.1-live`（2026-11-23）：实时语音对话，后台任务执行期间前台仍可交谈并播报结果。
- `qwen-audio-3.1-captioner`（2026-11-23）：音频全要素转写与分离，强化说话人、时间戳、环境音/音效/音乐感知。
- `qwen-audio-3.1-realtime-flash`（2026-10-27）：双工语音对话，支持工具调用、联网搜索、声音复刻，上下文 262,144 Token。
- `qwen-audio-3.1-tts-plus`（2026-10-21）：专业级 TTS，free-style 指令与细粒度标签控制情绪、语速、音量。
- `qwen-audio-3.1-tts-next`（2026-09-21）：统一 Audiogen，一次生成含人声、音效、环境音的完整音频。
- `qwen-audio-3.1-asr-flash-message`（2026-09-21）：流式上屏、P0/P1 热词、文本归一化、可开关原生润色。
- `qwen3.8-omni-flash-realtime`（2026-09-21）：实时全模态，支持 WebSocket、WebRTC、AOQ 接入及远程 MCP 工具调用。
- Token Plan 侧已接入 `qwen-audio-3.0-asr-flash`（2026-10-29）与 `qwen-audio-3.0-realtime-plus`（2026-10-22）。

### 图像、视频与 3D

- 图像：`kling/kling-v4-image-generation`（2K/4K/8K）、`kling/kling-v4-long-image-generation`（电商详情页长图，1K/2K）、`vidu/vidu-i2.5-fos_reference2image` 与 `vidu-i2.5-solis_reference2image`（文生图/参考生图/编辑，支持透明背景，按输入输出 Token 积分计费）、`qwen-image-2.1-turbo`、`qwen-image-2.1-pro`（最多 10 张参考图，原生 RGBA）。
- 视频：`vidu/viduq4-preview_img2video` 与 `viduq4-preview_reference2video`（3–16 秒，最高 4K，参考图 1–15 张）、`pixverse/pixverse-v6-max-t2v` 与 `-it2v`（最长 15 秒，有声，360P–1080P）、Token Plan 新增 `wan3.0-video`。
- 3D：Tripo 系列一次性上线 ImageToSplat、Texture、Segmentation、SmartSegmentation、MeshCompletion、Retopology、ConvertFormat、RigCheck、AutoRig、AnimationRetarget 共 10 个能力（2026-10-27）。

## 三、模型下线与迁移

### 下线节点

| 服务形态 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- |
| 模型 API（公池按量付费） | T+30 天 | — | T+3 个月 |
| PTU / TPM 预留 | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 | T+3 个月 | — | T+6 个月 |
| 专属部署 | T+3 个月 | T+4 个月 | T+6 个月 |

- 正式版模型不晚于 EoS 前 3 个月通知；预览版不晚于 EoS 前 14 天通知，且预览版启动下线后 14 天即停止服务。
- 自启动下线之日起停止新用户接入，并逐步下调 QPM/TPM；已扩容的模型先恢复默认限流再缩减。
- 除另有注明外，模型在所有地域同步下线；同一型号有多份公告时以最新公告日期为准。

### 近期需要关注的下线批次

| 停止服务日期 | 涉及模型（节选） | 停止新购 |
| --- | --- | --- |
| 2026-12-14 | `decision-model-preview` | — |
| 2027-01-19 10:00 | `qwen3.5-plus`、`qwen3.5-plus-2026-02-15`、`qwen3.5-plus-2026-04-20`、`qwen3.5-397b-a17b` | 2026-11-18 |
| 2027-03-01 | `qwen-plus`/`qwen-max`/`qwen-flash`/`qwen-long` 主线、`qwen3.5-flash`、大批 `wan2.x`/`wanx*`、`sambert-*`、`text-embedding-v1/v2` 等 | 2026-12-30 |

已于 2026-10-10 批量下线的包括 `qwen-turbo`、`qwen-vl-max`、`qwq-plus`、`qwen3-max`、`qwen3-vl-flash`、`deepseek-v3`/`deepseek-r1` 系列及大量历史快照与语音模型，完整清单见 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)。

### 预览版转正的路由行为

`qwen4-max-preview` 于 2026-11-25 10:00 下线，原模型 ID 仍可调用，请求自动路由至 `qwen4-max`，Credits 抵扣与用量统计按 `qwen4-max` 计算。同类情况还有 `qwen3.8-max-preview` → `qwen3.8-max`（2026-08-05）。

> **注意**：预览期的限时折扣（Credits 低至 2 折、个人版夜间再享 4 折）在转正后不再适用，实际费用可能高于预览期。建议主动将配置中的模型 ID 改为正式版本，而非依赖自动路由。

### 操作建议

1. 在控制台「模型监控」页面确认账号是否仍在调用待下线模型。
2. 先用替代模型验证业务效果，再切换线上配置。
3. 若下线公告明确涵盖 Coding Plan / Token Plan，套餐内对应型号也会按公告指定的地域与时间停止推理。

## 四、API 兼容性与关键参数

### `max_tokens` 语义变更（2026-11-02）

涉及 OpenAI Chat Completions API 与 DashScope API：

- **变更前**：`max_tokens` 的限制范围随模型和 `thinking_budget` 而异，可能只覆盖最终回答，也可能覆盖思考 + 回答。
- **变更后**：自 `qwen4-max-preview` / `qwen4-max` 起，Qwen 系列新模型的 `max_tokens` 等效于 `max_completion_tokens`，限制**思考内容与最终回答的 Token 总量**；`max_completion_tokens` 含义不变。
- **兼容边界**：`qwen4-max-preview` 之前的存量模型行为不变。

迁移提示：开启思考的新模型上，若沿用旧的 `max_tokens` 取值，思考内容会挤占回答预算，可能导致回答被截断。建议显式改用 `max_completion_tokens` 并按"思考 + 回答"总量重新估算。详见 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)。

### 其他接口层变更

| 日期 | 变更 | 关键参数 / 说明 |
| --- | --- | --- |
| 2026-06-01 | Responses API 异步调用 | `background=true` 提交长耗时任务后轮询结果 |
| 2026-05-15 | 文本生成 API 入口聚合 | 新增 OpenAI Responses 与 Anthropic Messages 接口分类 |
| 2026-04-23 | 异步任务事件推送 | 通过 EventBridge HTTP 回调 / RocketMQ 主动推送，免轮询 |
| 2026-06-03 | 模型导入 API、临时 API Key | 不可信环境下用临时 Key 避免永久 Key 泄露 |
| 2026-06-29 | API Key 加密存储、业务空间专属推理域名升级 | 需按公告核对域名配置 |
| 2026-07-13 | 网关变更通告 | 以官网公告为准 |

## 五、模型平台功能

- **调优**：视频生成模型（2026-01-21）、视觉理解 VL 模型（2026-01-22）、0 代码安全合规强化（2026-05-04）、图像生成模型 Wan/Wanx（2026-05-28）、强化学习 RL 训练（2026-05-31，邀约制）；更早支持千问 2.5/3 系列 DPO 偏好训练与千问 3-VL-8B SFT。
- **压缩与部署**：模型压缩模块（2026-05-25，量化降低部署成本）；PTU 新增长输入与前缀缓存（2026-06-15）；模型部署 API 支持 `qwen-flash`/`qwen-plus` 等预置模型及按模型单元（MU）时长计费（2026-01-23）。
- **评测与观测**：排行榜与综合评测（2026-06-09，支持 BLEU_4 等）、多种评估器（2025-12-15）、模型推理日志查看（2025-11-06）、免费额度与用量看板（2025-12-22）。
- **地域与导入**：新增美国、德国、日本地域与服务部署范围（2026-06-12）；模型导入国际站上线，支持从 OSS 导入 LoRA（2026-06-05）。
- **客户端接入**：Codex（2026-06-24）、Kilo CLI（2026-02-22，支持 Token Plan / Coding Plan / 按量计费三种方式）。

## 六、Agent 平台功能

### Managed Agent

| 日期 | 能力 | 使用要点 |
| --- | --- | --- |
| 2026-11-30 | Git 仓库挂载 | 创建会话时挂载指定分支/提交，支持多仓库；**必须开启沙箱持久化**；提供凭据轮换接口 |
| 2026-11-08 | 沙箱持久化 | 默认关闭，快照保留默认 3 天（可设 1–30 天），按快照存在时长计费；创建 Session 支持 `sandbox`，Get Session 返回 `usage.sandbox` |
| 2026-10-15 | 内置 `todo_write` | 结构化待办列表，跟踪多步任务状态 |
| 2026-10-14 | 会话级配置覆盖 | `agent` 对象覆盖系统提示词/工具/MCP Server/技能；`mcp_configs` 注入自定义请求头 |
| 2026-10-08 | 智能模式与环境预热 | `model.id` 支持 `auto`/`performance`/`balanced`/`economy`；预热中的环境不可被会话引用 |
| 2026

## 来源文档

- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)



