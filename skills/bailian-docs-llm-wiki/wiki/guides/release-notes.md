# release notes

本页汇总阿里云百炼平台的模型上架与下线、Token Plan 权益变更、模型平台与 Agent 平台功能更新，以及 API 兼容性调整。内容按主题聚合自各条产品动态子页，便于开发者快速定位影响自身集成的变更；具体日期、地域和参数以对应原始文档为准。

## 一、动态入口与阅读方式

[产品动态](../../raw/product-updates/release-notes.md) 是总索引，下分七类记录：

| 类别 | 用途 |
| --- | --- |
| Token Plan 功能更新 | 套餐支持的模型、工具接入、计费与权益调整 |
| 模型上架与更新 | 按地域/服务部署范围列出新模型及能力说明 |
| 模型下线机制说明 | 下线节点、通知机制、计划下线与已下线清单 |
| 模型平台功能更新 | 调优、评测、部署、API 目录等平台侧能力 |
| Agent 平台功能更新 | Flow Agent / Managed Agent / Knowledge / Evolution 等模块 |
| API 兼容性升级 | 请求参数、响应结构与接口行为的不兼容或语义变更 |
| 控制台导航对照 | 新旧控制台菜单映射 |

建议关注顺序：**API 兼容性升级 → 模型下线清单 → 所用模型的上架记录 → 平台功能**。前两类可能直接导致调用失败或计费变化。

## 二、模型上架与更新

完整清单见 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)，按地域（如华北2·北京）与服务部署范围（中国内地 / 美国等）分别列出。近期重点：

### 文本生成与多模态理解

| 模型 ID | 上架日期 | 关键能力 |
| --- | --- | --- |
| `qwen4-max` | 2026-11-16 | 旗舰多模态，文本/图片/视频理解 + 深度思考；支持联网搜索、工具调用、结构化输出；兼容 OpenAI 与 Anthropic API |
| `glm-5.4` / `ZHIPU/GLM-5.4` | 2026-12-04 / 12-02 | Loop Transformer 架构，1M 上下文、128K 输出，新增视觉理解 |
| `MiniMax/MiniMax-M4` | 2026-12-04 | 2.74T 总参 / 66B 激活，1M 上下文，思考常开、五档思考深度，支持结构化输出 |
| `qwen4-35b-a3b` | 2026-12-04 | 开源 MoE，35B 总参 / ~3B 激活，1M 上下文（中国内地部署） |
| `stepfun/step-5` | 2026-12-01 | 原生文本/图片/视频输入，1M 上下文，面向编程与长程任务 |
| `kimi-k3.1-pro` | 2026-11-04 | 1M 上下文，文本+图片输入；另有 `-prime`（11-19）与 `kimi/kimi-k3.1-pro-highspeed`（10-24，输出速度约 2–3 倍） |
| `Xing/Xing4.1-Preview` | 2026-11-23 | 285B 总参 / 17B 激活，昇腾算力，1M 上下文 |
| `antdigital/Ling-3.1-flash` | 2026-10-29 | ~560B / 25B 激活，1M 上下文，仅文本输入，默认开启思考 |
| `vanchin/deepseek-v4.1-flash-1017` | 2026-10-27 | 原生视觉理解，优化推理速度与吞吐 |

### 语音与音频

- `qwen-audio-3.1-understanding`（12-08）：语音识别 + 分角色转写 + 通用音频理解。
- `qwen-audio-3.1-live`（11-23）：实时语音对话，后台任务执行期间前台仍可对话并播报结果。
- `qwen-audio-3.1-captioner`（11-23）：说话人、时间戳、环境音/音乐等多维打标与分离。
- `qwen-audio-3.1-realtime-flash`（10-27）：双工语音，支持工具调用、联网搜索、声音复刻，上下文 262,144 Token。

### 视频、图片与 3D

- 视频：`happywan` / `happywan-prime`（12-07，480P–1080P，最长 45 秒，支持首尾帧与参考生视频）、`vidu/viduq4-preview_*`（12-03，3–16 秒，最高 4K）、`pixverse/pixverse-v6-max-t2v|it2v`（11-18，最长 15 秒，支持有声视频）。
- 图片：`kling/kling-v4-image-generation`（12-05，2K/4K/8K）、`kling/kling-v4-long-image-generation`（长图，1K/2K）、`vidu/vidu-i2.5-*_reference2image`（12-02，按输入输出 Token 积分计费）。
- 3D：Tripo 系列（10-27）覆盖 ImageToSplat、Texture、Segmentation、Retopology、AutoRig、AnimationRetarget 等全流程算子。

### 决策模型

`decision-model`（11-25）面向高频业务判断，输入文本/图片/业务状态，并行输出分类、是非判断与评分，返回概率分布与置信度，适用于工单分流、内容审核、Agent 路由与结果校验。

> **注意**：`decision-model` 在 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) 中记为 2026-11-25 上架，而其锚点标识为 `decision-model-release-0-2026-11-18`；同时 `decision-model-preview` 计划于 2026-12-14 下线。集成时请使用稳定版 ID `decision-model`，不要依赖 preview 版本。

## 三、Token Plan 支持与权益

详见 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)。

- **模型接入**：`GLM-5.4`（12-04）、`decision-model`（12-02）、`happywan`（12-08）个人版与团队版均支持；`Kimi K3.1 Pro`（12-08）仅团队版；`deepseek-v4.1-flash-1017`（10-19）、`wan3.0-video`（10-10）见个人版模型表。
- **工具接入**：语音识别 `qwen-audio-3.0-asr-flash`（10-29，本地音频或 URL → 转写文本）；实时语音 `qwen-audio-3.0-realtime-plus`（10-22，由 Agent 工具创建并运行语音客户端）。
- **计费与权益**：2026-11-09 四档套餐额度上调、Pro 套餐降价；2026-09-09 起 Standard/Pro 附赠 Harness 权益（AgentStudio 工具月度免费额度与后付费折扣，不占用套餐 Credits）。

> **注意**：`qwen4-max-preview` 已于 2026-11-25 10:00（UTC+8）下线。原 ID 仍可调用，但请求自动路由至 `qwen4-max`，Credits 抵扣与用量统计按 `qwen4-max` 计算，预览期 2 折及夜间 4 折优惠不再适用，费用可能上升。请尽快将配置中的模型 ID 改为 `qwen4-max`。

## 四、模型下线机制与迁移

规则与完整清单见 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md)。

### 关键节点（以公告日 T 为基准）

| 服务形态 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- |
| 模型 API（公池按量付费） | T+30 天 | — | T+3 个月 |
| 吞吐预留（PTU / TPM 预留） | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 | T+3 个月 | — | T+6 个月 |
| 专属部署 | T+3 个月 | T+4 个月 | T+6 个月 |

- 通知提前量：正式版不晚于 EoS 前 3 个月，预览版不晚于 EoS 前 14 天；预览版无「停止新购」节点，EoS 为启动下线后 14 天。
- 自启动下线之日起停止新用户接入，并逐步下调 QPM/TPM；已扩容的模型先恢复默认限流再缩减。
- 除另有注明外全地域下线；公告若明确涵盖 Coding Plan / Token Plan，套餐内对应型号同步停服。

### 近期计划下线（节选）

| 日期 | 代表模型 |
| --- | --- |
| 2026-12-14 | `decision-model-preview` |
| 2027-01-19 10:00 | `qwen3.5-plus` 及其快照、`qwen3.5-397b-a17b`（2026-11-18 停止新购） |
| 2027-03-01 | `qwen-max`、`qwen-plus` 系列、`qwen-flash`、`qwen-long`、`qwen3-vl-plus`、`qwen3.5-flash`、`text-embedding-v1/v2`、`wan2.x`/`wanx` 大批历史模型等（2026-12-30 停止新购） |

**操作建议**：先到控制台「模型监控」确认账号是否仍在调用待下线模型，测试替代模型效果后再切换；不要等到 EoS 当日。

## 五、API 兼容性与关键参数

[API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) 记录会影响既有代码的语义变更。当前最重要的一条（2026-11-02）：

- **涉及接口**：OpenAI Chat Completions API、DashScope API。
- **变更**：自 `qwen4-max-preview` / `qwen4-max` 起，Qwen 系列新模型的 `max_tokens` 等效于 `max_completion_tokens`，限制**思考内容 + 最终回答**的 Token 总量；`max_completion_tokens` 含义不变。
- **影响**：开启思考时，思考内容会占用同一输出预算，原先按「仅最终回答」估算的 `max_tokens` 可能导致回答被截断。
- **兼容范围**：`qwen4-max-preview` 之前的存量模型行为不变。

其他与调用相关的平台变更（见 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)）：

- 2026-06-01：Responses API 支持异步调用，`background=true` 提交长耗时任务后轮询结果。
- 2026-04-23：异步任务支持 EventBridge HTTP 回调与 RocketMQ 推送，免轮询。
- 2026-05-15：文本生成 API 入口聚合 OpenAI Responses 与 Anthropic Messages 四类接口。
- 2026-06-03：模型导入 API 上线；新增临时 API Key 生成文档，用于不可信环境。
- 2026-06-29：API Key 加密存储与业务空间专属推理 API 域名升级（需核对 endpoint 配置）。

## 六、Agent 平台能力更新

按模块摘录 [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) 中的近期条目：

- **Agents API（12-09）**：Automations 定时触发上线，支持 CRUD、暂停/恢复与运行记录查询；每个创建者 UID 跨全部工作空间默认最多 1,000 个生效 Automation。Session 新增 `prompt_cache_options`、`metadata`；Agent 新增 `json_schema`、`metadata`；Turn 新增 `queued` 状态。
- **Managed Agents**：Credential 支持 `env_oauth` 托管（12-07，敏感值只写不回显）；`session_status` 事件新增 `turn_usage`（12-04）；Git 仓库挂载（11-30，需开启沙箱持久化）；沙箱持久化（11-08，默认关闭，快照保留 1–30 天，默认 3 天，按快照存在时长计费）；智能模式 `model.id` 支持 `auto`/`performance`/`balanced`/`economy`（10-08）。
- **Agent 2.0（12-02）**：支持挂载记忆库（每应用最多 8 个），在线调用可传 `entity_id`；知识检索可通过 `kb_search_configs` 按知识库与文档标签过滤。
- **Knowledge（11-24）**：旗舰版文档知识库支持 Wiki 与本体知识图谱，Wiki Page 参与检索召回、图谱数据不参与；抽取模型可选 `qwen3.8-max`/`qwen3.8-flash`/`qwen3.7-plus`，按实际输入输出 Token 独立计费，不含在知识库规格费用或免费额度内。
- **Harness Agent（11-23）**：原 Sandbox 更名，能力、入口、API 与计费不变；新增 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 四种全托管运行时模版。
- **Evolution**：轨迹评测（10-21）、多模态评测（11-11）上线。

> **注意**：文档中「Sandbox」与「Harness Agent」为同一产品的前后名称（2026-11-23 更名）。查阅 10-22 及更早条目时出现的 Sandbox 模版、`mntConfig.mountPath` 等约束仍然有效，API 路径未变。

## 七、控制台入口变化

新版顶部导航为**模型 / 智能体 / TokenPlan / CLI / 文档**，常用映射（详见 [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md)）：

- TPM 预留 → 模型 > 模型推理 > **吞吐预留**；模型部署 → **专属部署**。
- 数据管理 / 模型调优 / 模型评测 / 模型压缩 / 我的模型 → 统一归入 **模型训练**。
- 监控告警 → 拆分为 **模型监控**（看数据）与 **模型告警**（管告警）。
- 额度管理 → 费用用量 > **模型限额**。
- 应用管理 → 智能体 > **Flow Agent**；企业知识库 → Knowledge > **知识管理**；应用评测 → **Evolution**。

> **注意**：新版控制台**不再提供「限流提额」功能**，旧链接会跳转到模型广场。需要调整 QPM/TPM 的场景请改用吞吐预留或专属部署方案。部分菜单仅在特定地域开放，以控制台实际显示为准。

## 八、使用限制与注意事项

1. **地域差异**：模型上架记录按地域和服务部署范围区分，同一模型 ID 在不同地域可用性不同；下线默认全地域生效，个别条目仅限特定部署模式（如美东·弗吉尼亚的美国部署模式）。
2. **预览版风险**：预览版从公告到 EoS 仅 14 天，且优惠随下线终止，生产环境应尽早切换到正式版 ID。
3. **输出预算**：新 Qwen 模型开启思考时务必按「思考 + 回答」总量设置 `max_tokens` / `max_completion_tokens`。
4. **额外计费项**：Wiki 抽取、沙箱持久化快照、Vidu 图像 Token 积分等为独立计费项，不包含在套餐 Credits 或知识库规格费用中。
5. **配额上限**：Automation 1,000 个/UID、记忆库 8 个/应用、Sandbox 模版挂载文件 5 个，超限需拆分设计。
6. **公告可能变更**：下线计划可能暂停、延期或中止，公告更新会附「变更说明」，迁移前请以最新公告为准。

## 来源文档

- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) · [官网](https://help.aliyun.com/zh/model-studio/console-navigation-changes)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)


