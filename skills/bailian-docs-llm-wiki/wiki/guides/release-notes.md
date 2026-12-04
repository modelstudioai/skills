# release notes

本页汇总百炼平台的模型上架/下线、平台功能、Agent 模块与 API 兼容性变更，面向需要跟踪版本差异的开发者。原始记录分散在多篇按日期倒序排列的更新日志中，本页按主题重组关键信息，并标注跨文档不一致之处。完整逐日条目请查阅各原始文档。

## 一、发布记录的组成

| 记录 | 覆盖范围 |
| --- | --- |
| [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) | 按地域与服务部署范围的模型上架、能力说明 |
| [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) | 下线节点、通知机制、计划下线与已下线清单 |
| [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) | 调优、部署、评测、观测、API 目录等平台侧变更 |
| [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) | Managed Agent、知识库、Harness Agent、Evolution、Security |
| [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) | 套餐模型支持、工具接入、计费权益调整 |
| [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) | 请求参数、响应结构与接口行为的不兼容调整 |

## 二、近期上架的模型

### 文本生成 / 多模态理解

| 上架日期 | 模型 ID | 关键规格 |
| --- | --- | --- |
| 2026-12-04 | `MiniMax/MiniMax-M4` | 2.74T 总参 / 66B 激活，1M 上下文，思考常开、五档深度，结构化输出 |
| 2026-12-04 | `qwen4-35b-a3b` | 稀疏 MoE，35B 总参 / ~3B 激活，1M 上下文（中国内地部署） |
| 2026-12-02 | `ZHIPU/GLM-5.4` | Loop Transformer，1M 上下文 / 128K 输出，图像·视频·文件输入 |
| 2026-11-23 | `Xing/Xing4.1-Preview` | 285B / 17B 激活，1M 上下文，昇腾算力训练 |
| 2026-11-19 | `kimi-k3.1-pro-prime` | K3.1-Pro 的 Prime 高速模式，能力与限制同原版 |
| 2026-11-16 | `qwen4-max` | 旗舰多模态，联网搜索、工具调用、结构化输出，兼容 OpenAI / Anthropic API |
| 2026-11-05 | `kimi-k3.1-pro` | 3T 级开放权重，1M 上下文 |
| 2026-10-29 | `antdigital/Ling-3.1-flash` | ~560B / 25B 激活，1M 上下文，仅文本输入，默认开启思考 |
| 2026-10-17 | `deepseek-v4.1-flash-1017` | 552B MoE，1M 上下文 / 384K 输出，原生视觉理解 |

三方直供版本（如 `kimi/kimi-k3.1-pro-highspeed`、`vanchin/deepseek-v4.1-flash-1017`、`xiaomi/mimo-v2.6-pro-ultraspeed`）与平台自营同名模型是**不同的模型 ID**，计费和限流独立，切换时需同时改 ID 与鉴权配置。

### 语音与实时交互

- `qwen-audio-3.1-live`（2026-11-23）：实时语音对话，后台任务执行期间前台仍可交谈并播报结果。
- `qwen-audio-3.1-captioner`（2026-11-23）：音频全要素转写，含说话人、时间戳、环境音分离。
- `qwen-audio-3.1-realtime-flash`（2026-10-27）：双工对话，262,144 Token 上下文，支持工具调用、联网搜索、声音复刻。
- `qwen-audio-3.1-tts-plus` / `tts-next`：前者侧重高音质与细粒度标签控制，后者为统一 Audiogen（人声 + 音效 + 环境音一次生成）。
- ASR 四件套：`asr-flash`（短语音）、`asr-flash-streaming`（实时流）、`asr-flash-message`（语音消息/输入法）、`asr-flash-filetrans`（文件转写）。

### 图片 / 视频 / 3D

- 图片：`kling/kling-v4-image-generation`（2K/4K/8K）、`kling-v4-long-image-generation`（详情页长图）、`vidu/vidu-i2.5-fos_reference2image`、`vidu-i2.5-solis_reference2image`、`qwen-image-2.1-pro` / `-turbo`（原生透明 RGBA、最多 10 张参考图）。
- 视频：`vidu/viduq4-preview_img2video` 与 `_reference2video`（3–16 秒，最高 4K，参考图 1–15 张）、`pixverse/pixverse-v6-max-t2v` / `-it2v`（最长 15 秒，360P–1080P，支持有声）。
- 3D：Tripo 系列覆盖 Splat 生成、贴图、分割、补全、重拓扑、格式转换、绑骨与动画重定向。

### 决策模型

`decision-model`（2026-11-25 正式版）面向高频业务判断，并行完成分类、是非判断与评分，返回概率分布与置信度，适用于工单分流、内容审核、智能体路由。

> **注意**：[模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) 中 decision-model 条目的锚点为 `decision-model-release-0-2026-11-18`，但正文标题日期为 2026-11-25；预览版 `decision-model-preview` 于 2026-09-24 上架、2026-12-14 下线。以正文日期与下线公告为准，不要依赖锚点推断时间。

## 三、模型下线机制与迁移

### 关键节点

| 服务形态 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- |
| 模型 API（公池按量付费） | T+30 天 | — | T+3 个月 |
| PTU / TPM 预留 | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 / 专属部署 | T+3 个月 | T+4 个月（专属） | T+6 个月 |

- 正式版模型不晚于 EoS 前 3 个月通知；预览版不晚于 EoS 前 14 天，且预览版无「停止新购」阶段。
- 自启动下线之日起即停止新用户接入，并逐步下调 QPM/TPM；已扩容的模型先恢复默认限流再缩减。
- 除另有注明外，模型在所有地域同步下线。

### 待处理的下线批次

| 停止服务日期 | 代表模型 |
| --- | --- |
| 2026-12-14 | `decision-model-preview` |
| 2027-01-19 10:00 | `qwen3.5-plus` 系列快照、`qwen3.5-397b-a17b`（2026-11-18 已停止新购） |
| 2027-03-01 | `qwen-plus` / `qwen-max` / `qwen-flash` / `qwen-long`、`text-embedding-v1/v2`、`wan2.x` 与 `wanx*` 大批历史模型、全部 `sambert-*` 音色等（2026-12-30 停止新购） |

### 迁移操作建议

1. 在控制台「模型监控」页确认账号是否仍在调用待下线模型。
2. 先验证替代模型的业务效果，再切换模型 ID。
3. 检查吞吐预留、专属部署、LoRA 部署等关联资源——它们的停服时间晚于 API，但仍需单独排期。

> **注意**：`qwen4-max-preview` 属于「升级式下线」而非普通下线：2026-11-25 10:00（UTC+8）后原 ID 仍可调用，请求自动路由至 `qwen4-max`，Credits 抵扣与用量统计按 `qwen4-max` 计算，预览期折扣（低至 2 折、个人版夜间再 4 折）不再适用，实际费用可能上升。建议显式改为 `qwen4-max`。同类情况还有 `qwen3.8-max-preview` → `qwen3.8-max`（2026-08-05）。

## 四、API 兼容性变更

### max_tokens 语义调整（2026-11-02）

涉及 OpenAI Chat Completions API 与 DashScope API：

- **升级前**：`max_tokens` 的限制范围随模型和 `thinking_budget` 而异，可能只覆盖最终回答，也可能覆盖思考 + 回答。
- **升级后**：自 `qwen4-max-preview` / `qwen4-max` 起，Qwen 系列新模型的 `max_tokens` 等效于 `max_completion_tokens`，限制**思考内容与最终回答的 Token 总量**。开启思考时思考占用同一输出预算。
- `qwen4-max-preview` 之前的存量模型行为不变。

迁移提示：从旧模型切到 Qwen4 系列时，若沿用原来的 `max_tokens` 值，开启思考后可用于最终回答的预算会被压缩，需相应上调或改用 `max_completion_tokens` 显式表达意图。详见 [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)。

### 其他接口层变更

- Responses API 新增异步调用：`background=true` 提交长耗时任务后轮询结果（2026-06-01）。
- 异步任务支持 EventBridge HTTP 回调与 RocketMQ 推送，免轮询（2026-04-23）。
- 文本生成 API 入口聚合四类接口，新增 OpenAI Responses 与 Anthropic Messages 分类（2026-05-15）。
- 模型导入 API 上线，覆盖导入任务与自定义模型对象（2026-06-03）；同期新增临时 API Key 生成文档，用于不可信环境。
- API Key 加密存储与业务空间专属推理 API 域名升级（2026-06-29 公告）。

## 五、平台功能更新要点

**调优与部署**

- 调优支持的模型类型逐步扩展：视觉理解 VL（2026-01-22）、视频生成（2026-01-21）、图像生成（2026-05-28）；新增 0 代码安全合规强化（2026-05-04）与强化学习 RL 训练（2026-05-31，邀约制）。
- 模型压缩模块上线（2026-05-25），量化降低部署成本。
- 部署新增按模型单元（MU）时长计费（2025-10-24），API 部署支持预置模型（2026-01-23）；PTU 新增长输入与前缀缓存（2026-06-15）。

**评测与观测**

- 模型评测排行榜与综合评测（2025-12-15 / 2026-06-09），支持 BLEU_4、ROUGE 等方法及多种评估器。
- 模型推理日志查看（2025-11-06）、告警与通知（2025-06-05）、免费额度与用量看板（2025-12-22）。
- 免费额度用完即停（2025-07-29）：额度耗尽返回 `AllocationQuota.FreeTierOnly`，避免意外计费。

**地域与接入**

- 新增美国、德国、日本地域与服务部署范围（2026-06-12）。注意部分模型标注「服务部署范围：中国内地」，跨地域调用前先核对。
- 客户端接入新增 Kilo CLI（2026-02-22）、Codex（2026-06-24）。

## 六、Agent 侧变更要点

- **Managed Agent**：记忆库 Memory Store（2026-09-17）、定时任务（2026-09-20）、多模态用户消息与环境变量（2026-09-07）、Delta 增量事件流（2026-09-09）、智能模式路由 `auto`/`performance`/`balanced`/`economy`（2026-10-08）、会话级 Agent 配置覆盖与 MCP 请求头（2026-10-14）、沙箱持久化（2026-11-08，默认关闭，快照保留 1–30 天、默认 3 天，按时长计费）、Git 仓库挂载（2026-11-30，需开启沙箱持久化）。
- **内置工具变动**：新增 `web_search`（0.03 元/次）、`web_fetch`（限时免费）、`todo_write`；`download_file` 已下线，由 `mark_artifacts` 替代。
- **知识库**：旗舰版支持 Wiki 与本体知识图谱（2026-11-24）。Wiki Page 参与检索召回，图谱数据仅用于浏览；抽取模型可选 `qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`，按输入/输出 Token **独立计费**，不含在知识库规格费用或免费额度内。
- **Evolution / Security**：Prompt 优化、轨迹评测、多模态评测、告警管理陆续上线；Security 模块提供默认防护，高级防护 7 项策略限时免费。

> **注意**：Sandbox 已于 2026-11-23 更名为 **Harness Agent**，能力、控制台路径、API 与计费方式不变，但文档中仍并存「Sandbox 模版」「Harness 模版」两种称呼。新增 Harness 模版支持 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 四种全托管运行时。检索旧文档时两个名称都要覆盖。

## 七、Token Plan 相关变更

- 模型支持：`wan3.0-video`（2026-10-10）、`deepseek-v4.1-flash-1017`（2026-10-19）、`qwen4-max`（2026-11-16）、`GLM-5.4` 与 `decision-model`（2026-12-02），个人版与团队版均支持。
- 语音接入：`qwen-audio-3.0-asr-flash`（2026-10-29）、`qwen-audio-3.0-realtime-plus`（2026-10-22）。
- 计费权益：四档套餐额度上调、Pro 套餐降价（2026-11-09）；Standard 与 Pro 附赠 Harness 权益，覆盖 AgentStudio 工具月度免费额度与后付费折扣，**不占用套餐 Credits**（2026-09-09）；团队版共享用量包可跨坐席抵扣超额（2026-06-30）。

> **注意**：Token Plan 接入的语音模型为 `qwen-audio-3.0-*` 系列，而平台主线已上架 `qwen-audio-3.1-*`。两者不是同一代模型，套餐支持范围以 [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) 及个人版/团队版模型表为准，不要直接套用主线模型 ID。

## 八、使用建议

1. **锁定快照版本**：主线 ID（如 `qwen-plus`）会随迭代变化并进入下线清单，生产环境优先使用带日期后缀的快照 ID，并订阅下线公告。
2. **区分「下线」与「升级」**：升级式下线不会报错，但计费口径会变，需主动核对账单。
3. **跨代迁移必测三项**：输出预算语义（`max_tokens`）、思考模式默认值、上下文/输出上限。
4. **关注独立计费项**：Wiki 抽取、沙箱持久化快照、`web_search` 等均不含在套餐或规格费用内。

## 来源文档

- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)


