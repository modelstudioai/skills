# release notes

本页汇总阿里云百炼平台的版本更新记录，覆盖模型上架与下线、模型平台与 Agent 平台功能变更、Token Plan 权益调整以及 API 兼容性升级。内容按主题聚合，便于开发者快速定位影响自身集成的变更；完整时间线请查阅各子文档。

## 更新记录的组成

平台的产品动态分为六个独立维护的清单：

| 清单 | 内容范围 |
| --- | --- |
| [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) | 套餐支持的模型、工具接入、Credits 计费与权益调整 |
| [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) | 按地域和服务部署范围记录的新模型上线 |
| [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) | 下线节点规则、通知机制、计划下线与已下线清单 |
| [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) | 调优、部署、评测、观测、API 目录等平台能力 |
| [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) | Managed Agent、知识库、Evolution、Security 等模块 |
| [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) | 请求参数、响应结构与接口行为的破坏性/语义调整 |

## 近期新增模型

### 文本生成与多模态

| 日期 | 模型 ID | 关键规格 |
| --- | --- | --- |
| 2026-12-04 | `MiniMax/MiniMax-M4` | 2.74T 总参 / 66B 激活，1M 上下文，思考常开、五档深度，支持结构化输出 |
| 2026-12-04 | `qwen4-35b-a3b` | 稀疏 MoE，35B 总参 / ~3B 激活，1M 上下文（中国内地部署） |
| 2026-12-02 | `ZHIPU/GLM-5.4` | Loop Transformer，1M 上下文 / 128K 输出，原生图像、视频、文件输入 |
| 2026-11-23 | `Xing/Xing4.1-Preview` | 285B / 17B 激活，1M 上下文，昇腾算力训练 |
| 2026-11-19 | `kimi-k3.1-pro-prime` | K3.1-Pro 的 Prime 模式，能力与限制同原版，输出更快 |
| 2026-11-16 | `qwen4-max` | 旗舰多模态，支持联网搜索、工具调用、结构化输出，兼容 OpenAI 与 Anthropic API |
| 2026-10-17 | `deepseek-v4.1-flash-1017` | 552B MoE，1M 上下文 / 384K 最大输出，原生视觉理解 |

### 语音与实时交互

- `qwen-audio-3.1-live`（2026-11-23）：实时语音对话，后台任务执行期间前台仍可交谈并播报结果。
- `qwen-audio-3.1-captioner`（2026-11-23）：音频全要素转写，含说话人、时间戳、环境音分离。
- `qwen-audio-3.1-realtime-flash`（2026-10-27）：双工对话，262,144 Token 上下文，支持工具调用、联网搜索、声音复刻。
- `qwen-audio-3.1-tts-plus` / `qwen-audio-3.1-tts-next`：前者侧重高音质与细粒度标签控制，后者为统一 Audiogen，可一次生成人声、音效与环境音。

### 图像、视频与 3D

- 图像：`kling/kling-v4-image-generation`（2K/4K/8K）、`kling/kling-v4-long-image-generation`（长图，1K/2K）、`qwen-image-2.1-pro` / `-turbo`（原生 RGBA 透明、最多 10 张参考图编辑）、`vidu/vidu-i2.5-*_reference2image`。
- 视频：`vidu/viduq4-preview_img2video` 与 `_reference2video`（3–16 秒，最高 4K，参考图 1–15 张）、`pixverse/pixverse-v6-max-t2v` / `-it2v`（最长 15 秒，360P–1080P，支持有声）。
- 3D：Tripo 系列覆盖 Splat 生成、贴图、分割、补全、重拓扑、格式转换、绑骨与动画重定向。

### 决策模型

`decision-model`（2026-11-25）面向高频业务判断，可对文本、图片或业务状态并行完成分类、是非判断与评分，返回概率分布与置信度，适用于工单分流、内容审核、智能体路由与结果校验。

> **注意**：`decision-model-preview`（2026-09-24 上线）仅支持文本与业务状态输入，且已列入 2026 年 12 月 14 日下线计划。新集成请直接使用稳定版 `decision-model`。

## 关键参数与 API 行为变更

### max_tokens 语义对齐（2026-11-02）

自 `qwen4-max-preview` / `qwen4-max` 起，Qwen 系列新模型的 `max_tokens` 等效于 `max_completion_tokens`，限制**思考内容 + 最终回答**的 Token 总量；开启思考时思考内容占用同一输出预算。`max_completion_tokens` 含义不变，`qwen4-max-preview` 之前的存量模型行为不变。涉及 OpenAI Chat Completions API 与 DashScope API，详见 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)。

迁移建议：对启用思考的新模型，显式改用 `max_completion_tokens` 并按"思考 + 回答"重新估算预算，避免回答被截断。

### 其他常用参数

- Responses API 异步调用：`background=true` 提交长耗时任务后轮询结果（2026-06-01）。
- 异步任务事件推送：通过 EventBridge HTTP 回调或 RocketMQ 接收完成事件，替代轮询（2026-04-23）。
- Managed Agent 智能路由：`model.id` 支持 `auto`、`performance`、`balanced`、`economy` 四档。
- Managed Agent 沙箱持久化：创建 Session 时传 `sandbox`，快照保留 1–30 天（默认 3 天），Get Session 响应新增 `usage.sandbox`。
- Managed Agent 会话事件流：订阅时通过 `event_deltas[]` 为 `message`、`reasoning` 开启增量推送。

## 平台能力更新要点

### 模型平台

- 调优：新增视觉理解（VL）、视频生成、图像生成模型类型；支持 DPO 偏好训练、0 代码安全合规强化；强化学习（RL）训练邀约制开放。
- 部署：PTU 新增长输入与前缀缓存；按模型单元（MU）时长计费；模型导入支持从 OSS 导入 LoRA 微调模型，并提供完整导入 API。
- 评测与观测：排行榜与综合评测（BLEU_4 等）、多种评估器、推理日志查看、免费额度与用量看板。
- 鉴权：新增临时 API Key 生成能力，用于不可信环境；API Key 加密存储与业务空间专属推理域名升级。

### Agent 平台

- Managed Agent：Git 仓库挂载（需开启沙箱持久化，支持凭据轮换）、记忆库 Memory Store（跨会话持久化，只读/读写挂载）、定时任务（cron 触发）、会话级 Agent 配置覆盖与 MCP 自定义请求头、环境变量、多模态用户消息（`image` / `video` / `file` 内容块）。
- 内置工具：新增 `web_search`（0.03 元/次）、`web_fetch`（限时免费）、`todo_write`；`download_file` 已下线，由 `mark_artifacts` 替代。
- 知识库：旗舰版文档知识库支持 Wiki 与本体知识图谱，Wiki Page 独立索引参与召回，图谱数据仅用于浏览；抽取模型可选 `qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`，按实际输入/输出 Token 独立计费，不含在知识库规格费用或免费额度内。
- Evolution：轨迹评测、多模态评测、Prompt 优化、告警管理陆续上线。
- Security：默认防护开箱即用，高级防护 7 项策略限时免费。

> **注意**：Sandbox 已于 2026-11-23 更名为 Harness Agent，能力、控制台入口、API 与计费方式不变；旧文档中的 "Sandbox" 与 "Harness Agent" 指同一产品。同期新增 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 四种全托管模版。

## Token Plan 与计费

- 模型支持：GLM-5.4（2026-12-04）、decision-model（2026-12-02）、Qwen4-Max（2026-11-16）、`wan3.0-video`（2026-10-10）、`deepseek-v4.1-flash-1017`（2026-10-19）均已进入个人版/团队版模型表。
- 语音接入：`qwen-audio-3.0-asr-flash`（本地音频或 URL 转写）、`qwen-audio-3.0-realtime-plus`（由 Agent 工具创建语音客户端）。
- 权益：Standard 与 Pro 套餐附赠 Harness 权益，覆盖 AgentStudio 工具的每月免费额度与后付费折扣，不占用套餐 Credits；2026-11-09 四档套餐额度上调、Pro 套餐降价；团队版新增跨坐席共享 Credits 弹性用量包。

> **注意**：`qwen4-max-preview` 已于 2026-11-25 10:00（UTC+8）下线。原模型 ID 仍可调用，但请求自动路由至 `qwen4-max`，Credits 抵扣与用量统计按 `qwen4-max` 计算，预览期 2 折及夜间叠加折扣不再适用，实际费用可能上升。请尽快将配置中的模型 ID 改为 `qwen4-max`。

## 模型下线机制与注意事项

下线以公告日 T 为基准，不同服务形态的时间安排不同：

| 服务形态 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- |
| 模型 API（公池按量付费） | T+30 天 | — | T+3 个月 |
| 吞吐预留（PTU / TPM 预留） | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 | T+3 个月 | — | T+6 个月 |
| 专属部署 | T+3 个月 | T+4 个月 | T+6 个月 |

- 通知提前量：正式版不晚于 EoS 前 3 个月，预览版不晚于 EoS 前 14 天；预览版不涉及"停止新购"节点。近 3 个月调用过待下线模型的账号会额外收到邮件、短信或站内信。
- 自启动下线之日起停止新用户接入，并逐步下调 QPM/TPM；已扩容的模型先恢复默认限流再缩减。此阶段 API 与控制台功能仍可用。
- EoS 后按量付费调用失败，控制台功能与文档同步下线，数据清理、权限撤销。除另有注明外，模型在所有地域下线。
- 下线计划可能暂停、延期或中止，公告更新会附"变更说明"。

近期需要关注的下线批次：

| 停止服务日期 | 范围 |
| --- | --- |
| 2026-12-14 | `decision-model-preview` |
| 2027-01-19 10:00 | `qwen3.5-plus` 及其快照、`qwen3.5-397b-a17b`（2026-11-18 停止新购） |
| 2027-03-01 | 大批历史模型，含 `qwen-plus`/`qwen-max`/`qwen-long`/`qwen-flash`、`text-embedding-v1/v2`、sambert 全系列、wan2.x 系列等（2026-12-30 停止新购） |

操作建议：先到模型监控页面确认账号是否仍在调用待下线模型，测试替代模型的业务效果后再切换；同时检查基于该模型的吞吐预留、专属部署、训练任务与 LoRA 部署，按各自节点提前迁移。

> **注意**：Coding Plan / Token Plan 中的模型仅在公告明确涵盖时才随之下线，且部分模型（如 `qwen4-max-preview`、`qwen3.8-max-preview`）下线后原 ID 会路由到替代模型而非直接报错——这类"静默升级"会改变计费口径，不能仅以调用是否成功判断迁移是否完成。

## 来源文档

- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)



