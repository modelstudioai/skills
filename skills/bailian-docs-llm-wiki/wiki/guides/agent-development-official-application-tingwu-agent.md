# agent development official application tingwu agent

通义听悟 Agent 是阿里云百炼应用广场中的一组官方音视频智能分析应用，将语音识别（ASR）与千问系列大模型（含 SFT 微调洞察模型、ccai-pro）组合为可直接调用的行业能力。当前包含汽车销售服务洞察、购车客户画像、通用服务洞察、工业生产指令转写、智能纪要五个 Agent，统一通过 DashScope HTTP 接口（离线/异步任务）与 WebSocket 接口（实时转写）接入。本页汇总各 Agent 的模型标识、关键参数、调用方式与限制，供集成开发参考。

## 支持的 Agent 与模型

| Agent | `model` 取值 | 核心模型/能力 | 典型场景 |
| --- | --- | --- | --- |
| 汽车销售服务洞察 | `tingwu-automotive-service-insights` | 汽车领域 ASR + SFT 洞察模型 | 电话邀约、门店接待、试乘试驾、售后服务质检 |
| 购车客户画像 | `tingwu-automotive-customer-profile` | `ccai-pro`（强化语义理解与指令遵循） | 车型配置、用车成本、竞品反馈、订单优惠等关注点画像 |
| 通用服务洞察 | `tingwu-service-insights` | 通用 ASR + SFT 洞察模型 | 电销、地推、客服、工单、售后 |
| 工业生产指令转写 | `tingwu-industrial-instruction` | 一句话识别及翻译 V1.0（单段音频 ≤ 60s）+ 指令集纠错 | 质检、装配、巡检语音指令 |
| 智能纪要 | `tingwu-meeting` | ASR + 大模型摘要 + 多模态 PPT 提取 + 翻译 | 会议、访谈、课堂的实时/离线纪要 |

功能划分与场景说明见 [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md)。

### 可选转写模型（洞察类与智能纪要）

内容来源为音频文件时需指定转写模型：

- 汽车领域模型（中英粤）
- `paraformer-v2`（中英日韩粤）
- `paraformer-8k-v2`（中文）
- 教育领域模型（中英）

音频类型二选一：**电话录音或 16K 及以上单声道** / **16K 及以上多声道（车载设备录制）**。

### 智能纪要的大模型能力（可叠加）

章节速览、全文摘要、发言总结、要点回顾、思维导图、待办事项、关键词、口语书面化、自定义 Prompt；可选多模态（视频 PPT 提取 + PPT 摘要）与实时/离线翻译。各项能力按时长**独立叠加计费**，详见 [产品概述（智能纪要）](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md)。

## 接入准备

1. 开通通义听悟 Agent 服务（一次开通可用全系 Agent）。
2. 在百炼控制台对应 Agent 页面**创建应用**，获取 `appId`；完成调试配置后**发布应用**，未发布的应用调用会报 `Agent.AppNotPublished`。
3. 获取 API Key 并配置到环境变量，禁止硬编码。临时调用场景可用有效期 60 秒的临时鉴权 Token 替换 API Key。
4. 子账号需双重授权：RAM 控制台授予 `AliyunTingwuFullAccess`，并在百炼控制台「权限管理」中添加该 RAM 用户/角色并授权，见 [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md)。

## 使用方式

### 1. 离线/异步任务（HTTP）

所有洞察类 Agent 与离线会议纪要共用同一接入地址：

```http
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
Authorization: Bearer {api-key}
Content-Type: application/json
```

创建任务的关键参数（以通用服务洞察为例，其余 Agent 仅需替换 `model`）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `model` | 是 | 业务类型，如 `tingwu-service-insights` |
| `input.appId` | 是 | 控制台应用配置页获取 |
| `input.task` | 是 | `createTask` / `getTask` |
| `input.fileUrl` | 三选一 | 音视频文件的 OSS URL（带签名） |
| `input.text` | 三选一 | 待分析文本，每行格式 `${发言人名称}: ${发言人内容}` |
| `input.dataId` | 三选一 | 复用已解析完成的任务 ID，节省转写费用 |

完整字段见 [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md)。

查询结果时传 `input.task=getTask` 与 `input.dataId`，返回 `output.status`：`0` 成功、`1` 进行中、`2` 失败（失败时读 `output.errorCode` / `output.errorMessage`，如 `TSC.FileError`），参见 [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md)。

> **注意**：控制台调试产生的 `dataId` 不允许通过 SDK/API 复用，会返回 `Agent.InputInvalidDataId`；`dataId` 还必须与当前账号、`appId`、`model` 匹配，否则报 `Agent.InputDataIdSSRF` 或 `Agent.InputDataIdNotMatchAppOrModel`。使用指南中"填写历史 TaskID 节省转写成本"的描述仅适用于同一调用链路内的任务复用。

### 2. 实时转写（WebSocket）

工业生产指令转写与实时会议纪要使用：

```http
wss://dashscope.aliyuncs.com/api-ws/v1/inference
Authorization: Bearer {api-key}
Upgrade: websocket
Connection: Upgrade
```

指令以 Text Frame 发送 JSON，分为 `run-task`（开始）与 `finish-task`（结束），必须严格遵循文档时序图，否则调用失败。协议细节见 [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md)。

实时会议的完整链路为：`CreateTask`（`input.type=realtime`）拿到 `dataId` → WebSocket 流式送音频、实时取识别/翻译结果 → 断开连接可暂停，`dataId` 有效期 24 小时内可重连恢复 → **会议结束后必须再次主动调用 `CreateTask` 创建纪要分析任务**（不会自动生成）→ `GetTask` 取纪要。见 [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md)。

### 3. SDK

| SDK | 最低 DashScope 版本 | 入口 |
| --- | --- | --- |
| 服务端 Java（离线） | ≥ 2.21.1 | `TingWuParam` |
| 服务端 Java（实时） | ≥ 2.21.7 | `TingWuRealtimeParam` / `TingWuRealtime` |
| 服务端 Python（离线） | ≥ 1.24.1，Python ≥ 3.9 | `TingWu.call(model, user_defined_input, parameters, api_key)` |
| 服务端 Python（实时） | ≥ 1.24.4 | `TingWuRealtime` + `TingWuRealtimeCallback` |

实时接口常用参数：`appId`（必填）、`format`（必填，pcm/wav/mp3/opus/speex/aac/amr；opus、speex 需 ogg 封装，wav 需 pcm 编码）、`sampleRate`（仅支持 16000 Hz）、`maxEndSilence`（最大静音时长 ms，判定一句话结束）、`terminology`（纠正指令集 ID）。参考 [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) 与 [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md)。

前端可用开源 JS SDK 快速搭建智能纪要 Demo（文件处理、实时录音、纪要二次 AI 分析），见 [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md)；该示例依赖包未发布到公共 npm 仓库，二次开发需自行重命名包名。

### 4. 异步结果获取：轮询或回调

除轮询 `GetTask` 外，可配置 HTTP 回调或 EventBridge 回调接收任务结果，两种方式的 `data` 字段与通知节奏一致。使用 EventBridge 需先开通并授权。**仅 SDK/API 提交的任务触发回调，百炼控制台提交的任务不触发**；回调 URL 校验失败会返回 `VerifyFailed`。详见 [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)。

## 计费要点

| Agent | 音视频处理 | 纯文本处理 |
| --- | --- | --- |
| 汽车销售服务洞察 | 0.73 元/小时（含转写与洞察） | 1.9 元/千次 |
| 通用服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 购车客户画像 | 转写 0.6 + 线索/试驾意向评分/一句话画像 0.064 + 详细关注点分析 0.13 元/小时 | 0.95 / 1.9 元/千次 |
| 工业生产指令转写 | 按转写次数计（不适用时长资源包） | 1.9 元/千次 |
| 智能纪要 | ASR 0.6；每项大模型能力 0.064；多模态 0.64；实时翻译 4 / 离线翻译 0.5 元/小时 | 0.95 元/千次 |

- 时长计费按秒结算：`实际录音秒数 / 3600 × 单价`，账号下所有录音汇总出账。
- 文本计次：每 150 tokens 计 1 次，不足 150 也计 1 次（400 tokens = 3 次）。
- 特惠 ASR 资源包为 Paraformer-v2 / Paraformer-realtime-v2 定制版，支持热词但**不可效果调优**，有效期 3 个月、不支持退款，可抵扣汽车销售服务洞察、购车客户画像、通用服务洞察、智能纪要的转写时长，**不能抵扣工业语音指令转写次数**；离线转写走 Batch，24 小时内返回。需在项目详情勾选"使用特惠转写资源包"才生效。建议先买 350 小时验证效果，见 [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)。

> **注意**：特惠资源包价目表中单价并非随规格单调递减（1,500,000 小时档 0.03520 元/小时低于 2,000,000 小时档 0.03990 元/小时），且 4,500,000 / 9,000,000 小时档总价书写为"15,1200 元""25,2000 元"，数字格式异常。采购前请以购买页实际报价为准。

## 限制与注意事项

**输入限制**

- 音频：mp3、wav、m4a、wma、aac、ogg、amr、flac、aiff；视频：mp4、wmv、m4v、flv、rmvb、dat、mov、mkv、webm、avi、mpeg、3gp、ogg。单文件 ≤ 6 GB。
- 文本输入必须逐行 `发言人: 内容`，否则报 `Agent.InputTextFormatError`。
- 工业指令转写单段音频 ≤ 60s；实时接口采样率仅 16000 Hz。

**指令集（工业 Agent）**

- 支持 .xlsx / .xls / .csv / .txt 上传；每个指令集 ≤ 1000 行，每条指令 2–30 字符，仅支持中文、英文、数字，不支持符号。
- 最多 10 个指令集，在所有工业指令转写应用间共享。
- 输入语种可设为多语种自动识别，或指定中、英、粤、韩、日、德、法、俄、意、西之一。

**应用与配置**

- 工业生产指令转写、智能纪要明确支持最多 100 个应用；洞察类文档仅表述为"支持创建多个应用"。
- 界面化配置**发布后才对 API 生效**；控制台调试完成后 API 接入页参考代码会自动更新。

**常见错误码**（完整表见 [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md)）

| 网关 code | 控台 code | 处理建议 |
| --- | --- | --- |
| `Arrearage` | `BIL.UserArrears` | 账号欠费，充值后重试 |
| `UnpurchasedAccess` | `BIL.ServiceNotActivate` | 未开通听悟 Agent 服务 |
| `InvalidParameter` | `Agent.AppNotPublished` | 应用未发布 |
| `InvalidParameter` | `Agent.ModelNotCompatibleWithAppId` | `model` 与 `appId` 不匹配 |
| `InvalidParameter` | `Agent.InputInvalidDataId` | 控制台产生的 dataId 不可用于 SDK |
| `InvalidParameter` | `VerifyFailed` | HTTP 回调 URL 校验失败 |

> **注意**：[产品概述（工业生产指令转写）](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) 中"大模型驱动"一节沿用了汽车销售场景的销售转化/质检文案，与工业指令场景不符；该概述还称支持电话、工牌、车载等录音输入，但使用指南实际仅提供 ≤60s 的一句话识别模型与实时录音入口。集成时以使用指南和 WebSocket 协议文档为准。

> **注意**：各 Agent 计费口径不一致——汽车/通用服务洞察为 0.73 元/小时的打包价，购车客户画像与智能纪要为"转写 + 各能力"分项叠加价。使用特惠资源包时仅抵扣转写部分，洞察/摘要能力仍按原价计费，估算成本时勿直接套用打包价。

## 来源文档

- [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tingwu-agent)
- [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md) · [官网](https://help.aliyun.com/zh/model-studio/product-introduction-2)
- [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-ram-agent)
- [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/purchase-and-use-discount-asr)
- [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-overview)
- [汽车销售服务洞察](../../raw/_short/tingwu-automotive-service-insights-94d0acc8e49a880f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights)
- [使用指南](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-guidelines)
- [业务流程](../../raw/_short/tingwu-automotive-service-insights-process-6b48f7163c15b3c4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-process)
- [API参考](../../raw/_short/tingwu-automotive-service-insights-api-86d5370ec77024c9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api)
- [GetTask - 查询汽车销售服务洞察任务状态和结果](../../raw/_short/tingwu-automotive-service-insights-api-get-task-67ae4401f0d3ed1a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-get-task)
- [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile)
- [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-create-task)
- [使用指南](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-guidelines)
- [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-overview)
- [业务流程](../../raw/_short/tingwu-automotive-customer-profile-process-7e2c6dcbe4b56a41.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-process)
- [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-create-task)
- [API参考](../../raw/_short/tingwu-automotive-customer-profile-api-9e1f3b05a5915147.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api)
- [GetTask - 查询购车客户画像任务状态和结果](../../raw/_short/tingwu-automotive-customer-profile-api-get-task-449bd77e22d5dfa9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-get-task)
- [使用指南](../../raw/_short/tingwu-service-insights-guidelines-735725645b24ed82.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-guidelines)
- [通用服务洞察](../../raw/_short/tingwu-service-insights-658fd09d5945f4bb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights)
- [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-overview)
- [业务流程](../../raw/_short/tingwu-service-insights-process-25e2f0065e5f77fd.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-process)
- [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-create-task)
- [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-get-task)
- [API参考](../../raw/_short/tingwu-service-insights-api-b25dc9a7a1218e0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api)
- [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-overview)
- [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction)
- [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-guidelines)
- [业务流程](../../raw/_short/tingwu-industrial-instruction-process-15964a505b13c244.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-process)
- [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api-websocket)
- [API参考](../../raw/_short/tingwu-industrial-instruction-api-99711776ad62e866.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api)
- [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting)
- [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview)
- [使用指南](../../raw/_short/tingwu-meeting-summary-guidelines-d549decfef766374.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-guidelines)
- [业务流程](../../raw/_short/tingwu-meeting-summary-process-861ccc8ce52c4e4e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-process)
- [离线会议](../../raw/_short/tingwu-meeting-offline-api-usage-efc58e23392b0c0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-usage)
- [API参考](../../raw/_short/tingwu-meeting-api-10399fd8fe3602ba.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api)
- [CreateTask - 创建离线会议纪要任务](../../raw/_short/tingwu-meeting-offline-api-create-task-02e8870239b7a8b2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-create-task)
- [GetTask - 获取离线会议纪要任务结果](../../raw/_short/tingwu-meeting-offline-api-get-task-ef55d4def8d24682.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-get-task)
- [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-create-task)
- [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-websocket)
- [GetTask - 查询实时会议纪要生成任务状态和结果](../../raw/_short/tingwu-meeting-api-get-task-b1c792d0c6f92109.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-get-task)
- [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) · [官网](https://help.aliyun.com/zh/model-studio/open-source-js-sdk)
- [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk)
- [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java)
- [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python)
- [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java-realtime)
- [最佳实践](../../raw/_short/tingwu-agent-best-practices-502511aa58255e97.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-best-practices)
- [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-async-get-task-result)
- [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python-realtime)
- [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-error-information-query)
- [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-usage)
- [听悟 Agent 常见问题](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-faq)


