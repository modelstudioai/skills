# release notes

本页汇总阿里云百炼（Model Studio）产品动态的查阅入口与近期关键变更，覆盖模型上架/下线、Token Plan 权益、模型平台与 Agent 平台功能、API 兼容性调整以及控制台导航迁移。内容面向开发者，聚焦「哪些模型可用、哪些参数变了、什么时候会失效」三类问题。完整的逐条时间线请以下方各原始动态页为准。

## 动态文档入口

[产品动态](../../raw/product-updates/release-notes.md) 是总入口，按主题拆分为以下子页：

| 子页 | 内容 |
| --- | --- |
| [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) | 按地域/服务部署范围记录新模型与能力 |
| [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) | 下线节点、通知机制、计划下线与已下线清单 |
| [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) | 套餐模型支持、工具接入、计费与权益 |
| [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) | 训练、部署、评测、API 目录等平台能力 |
| [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) | Flow Agent / Managed Agent / Knowledge / Evolution |
| [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) | 请求参数、响应结构与接口行为变更 |
| [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) | 菜单更名与入口迁移 |

## 近期上架模型（华北2·北京，2026 Q4）

| 日期 | 模型 ID | 能力 | 要点 |
| --- | --- | --- | --- |
| 12-10 | `antdigital/ling-3.2-air` | 文本/视觉/思考 | 124B 总参、5.5B 激活，1M 上下文，默认开启思考 |
| 12-08 | `qwen-audio-3.1-understanding` | 音频理解 | 分角色转写 + 环境声/音乐理解 |
| 12-07 | `happywan` / `happywan-prime` | 视频生成 | 文生/图生（首尾帧）/参考生/视频延长，480P–1080P，最长 45s；prime 为优速版 |
| 12-05 | `kling/kling-v4-image-generation`、`kling/kling-v4-long-image-generation` | 图片生成 | 单图/组图 2K–8K；长图 1K–2K |
| 12-04 | `MiniMax/MiniMax-M4` | 文本/视觉/思考 | 2.74T 总参、66B 激活，1M 上下文，思考常开、五档深度，支持结构化输出 |
| 12-04 | `qwen4-35b-a3b` | 文本/视觉/思考 | 开源 MoE，35B 总参 / ~3B 激活，1M 上下文 |
| 12-04 / 12-02 | `glm-5.4` / `ZHIPU/GLM-5.4` | 文本/视觉/思考 | Loop Transformer，1M 上下文 / 128K 输出 |
| 12-03 | `vidu/viduq4-preview_img2video`、`..._reference2video` | 视频生成 | 3–16s，最高 4K；参考图 1–15 张 |
| 12-01 | `stepfun/step-5` | 文本/视觉/思考 | 原生文本/图片/视频输入，1M 上下文 |
| 11-25 | `decision-model` | 结构化决策 | 并行分类/是非判断/评分，返回概率分布与置信度 |
| 11-23 | `qwen-audio-3.1-live`、`qwen-audio-3.1-captioner` | 实时语音 / 音频打标 | 前台对话与后台任务并行；说话人与背景音分离 |
| 11-16 | `qwen4-max` | 多模态旗舰 | 联网搜索、工具调用、结构化输出，兼容 OpenAI 与 Anthropic API |
| 11-04 / 10-24 | `kimi-k3.1-pro`、`kimi/kimi-k3.1-pro-highspeed`、`kimi-k3.1-pro-prime` | 文本/视觉/思考 | 1M 上下文；highspeed 输出速度约 2–3 倍 |

> **注意**：`glm-5.4`（12-04）与 `ZHIPU/GLM-5.4`（12-02）在[模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)中描述不一致：前者写「文本、图像输入，文本输出」，后者写「原生支持图像、视频与文件输入」。两者为不同上架条目（平台版 / 厂商直供版），实际输入模态请以对应模型详情页为准。

> **注意**：`decision-model` 在上架页的标题日期为 2026-11-25，但锚点为 `decision-model-release-0-2026-11-18`；同时 `decision-model-preview` 已列入 2026-12-14 下线清单。新接入请直接使用稳定版 `decision-model`。

## Token Plan / Coding Plan

来自 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)：

- **模型支持**：`Kimi K3.1 Pro`（12-08，仅团队版）、`happywan`（12-08，个人版+团队版）、`GLM-5.4`（12-04）、`decision-model`（12-02，消耗 Credits）、`Qwen4-Max`（11-16）、`wan3.0-video`（10-10）、`deepseek-v4.1-flash-1017`（10-19）。
- **语音接入**：`qwen-audio-3.0-asr-flash`（10-29，本地音频或音频 URL → 转写文本）、`qwen-audio-3.0-realtime-plus`（10-22，由 Agent 工具创建并运行语音客户端）。
- **计费与权益**：11-09 个人版四档套餐额度上调、Pro 套餐降价；09-09 Standard/Pro 附赠 Harness 权益（AgentStudio 工具月度免费额度 + 后付费折扣，不占用套餐 Credits）；06-30 团队版新增跨坐席共享 Credits 弹性用量包。
- **工具接入**：Codex 客户端（06-24）、Kilo CLI（02-22，支持 Token Plan / Coding Plan / 按量计费三种方式）；Coding Plan 联网搜索 MCP 升级 Streamable HTTP，前 2000 次免费。

> **注意**：`qwen4-max-preview` 已于 **2026-11-25 10:00（UTC+8）下线**。原模型 ID 仍可调用，但请求自动路由至 `qwen4-max`，Credits 抵扣与用量按 `qwen4-max` 统计，**预览期 2 折 / 夜间 4 折优惠不再适用**，费用可能上升。建议尽快把配置中的模型 ID 改为 `qwen4-max`。

## 关键参数与接口变更

### `max_tokens` 语义对齐 OpenAI（2026-11-02）

见 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)，涉及 OpenAI Chat Completions API 与 DashScope API：

- 自 `qwen4-max-preview` / `qwen4-max` 起的 Qwen 系列新模型，`max_tokens` 等效于 `max_completion_tokens`，限制**思考内容 + 最终回答的 Token 总量**；开启思考时思考内容占用同一输出预算。
- `max_completion_tokens` 含义不变；`qwen4-max-preview` 之前的存量模型行为不变（仍受 `thinking_budget` 影响，范围可能仅含最终回答）。
- 迁移建议：新模型上如需保证回答长度，应同时评估 `thinking_budget` 与总输出预算，避免回答被思考内容挤占。

### Agent / Agents API 新增参数

来自 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)：

| 参数 / 能力 | 位置 | 说明 |
| --- | --- | --- |
| Automations | Agents API | 定时触发 Agent 运行，支持 CRUD、暂停/恢复、运行记录查询 |
| `prompt_cache_options`、`metadata` | Session | 提示词缓存配置与自定义元数据 |
| `json_schema`、`metadata` | Agent | 结构化输出 |
| Turn `queued` 状态 | Turns 列表/详情/SSE | 执行前即可读取排队状态 |
| `env_oauth`、`auth.expires_at`、`auth.refresh.expires_at` | Managed Agents Credential | OAuth 托管；对应模式下过期时间必填，敏感值只写不回显 |
| `turn_usage` | `session_status` 事件 | 本轮起止时间、时长、步骤数、按模型/工具分组用量 |
| `sandbox`、`usage.sandbox` | 创建 / 获取 Session | 沙箱持久化开关与用量 |
| `agent`、`mcp_configs` | 创建会话 | 会话级覆盖系统提示词/工具/MCP/技能，注入 MCP 自定义请求头 |
| `model.id` = `auto`/`performance`/`balanced`/`economy` | 定义 Agent | 智能模式路由四档 |
| `kb_search_configs`、`entity_id` | Agent 2.0 在线调用 | 按知识库/文档标签过滤检索；传入访问者实体 ID |
| `mntConfig.mountPath` | Sandbox 模版 API | 必须以 `/home/user/workspace/uploads/` 开头 |

### 模型平台侧

来自 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)：

- **Responses API 异步调用**（06-01）：`background=true` 提交长耗时任务后轮询结果。
- **异步任务事件推送**（04-23）：通过 EventBridge HTTP 回调 / RocketMQ 推送完成事件，免轮询。
- **文本生成 API 入口**（05-15）：新增 OpenAI Responses 与 Anthropic Messages 接口分类。
- **训练与部署**：调优支持视频生成（01-21）、视觉理解（01-22）、图像生成（05-28）、0 代码安全合规强化（05-04）、强化学习 RL（05-31，邀约制）；模型压缩模块（05-25）；模型导入 API（06-03）与国际站 OSS 导入 LoRA（06-05）；PTU 长输入与前缀缓存（06-15）；部署 API 支持预置模型与按模型单元（MU）时长计费（01-23）。
- **安全**：新增生成临时 API Key 文档（06-03），用于不可信环境；API Key 加密存储与业务空间专属推理域名升级（06-29）。
- **地域**：06-12 新增美国、德国、日本地域与服务部署范围。

## 模型下线机制与计划

规则详见 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)。

**关键节点（T 为公告日）**

| 服务形态 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- |
| 模型 API（公池按量付费） | T+30 天 | — | T+3 个月 |
| 吞吐预留（PTU / TPM 预留） | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 | T+3 个月 | — | T+6 个月 |
| 专属部署 | T+3 个月 | T+4 个月 | T+6 个月 |

- 通知提前量：正式版不晚于 EoS 前 3 个月，预览版不晚于 EoS 前 14 天；预览版启动下线后 14 天即停止服务，且不涉及停止新购。
- 自启动下线起停止新用户接入，并逐步下调 QPM/TPM；已扩容的模型先回落到默认限流再缩减。
- 除另有注明外全地域下线；公告若涵盖 Coding Plan / Token Plan，套餐内对应型号同步停服。

**计划下线（以实际变更时间为准）**

| 日期 | 范围 | 停止新购 |
| --- | --- | --- |
| 2026-12-14 | `decision-model-preview` | — |
| 2027-01-19 10:00 | `qwen3.5-plus` 及其快照、`qwen3.5-397b-a17b` | 2026-11-18 |
| 2027-03-01 | 大批历史模型，含 `qwen-max`、`qwen-plus`/`-latest`、`qwen-flash`、`qwen-long`、`glm-5`、`kimi-k2.5`、`MiniMax-M2.5`、`text-embedding-v1/v2`、`wan2.x`/`wanx` 系列、`sambert-*`、`qwen3-asr/tts/omni` 系列等 | 2026-12-30 |

其中 `qwen3.6-flash`、`wan2.6-i2v` 的下线**仅限美东（弗吉尼亚）的美国部署模式**。

**开发者动作**：先到控制台「模型监控」确认账号是否仍在调用待下线模型，再用替代模型做业务效果回归，最后切换模型 ID；不要等到 EoS 当天。

> **注意**：`qwen4-max-preview` 属于「下线后原 ID 自动路由」的例外，与「停止服务后按量付费调用失败」的通用规则不同。是否存在路由兜底以具体公告为准，不能默认所有下线模型都会自动转发。

## 控制台导航迁移

[新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) 给出完整映射，常用变更：

- 顶部导航：**模型 / 智能体 / TokenPlan / CLI / 文档**。
- `TPM 预留` → 模型 > 模型推理 > **吞吐预留**；`模型部署` → **专属部署**。
- `监控告警` 拆为 **模型监控**（看数据）与 **模型告警**（管规则）。
- `额度管理` → 费用用量 > **模型限额**；`免费额度`、`模型用量`、`费用成本` 迁入「费用用量」。
- `应用管理` → 智能体 > **Flow Agent**；`Managed Agents` → Managed Agent > 智能体；`企业知识库/知识库` → Knowledge > **知识管理**；`应用数据`/`数据连接` → Knowledge > **数据集**；`应用评测`/`应用观测` → **Evolution**。
- **限流提额功能已取消**，新版无入口，旧链接跳转模型广场。

> **注意**：旧版控制台已于 **2026-12-11 下线**，仅保留 1 周过渡期。文档或书签中指向旧版控制台的链接可能已失效，请统一改用新版入口。

## 其他限制与注意事项

- **Automations 配额**：每个创建者 UID 在全部工作空间合计默认最多 1,000 个生效 Automation。
- **Agent 2.0 记忆库**：每个应用最多挂载 8 个。
- **Sandbox / Harness Agent 模版**：本地文件挂载最多 5 个，路径须在 `/home/user/workspace/uploads/` 下。
- **沙箱持久化**：默认关闭，快照保留默认 3 天（可设 1–30 天），按快照存在时长计费；挂载 Git 仓库的会话必须开启持久化。
- **知识库 Wiki**：仅旗舰版文档知识库支持；Wiki Page 参与检索召回，图谱数据不参与检索；抽取模型（`qwen3.8-max`/`qwen3.8-flash`/`qwen3.7-plus`）按输入/输出 Token **独立计费**，不含在知识库规格费用或免费额度内。
- **命名变更**：Sandbox 已更名为 **Harness Agent**（2026-11-23），能力、控制台路径、API 与计费不变；新增 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 四种全托管运行时模版。检索旧文档时注意名称对应。
- **地域差异**：模型上架按地域与服务部署范围区分（如 `qwen4-max`、`qwen4-35b-a3b` 标注「中国内地」），部分控制台菜单仅在特定地域开放，以控制台实际显示为准。
- **下线计划可变**：公告可能暂停、延期或中止下线，更新时会附「变更说明」；同一型号多次公告时以下线清单中的最新日期为准。

## 来源文档

- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) · [官网](https://help.aliyun.com/zh/model-studio/console-navigation-changes)


