# agent development official application tingwu agent

通义听悟 Agent 是阿里云百炼应用广场中的一组官方音视频智能分析应用，融合语音识别（ASR）与千问大模型/SFT 洞察模型，面向汽车销售、通用服务质检、工业语音指令、会议纪要等垂直场景。开发者在百炼控制台创建并发布应用后，通过 DashScope HTTP 异步任务接口或 WebSocket 实时接口调用，也可使用 Java/Python SDK 接入。本页汇总各 Agent 的模型能力、关键参数、接入方式、计费与限制。

## 一、应用与模型能力

| Agent | `model` 取值 | 核心能力 | 底层模型 |
| --- | --- | --- | --- |
| 汽车销售服务洞察 | `tingwu-automotive-service-insights` | 电话邀约/门店接待/试乘试驾/售后全流程服务质检 | 汽车领域专用 ASR + SFT 洞察模型 |
| 购车客户画像 | `tingwu-automotive-customer-profile` | 线索评分、试驾意向评分、一句话画像、客户详细关注点分析 | 强化语义理解与指令遵循的 `ccai-pro` |
| 通用服务洞察 | `tingwu-service-insights` | 电销、地推、门店、售后、客服、工单质检 | 通用 ASR + SFT 洞察模型 |
| 工业生产指令转写 | `tingwu-industrial-instruction` | 高噪环境语音指令识别与纠错，支持指令集（热词） | 一句话识别及翻译 V1.0（单条音频 ≤ 60s） |
| 智能纪要 | `tingwu-meeting` | 实时/离线转写、章节速览、摘要、思维导图、待办、PPT 提取、翻译 | ASR + 大模型 + 多模态 |

详见 [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md)。

**可选转写模型（控制台配置，洞察类与智能纪要通用）**

- 汽车领域模型（中英粤）
- paraformer-v2（中英日韩粤）
- paraformer-8k-v2（中文）
- 教育领域模型（中英）

**音频类型**：`电话录音 或 16K及以上单声道` / `16K及以上多声道（车载设备录制）`。

**工业指令语种**：多语种自动识别，或指定中文、英文、粤语、韩语、日语、德语、法语、俄语、意大利语、西班牙语。

> **注意**：[产品概述（工业生产指令转写）](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) 中"大模型驱动"一节的产品优势文案（"实时监测销售关键环节""提升成交率"）与工业场景无关，疑似从汽车销售文档复制，属过时/错误内容，请以功能描述与 API 文档为准。

## 二、使用方式

### 2.1 前置准备

1. 开通通义听悟 Agent 服务（一次开通即可使用全系 Agent）。
2. 获取 API Key 并配置到环境变量，禁止硬编码。临时调用场景可用有效期 60 秒的临时鉴权 Token 替换 API Key。
3. RAM 子账号需**双向授权**：RAM 控制台授予 `AliyunTingwuFullAccess`，并在百炼控制台"权限管理"中添加该用户并授予管理员权限。参见 [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md)。
4. 控制台创建应用 → 调试配置 → 体验效果 → **发布应用** → 参照"API 接入"页参考代码开发。未发布会报 `Agent.AppNotPublished`。

### 2.2 离线/异步任务（HTTP）

接入地址（所有洞察类与纪要类 Agent 共用）：

```http
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
Authorization: Bearer {api-key}
Content-Type: application/json
```

关键请求参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 业务类型，见上表 |
| `input.appId` | string | 是 | 控制台应用配置页获取 |
| `input.task` | string | 是 | `createTask` 创建任务 / `getTask` 查询结果 |
| `input.fileUrl` | string | 三选一 | 待分析音视频文件的 OSS URL（带签名） |
| `input.text` | string | 三选一 | 对话文本，每行 `${发言人名称}: ${发言人内容}` |
| `input.dataId` | string | 三选一 | 复用已解析完成的任务 ID，节省转写费用 |
| `input.type` | string | 实时会议必填 | 固定 `realtime` |

`fileUrl` / `text` / `dataId` **互斥且必选其一**。参见 [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md)。

查询结果时仅需 `model` + `input.task=getTask` + `input.dataId`。返回体关键字段：

- `output.status`：`0` 成功、`1` 进行中、`2` 失败
- `output.errorCode` / `output.errorMessage`：任务提交成功但执行失败时的错误信息（如 `TSC.FileError`）
- `code` / `message` / `request_id` / `usage`

### 2.3 实时转写（WebSocket）

```http
wss://dashscope.aliyuncs.com/api-ws/v1/inference
Authorization: Bearer {api-key}
Upgrade: websocket
Connection: Upgrade
```

- 指令以 Text Frame 发送 JSON：`run-task` 开始、`finish-task` 结束；音频以 Binary Frame 推送。**必须严格遵循官方时序图**，否则调用失败。参见 [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md)。
- 实时会议流程：`CreateTask(type=realtime)` 拿到 `dataId` → WebSocket 流式送音频获取识别/翻译结果 → 断开连接可暂停，`dataId` 有效期 **24 小时**内可重连恢复 → 会议结束后**必须主动再次调用 CreateTask** 才会生成纪要（不会自动生成）→ `GetTask` 拉取结果。参见 [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md)。

### 2.4 SDK

| SDK | 最低版本 | 入口 |
| --- | --- | --- |
| Java（离线） | DashScope ≥ 2.21.1 | `TingWuParam` |
| Java（实时） | DashScope ≥ 2.21.7 | `TingWuRealtimeParam` / `TingWuRealtime` |
| Python（离线） | DashScope ≥ 1.24.1，Python ≥ 3.9 | `TingWu.call(model, user_defined_input, parameters, api_key)` |
| Python（实时） | DashScope ≥ 1.24.4 | `TingWuRealtime` + `TingWuRealtimeCallback` |

实时接口关键参数（[tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md)）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `appId` | 是 | 应用 ID |
| `format` | 是 | pcm、wav、mp3、opus、speex、aac、amr；opus/speex 需 ogg 封装，wav 需 pcm 编码 |
| `sampleRate` | 否 | **仅支持 16000 Hz** |
| `maxEndSilence` | 否 | 最大静音时长（ms），超时判定一句话结束 |
| `terminology` | 否 | 纠正指令集 ID |
| `callback` | Python 必填 | 实时事件与结果回调 |

前端可参考 [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) 的开源 JS SDK 快速搭建 Demo（注意：其依赖包未发布到公共 npm，二次开发需自行重命名包名）。

### 2.5 异步结果回调

除轮询 `GetTask` 外，可配置 HTTP 回调或阿里云 EventBridge 回调，两者 `data` 字段与通知节奏一致。要点（[通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)）：

- **仅 SDK/API 提交的任务触发回调**，百炼控制台提交的任务不触发。
- 使用 EventBridge 需先开通并授权。
- 回调 URL 校验失败会返回 `VerifyFailed`。

## 三、计费

| Agent | 音频处理 | 纯文本处理 |
| --- | --- | --- |
| 汽车销售服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 通用服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 购车客户画像 | 转写 0.6 + 线索/试驾意向/一句话画像 0.064 + 详细关注点 0.13 元/小时 | 0.95 / 1.9 元/千次 |
| 工业生产指令转写 | —（文档仅列文本计费） | 1.9 元/千次 |
| 智能纪要 | ASR 0.6；大模型每项能力 0.064（叠加计费）；多模态 0.64；实时翻译 4 / 离线翻译 0.5 元/小时 | 0.95 元/千次 |

- 音频按阿里云账号下录音总时长汇总、**按秒折算**：`(实际秒数/3600) × 单价`。
- 文本按输入 token 计次：**每 150 tokens 计 1 次，不足 150 也计 1 次**（400 tokens = 3 次）。
- 智能纪要多项大模型能力叠加，例如关键词 + 章节速览 = 0.128 元/小时。

**特惠 ASR 资源包**（[特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)）：

- 可抵扣汽车销售服务洞察、购车客户画像、通用服务洞察、智能纪要四个 Agent 的转写时长；**不可抵扣工业语音指令**。
- 模型为 Paraformer-v2 / Paraformer-realtime-v2 定制版，支持热词但**无法效果调优**；离线转写走 Batch，**24 小时内返回**。
- 有效期 3 个月，不支持退款；建议先买 350 小时（210 元，0.6 元/小时）验证效果。
- 需在项目详情中勾选"使用特惠转写资源包"才生效。

> **注意**：资源包价格表存在数据异常——1,500,000 小时档单价 0.03520 元/小时低于 2,000,000 小时档的 0.03990 元/小时（单价倒挂），且 4,500,000 / 9,000,000 小时档总价写作"15,1200 元""25,2000 元"（分位符位置错误）。采购前请以购买页实际报价为准。

> **注意**：工业生产指令转写的产品概述只给出"纯文本 1.9 元/千次"，但资源包文档提到"工业语音指令的转写次数"，暗示其语音链路按次计费。音频侧计费口径在文档间不一致，建议以控制台账单为准。

## 四、限制与注意事项

**输入限制**

- 音视频文件 ≤ **6 GB**；音频支持 mp3/wav/m4a/wma/aac/ogg/amr/flac/aiff，视频支持 mp4/wmv/m4v/flv/rmvb/dat/mov/mkv/webm/avi/mpeg/3gp/ogg。
- 文本必须逐行 `发言人: 内容`，否则报 `Agent.InputTextFormatError`。
- 实时接口采样率仅 16000 Hz；工业一句话识别单条音频 ≤ 60s。

**应用与指令集配额**

- 工业生产指令转写、智能纪要：单账号最多 **100 个应用**。
- 指令集最多 **10 个**，在所有工业指令转写应用间**共享**；每个指令集 ≤ 1000 行，每条指令 2–30 字符，仅支持中文/英文/数字，不支持符号；上传格式 .xlsx/.xls/.csv/.txt。

**dataId 复用规则（易踩坑）**

- `dataId` 必须属于**同一账号、同一应用、同一模型**，否则报 `Agent.InputDataIdSSRF` / `Agent.InputDataIdNotMatchAppOrModel`。
- **百炼控制台产生的 dataId 不允许 SDK/API 调用**（`Agent.InputInvalidDataId`）。

> **注意**：[使用指南（购车客户画像）](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) 描述可填写"通义听悟 Agent 历史已完成的转写任务 ID"，而汽车销售/通用服务洞察/智能纪要的使用指南均限定为"**当前应用**历史已完成的转写任务 ID"。结合错误码约束，应以后者（同应用同模型）为准。

**其他**

- 控制台界面化配置**发布后才对 API 生效**。
- 实时会议 `dataId` 有效期 24 小时；纪要需主动触发生成。
- 常见错误码：`BIL.UserArrears`（欠费）、`BIL.ServiceNotActivate`（未开通）、`Agent.AppNotExist`、`Agent.AppNotPublished`、`Agent.ModelNotCompatibleWithAppId`。完整列表见 [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md)。

> **注意**：智能纪要的 API `model` 参数为 `tingwu-meeting`，而控制台应用路径为 `tingwu-meeting-summary`，两者不同名，接入时勿混用。

## 来源文档

- [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tingwu-agent)
- [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md) · [官网](https://help.aliyun.com/zh/model-studio/product-introduction-2)
- [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-ram-agent)
- [汽车销售服务洞察](../../raw/_short/tingwu-automotive-service-insights-94d0acc8e49a880f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights)
- [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-overview)
- [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/purchase-and-use-discount-asr)
- [API参考](../../raw/_short/tingwu-automotive-service-insights-api-86d5370ec77024c9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api)
- [GetTask - 查询汽车销售服务洞察任务状态和结果](../../raw/_short/tingwu-automotive-service-insights-api-get-task-67ae4401f0d3ed1a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-get-task)
- [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile)
- [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-overview)
- [使用指南](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-guidelines)
- [业务流程](../../raw/_short/tingwu-automotive-customer-profile-process-7e2c6dcbe4b56a41.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-process)
- [API参考](../../raw/_short/tingwu-automotive-customer-profile-api-9e1f3b05a5915147.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api)
- [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-create-task)
- [通用服务洞察](../../raw/_short/tingwu-service-insights-658fd09d5945f4bb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights)
- [GetTask - 查询购车客户画像任务状态和结果](../../raw/_short/tingwu-automotive-customer-profile-api-get-task-449bd77e22d5dfa9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-get-task)
- [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-create-task)
- [使用指南](../../raw/_short/tingwu-service-insights-guidelines-735725645b24ed82.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-guidelines)
- [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-overview)
- [业务流程](../../raw/_short/tingwu-service-insights-process-25e2f0065e5f77fd.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-process)
- [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-create-task)
- [API参考](../../raw/_short/tingwu-service-insights-api-b25dc9a7a1218e0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api)
- [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-get-task)
- [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction)
- [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-guidelines)
- [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-overview)
- [业务流程](../../raw/_short/tingwu-industrial-instruction-process-15964a505b13c244.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-process)
- [API参考](../../raw/_short/tingwu-industrial-instruction-api-99711776ad62e866.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api)
- [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api-websocket)
- [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting)
- [使用指南](../../raw/_short/tingwu-meeting-summary-guidelines-d549decfef766374.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-guidelines)
- [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview)
- [业务流程](../../raw/_short/tingwu-meeting-summary-process-861ccc8ce52c4e4e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-process)
- [API参考](../../raw/_short/tingwu-meeting-api-10399fd8fe3602ba.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api)
- [CreateTask - 创建离线会议纪要任务](../../raw/_short/tingwu-meeting-offline-api-create-task-02e8870239b7a8b2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-create-task)
- [离线会议](../../raw/_short/tingwu-meeting-offline-api-usage-efc58e23392b0c0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-usage)
- [GetTask - 获取离线会议纪要任务结果](../../raw/_short/tingwu-meeting-offline-api-get-task-ef55d4def8d24682.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-get-task)
- [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-usage)
- [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-websocket)
- [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-create-task)
- [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) · [官网](https://help.aliyun.com/zh/model-studio/open-source-js-sdk)
- [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk)
- [GetTask - 查询实时会议纪要生成任务状态和结果](../../raw/_short/tingwu-meeting-api-get-task-b1c792d0c6f92109.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-get-task)
- [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java)
- [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python)
- [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java-realtime)
- [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python-realtime)
- [最佳实践](../../raw/_short/tingwu-agent-best-practices-502511aa58255e97.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-best-practices)
- [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-async-get-task-result)
- [听悟 Agent 常见问题](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-faq)
- [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-error-information-query)
- [使用指南](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-guidelines)
- [业务流程](../../raw/_short/tingwu-automotive-service-insights-process-6b48f7163c15b3c4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-process)


