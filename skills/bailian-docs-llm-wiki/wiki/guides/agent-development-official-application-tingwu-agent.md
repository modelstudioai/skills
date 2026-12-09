# agent development official application tingwu agent

通义听悟 Agent 是阿里云百炼平台上的一组官方应用，融合语音识别（ASR）与千问大模型能力，面向汽车销售、通用客服质检、工业生产指令、会议纪要等垂直场景提供音视频智能分析。开发者通过控制台创建并发布应用后，使用 DashScope HTTP API 或 WebSocket 协议接入，也可借助 Java/Python SDK 快速集成。本文汇总各子 Agent 的模型标识、关键参数、调用方式与计费限制，供开发参考。

## 支持的子 Agent 与模型标识

平台目前提供五个子 Agent，每个对应一个固定的 `model` 值（详见 [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md)）：

| 子 Agent | model 值 | 核心能力 | 洞察模型 |
| --- | --- | --- | --- |
| 汽车销售服务洞察 | `tingwu-automotive-service-insights` | 电话邀约/门店接待/试驾全流程服务质检 | 汽车领域 ASR + SFT 洞察模型 |
| 购车客户画像 | `tingwu-automotive-customer-profile` | 车型配置、用车成本、竞品反馈等客户关注点画像 | ccai-pro |
| 通用服务洞察 | `tingwu-service-insights` | 电销、客服、工单等通用场景质检 | 通用 ASR + SFT 洞察模型 |
| 工业生产指令转写 | `tingwu-industrial-instruction` | 高噪环境专业术语指令修正 | 一句话识别及翻译 V1.0（≤60s） |
| 智能纪要 | `tingwu-meeting` | 章节速览、摘要、待办、思维导图、PPT 提取、口语书面化、自定义 [prompt](prompt.md) | ASR + 大模型 |

### 可选转写模型（音频输入时）

服务洞察类与智能纪要支持以下 ASR 模型：

- **汽车领域模型**（中英粤）
- **paraformer-v2**（中英日韩粤）
- **paraformer-8k-v2**（中文，适配电话 8k）
- **教育领域模型**（中英）

音频类型分为「电话录音 / 16K 及以上单声道」和「16K 及以上多声道（车载设备录制）」两类。工业指令转写仅支持 16000Hz 采样率。

## 关键参数

### HTTP 任务接口（CreateTask / GetTask）

除工业指令转写外，其余 Agent 均使用统一的异步任务接口，参见 [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md)。

- **接入地址**：`https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`
- **请求方式**：POST
- **请求头**：`Authorization: Bearer {api-key}`、`Content-Type: application/json`

核心请求参数：

| 参数 | 说明 |
| --- | --- |
| `model` | 业务类型，取上表固定值 |
| `input.appId` | 应用 ID，控制台应用配置页获取（必填） |
| `input.task` | 任务类型；查询结果时固定为 `getTask` |
| `input.fileUrl` / `input.text` / `input.dataId` | **三选一互斥**：音频 OSS 地址 / 待分析文本 / 已解析任务 ID |
| `input.type` | 实时会议创建时固定为 `realtime` |

内容来源三种方式中，复用历史 `dataId`（TaskID）或直接传入对话文本可节省语音转文字成本。文本格式须为每行 `${发言人名称}: ${发言人内容}`。

GetTask 返回 `output.status`：`0` 成功、`1` 进行中、`2` 失败；失败时通过 `output.errorCode` / `output.errorMessage` 定位问题。

### WebSocket 实时接口

工业指令转写与实时会议纪要采用 WebSocket 流式协议：

- **接入地址**：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`
- **建联头**：`Authorization: Bearer {api-key}`、`Upgrade: websocket`、`Connection: Upgrade`
- **控制指令**：`run-task`（开始）、`finish-task`（停止），均以 Text Frame 发送 JSON

必须严格遵循时序图顺序调用，否则可能运行失败。工业指令实时参数（见 [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md)）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `appId` | 是 | 应用 ID |
| `format` | 是 | pcm、wav、mp3、opus、speex、aac、amr（opus/speex 需 ogg 封装，wav 需 pcm 编码） |
| `sampleRate` | 否 | 仅支持 16000Hz |
| `maxEndSilence` | 否 | 最大静音时长（ms），超时判定一句话结束 |
| `terminology` | 否 | 纠正指令集 ID |

## 使用方式

### 标准接入流程

1. **开通服务**：开通通义听悟 Agent 后即可使用全系子 Agent。
2. **创建应用**：控制台创建应用（工业指令转写、智能纪要最多 100 个）。
3. **调试配置**：选择内容来源、转写模型、制定洞察/画像规则，多次体验效果。
4. **发布应用**：界面配置发布后才对 API 生效。
5. **API 接入**：参照自动生成的参考代码进行开发调用。

> **注意**：应用未发布会返回 `Agent.AppNotPublished` 错误；来自百炼控制台的 `dataId` 不允许 SDK 调用（`Agent.InputInvalidDataId`）。请确保 `model` 与 `appId` 匹配，否则报 `Agent.ModelNotCompatibleWithAppId`。

### SDK 集成

DashScope SDK 版本要求（离线 vs 实时不同）：

| SDK | 离线接口最低版本 | 实时接口最低版本 |
| --- | --- | --- |
| Java | ≥ 2.21.1 | ≥ 2.21.7 |
| Python | ≥ 1.24.1（Python ≥ 3.9） | ≥ 1.24.4 |

Java 通过 `TingWuParam` / `TingWuRealtimeParam` 构建参数，Python 通过 `TingWu.call()` / `TingWuRealtime` 调用。智能纪要另提供开源 JS SDK 用于快速搭建前端 Demo（依赖包未发布到公共 npm，二次开发需自行重命名包名）。

### 异步结果获取

任务创建为异步接口，两种获取结果方式（见 [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)）：

1. **主动轮询** GetTask 接口。
2. **配置回调通知**：支持 HTTP 回调与阿里云 EventBridge，两者 `data` 字段一致、通知节奏相同。

> **注意**：仅 SDK/API 调用触发回调，百炼控制台提交的任务不触发回调。使用 EventBridge 需先开通并授权。

### 实时会议纪要调用链

实时会议需按序完成：CreateTask 创建会议获取 `dataId` → WebSocket 流式传音频获取实时识别/翻译 → 断开连接可暂停（`dataId` 有效期 24h 内可恢复）→ 会议结束后**主动**调用 CreateTask 创建纪要分析任务 → GetTask 获取纪要。

> **注意**：会议结束后听悟 Agent 不会自动生成纪要，必须主动调用 CreateTask 才会创建分析任务。

## 计费规则

各 Agent 独立计费，音频按秒折算时长（实际秒数 / 3600 × 单价），文本按每 150 tokens 计 1 次（不足 150 也计 1 次）。

| Agent | 音频处理 | 纯文本处理 |
| --- | --- | --- |
| 汽车销售服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 通用服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 购车客户画像 | 转写 0.6 + 线索/意向/一句话画像 0.064 + 详细关注点 0.13 元/小时 | 画像 0.95 / 详细分析 1.9 元/千次 |
| 工业生产指令转写 | —（按次） | 1.9 元/千次 |
| 智能纪要 | ASR 0.6；大模型每项能力 0.064（叠加计费）；多模态 0.64；翻译实时 4 / 离线 0.5 元/小时 | 0.95 元/千次 |

> **注意**：智能纪要的大模型能力（关键词、章节速览、摘要等）分别独立计费并叠加，例如同时用关键词+章节速览为 0.064+0.064=0.128 元/小时。

### 特惠 ASR 资源包

可购买特惠语音转写资源包抵扣转写时长（见 [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)）：

- 适用于汽车销售服务洞察、购车客户画像、通用服务洞察、智能纪要四个 Agent，**无法抵扣工业语音指令转写次数**。
- 定制版 Paraformer-v2 / Paraformer-realtime-v2，支持热词但无法效果调优；离线转写走 Batch，24 小时内返回。
- 有效期三个月，不支持退款；建议先购 350 小时验证效果再加量。
- 需在项目详情勾选「使用特惠转写资源包」方可生效。

## 权限与安全

- **RAM 子账号**：需同时在 RAM 控制台授予 `AliyunTingwuFullAccess`，并在百炼控制台「权限管理」添加用户并授权。
- **API Key 安全**：务必配置到环境变量，切勿硬编码或提交仓库。临时访问场景建议使用临时鉴权 Token（时效 60 秒），直接替换 Authorization 中的 API Key 即可。

## 限制与注意事项

- **文件大小**：音视频文件不超过 6GB；支持 mp3/wav/m4a 等音频及 mp4/mkv/webm 等视频格式。
- **工业指令集**：每个指令集最多 1000 行，每条 2–30 字符，仅支持中英文和数字（不支持符号）；最多 10 个指令集，在所有工业指令应用间共享。
- **工业指令音频**：单次识别最长 60s，采样率仅 16000Hz。
- **常见错误码**：欠费 `BIL.UserArrears`、未开通 `BIL.ServiceNotActivate`、文本格式错误 `Agent.InputTextFormatError`、dataId 越权 `Agent.InputDataIdSSRF` 等，完整列表见 Agent 错误信息查询文档。

## 来源文档

- [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tingwu-agent)
- [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md) · [官网](https://help.aliyun.com/zh/model-studio/product-introduction-2)
- [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/purchase-and-use-discount-asr)
- [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-ram-agent)
- [汽车销售服务洞察](../../raw/_short/tingwu-automotive-service-insights-94d0acc8e49a880f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights)
- [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-overview)
- [业务流程](../../raw/_short/tingwu-automotive-service-insights-process-6b48f7163c15b3c4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-process)
- [使用指南](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-guidelines)
- [API参考](../../raw/_short/tingwu-automotive-service-insights-api-86d5370ec77024c9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api)
- [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-create-task)
- [GetTask - 查询汽车销售服务洞察任务状态和结果](../../raw/_short/tingwu-automotive-service-insights-api-get-task-67ae4401f0d3ed1a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-get-task)
- [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile)
- [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-overview)
- [使用指南](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-guidelines)
- [业务流程](../../raw/_short/tingwu-automotive-customer-profile-process-7e2c6dcbe4b56a41.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-process)
- [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-create-task)
- [GetTask - 查询购车客户画像任务状态和结果](../../raw/_short/tingwu-automotive-customer-profile-api-get-task-449bd77e22d5dfa9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-get-task)
- [API参考](../../raw/_short/tingwu-automotive-customer-profile-api-9e1f3b05a5915147.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api)
- [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-overview)
- [业务流程](../../raw/_short/tingwu-service-insights-process-25e2f0065e5f77fd.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-process)
- [API参考](../../raw/_short/tingwu-service-insights-api-b25dc9a7a1218e0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api)
- [使用指南](../../raw/_short/tingwu-service-insights-guidelines-735725645b24ed82.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-guidelines)
- [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-get-task)
- [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction)
- [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-overview)
- [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-guidelines)
- [业务流程](../../raw/_short/tingwu-industrial-instruction-process-15964a505b13c244.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-process)
- [API参考](../../raw/_short/tingwu-industrial-instruction-api-99711776ad62e866.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api)
- [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api-websocket)
- [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting)
- [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-create-task)
- [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview)
- [使用指南](../../raw/_short/tingwu-meeting-summary-guidelines-d549decfef766374.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-guidelines)
- [业务流程](../../raw/_short/tingwu-meeting-summary-process-861ccc8ce52c4e4e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-process)
- [API参考](../../raw/_short/tingwu-meeting-api-10399fd8fe3602ba.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api)
- [离线会议](../../raw/_short/tingwu-meeting-offline-api-usage-efc58e23392b0c0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-usage)
- [CreateTask - 创建离线会议纪要任务](../../raw/_short/tingwu-meeting-offline-api-create-task-02e8870239b7a8b2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-create-task)
- [GetTask - 获取离线会议纪要任务结果](../../raw/_short/tingwu-meeting-offline-api-get-task-ef55d4def8d24682.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-get-task)
- [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-create-task)
- [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-usage)
- [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-websocket)
- [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk)
- [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java)
- [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python)
- [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java-realtime)
- [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python-realtime)
- [最佳实践](../../raw/_short/tingwu-agent-best-practices-502511aa58255e97.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-best-practices)
- [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-async-get-task-result)
- [听悟 Agent 常见问题](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-faq)
- [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-error-information-query)
- [GetTask - 查询实时会议纪要生成任务状态和结果](../../raw/_short/tingwu-meeting-api-get-task-b1c792d0c6f92109.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-get-task)
- [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) · [官网](https://help.aliyun.com/zh/model-studio/open-source-js-sdk)
- [通用服务洞察](../../raw/_short/tingwu-service-insights-658fd09d5945f4bb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights)


