# release notes

本页汇总阿里云百炼平台的产品动态，覆盖模型上架与下线、Token Plan 权益变更、模型平台与 Agent 平台功能更新、API 兼容性调整及控制台导航变化。开发者可据此跟踪可用模型范围、接口行为变更和迁移时间点，及时调整调用配置。完整分类索引见[产品动态](../../raw/product-updates/release-notes.md)。

## 文档结构与查阅方式

| 主题 | 文档 | 适用场景 |
| --- | --- | --- |
| Token Plan 权益与模型支持 | [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) | 套餐额度、Credits 折扣、套餐内可用模型 |
| 模型上架清单（按地域） | [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) | 确认模型 ID、能力标签、部署范围 |
| 模型下线规则与清单 | [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) | EoM/EoS 节点、替代模型迁移 |
| 模型平台功能 | [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) | 调优、评测、部署、API 目录变更 |
| Agent 平台功能 | [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) | Agents API、Managed Agent、知识库、Evolution |
| API 行为变更 | [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) | 请求参数语义调整 |
| 控制台入口迁移 | [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) | 旧菜单找不到时的定位 |

## 近期上架的模型

以下为华北2（北京）地域记录，其他地域请以对应页签为准。

### 文本生成 / 多模态理解

| 日期 | 模型 ID | 关键能力与参数 |
| --- | --- | --- |
| 2026-12-04 | `MiniMax/MiniMax-M4` | 总参 2.74T、激活 66B；1M 上下文；文本/图片/视频输入；思考常开，五档深度；结构化输出 |
| 2026-12-04 | `qwen4-35b-a3b` | 稀疏 MoE，总参 35B、激活约 3B；1M 上下文；开源版本 |
| 2026-12-04 | `glm-5.4` / `ZHIPU/GLM-5.4` | Loop Transformer 架构；1M 上下文、128K 输出；视觉理解 |
| 2026-12-01 | `stepfun/step-5` | 1M 上下文；文本/图片/视频输入；面向编程与长程任务 |
| 2026-11-23 | `Xing/Xing4.1-Preview` | 总参 285B、激活 17B；1M 上下文；昇腾算力训练 |
| 2026-11-19 | `kimi-k3.1-pro-prime` | K3.1 Pro 的 Prime 模式，能力与限制同原版，输出更快 |
| 2026-11-16 | `qwen4-max` | 旗舰多模态；联网搜索、工具调用、结构化输出；兼容 OpenAI 与 Anthropic API |
| 2026-11-04 | `kimi-k3.1-pro` | 3T 级开放权重；1M 上下文；文本+图片输入 |
| 2026-10-29 | `antdigital/Ling-3.1-flash` | 约 560B 总参、激活约 25B；1M 上下文；仅文本输入，默认开启思考 |
| 2026-10-27 | `vanchin/deepseek-v4.1-flash-1017` | 原生视觉理解，优化推理速度与吞吐 |
| 2026-10-24 | `kimi/kimi-k3.1-pro-highspeed` | 直供高速版，输出速度约为原版 2–3 倍 |
| 2026-10-21 | `MiniMax/MiniMax-M3.1-Flash` | 约 170 tokens/s；1M 上下文；五档思考深度，思考常开 |

> **注意**：`glm-5.4`（2026-12-04）与 `ZHIPU/GLM-5.4`（2026-12-02）为两条独立上架记录，输入模态描述不一致——前者写"支持文本、图像输入，文本输出"，后者写"原生支持图像、视频与文件输入"。两者模型详情页不同，调用前请以目标模型 ID 的详情页为准。

### 语音与音频

- `qwen-audio-3.1-understanding`（2026-12-08）：语音识别 + 分角色转写 + 通用音频理解。
- `qwen-audio-3.1-live`（2026-11-23）：实时语音对话，后台任务执行期间前台仍可交谈并播报结果。
- `qwen-audio-3.1-captioner`（2026-11-23）：音频全要素转写与分离，含说话人、时间戳、环境音、音乐。
- `qwen-audio-3.1-realtime-flash`（2026-10-27）：双工语音对话，支持工具调用、联网搜索、声音复刻，上下文 262,144 Token。

### 视频 / 图片 / 3D

- `happywan`、`happywan-prime`（2026-12-07）：文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频延长；480P/720P/1080P，最长 45 秒。prime 为优速版，能力对齐标准版。
- `kling/kling-v4-image-generation`（2026-12-05）：文生图、参考图生图，单图或组图，2K/4K/8K。
- `kling/kling-v4-long-image-generation`（2026-12-05）：电商详情页与网页长图，1K/2K。
- `vidu/viduq4-preview_img2video`、`vidu/viduq4-preview_reference2video`（2026-12-03）：3–16 秒，最高 4K；参考生视频支持 1–15 张参考图。
- `vidu/vidu-i2.5-fos_reference2image`、`vidu/vidu-i2.5-solis_reference2image`（2026-12-02）：文生图、参考生图、图片编辑，自定义尺寸、多图、透明背景，按输入输出 Token 积分计费。
- `pixverse/pixverse-v6-max-t2v`、`-it2v`（2026-11-18）：最长 15 秒，有声视频，360P–1080P。
- Tripo 系列（2026-10-27）：`Tripo-ImageToSplat`、`Tripo-Texture`、`Tripo-Segmentation`、`Tripo-SmartSegmentation`、`Tripo-MeshCompletion`、`Tripo-Retopology`、`Tripo-ConvertFormat`、`Tripo-RigCheck`、`Tripo-AutoRig`、`Tripo-AnimationRetarget`，覆盖 3D 生成到绑骨动画的完整链路。

### 决策模型

`decision-model`（上架记录 2026-11-25）：面向高频业务判断的结构化决策，支持文本/图片/业务状态输入，并行完成分类、是非判断与评分，返回概率分布与置信度。适用于工单分流、内容审核、智能体路由、结果校验。

> **注意**：`decision-model` 在[模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md)中记为 2026-11-25 上架，而[Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md)记为 2026-12-02 上线 Token Plan。两者分别指平台上架与套餐接入，时间不同属正常，但引用时需区分口径。另注意 `decision-model-preview` 计划于 2026-12-14 下线，应使用稳定版 `decision-model`。

## Token Plan 相关变更

- **2026-12-08**：`Kimi K3.1 Pro` 上线团队版；`happywan` 上线个人版与团队版（视频生成，支持文本/图片/视频/音频输入）。
- **2026-12-04**：`GLM-5.4` 上线个人版与团队版。
- **2026-12-02**：`decision-model` 上线个人版与团队版，调用消耗 Credits。
- **2026-11-16**：`Qwen4-Max` 正式上线，个人版与团队版均支持。
- **2026-11-09**：个人版四档套餐额度上调，Pro 套餐目录价与官网折扣价下调。
- **2026-10-29 / 10-22**：分别接入 `qwen-audio-3.0-asr-flash`（语音识别）与 `qwen-audio-3.0-realtime-plus`（实时语音对话，由 Agent 工具创建并运行语音客户端）。
- **2026-10-19**：`deepseek-v4.1-flash-1017` 加入个人版，限时夜间五折。
- **2026-10-10**：个人版与团队版新增 `wan3.0-video`。
- **2026-09-09**：Standard 与 Pro 套餐附赠 Harness 权益，覆盖 AgentStudio 工具每月免费额度与后付费折扣，**不占用套餐 Credits**。

### Qwen4-Max-Preview 下线路径

预览期 2026-11-11 10:00 至 11-25 10:00（UTC+8），期间 Credits 低至 2 折，个人版 22:00–次日 08:00 再享 4 折。11-25 下线后：

- 原模型 ID `qwen4-max-preview` **仍可调用**，请求自动路由至 `qwen4-max`；
- Credits 抵扣与用量统计按 `qwen4-max` 计算；
- 预览期限时折扣失效，按 `qwen4-max` 标准价计费，**费用可能高于预览期**。

建议直接将配置中的模型 ID 改为 `qwen4-max`，避免账单口径混淆。

## API 兼容性变更（需重点关注）

2026-11-02 公告：`max_tokens` 行为对齐 OpenAI 最新协议，涉及 OpenAI Chat Completions API 与 DashScope API。

| | 行为 |
| --- | --- |
| 升级前 | 限制范围随模型及 `thinking_budget` 而异，可能仅含最终回答，也可能含思考+回答 |
| 升级后 | 自 `qwen4-max-preview` / `qwen4-max` 起，Qwen 系列新模型的 `max_tokens` 等效于 `max_completion_tokens`，限制**思考内容与最终回答的 Token 总量** |

要点：

- `max_completion_tokens` 含义不变；
- 开启思考时，思考内容占用同一输出预算，原先按"仅回答长度"设置的 `max_tokens` 可能导致回答被截断，迁移到新模型时需上调该值或改用 `thinking_budget` 控制思考长度；
- `qwen4-max-preview` 之前的存量模型行为不变。

详见[API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md)。

## 模型下线机制

### 关键节点

| 服务形态 | 对客通知 | 停止新购 | 停止续费 | 停止服务 |
| --- | --- | --- | --- | --- |
| 模型 API（公池按量付费） | T 日 | T+30 天 | — | T+3 个月 |
| 吞吐预留·高速（PTU） | T 日 | T+3 个月 | T+4 个月 | T+6 个月 |
| 吞吐预留·标速（TPM 预留） | T 日 | T+3 个月 | T+4 个月 | T+6 个月 |
| 模型训练（调优） | T 日 | T+30 天 | — | T+3 个月（停止部署） |
| LoRA 部署 | T 日 | T+3 个月 | — | T+6 个月 |
| 专属部署 | T 日 | T+3 个月 | T+4 个月 | T+6 个月 |

- **正式版**：不晚于 EoS 前 3 个月发布通知；启动下线后 30 天停止新购，3 个月停止服务。
- **预览版**：不晚于 EoS 前 14 天发布通知；不涉及停止新购，启动下线后 14 天停止服务。
- 自启动下线之日起停止新用户接入，并逐步缩减 QPM/TPM；已申请扩容的会先恢复至默认限流再缩减。此阶段 API 与控制台功能仍正常。
- 通知渠道：官网公告、邮件、短信、站内信；近 3 个月调用过待下线模型的账号会额外定向通知。
- 除另有注明外，模型在所有地域下线；同一型号同一地域有多份公告时，以最新公告日期为准。
- 下线可能暂停、延期或中止；公告更新会附"变更说明"。

### 计划下线（节选）

| 日期 | 模型 ID |
| --- | --- |
| 2026-12-14 | `decision-model-preview` |
| 2027-01-19 10:00 | `qwen3.5-plus`、`qwen3.5-plus-2026-02-15`、`qwen3.5-plus-2026-04-20`、`qwen3.5-397b-a17b`（2026-11-18 停止新购） |
| 2027-03-01 | 大批历史模型，含 `qwen-max`、`qwen-plus` 及其快照、`qwen-flash`、`qwen-long`、`glm-5`、`kimi-k2.5`、`MiniMax-M2.5`、`text-embedding-v1/v2`、`wan2.x` / `wanx*` 系列、`sambert-*` 全系列等（2026-12-30 停止新购） |

其中 `qwen3.6-flash`、`wan2.6-i2v` 的 2027-03-01 下线**仅限美东（弗吉尼亚）的美国部署模式**。完整清单见原文。

### 迁移操作建议

1. 前往控制台「模型监控」检查账号是否正在调用待下线模型；
2. 先用替代模型验证业务效果，再切换模型 ID；
3. 注意 PTU / 专属部署 / LoRA 的停服时间比 API 晚，需分别排期。

> **注意**：模型下线并不总意味着调用立即失败。如 `qwen4-max-preview` 的案例，公告可指定原 ID 请求路由到其他模型；Coding Plan / Token Plan 中的对应型号也仅在公告明确涵盖时才在指定地域和时间停服。请以具体公告为准，不要按下线日期一刀切判断可用性。

## 模型平台功能更新（节选）

- **2026-06-30**：团队版新增共享用量包，跨坐席共享 Credits 弹性用量，可抵扣超额用量。
- **2026-06-24**：新增 Codex 终端 AI 编程助手接入。
- **2026-06-15**：预置吞吐部署新增长输入与前缀缓存能力。
- **2026-06-12**：新增美国、德国、日本地域与服务部署范围。
- **2026-06-11**：Coding Plan 联网搜索 MCP 升级 Streamable HTTP 协议，前 2000 次免费。
- **2026-06-09**：模型评测新增排行榜（Leaderboard）管理入口与综合评测，支持 BLEU_4 等评分方法。
- **2026-06-05 / 06-03**：模型导入功能国际站上线（支持从 OSS 导入 LoRA 微调模型）；模型导入 API 上线，涵盖导入任务与自定义模型对象。
- **2026-06-03**：新增生成临时 API Key 文档，用于不可信环境避免永久 Key 泄露。
- **2026-06-01**：Responses API 新增异步调用，`background=true` 提交长耗时任务并轮询结果。
- **

## 来源文档

- [产品动态](../../raw/product-updates/release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/release-notes)
- [Token Plan 功能更新](../../raw/product-updates/release-notes/token-plan-product-updates.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-product-updates)
- [模型上架与更新](../../raw/product-updates/release-notes/newly-released-models.md) · [官网](https://help.aliyun.com/zh/model-studio/newly-released-models)
- [模型下线机制说明](../../raw/product-updates/release-notes/model-depreciation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-depreciation)
- [模型平台功能更新](../../raw/product-updates/release-notes/model-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/model-release-notes)
- [Agent 平台功能更新](../../raw/product-updates/release-notes/application-release-notes.md) · [官网](https://help.aliyun.com/zh/model-studio/application-release-notes)
- [API 兼容性升级](../../raw/product-updates/release-notes/api-compatibility-upgrade-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/api-compatibility-upgrade-notice)
- [新版与旧版控制台导航对照](../../raw/product-updates/release-notes/console-navigation-changes.md) · [官网](https://help.aliyun.com/zh/model-studio/console-navigation-changes)


