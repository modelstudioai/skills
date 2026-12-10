# agent development official application tingwu agent

通义听悟 Agent 是阿里云百炼平台上的一组官方应用，融合语音识别（ASR）与千问大模型能力，面向汽车销售、通用客服质检、工业生产指令、会议纪要等垂直场景提供音视频智能分析。开发者通过控制台创建并发布应用后，使用 DashScope HTTP/WebSocket API 或 Java/Python SDK 接入，按录音时长或文本调用次数计费。本文汇总各子 Agent 的模型标识、关键参数、调用方式与限制，便于快速集成。

## 子 Agent 一览与模型标识

所有离线类 Agent 共用同一 HTTP 接入地址，通过请求体中的 `model` 字段区分业务类型：

| 子 Agent | model 取值 | 核心能力 | 参考文档 |
| --- | --- | --- | --- |
| 汽车销售服务洞察 | `tingwu-automotive-service-insights` | 电话邀约/门店接待/试乘试驾全流程服务质检，汽车领域 ASR + SFT 洞察模型 | [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md) |
| 购车客户画像 | `tingwu-automotive-customer-profile` | 基于 ccai-pro 模型生成客户关注点画像、线索评分、试驾意向评分 | [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) |
| 通用服务洞察 | `tingwu-service-insights` | 电销、地推、客服、工单等通用场景质检 | [CreateTask - 创建通用服务洞察任务](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-service-insights/tingwu-service-insights-api/tingwu-automotive-service-insights-api-create-task.md) |
| 工业生产指令转写 | `tingwu-industrial-instruction` | 高噪环境下专业术语指令识别与纠错，WebSocket 实时接口 | [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) |
| 智能纪要 | `tingwu-meeting` | 实时/离线会议转写、章节速览、摘要、思维导图、PPT 提取、翻译 | [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) |

### 可选转写模型（音频输入时）

服务洞察类与购车画像 Agent 在控制台可选择以下 ASR 模型（详见[使用指南](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md)）：

- **汽车领域模型**（中/英/粤）
- **paraformer-v2**（中/英/日/韩/粤）
- **paraformer-8k-v2**（中文，适合 8k 电话录音）
- **教育领域模型**（中/英）

音频类型分为「电话录音或 16K 及以上单声道」和「16K 及以上多声道（车载设备录制）」两类。工业指令转写目前仅支持一句话识别及翻译 V1.0 模型（最长 60s 音频），采样率固定 16000Hz。

## 使用流程

标准接入路径为：**开通服务 → 创建应用 → 调试配置 → 发布应用 → API/SDK 调用**。

1. **开通服务**：一次开通即可使用全系听悟 Agent。
2. **创建应用并获取 appId**：在百炼控制台对应 Agent 页面创建应用；工业指令转写和智能纪要最多可创建 100 个应用。
3. **调试与发布**：控制台在线体验效果，确认满足预期后必须**发布应用**，否则 API 调用会返回 `Agent.AppNotPublished` 错误。界面化配置在发布后才对 API 生效。
4. **鉴权**：使用百炼 API Key（建议配置到环境变量，勿硬编码）。临时访问场景可使用有效期 60 秒的临时鉴权 Token 替换 API Key。RAM 子账号需同时在 RAM 控制台授予 `AliyunTingwuFullAccess` 权限，并在百炼控制台完成用户授权，参见 [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md)。

### 内容来源（三选一，互斥）

- `input.fileUrl`：音视频文件的 OSS URL。支持 mp3/wav/m4a/wma/aac/ogg/amr/flac/aiff 音频及 mp4/wmv/mkv/avi 等视频格式，单文件不超过 **6GB**。
- `input.text`：直接传入对话文本，节省转写费用。每行须为 `${发言人名称}: ${发言人内容}` 格式。
- `input.dataId`：复用历史已完成转写任务的 TaskID，避免重复转写计费。

> **注意**：汽车销售服务洞察与通用服务洞察的使用指南要求 dataId 来自"当前应用"的历史任务，而购车客户画像允许引用任意听悟 Agent 的历史转写任务。同时错误码表明确：来自百炼控制台提交的 dataId 不允许 SDK 调用（`Agent.InputInvalidDataId`），且 dataId 必须与账号、appId、model 匹配，跨用会触发越权或不匹配错误。

## HTTP API 关键参数

离线任务统一采用异步模式：`CreateTask` 提交任务返回 `dataId`，再用 `GetTask` 轮询结果。

```http
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
Authorization: Bearer {api-key}
Content-Type: application/json
```

CreateTask 主要参数（以[CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md)为准）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 业务类型标识，见上表 |
| `input.appId` | string | 是 | 控制台应用配置页获取 |
| `input.task` | string | 是 | 任务类型；查询时固定为 `getTask` |
| `input.fileUrl` / `input.text` / `input.dataId` | string | 三选一 | 内容来源 |

GetTask 返回的 `output.status`：`0` 成功、`1` 进行中、`2` 失败（失败时查看 `output.errorCode` / `output.errorMessage`，如 `TSC.FileError`）。完整错误码见 [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md)。

### 异步结果的两种获取方式

除主动轮询 GetTask 外，还可配置回调通知（HTTP 回调或阿里云 EventBridge），参见[通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)。注意：

- 仅 SDK/API 提交的任务触发回调，控制台提交的任务不触发；
- 两种回调方式的 `data` 字段结构与通知节奏一致；
- 使用 EventBridge 需先开通并授权。

## WebSocket 实时接口

工业指令转写与实时会议纪要通过 WebSocket 流式传输音频：

```http
wss://dashscope.aliyuncs.com/api-ws/v1/inference
Authorization: Bearer {api-key}
Upgrade: websocket
Connection: Upgrade
```

交互指令为 `run-task`（开始）与 `finish-task`（结束），均以 Text Frame 发送 JSON，必须严格遵循文档时序图，否则可能运行失败。实时关键参数：

| 参数 | 说明 |
| --- | --- |
| `appId` | 必填，应用 ID |
| `format` | 必填，pcm/wav/mp3/opus/speex/aac/amr；opus/speex 需 ogg 封装，wav 需 pcm 编码 |
| `sampleRate` | 仅支持 16000Hz |
| `maxEndSilence` | 最大静音时长（ms），超时判定一句话结束 |
| `terminology` | 纠正指令集 ID（工业场景） |

**实时会议纪要流程**：CreateTask（`input.type=realtime`）创建会议获取 dataId → WebSocket 流式识别 → 断开连接可暂停会议，dataId 有效期 **24 小时**内可重连恢复 → 会议结束后**必须主动再次调用 CreateTask** 创建纪要分析任务（系统不会自动生成）→ GetTask 获取纪要结果。

### 工业指令集限制

- 每个指令集最多 1000 行，每条指令 2–30 字符，仅支持中文、英文、数字，不支持符号；
- 最多添加 10 个指令集，在所有工业指令转写应用间共享；
- 上传格式：.xlsx / .xls / .csv / .txt。

## SDK 与前端示例

服务端 SDK 基于 DashScope SDK 封装（详见 [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md)目录下的分语言文档）：

| SDK | 最低版本要求 | 入口 |
| --- | --- | --- |
| Java（离线） | DashScope ≥ 2.21.1 | `TingWuParam` / call |
| Java（实时） | DashScope ≥ 2.21.7 | `TingWuRealtimeParam` / `TingWuRealtime` |
| Python（离线） | DashScope ≥ 1.24.1，Python ≥ 3.9 | `TingWu.call(model, user_defined_input, ...)` |
| Python（实时） | DashScope ≥ 1.24.4 | `TingWuRealtime` + `TingWuRealtimeCallback` |

智能纪要另提供开源 JS SDK 用于快速搭建前端 Demo（文件上传转写、麦克风实时录音、纪要二次 AI 分析），参见[智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md)。注意其依赖包未发布到公共 npm 仓库，二次开发或发布需自行重命名包名；实时录音需浏览器麦克风授权。

## 计费要点

| Agent | 音频处理 | 纯文本处理 |
| --- | --- | --- |
| 汽车销售服务洞察 / 通用服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 购车客户画像 | 转写 0.6 元/小时 + 线索/意向评分 0.064 元/小时 + 详细关注点分析 0.13 元/小时 | 评分类 0.95 元/千次；详细分析 1.9 元/千次 |
| 工业生产指令转写 | —（按次计） | 1.9 元/千次 |
| 智能纪要 | ASR 0.6 元/小时；大模型各能力（摘要/关键词/章节速览等）每项 0.064 元/小时叠加计费；PPT 多模态 0.64 元/小时；实时翻译 4 元/小时、离线翻译 0.5 元/小时 | 0.95 元/千次 |

计费口径：音频按账号下录音总时长汇总、精确到秒折算；文本每 150 tokens 计 1 次，不足 150 也计 1 次（400 tokens = 3 次）。

### 特惠 ASR 资源包

可购买 Paraformer-v2 / Paraformer-realtime-v2 定制版转写资源包抵扣时长（0.028–0.6 元/小时不等），详见[特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)。限制：

- 仅可抵扣汽车销售服务洞察、购车客户画像、通用服务洞察、智能纪要四个 Agent 的转写时长，**不能抵扣工业语音指令的转写次数**；
- 有效期三个月，不支持退款；支持热词但无法效果调优，建议先购 350 小时验证效果；
- 离线转写走 Batch 方式，**24 小时内返回结果**；
- 需在项目详情中勾选"使用特惠转写资源包"方可生效。

> **注意**：特惠资源包价格表中存在疑似排版错误——2,000,000 小时档单价（0.03990 元/小时）高于 1,500,000 小时档（0.03520 元/小时），不符合量大价优规律；4,500,000 与 9,000,000 小时档总价写作"15,1200 元 / 25,2000 元"，按单价推算应为 151,200 元 / 252,000 元。购买前请以售卖页实际价格为准。

## 常见错误与排查

| 错误码 | 含义与处理 |
| --- | --- |
| `BIL.UserArrears` | 账号欠费，充值后重试 |
| `BIL.ServiceNotActivate` | 未开通听悟 Agent 服务 |
| `Agent.AppNotPublished` | 应用未发布，先在控制台发布 |
| `Agent.ModelNotCompatibleWithAppId` | model 与 appId 不匹配 |
| `Agent.InputTextFormatError` | 文本未按 `发言人: 内容` 逐行格式 |
| `Agent.InputDataIdSSRF` / `Agent.InputDataIdNotMatchAppOrModel` | dataId 越权或与账号/应用/模型不匹配 |
| `Agent.InputInvalidDataId` | 引用了控制台创建的 dataId，SDK 不允许调用 |
| `VerifyFailed` | 回调 URL 验证失败，检查 HTTP 回调服务 |

## 来源文档

- [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tingwu-agent)
- [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-ram-agent)
- [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/purchase-and-use-discount-asr)
- [汽车销售服务洞察](../../raw/_short/tingwu-automotive-service-insights-94d0acc8e49a880f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights)
- [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-overview)
- [使用指南](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-guidelines)
- [业务流程](../../raw/_short/tingwu-automotive-service-insights-process-6b48f7163c15b3c4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-process)
- [API参考](../../raw/_short/tingwu-automotive-service-insights-api-86d5370ec77024c9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api)
- [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-create-task)
- [GetTask - 查询汽车销售服务洞察任务状态和结果](../../raw/_short/tingwu-automotive-service-insights-api-get-task-67ae4401f0d3ed1a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-get-task)
- [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md) · [官网](https://help.aliyun.com/zh/model-studio/product-introduction-2)
- [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-overview)
- [使用指南](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-guidelines)
- [业务流程](../../raw/_short/tingwu-automotive-customer-profile-process-7e2c6dcbe4b56a41.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-process)
- [API参考](../../raw/_short/tingwu-automotive-customer-profile-api-9e1f3b05a5915147.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api)
- [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-create-task)
- [GetTask - 查询购车客户画像任务状态和结果](../../raw/_short/tingwu-automotive-customer-profile-api-get-task-449bd77e22d5dfa9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-get-task)
- [通用服务洞察](../../raw/_short/tingwu-service-insights-658fd09d5945f4bb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights)
- [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-overview)
- [使用指南](../../raw/_short/tingwu-service-insights-guidelines-735725645b24ed82.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-guidelines)
- [业务流程](../../raw/_short/tingwu-service-insights-process-25e2f0065e5f77fd.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-process)
- [API参考](../../raw/_short/tingwu-service-insights-api-b25dc9a7a1218e0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api)
- [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-create-task)
- [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction)
- [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-get-task)
- [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-overview)
- [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-guidelines)
- [业务流程](../../raw/_short/tingwu-industrial-instruction-process-15964a505b13c244.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-process)
- [API参考](../../raw/_short/tingwu-industrial-instruction-api-99711776ad62e866.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api)
- [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api-websocket)
- [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting)
- [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview)
- [使用指南](../../raw/_short/tingwu-meeting-summary-guidelines-d549decfef766374.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-guidelines)
- [业务流程](../../raw/_short/tingwu-meeting-summary-process-861ccc8ce52c4e4e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-process)
- [API参考](../../raw/_short/tingwu-meeting-api-10399fd8fe3602ba.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api)
- [离线会议](../../raw/_short/tingwu-meeting-offline-api-usage-efc58e23392b0c0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-usage)
- [CreateTask - 创建离线会议纪要任务](../../raw/_short/tingwu-meeting-offline-api-create-task-02e8870239b7a8b2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-create-task)
- [GetTask - 获取离线会议纪要任务结果](../../raw/_short/tingwu-meeting-offline-api-get-task-ef55d4def8d24682.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-get-task)
- [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-create-task)
- [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-usage)
- [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile)
- [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-websocket)
- [GetTask - 查询实时会议纪要生成任务状态和结果](../../raw/_short/tingwu-meeting-api-get-task-b1c792d0c6f92109.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-get-task)
- [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) · [官网](https://help.aliyun.com/zh/model-studio/open-source-js-sdk)
- [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk)
- [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java)
- [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java-realtime)
- [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python)
- [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-async-get-task-result)
- [最佳实践](../../raw/_short/tingwu-agent-best-practices-502511aa58255e97.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-best-practices)
- [听悟 Agent 常见问题](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-faq)
- [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-error-information-query)
- [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python-realtime)


