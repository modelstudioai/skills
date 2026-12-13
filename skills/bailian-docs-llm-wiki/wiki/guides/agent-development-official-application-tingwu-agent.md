# agent development official application tingwu agent

通义听悟 Agent 是百炼应用广场中的一组官方音视频智能分析应用，将语音识别（ASR）与千问系列大模型（含 SFT 微调模型、ccai-pro）组合，面向汽车销售服务洞察、购车客户画像、通用服务洞察、工业生产指令转写和智能纪要五类场景。所有应用共用一套开通入口与 DashScope 接入地址，通过 `model` 字段区分业务类型，离线任务走 HTTP 异步接口（CreateTask/GetTask），实时任务走 WebSocket 或实时 SDK。本文汇总各应用的模型标识、关键参数、调用方式与限制，供集成开发参考。

## 支持的应用与模型

| 应用 | `model` 取值 | 核心能力 | 接入方式 |
| --- | --- | --- | --- |
| 汽车销售服务洞察 | `tingwu-automotive-service-insights` | 汽车专用 ASR + SFT 洞察模型，服务流程/业务要求/竞品应对质检 | HTTP 异步 |
| 购车客户画像 | `tingwu-automotive-customer-profile` | ccai-pro 模型，线索评分、试驾意向评分、一句话画像、详细关注点分析 | HTTP 异步 |
| 通用服务洞察 | `tingwu-service-insights` | 通用 ASR + SFT 洞察模型，电销/客服/工单质检 | HTTP 异步 |
| 工业生产指令转写 | `tingwu-industrial-instruction` | 指令集纠错、多语种一句话识别及翻译 V1.0（≤60s 音频） | WebSocket / 实时 SDK |
| 智能纪要 | `tingwu-meeting` | 章节速览、全文摘要、发言总结、要点回顾、思维导图、待办、关键词、口语书面化、自定义 Prompt、PPT 提取与摘要、翻译 | 离线 HTTP + 实时 WebSocket |

应用清单与场景说明见 [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md)。

### 可选转写模型（内容来源为音频文件时）

- 汽车领域模型（中英粤）
- paraformer-v2（中英日韩粤）
- paraformer-8k-v2（中文）
- 教育领域模型（中英）

音频类型二选一：**电话录音或 16K 及以上单声道** / **16K 及以上多声道（车载设备录制）**。详见 [使用指南（汽车销售服务洞察）](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md)。

## 关键参数

### 离线任务：CreateTask

- 接入地址：`https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`
- 方法：POST；请求头：`Authorization: Bearer {api-key}`、`Content-Type: application/json`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 业务类型，取上表中的固定值 |
| `input.appId` | string | 是 | 控制台应用配置页获取的应用 ID |
| `input.task` | string | 是 | 任务类型（创建任务 / `getTask`） |
| `input.fileUrl` | string | 三选一 | 待分析音视频文件的 OSS URL（带签名） |
| `input.text` | string | 三选一 | 待分析文本，每行格式 `${发言人名称}: ${发言人内容}` |
| `input.dataId` | string | 三选一 | 关联已解析完成的任务 ID，复用转写结果 |
| `input.type` | string | 实时会议必填 | 创建实时会议固定为 `realtime` |

`fileUrl` / `text` / `dataId` 互斥且必选其一，参数定义见 [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) 与 [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md)。

### 离线任务：GetTask

请求地址与请求头同上，参数为 `model` + `input.task=getTask` + `input.dataId`（来自 CreateTask 返回）。返回体关键字段：

- `output.status`：`0` 成功、`1` 进行中、`2` 失败
- `output.errorCode` / `output.errorMessage`：任务提交成功但执行失败时的错误信息（如 `TSC.FileError`）
- `code` / `message` / `request_id` / `usage`

实时会议纪要的结果查询与离线纪要共用同一 GetTask 接口。

### 实时接口（WebSocket / 实时 SDK）

- 接入地址：`wss://dashscope.aliyuncs.com/api-ws/v1/inference`
- 建联头：`Authorization: Bearer {api-key}`、`Upgrade: websocket`、`Connection: Upgrade`
- 控制指令：`run-task`、`finish-task`，均以 Text Frame 发送 JSON；必须严格遵循官方时序图，否则可能调用失败

实时 SDK 主要参数（以工业指令转写为例）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `appId` | 是 | 应用 ID |
| `format` | 是 | pcm、wav、mp3、opus、speex、aac、amr；opus/speex 需 ogg 封装，wav 需 pcm 编码 |
| `sampleRate` | 否 | 仅支持 16000 Hz |
| `maxEndSilence` | 否 | 最大静音时长（ms），超时判定一句话结束 |
| `terminology` | 否 | 纠正指令集 ID |
| `callback` | Python 必填 | 实时转写事件与结果回调 |

协议细节见 [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md)。

## 使用方式

### 1. 开通与授权

1. 开通通义听悟 Agent 服务（`commodityCode=sfm_TingWuAgent_public_cn`），一次开通即可使用全系应用。
2. 获取 API Key 并配置到环境变量，禁止硬编码；临时/第三方访问场景可用有效期 60 秒的临时鉴权 Token 替换 API Key。
3. 子账号需**双重授权**：RAM 控制台授予 `AliyunTingwuFullAccess`，并在百炼控制台「权限管理」中添加 RAM 用户/角色并配置权限，见 [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md)。

### 2. 控制台配置流程

创建应用 → 调试配置（选择内容来源、转写模型、音频类型，制定洞察/画像规则或指令集）→ 体验效果 → **发布应用** → 参照「API 接入」页自动生成的参考代码开发。

> **注意**：应用未发布会导致调用报错 `Agent.AppNotPublished`；界面化配置只有在发布后才对 API 生效。

内容来源可选：音频/视频文件、历史通义听悟任务 TaskID（复用转写省成本）、对话文本（智能纪要额外支持实时转写）。

### 3. SDK

| SDK | 版本要求 |
| --- | --- |
| Java（离线 `TingWuParam` / `TingWu`） | DashScope ≥ 2.21.1 |
| Java（实时 `TingWuRealtimeParam`） | DashScope ≥ 2.21.7 |
| Python（离线 `TingWu.call`） | DashScope ≥ 1.24.1，Python ≥ 3.9 |
| Python（实时 `TingWuRealtime`） | DashScope ≥ 1.24.4 |

> **注意**：离线与实时接口的 SDK 最低版本不同，混用同一工程时请按实时接口的更高版本要求安装，参见 [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) 与 [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md)。

智能纪要另提供开源 JS SDK 前端示例（文件处理、实时录音、纪要二次 AI 分析），其依赖包**未发布到公共 npm 仓库**，二次开发或发布需自行重命名包名，见 [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md)。

### 4. 获取异步结果

两种方式：主动轮询 GetTask，或配置回调通知（HTTP 回调 / 阿里云 EventBridge）。回调要点：

- 仅 SDK/API 调用触发回调，百炼控制台提交的任务不触发
- HTTP 回调与 EventBridge 回调的 `data` 字段一致，通知节奏相同
- 使用 EventBridge 需先开通并授权；回调 URL 校验失败会返回 `VerifyFailed`

详见 [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)。

### 5. 实时会议调用链

CreateTask（`input.type=realtime`）获取 `dataId` → WebSocket 流式推音频并接收识别/翻译结果 → 断开连接可暂停会议，`dataId` 有效期 24 小时内可重连恢复 → **会议结束后必须主动再次调用 CreateTask 创建纪要分析任务**（不会自动生成）→ GetTask 获取纪要，见 [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md)。

## 计费

| 应用 | 音视频处理 | 纯文本处理 |
| --- | --- | --- |
| 汽车销售服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 购车客户画像 | 转写 0.6 + 线索/试驾意向/一句话画像 0.064 + 详细关注点 0.13 元/小时 | 0.95 / 1.9 元/千次 |
| 通用服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 工业生产指令转写 | —（按次） | 1.9 元/千次 |
| 智能纪要 | ASR 0.6；大模型每项能力 0.064（叠加计费）；多模态 0.64；实时翻译 4 / 离线翻译 0.5 元/小时 | 0.95 元/千次 |

- 时长计费按秒汇总：`(实际录音秒数/3600) × 单价`。
- 文本计费：每 150 tokens 计 1 次，不足 150 也计 1 次（400 tokens = 3 次）。
- 智能纪要使用多个大模型能力或多个 Prompt 时按能力叠加，例如关键词 + 章节速览 = 0.128 元/小时。

### 特惠 ASR 资源包

定制版 Paraformer-v2 / Paraformer-realtime-v2，支持热词但**无法效果调优**；有效期 3 个月、不支持退款；离线转写走 Batch，24 小时内返回结果。可抵扣汽车销售服务洞察、购车客户画像、通用服务洞察、智能纪要四个 Agent 的转写时长，**不能抵扣工业语音指令的转写次数**。使用前需在对应应用的「项目详情」中勾选「使用特惠转写资源包」。建议先购买 350 小时验证效果再扩容，详见 [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)。

> **注意**：原文价格表存在数据异常——2,000,000 小时档单价（0.03990 元/小时）高于 1,500,000 小时档（0.03520 元/小时），出现价格倒挂；4,500,000 与 9,000,000 小时档价格写作「15,1200 元」「25,2000 元」，千分位格式错误。实际下单请以购买页展示价格为准。

## 限制与注意事项

**输入限制**

- 音视频文件 ≤ 6 GB；音频支持 mp3、wav、m4a、wma、aac、ogg、amr、flac、aiff，视频支持 mp4、wmv、m4v、flv、rmvb、dat、mov、mkv、webm、avi、mpeg、3gp、ogg。
- 文本输入必须逐行遵循 `发言人: 内容` 格式，否则报 `Agent.InputTextFormatError`。
- 工业指令实时识别单句音频最长 60 秒，采样率仅 16000 Hz。

**指令集限制（工业生产指令转写）**

- 最多 10 个指令集，在所有工业指令转写应用间共享；每个指令集最多 1000 行，单条指令 2–30 字符。
- 仅支持中文、英文、数字，不支持符号；上传文件格式 .xlsx/.xls/.csv/.txt。
- 输入语种支持多语种自动识别，或指定中、英、粤、韩、日、德、法、俄、意、西班牙语。

**应用数量**

> **注意**：文档对应用数量上限描述不一致——工业指令转写与智能纪要明确「最多 100 个应用」，而汽车销售服务洞察、购车客户画像、通用服务洞察仅写「支持创建多个应用」，未给出上限。批量创建前建议以控制台实际配额为准。

**dataId 使用**

- `dataId` 必须属于同一账号、同一应用且与 `model` 匹配，否则报 `Agent.InputDataIdSSRF`、`Agent.InputDataIdNotMatchAppOrModel`。
- 来自百炼控制台的 `dataId` 不允许 SDK 调用（`Agent.InputInvalidDataId`），只能复用 API/SDK 创建的任务。

**常见错误码**（完整列表见 [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md)）

| 网关 code | 控台 code | 处理建议 |
| --- | --- | --- |
| Arrearage | BIL.UserArrears | 账号欠费，充值后重试 |
| UnpurchasedAccess | BIL.ServiceNotActivate | 未开通听悟 Agent 服务 |
| InvalidParameter | Agent.AppNotExist / Agent.AppNotPublished | 检查 appId 归属账号；先发布应用 |
| InvalidParameter | Agent.ModelNotCompatibleWithAppId | `model` 与 `appId` 不匹配 |
| InvalidParameter | Agent.InputDataIdIllegal / InputInvalidDataId | dataId 非法或来自控制台 |
| InvalidParameter | VerifyFailed | 回调 URL 校验失败 |

**文档一致性提示**

> **注意**：[产品概述（工业生产指令转写）](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) 中「大模型驱动，转写准确率行业领先」小节的正文误用了汽车销售场景文案（销售转化率、门店质检等），与工业指令转写能力无关；同页配图亦与汽车销售洞察复用。理解该应用能力时请以「产品简介」和「使用指南」为准。

## 来源文档

- [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tingwu-agent)
- [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md) · [官网](https://help.aliyun.com/zh/model-studio/product-introduction-2)
- [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-ram-agent)
- [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/purchase-and-use-discount-asr)
- [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-overview)
- [汽车销售服务洞察](../../raw/_short/tingwu-automotive-service-insights-94d0acc8e49a880f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights)
- [业务流程](../../raw/_short/tingwu-automotive-service-insights-process-6b48f7163c15b3c4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-process)
- [使用指南](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-guidelines)
- [API参考](../../raw/_short/tingwu-automotive-service-insights-api-86d5370ec77024c9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api)
- [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-create-task)
- [GetTask - 查询汽车销售服务洞察任务状态和结果](../../raw/_short/tingwu-automotive-service-insights-api-get-task-67ae4401f0d3ed1a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-get-task)
- [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile)
- [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-overview)
- [使用指南](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-guidelines)
- [业务流程](../../raw/_short/tingwu-automotive-customer-profile-process-7e2c6dcbe4b56a41.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-process)
- [API参考](../../raw/_short/tingwu-automotive-customer-profile-api-9e1f3b05a5915147.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api)
- [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-create-task)
- [通用服务洞察](../../raw/_short/tingwu-service-insights-658fd09d5945f4bb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights)
- [GetTask - 查询购车客户画像任务状态和结果](../../raw/_short/tingwu-automotive-customer-profile-api-get-task-449bd77e22d5dfa9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-get-task)
- [使用指南](../../raw/_short/tingwu-service-insights-guidelines-735725645b24ed82.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-guidelines)
- [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-overview)
- [API参考](../../raw/_short/tingwu-service-insights-api-b25dc9a7a1218e0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api)
- [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-create-task)
- [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction)
- [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-overview)
- [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-get-task)
- [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-guidelines)
- [API参考](../../raw/_short/tingwu-industrial-instruction-api-99711776ad62e866.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api)
- [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api-websocket)
- [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting)
- [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview)
- [使用指南](../../raw/_short/tingwu-meeting-summary-guidelines-d549decfef766374.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-guidelines)
- [业务流程](../../raw/_short/tingwu-meeting-summary-process-861ccc8ce52c4e4e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-process)
- [API参考](../../raw/_short/tingwu-meeting-api-10399fd8fe3602ba.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api)
- [离线会议](../../raw/_short/tingwu-meeting-offline-api-usage-efc58e23392b0c0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-usage)
- [CreateTask - 创建离线会议纪要任务](../../raw/_short/tingwu-meeting-offline-api-create-task-02e8870239b7a8b2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-create-task)
- [业务流程](../../raw/_short/tingwu-service-insights-process-25e2f0065e5f77fd.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-process)
- [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-usage)
- [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-websocket)
- [GetTask - 查询实时会议纪要生成任务状态和结果](../../raw/_short/tingwu-meeting-api-get-task-b1c792d0c6f92109.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-get-task)
- [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) · [官网](https://help.aliyun.com/zh/model-studio/open-source-js-sdk)
- [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk)
- [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java)
- [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python)
- [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java-realtime)
- [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python-realtime)
- [最佳实践](../../raw/_short/tingwu-agent-best-practices-502511aa58255e97.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-best-practices)
- [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-async-get-task-result)
- [听悟 Agent 常见问题](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-faq)
- [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-error-information-query)
- [业务流程](../../raw/_short/tingwu-industrial-instruction-process-15964a505b13c244.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-process)
- [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-create-task)
- [GetTask - 获取离线会议纪要任务结果](../../raw/_short/tingwu-meeting-offline-api-get-task-ef55d4def8d24682.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-get-task)


