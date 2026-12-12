# release notes

本页汇总阿里云百炼平台的产品动态，包括模型上架与下线、Token Plan 权益调整、API 兼容性变更、模型平台与 Agent 平台功能更新，以及控制台导航迁移。内容面向开发者，用于评估升级影响、规划模型切换与迁移排期。各条动态的完整清单以对应子文档为准，本页仅做归类索引与要点提炼。

## 动态分类与查阅入口

[产品动态](../../raw/product-updates/release-notes.md) 将更新记录拆分为以下几类，建议按需订阅：

| 类别 | 内容 | 文档 |
| --- | --- | --- |
| 模型上架与更新 | 按地域/服务部署范围记录新模型上架 | [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) |
| 模型下线 | 下线节点、通知机制、下线清单 | [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) |
| Token Plan | 模型支持、工具接入、计费与权益 | [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) |
| 模型平台 | 调优、部署、评测、API 目录等 | [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) |
| Agent 平台 | Agents API、Managed Agent、知识库、评测 | [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) |
| API 兼容性 | 请求参数、响应结构、接口行为调整 | [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) |
| 控制台 | 新旧导航对照 | [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) |

## 近期上架的模型与能力

以下摘自 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)（华北2·北京，2026 年 10–12 月）。

### 文本生成 / 多模态理解

| 模型 ID | 上架日期 | 关键规格 |
| --- | --- | --- |
| `antdigital/ling-3.2-air` | 2026-12-10 | 124B 总参 / 5.5B 激活，1M 上下文，文本+图片输入，默认开启思考 |
| `MiniMax/MiniMax-M4` | 2026-12-04 | 2.74T 总参 / 66B 激活，1M 上下文，文本/图片/视频输入，思考常开、五档深度，支持结构化输出 |
| `qwen4-35b-a3b` | 2026-12-04 | 稀疏 MoE，35B 总参 / ~3B 激活，1M 上下文（中国内地部署） |
| `glm-5.4` / `ZHIPU/GLM-5.4` | 2026-12-04 / 2026-12-02 | Loop Transformer，~750B 参数，1M 上下文 / 128K 输出，新增视觉理解 |
| `stepfun/step-5` | 2026-12-01 | 1M 上下文，原生文本/图片/视频输入，面向编程与长任务 |
| `Xing/Xing4.1-Preview` | 2026-11-23 | 285B 总参 / 17B 激活，1M 上下文，昇腾算力训练 |
| `kimi-k3.1-pro` 及 `-prime` / `-highspeed` | 2026-11-04 / 11-19 / 10-24 | 3T 级参数，1M 上下文；Prime/Highspeed 为提速版本，能力对齐 |
| `qwen4-max` | 2026-11-16 | 多模态旗舰，支持联网搜索、工具调用、结构化输出，兼容 OpenAI 与 Anthropic API |
| `decision-model` | 2026-11-25 | 结构化决策：分类/是非判断/评分，返回概率分布与置信度 |

### 视频与图片生成

- `happywan` / `happywan-prime`（2026-12-07）：文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频延长；480P/720P/1080P，最长 45 秒。Prime 为优速版。
- `kling/kling-v4-image-generation`、`kling-v4-long-image-generation`（2026-12-05）：单图/组图，2K–8K；长图支持 1K/2K。
- `vidu/viduq4-preview_img2video`、`viduq4-preview_reference2video`（2026-12-03）：3–16 秒，最高 4K；参考生视频支持 1–15 张参考图。
- `vidu/vidu-i2.5-fos_reference2image`、`vidu-i2.5-solis_reference2image`（2026-12-02）：文生图/参考生图/图片编辑，透明背景，按输入输出 Token 积分计费。
- `pixverse/pixverse-v6-max-t2v`、`-it2v`（2026-11-18）：最长 15 秒，有声视频，360P–1080P。

### 语音与音频

- `qwen-audio-3.1-understanding`（2026-12-08）：语音识别 + 分角色转写 + 通用音频理解。
- `qwen-audio-3.1-live`（2026-11-23）：实时语音对话，支持后台任务处理时前台继续交谈并播报结果。
- `qwen-audio-3.1-captioner`（2026-11-23）：说话人、时间戳、环境音/音乐的全要素转写与分离。
- `qwen-audio-3.1-realtime-flash`（2026-10-27）：双工语音，工具调用、联网搜索、声音复刻，上下文 262,144 Token。

### 3D 生成

Tripo 系列（2026-10-27）覆盖 `ImageToSplat`、`Texture`、`Segmentation`、`SmartSegmentation`、`MeshCompletion`、`Retopology`、`ConvertFormat`、`RigCheck`、`AutoRig`、`AnimationRetarget`，可串联为「生成 → 分割 → 补全 → 重拓扑 → 绑骨 → 动画」流水线。

## Token Plan 模型支持与权益

依据 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)：

- **模型接入**：`glm-5.4`、`decision-model`、`happywan`、`wan3.0-video`、`deepseek-v4.1-flash-1017` 个人版与团队版均支持（`deepseek-v4.1-flash-1017` 记录于个人版模型表）；`Kimi K3.1 Pro` 于 2026-12-08 上线**团队版**。
- **语音接入**：`qwen-audio-3.0-asr-flash`（本地音频或音频 URL → 转写文本）、`qwen-audio-3.0-realtime-plus`（由 Agent 工具创建并运行语音客户端）。
- **计费**：`decision-model` 调用消耗 Credits；2026-11-09 个人版四档套餐额度上调、Pro 套餐降价；2026-06-30 团队版新增跨坐席共享 Credits 弹性用量包。
- **Harness 权益**（2026-09-09）：Standard 与 Pro 套餐附赠，覆盖 AgentStudio 工具的每月免费额度与后付费折扣，**不占用套餐 Credits**。

> **注意**：同一模型在 Token Plan 与模型广场的上架日期不一致。例如 `happywan` 在 Token Plan 记为 2026-12-08、模型上架记为 2026-12-07；`decision-model` 分别记为 2026-12-02 与 2026-11-25；`Kimi K3.1 Pro` 分别记为 2026-12-08（团队版）与 2026-11-04（模型广场）。排期时以你实际使用的接入渠道文档为准。

> **注意**：`glm-5.4` 与 `ZHIPU/GLM-5.4` 为两条独立记录，输入模态描述不同（前者为文本+图像输入、文本输出；后者称原生支持图像、视频与文件输入）。调用前请以对应模型详情页的能力声明为准。

## 关键参数与 API 行为变更

### `max_tokens` 语义对齐 OpenAI（2026-11-02）

见 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)，涉及 OpenAI Chat Completions API 与 DashScope API：

- **升级前**：`max_tokens` 限制范围随模型与 `thinking_budget` 而异，可能仅含最终回答，也可能含思考+回答。
- **升级后**：自 `qwen4-max-preview` / `qwen4-max` 起，Qwen 系列新模型的 `max_tokens` 等效于 `max_completion_tokens`，限制**思考内容与最终回答的 Token 总量**；`max_completion_tokens` 含义不变。
- **兼容范围**：`qwen4-max-preview` 之前的存量模型行为不变。

> **注意**：公告以 `qwen4-max-preview` 为分界，但该预览模型已于 2026-11-25 下线并路由至 `qwen4-max`。实际迁移时应以 `qwen4-max` 作为新行为的起点模型；开启思考时务必为思考内容预留输出预算，否则最终回答可能被截断。

### 其他接口能力

- **Responses API 异步调用**（2026-06-01）：`background=true` 提交长耗时任务后轮询结果。
- **异步任务事件推送**（2026-04-23）：通过 EventBridge 支持 HTTP 回调与 RocketMQ，免轮询。
- **文本生成 API 入口聚合**（2026-05-15）：新增 OpenAI Responses 与 Anthropic Messages 接口分类。
- **临时 API Key**（2026-06-03）：不可信环境下避免永久 Key 泄露；同期发布 API Key 加密存储与业务空间专属推理域名升级公告（2026-06-29）。
- **模型导入 API**（2026-06-03）：覆盖导入任务与自定义模型对象；国际站支持从 OSS 导入 LoRA 微调模型（2026-06-05）。

### Agents API / Managed Agent 新增字段

依据 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md)：

| 字段 / 能力 | 说明 | 日期 |
| --- | --- | --- |
| Automations | 定时触发 Agent 运行，支持增删改查、暂停/恢复与运行记录查询 | 2026-12-09 |
| `prompt_cache_options`、`metadata`（Session）；`json_schema`、`metadata`（Agent） | 提示词缓存、自定义元数据、结构化输出 | 2026-12-09 |
| Turn `queued` 状态、Subagent 生命周期 / 推理摘要 / Environment Reset SSE 事件 | 执行前即可读取排队状态 | 2026-12-09 |
| Credential `env_oauth` | 托管 Access Token、自动刷新或浏览器授权；钉钉 DWS 为预置服务方 | 2026-12-07 |
| `session_status.turn_usage` | 本轮起止时间、时长、步骤数，按模型与工具类型分组用量 | 2026-12-04 |
| `kb_search_configs`、`entity_id` | 知识检索按知识库/文档标签过滤；记忆库访问者实体 ID | 2026-12-02 |
| Git 仓库挂载 + 凭据轮换接口 | 沙箱内读取指定分支/提交，需开启沙箱持久化 | 2026-11-30 |
| `sandbox`（创建 Session）、`usage.sandbox`（Get Session） | 沙箱持久化开关与计费字段 | 2026-11-08 |
| `agent` 覆盖对象、`mcp_configs` | 会话级覆盖提示词/工具/MCP/技能，注入 MCP 自定义请求头 | 2026-10-14 |
| `model.id` = `auto` / `performance` / `balanced` / `economy` | 智能模式四档路由 | 2026-10-08 |
| 内置工具 `todo_write` | 结构化待办列表，拆解多步任务 | 2026-10-15 |

## 平台功能更新要点

**模型平台**（详见 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)）：

- 调优：视频生成模型（2026-01-21）、视觉理解模型（2026-01-22）、0 代码安全合规强化（2026-05-04）、图像生成模型（2026-05-28）、强化学习 RL 训练（2026-05-31，**邀约制**）。
- 部署与推理：API 部署新增预置模型与按模型单元（MU）时长计费（2026-01-23）；PTU 新增长输入与前缀缓存（2026-06-15）；模型压缩模块上线（2026-05-25）。
- 评测：新增多种评估器与排行榜（2025-12-15），综合评测与 Leaderboard 管理入口（2026-06-09）。
- 地域：新增美国、德国、日本地域与服务部署范围（2026-06-12）。
- 客户端接入：Kilo CLI（2026-02-22，支持 Token Plan / Coding Plan / 按量计费）、Codex（2026-06-24）；Coding Plan 联网搜索 MCP 升级 Streamable HTTP，前 2000 次免费（2026-06-11）。

**Agent 平台**：

- 知识库 Wiki 与本体知识图谱（2026-11-24，旗舰版）：一次解析生成 Wiki Page 与关系视图；Wiki Page 建独立索引参与召回，**图谱数据不参与检索**；抽取模型可选 `qwen3.8-max` / `qwen3.8-flash` / `qwen3.7-plus`，按实际输入输出 Token **独立计费**，不含在知识库规格费用或免费额度内。
- Sandbox 更名为 **Harness Agent**（2026-11-23），能力、入口路径、API 与计费不变；新增 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 四种全托管运行时模版。
- Evolution：轨迹评测（2026-10-21）、多模态评测（2026-11-11）。

## 使用方式

1. **确认地域与部署范围**：模型上架按地域记录，部分模型标注「中国内地」或「仅美东（弗吉尼亚）美国部署模式」，调用前先核对目标地域是否支持。
2. **选择接入渠道**：按量付费 API、Token Plan（个人版/团队版）、Coding Plan 的支持模型清单与计费口径不同，模型 ID 相同不代表权益相同。
3. **升级前检查参数**：迁移到 `qwen4-max` 及之后的 Qwen 新模型时，重新核算 `max_tokens` / `max_completion_tokens` 与 `thinking_budget` 的组合。
4. **排查下线影响**：进入控制台「模型 > 运维管理 > 模型监控」确认账号是否仍在调用待下线模型，先灰度验证替代模型效果再切换。
5. **迁移控制台书签与自动化脚本**：参照导航对照更新入口路径。

## 模型下线机制与计划

依据 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)：

| 服务形态 | 通知 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- | --- |
| 模型 API（公池按量付费） | T | T+30 天 | — | T+3 个月 |
| 吞吐预留（PTU / TPM 预留） | T | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 | T | T+3 个月 | — | T+6 个月 |
| 专属部署 | T | T+3 个月 | T+4 个月 | T+6 个月 |

- **通知提前量**：正式版不晚于 EoS 前 3 个月；预览版不晚于 EoS 前 14 天（预览版 EoS 为启动下线后 14 天，不涉及 EoM）。
- **启动下线即生效的影响**：停止新用户接入，逐步下调 QPM/TPM；已扩容的模型先恢复默认限流再缩减。
- **EoS 后**：API 调用失败，控制台功能与文档同步下线，数据清理、权限撤销。
- **计划下线**：`decision-model-preview`（2026-12-14）；`qwen3.5-plus` 系列与 `qwen3.5-397b-a17b`（2027-01-19 10:00）；大批历史模型含 `qwen-max`、`qwen-plus`、`qwen-flash`、`qwen-long`、`glm-5`、`kimi-k2.5`、`wan2.x` / `wanx` 系列等（2027-03-01）。
- **已下线**：`qwen4-max-preview`（2026-11-25 10:00 UTC+8）；2026-10-10 批量下线 `qwen-turbo`、`qwen-vl-max`、`qwq-plus`、`qwen3-max`、`qwen3-vl-flash`、`qwen3-coder-plus` 等主线与快照模型。

> **注意**：`qwen4-max-preview` 属于例外——下线后原模型 ID 仍可调用，请求自动路由至 `qwen4-max`，Credits 抵扣与用量统计按 `qwen4-max` 计算，**预览期折扣不再适用，费用可能上升**。这与「EoS 后调用失败」的通用规则不同，仅在下线公告明确说明时成立。建议主动将配置中的模型 ID 改为 `qwen4-max`。

> **注意**：通用节点表给出「停止新购 = T+30 天」，但正文另注明 2027-01-19 下线型号于 2026-11-18 停止新购、2027-03-01 下线型号于 2026-12-30 停止新购，与 T+30 天并不吻合。以具体下线公告中的日期为准。

## 控制台导航迁移

[新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) 给出完整映射，顶部导航为**模型 / 智能体 / TokenPlan / CLI / 文档**。高频变更：

| 旧菜单 | 新入口 |
| --- | --- |
| TPM 预留 | 模型 > 模型推理 > 吞吐预留 |
| 模型部署 | 模型 > 模型推理 > 专属部署 |
| 监控告警 | 拆分为 模型 > 运维管理 > 模型监控 / 模型告警 |
| 额度管理 | 模型 > 费用用量 > 模型限额 |
| 应用管理 | 智能体 > Flow Agent（智能体 / 工作流） |
| 企业知识库、知识库 | 智能体 > Knowledge > 知识管理 |
| 数据连接 / 应用数据 | 智能体 > Knowledge > 数据集 |
| 应用评测 / 应用观测 | 智能体 > Evolution |
| Managed Agents | 智能体 > Managed Agent > 智能体 |

> **注意**：旧版控制台已于 **2026-12-11 下线**，仅保留 1 周过渡；新版**不再提供「限流提额」功能**，旧链接跳转至模型广场。依赖旧版页面路径的脚本、文档与内部 SOP 需尽快更新。

## 限制与注意事项

- **配额类**：Automation 每个创建者 UID 在全部工作空间合计默认最多 1,000 个生效项；Agent 2.0 每个应用最多挂载 8 个记忆库；Sandbox 模版最多挂载 5 个文件，`mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头。
- **沙箱持久化**：默认关闭，快照保留默认 3 天（可设 1–30 天），按快照存在时长计费；挂载 Git 仓库的会话必须开启持久化。
- **凭据安全**：`env_oauth` 下 `auth.expires_at`、`auth.refresh.expires_at` 在对应模式为必填；Access Token / Client Secret / Refresh Token 仅写入时传入，响应不返回明文。
- **环境预热**：配置预装包的环境创建后可能处于预热中，准备中的环境无法被会话引用。
- **计费独立项**：Wiki 抽取模型 Token、沙箱持久化快照、Vidu 图像模型积分均需单独核算；Harness 权益不占用套餐 Credits。
- **地域差异**：部分菜单与模型仅在特定地域开放；除另有注明外模型在所有地域下线，同一型号在同一地域有多份公告时以最新公告日期为准。
- **计划可变**：下线可能暂停、延期或中止，公告更新会附「变更说明」；上线折扣（如预览期 2 折、夜间 4/5 折）均为限时，不应写入长期成本模型。

## 来源文档

- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) · [官网](https://help.aliyun.com/zh/model-studio/console-navigation-changes)


