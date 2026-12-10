# release notes

百炼平台的变更记录按主题拆分为多篇文档，覆盖模型上架与下线、Token Plan 权益、模型平台与 Agent 平台功能、API 兼容性调整以及控制台导航变更。本页汇总各条记录线的入口、近期关键变更和对开发者的实际影响，便于快速定位需要跟进的升级项。完整索引见 [产品动态](../../raw/product-updates/release-notes.md)。

## 变更记录分区

| 记录线 | 内容范围 | 文档 |
| --- | --- | --- |
| 模型上架与更新 | 按地域（华北2 北京等）与服务部署范围列出新模型及能力说明 | [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) |
| 模型下线机制 | 下线节点、通知机制、影响范围、计划/已下线清单 | [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) |
| Token Plan | 套餐支持的模型、工具接入、Credits 与权益调整 | [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) |
| 模型平台 | 调优、部署、评测、导入、API 目录、计费公告 | [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) |
| Agent 平台 | Agents API、Managed Agent、Knowledge、Evolution 等模块 | [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) |
| API 兼容性 | 请求参数、响应结构、接口行为的破坏性或语义变更 | [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) |
| 控制台导航 | 新旧控制台菜单对照 | [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) |

## 近期模型上架（2026-10 ~ 2026-12）

以华北2（北京）为例，按能力分类：

- **文本生成 / 视觉理解 / 深度思考**：`glm-5.4`（1M 上下文、128K 输出）、`ZHIPU/GLM-5.4`（直供版，原生支持图像/视频/文件输入）、`MiniMax/MiniMax-M4`（1M 上下文，思考常开，五档思考深度，支持结构化输出）、`qwen4-35b-a3b`（MoE，350 亿总参 / 约 30 亿激活，1M 上下文）、`stepfun/step-5`（1M 上下文）、`antdigital/ling-3.2-air`（124B 总参 / 5.5B 激活，1M 上下文，默认开启思考）、`Xing/Xing4.1-Preview`（285B / 17B 激活，1M 上下文）、`kimi-k3.1-pro` 及 `kimi-k3.1-pro-prime`、`kimi/kimi-k3.1-pro-highspeed`（输出速度约为原版 2–3 倍）。
- **视频生成**：`happywan` / `happywan-prime`（文生、图生首/尾/首尾帧、参考生视频与视频延长，480P–1080P，最长 45 秒）、`vidu/viduq4-preview_img2video`、`vidu/viduq4-preview_reference2video`（3–16 秒，最高 4K，参考图 1–15 张）、`pixverse/pixverse-v6-max-t2v` 与 `-it2v`（最长 15 秒，360P–1080P，支持有声）。
- **图片生成**：`kling/kling-v4-image-generation`（2K/4K/8K，单图或组图）、`kling/kling-v4-long-image-generation`（长图，1K/2K）、`vidu/vidu-i2.5-fos_reference2image`、`vidu/vidu-i2.5-solis_reference2image`（按输入/输出 Token 积分计费）。
- **语音与音频**：`qwen-audio-3.1-understanding`（分角色转写 + 通用音频理解）、`qwen-audio-3.1-live`（实时对话，后台任务完成后前台播报）、`qwen-audio-3.1-realtime-flash`（262,144 Token 上下文，工具调用、联网搜索、声音复刻）、`qwen-audio-3.1-captioner`（说话人/时间戳/环境音打标与分离）。
- **3D 生成**：`Tripo/*` 系列（ImageToSplat、Texture、Segmentation、SmartSegmentation、MeshCompletion、Retopology、ConvertFormat、RigCheck、AutoRig、AnimationRetarget）。
- **决策模型**：`decision-model`，并行输出分类、是非判断与评分，返回概率分布与置信度，适用于工单分流、内容审核、Agent 路由与结果校验。

> **注意**：同一模型在「模型上架」与「Token Plan」两条记录线上的日期不同，例如 `happywan` 上架为 2026-12-07、Token Plan 上线为 2026-12-08；`decision-model` 上架记为 2026-11-25（锚点却为 `decision-model-release-0-2026-11-18`），Token Plan 上线为 2026-12-02。按量计费可用时间以模型上架记录为准，套餐内可抵扣时间以 Token Plan 记录为准。

## Token Plan 关键变更

- 模型范围：`qwen4-max`（2026-11-16）、`glm-5.4`（2026-12-04）、`decision-model`（2026-12-02）、`happywan`（2026-12-08）个人版与团队版均支持；`Kimi K3.1 Pro`（2026-12-08）仅团队版；`deepseek-v4.1-flash-1017`、`wan3.0-video` 见个人版模型表。
- 工具接入：语音识别 `qwen-audio-3.0-asr-flash`（本地音频或音频 URL）、实时语音对话 `qwen-audio-3.0-realtime-plus`（由 Agent 工具创建并运行语音客户端）。
- 计费与权益：2026-11-09 个人版四档套餐额度上调、Pro 套餐降价；2026-09-09 起 Standard/Pro 附赠 Harness 权益（AgentStudio 工具月度免费额度与后付费折扣，不占用套餐 Credits）；团队版新增跨坐席共享 Credits 弹性用量包（2026-06-30）。

> **注意**：`qwen4-max-preview` 已于 2026-11-25 10:00（UTC+8）下线，但 [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) 中仍保留其条目。原模型 ID 仍可调用并自动路由至 `qwen4-max`，Credits 抵扣与用量统计按 `qwen4-max` 计算，预览期折扣（低至 2 折、个人版夜间再 4 折）不再适用，费用可能上升。建议直接把配置中的模型 ID 改为 `qwen4-max`。

## 关键参数与接口行为

| 变更 | 参数 / 字段 | 说明 |
| --- | --- | --- |
| `max_tokens` 语义对齐 OpenAI（2026-11-02） | `max_tokens`、`max_completion_tokens`、`thinking_budget` | 自 `qwen4-max-preview` / `qwen4-max` 起，Qwen 新模型的 `max_tokens` 等效 `max_completion_tokens`，限制「思考 + 回答」总 Token；此前存量模型行为不变。详见 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) |
| Responses API 异步调用（2026-06-01） | `background=true` | 提交长耗时任务后轮询结果 |
| 异步任务事件推送（2026-04-23） | EventBridge HTTP 回调 / RocketMQ | 任务完成主动推送，替代轮询 |
| Agents API Automations（2026-12-09） | 定时触发规则；CRUD + 暂停/恢复 + 运行记录 | 每个创建者 UID 在全部工作空间合计默认最多 1,000 个生效 Automation |
| Agents API 结构化输出与缓存（2026-12-09） | Session：`prompt_cache_options`、`metadata`；Agent：`json_schema`、`metadata` | Turn 新增 `queued` 状态，可在执行前通过列表/详情/SSE 读取 |
| Managed Agent 用量事件（2026-12-04） | `session_status.turn_usage` | 含起止时间、时长、步骤数，按模型与工具类型分组 |
| 沙箱持久化（2026-11-08） | 创建 Session 的 `sandbox`；Get Session 的 `usage.sandbox` | 默认关闭，快照默认保留 3 天，可设 1–30 天，按快照存在时长计费 |
| OAuth 凭据托管（2026-12-07） | Credential `env_oauth`；`auth.expires_at`、`auth.refresh.expires_at` | 对应模式下必填；Token/Secret 仅写入时传入，响应不返回明文 |
| 智能模式路由（2026-10-08） | `model.id` = `auto` / `performance` / `balanced` / `economy` | 四档自动路由 |
| 会话级覆盖（2026-10-14） | `agent`、`mcp_configs` | 覆盖系统提示词、工具、MCP Server、技能，并注入 MCP 自定义请求头 |
| 知识检索过滤（2026-12-02） | `kb_search_configs`、`entity_id` | 按知识库与文档标签过滤；记忆库每应用最多 8 个 |
| 模版文件挂载（2026-10-22） | `mntConfig.mountPath` | 必须以 `/home/user/workspace/uploads/` 开头，最多 5 个文件 |

其他平台能力：模型调优支持视觉理解（2026-01-22）、视频生成（2026-01-21）、图像生成（2026-05-28）、0 代码安全合规强化（2026-05-04）、强化学习训练（2026-05-31，邀约制）；模型压缩模块上线（2026-05-25）；模型导入 API 与临时 API Key（2026-06-03）；PTU 长输入与前缀缓存（2026-06-15）；新增美国、德国、日本地域（2026-06-12）。详见 [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md)。

## 使用方式

1. **确认模型可用地域**：模型上架记录按地域和服务部署范围分栏，部分模型标注「服务部署范围：中国内地」，跨地域调用前先核对。
2. **接入客户端/编程工具**：Codex（2026-06-24）、Kilo CLI（2026-02-22，支持 Token Plan / Coding Plan / 按量计费三种接入方式）。
3. **Agent 侧升级**：Sandbox 已更名为 Harness Agent（2026-11-23），能力、控制台入口路径、API 与计费方式不变；新增 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 四种全托管运行时模版。Git 仓库挂载（2026-11-30）需开启沙箱持久化，并可通过更新凭据接口轮换访问令牌。
4. **控制台入口迁移**：TPM 预留 → 吞吐预留、模型部署 → 专属部署、应用管理 → Flow Agent、企业知识库/知识库 → Knowledge > 知识管理、应用评测 → Evolution。原「监控告警」拆分为模型监控与模型告警。对照表见 [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md)。

## 模型下线机制

通知提前量：正式版不晚于 EoS 前 3 个月，预览版不晚于 EoS 前 14 天；通过官网公告、邮件、短信、站内信通知，近 3 个月调用过该模型的账号会额外触达。

| 服务形态 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- |
| 模型 API（公池按量付费） | T+30 天 | — | T+3 个月 |
| 吞吐预留（PTU / TPM 预留） | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 | T+3 个月 | — | T+6 个月 |
| 专属部署 | T+3 个月 | T+4 个月 | T+6 个月 |

- 自启动下线日起停止新用户接入，并逐步下调 QPM/TPM；已扩容的模型先恢复默认限流再缩减，期间 API 与控制台功能仍可正常使用。
- 预览版 EoS 为启动下线后 14 天，不涉及停止新购。
- 除另有注明外模型在所有地域下线；同一型号同地域多份公告时，以最新公告日期为准。下线可能暂停、延期或中止，公告更新会附「变更说明」。

近期计划：`decision-model-preview` 2026-12-14 下线；`qwen3.5-plus` 系列与 `qwen3.5-397b-a17b` 2027-01-19 10:00 下线（2026-11-18 停止新购）；2027-03-01 大批历史模型下线（2026-12-30 停止新购），含 `qwen-plus`、`qwen-flash`、`qwen-max`、`qwen-long`、`glm-5`、`kimi-k2.5`、`MiniMax-M2.5`、`text-embedding-v1/v2`、`wan2.x` / `wanx*` 系列等；`qwen3.6-flash`、`wan2.6-i2v` 仅在美东（弗吉尼亚）的美国部署模式下线。

## 限制和注意事项

- **输出预算收紧**：升级到 `qwen4-max` 及之后的 Qwen 新模型时，开启思考会占用同一输出预算，原先按「仅最终回答」估算的 `max_tokens` 需重新评估，否则可能出现回答被截断。
- **下线后调用失败**：EoS 后按量付费 API 调用直接失败，依赖该模型的应用无法返回结果；控制台功能与文档同步下线、数据清理。仅在公告明确说明时原 ID 才会路由到替代模型。
- **套餐与地域绑定**：下线公告若涵盖 Coding Plan / Token Plan，套餐内对应型号会在公告指定的地域与时间停止推理。
- **额外计费项**：Wiki 抽取模型按实际输入/输出 Token 独立计费，不含在知识库规格费用或免费额度内；沙箱持久化按快照存在时长计费；`vidu-i2.5-*` 图像模型按输入/输出 Token 积分计费。
- **功能移除**：新版控制台不再提供「限流提额」入口，旧链接跳转到模型广场；UI 设计器直接跳转魔笔编辑界面，不再提供列表功能。
- **图谱不参与检索**：知识库 Wiki Page 构建独立索引参与召回，本体知识图谱数据仅用于浏览与关系展示。

> **注意**：`qwen-plus`、`qwen-flash` 已列入 2027-03-01 下线清单，而模型部署 API 在 2026-01-23 新增了这两个模型的预置部署与按模型单元（MU）时长计费。新建长周期部署前应结合 [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) 中的 PTU / 专属部署停止服务节点评估生命周期。

> **注意**：`decision-model-preview` 将于 2026-12-14 下线，而稳定版 `decision-model` 已在 2026-11/12 上架并接入 Token Plan。仍在使用 preview ID 的调用需切换到稳定版，两者计费与能力口径以稳定版文档为准。

**建议的跟进动作**：在模型监控页面核对账号是否正在调用待下线模型；先验证替代模型的业务效果再切换；对 API 语义变更（如 `max_tokens`）在预发环境回归后再上线。

## 来源文档

- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)
- [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) · [官网](https://help.aliyun.com/zh/model-studio/console-navigation-changes)


