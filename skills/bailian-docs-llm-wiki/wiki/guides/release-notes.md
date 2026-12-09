# release notes

百炼平台的发布记录按主题拆分为多个子页面，覆盖模型上架与下线、模型平台与 Agent 平台功能迭代、Token Plan 权益调整以及 API 兼容性变更。本页汇总各条更新线的入口、近期关键变更和开发者需要关注的行为差异，便于快速定位影响自身集成的改动。完整索引见[产品动态](../../raw/product-updates/release-notes.md)。

## 更新记录的分类与入口

| 更新线 | 内容范围 | 文档 |
| --- | --- | --- |
| 模型上架与更新 | 按地域（华北2 北京等）和服务部署范围记录新模型上线 | [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) |
| 模型下线机制 | 下线节点、通知机制、计划下线与已下线清单 | [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) |
| 模型平台功能 | 推理/训练/评测/部署/导入、API 目录、地域接入 | [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) |
| Agent 平台功能 | Managed Agent、Knowledge、Memory、Evolution、Security | [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) |
| Token Plan | 套餐支持的模型、工具接入、计费与权益调整 | [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) |
| API 兼容性 | 请求参数、响应结构、接口行为的破坏性/语义变更 | [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) |
| 控制台导航 | 新旧版菜单对照 | [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) |

## 近期新增模型（2026 Q4）

按能力分类，详细参数以各模型详情页为准。

**文本生成 / 视觉理解 / 深度思考**

| 模型 ID | 上线日期 | 关键规格 |
| --- | --- | --- |
| `glm-5.4` / `ZHIPU/GLM-5.4` | 12-04 / 12-02 | Loop Transformer 架构，约 750B 参数，1M 上下文 / 128K 输出 |
| `MiniMax/MiniMax-M4` | 12-04 | 总参 2.74T、激活 66B，1M 上下文，思考始终开启，五档思考深度，支持结构化输出 |
| `qwen4-35b-a3b` | 12-04 | 稀疏 MoE，总参 35B / 激活约 3B，1M 上下文，开源版本 |
| `stepfun/step-5` | 12-01 | 原生文本/图片/视频输入，1M 上下文 |
| `Xing/Xing4.1-Preview` | 11-23 | 总参 285B / 激活 17B，昇腾算力，1M 上下文 |
| `kimi-k3.1-pro-prime` | 11-19 | K3.1-Pro 的 Prime 模式，能力与限制同原版，输出更快 |
| `qwen4-max` | 11-16 | 多模态旗舰，支持联网搜索、工具调用、结构化输出，兼容 OpenAI 与 Anthropic API |
| `kimi-k3.1-pro` | 11-04 | 3T 级开放权重，1M 上下文 |
| `antdigital/Ling-3.1-flash` | 10-29 | 约 560B / 激活 25B，1M 上下文，仅文本输入，默认开启思考 |

**视频 / 图片 / 3D**

- `happywan`、`happywan-prime`（12-07）：文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频延长；480P/720P/1080P，最长 45 秒。prime 为优速版，能力对齐标准版。
- `kling/kling-v4-image-generation`（12-05）：文生图与参考图生图，单图或组图，2K/4K/8K；长图版本支持 1K/2K。
- `vidu/viduq4-preview_img2video`、`_reference2video`（12-03）：3–16 秒，最高 4K；参考生视频接受 1–15 张参考图。
- `pixverse/pixverse-v6-max-t2v` / `-it2v`（11-18）：最长 15 秒，支持有声视频，360P–1080P。
- Tripo 系列（10-27）：ImageToSplat、Texture、Segmentation、Retopology、AutoRig、AnimationRetarget 等 3D 生产链路工具。

**语音 / 音频**

- `qwen-audio-3.1-understanding`（12-08）：语音识别 + 分角色转写 + 通用音频理解。
- `qwen-audio-3.1-live`（11-23）：实时语音对话，后台任务执行期间前台仍可交谈并播报结果。
- `qwen-audio-3.1-captioner`（11-23）：说话人、时间戳、环境音/音乐等多维打标与分离。
- `qwen-audio-3.1-realtime-flash`（10-27）：双工对话，支持工具调用、联网搜索、声音复刻，上下文 262,144 Token。

**决策类**

- `decision-model`（11-25）：面向高频业务判断，并行完成分类、是非判断与评分，返回概率分布与置信度，适用于工单分流、内容审核、Agent 路由与结果校验。

> **注意**：`decision-model` 在[模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)中记为 2026-11-25 上架，而[Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)记为 2026-12-02 上线 Token Plan。两者是不同渠道的开放时间，按量付费与套餐抵扣的可用时间需分别确认。另 `decision-model-preview` 已列入 2026-12-14 下线计划，应使用稳定版 ID。

## Token Plan 相关变更

- **模型接入**：`happywan`（12-08）、GLM-5.4（12-04）、`decision-model`（12-02）、Qwen4-Max（11-16）、`wan3.0-video`（10-10）、`deepseek-v4.1-flash-1017`（10-19）陆续加入个人版/团队版模型表。
- **工具接入**：`qwen-audio-3.0-asr-flash` 语音识别（10-29）、`qwen-audio-3.0-realtime-plus` 实时语音对话（10-22）。
- **计费与权益**：11-09 四档套餐额度上调、Pro 套餐降价；09-09 Standard 与 Pro 附赠 Harness 权益（AgentStudio 工具月度免费额度与后付费折扣，不占用套餐 Credits）。

> **注意**：`qwen4-max-preview` 已于 2026-11-25 10:00（UTC+8）下线。原模型 ID 仍可调用，但请求自动路由至 `qwen4-max`，Credits 抵扣与用量统计按 `qwen4-max` 计算，预览期 2 折及夜间叠加折扣不再适用，实际费用可能上升。建议直接把配置中的模型 ID 改为 `qwen4-max`。

## API 行为变更（需检查代码）

**`max_tokens` 语义对齐 OpenAI（2026-11-02）**

- 涉及 OpenAI Chat Completions API 与 DashScope API。
- 自 `qwen4-max-preview` / `qwen4-max` 起的 Qwen 系列新模型，`max_tokens` 等效于 `max_completion_tokens`，限制**思考内容 + 最终回答**的 Token 总量；开启思考时思考内容占用同一输出预算。
- `qwen4-max-preview` 之前的存量模型行为不变。迁移到新模型时若沿用旧的 `max_tokens` 值，可能出现回答被截断，需重新评估预算。详见[API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)。

**其他接口层更新**（见[模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)）

- Responses API 新增异步调用：`background=true` 提交长耗时任务后轮询结果（06-01）。
- 异步任务支持 EventBridge HTTP 回调与 RocketMQ 推送，免轮询（04-23）。
- 文本生成 API 入口聚合 OpenAI Responses 与 Anthropic Messages 接口分类（05-15）。
- 新增生成临时 API Key 文档，用于不可信环境避免永久 Key 泄露（06-03）；API Key 加密存储与业务空间专属推理域名升级（06-29）。
- 模型导入 API 上线，涵盖导入任务与自定义模型对象（06-03）。

## Agent 平台重点更新

- **Managed Agent**：Git 仓库挂载（11-30，需开启沙箱持久化，支持多仓库与凭据轮换）；沙箱持久化（11-08，默认关闭，快照保留默认 3 天，可设 1–30 天，按快照存在时长计费）；会话级 `agent` 配置覆盖与 `mcp_configs` 自定义请求头（10-14）；智能模式 `model.id` 支持 `auto`/`performance`/`balanced`/`economy`（10-08）；内置工具 `todo_write`、`web_search`（0.03 元/次）、`web_fetch`（限时免费）；定时任务按 cron 触发（09-20）；记忆库 Memory Store（09-17）。
- **Knowledge**：旗舰版文档知识库支持 Wiki 与本体知识图谱（11-24）。Wiki Page 建独立索引参与召回，图谱数据不参与检索；抽取模型可选 `qwen3.8-max`/`qwen3.8-flash`/`qwen3.7-plus`，按实际输入/输出 Token 独立计费，不含在知识库规格费用或免费额度内。
- **Evolution**：轨迹评测（10-21）、多模态评测（11-11）、Prompt 优化（09-18）、告警管理（09-17）。
- **Security**：安全模块上线（09-18），默认防护开箱即用，7 项高级策略当前限时免费。

> **注意**：原 **Sandbox** 已于 2026-11-23 更名为 **Harness Agent**，能力、控制台路径、API 与计费方式不变；同时新增 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 四种全托管模版。文档中仍出现的 "Sandbox" 字样指同一产品。

## 模型下线机制与限制

正式通知不晚于 EoS 前 3 个月（预览版 14 天），通过官网公告、邮件、短信、站内信下发；近 3 个月调用过该模型的账号会额外单独通知。

| 服务形态 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- |
| 模型 API（公池按量付费） | T+30 天 | — | T+3 个月 |
| 吞吐预留（PTU / TPM 预留） | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 | T+3 个月 | — | T+6 个月 |
| 专属部署 | T+3 个月 | T+4 个月 | T+6 个月 |

关键约束：

- 启动下线之日起停止新用户接入，并逐步下调 QPM/TPM；已扩容的模型先恢复默认限流再缩减。
- 预览版模型 EoS 为启动下线后 **14 天**，远短于正式版，不要在生产链路依赖 preview 型号。
- 除另有注明外模型在所有地域下线；下线公告明确涵盖 Coding Plan / Token Plan 时，套餐内对应型号同步停服。
- 近期计划：2026-12-14 `decision-model-preview`；2027-01-19 `qwen3.5-plus` 系列与 `qwen3.5-397b-a17b`；2027-03-01 大批历史模型（含 `qwen-plus`、`qwen-max`、`qwen-long`、`qwen-flash`、wan2.x 系列等）。完整清单见[模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)。

**操作建议**：在控制台「模型监控」确认账号是否仍在调用待下线模型 → 用替代模型跑业务效果回归 → 切换模型 ID 并清理旧配置。

## 控制台入口变化

新版顶部导航为**模型**、**智能体**、**TokenPlan**、**CLI**、**文档**。常见迁移：

- TPM 预留 → 模型 > 模型推理 > **吞吐预留**；模型部署 → **专属部署**。
- 数据管理/模型调优/模型评测/模型压缩/我的模型 → 统一归入**模型训练**。
- 监控告警拆分为**模型监控**（看数据）与**模型告警**（管告警）。
- 额度管理 → **模型限额**；应用管理 → 智能体 > **Flow Agent**；应用评测 → **Evolution**。
- **限流提额功能已下线**，无对应菜单，旧链接跳转模型广场。

对照全表见[新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md)。

## 来源文档

- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) · [官网](https://help.aliyun.com/zh/model-studio/console-navigation-changes)


