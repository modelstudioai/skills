# agent development official application tingwu agent

通义听悟 Agent 是百炼应用广场中的一组官方音视频智能分析应用，融合语音识别（ASR）与千问系列大模型（含 SFT 微调洞察模型、ccai-pro），面向汽车销售服务洞察、购车客户画像、通用服务质检、工业语音指令转写和会议智能纪要五类场景。开发者在控制台创建并发布应用后，通过 DashScope HTTP API 或 WebSocket 协议接入，也可使用 Java/Python SDK 调用。本文汇总五个子 Agent 的模型能力、关键参数、调用方式、计费与常见限制。

## 一、子 Agent 与支持的模型

| 子 Agent | model 取值 | 核心能力 | 底层模型 |
| --- | --- | --- | --- |
| 汽车销售服务洞察 | `tingwu-automotive-service-insights` | 电话邀约/门店接待/试乘试驾/售后全流程服务质检 | 汽车领域 ASR + SFT 洞察模型 |
| 购车客户画像 | `tingwu-automotive-customer-profile` | 车型配置、乘坐体验、用车成本、竞品反馈、订单优惠等关注点画像；线索评分、试驾意向评分 | ccai-pro（强化语义理解与指令遵循） |
| 通用服务洞察 | `tingwu-service-insights` | 电销、地推、门店、售后、客服、工单质检 | 通用 ASR + SFT 洞察模型 |
| 工业生产指令转写 | `tingwu-industrial-instruction` | 高噪环境语音指令识别与纠错，支持指令集定制 | 一句话识别及翻译 V1.0（≤60s 音频） |
| 智能纪要 | `tingwu-meeting` | 实时/离线转写、章节速览、摘要、思维导图、待办、PPT 提取、口语书面化、自定义 Prompt | ASR + 大模型 + 多模态 |

各子 Agent 的定位与功能清单见 [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md)。

### 可选转写模型（洞察类 / 智能纪要）

内容来源为音频文件时需指定转写模型：

- **汽车领域模型**（中/英/粤）
- **paraformer-v2**（中/英/日/韩/粤）
- **paraformer-8k-v2**（中文，电话 8k 场景）
- **教育领域模型**（中/英）

音频类型二选一：`电话录音 或 16K及以上单声道`、`16K及以上多声道（车载设备录制）`。详见 [使用指南（汽车销售服务洞察）](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md)。

### 工业指令转写的语种与指令集

- 输入语种支持「多语种自动识别」或指定单语种：中、英、粤、韩、日、德、法、俄、意大利、西班牙语。
- 指令集用于纠正专业词汇（如「左翼子板」「漆渣」「肠系膜上动脉栓塞」）：
  - 文件格式 `.xlsx / .xls / .csv / .txt`；
  - 每个指令集最多 **1000 行**，每条指令长度 **2–30 字符**；
  - 仅支持中文、英文、数字，**不支持符号**；
  - 账号下最多 **10 个指令集**，在所有工业指令转写应用间共享。

> **注意**：[产品概述（工业生产指令转写）](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) 中「大模型驱动，转写准确率行业领先」小节的正文误用了汽车销售洞察的销售转化描述，与该 Agent 实际能力无关，请以「产品简介」和「使用指南」为准。

## 二、关键参数

### 2.1 HTTP 异步任务（洞察类 / 离线纪要）

统一接入地址与方法：

```http
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
Authorization: Bearer {api-key}
Content-Type: application/json
```

CreateTask 主要请求参数（以通用服务洞察为例，其余子 Agent 结构一致，仅 `model` 不同）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 业务类型，取上表中的固定值 |
| `input.appId` | string | 是 | 控制台应用配置页获取的应用 ID |
| `input.task` | string | 是 | 任务类型（创建任务 / `getTask`） |
| `input.fileUrl` | string | 三选一 | 待分析文件的 OSS URL（带签名） |
| `input.text` | string | 三选一 | 待分析文本，每行须为 `${发言人名称}: ${发言人内容}` |
| `input.dataId` | string | 三选一 | 复用已解析完成的历史任务 ID，可省去转写费用 |

GetTask 只需 `model` + `input.task=getTask` + `input.dataId`。返回体关键字段：

- `output.status`：`0` 成功 / `1` 进行中 / `2` 失败；
- `output.errorCode` / `output.errorMessage`：任务提交成功但执行失败时的错误信息（如 `TSC.FileError`）；
- `request_id`、`usage`。

完整字段与示例见 [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) 与 [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md)。

### 2.2 WebSocket 实时接口（工业指令 / 实时纪要）

```http
wss://dashscope.aliyuncs.com/api-ws/v1/inference
Authorization: Bearer {api-key}
Upgrade: websocket
Connection: Upgrade
```

- 控制指令以 Text Frame 发送 JSON：`run-task`（开始）、`finish-task`（结束），必须严格遵循时序图顺序，否则可能运行失败。
- 音频以 Binary Frame 推送。
- 实时 SDK 侧关键参数（Java `TingWuRealtimeParam` / Python `TingWuRealtime`）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `appId` | 是 | 应用 ID |
| `format` | 是 | `pcm / wav / mp3 / opus / speex / aac / amr`；opus、speex 需 ogg 封装，wav 需 pcm 编码 |
| `sampleRate` | 否 | **仅支持 16000 Hz** |
| `maxEndSilence` | 否 | 最大静音时长（ms），超时判定一句话结束 |
| `terminology` | 否 | 纠正指令集 ID |
| `callback` | 是（Python） | 实时事件与结果回调 |

协议细节参见 [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) 和 [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md)。

### 2.3 实时会议的调用链

1. `CreateTask`（`input.type=realtime`）创建会议，拿到 `dataId`；
2. 建立 WebSocket 流式送音频，实时拿识别/翻译结果；断开连接即暂停会议；
3. `dataId` **有效期 24 小时**内可重连恢复同一会议；
4. 会议结束后**必须主动再次调用 `CreateTask`** 创建纪要分析任务，Agent 不会自动生成；
5. `GetTask` 轮询纪要状态与结果（与离线纪要 GetTask 接口一致）。

流程说明见 [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md)。

## 三、使用方式

### 3.1 控制台配置流程

1. [开通通义听悟 Agent 服务](https://common-buy.aliyun.com/?commodityCode=sfm_TingWuAgent_public_cn)，一次开通即可使用全系子 Agent。
2. 在对应子 Agent 控制台点击**创建应用**（工业指令转写、智能纪要明确上限 **100 个应用**）。
3. 调试配置：选择内容来源 → 转写模型/音频类型 → 制定洞察规则或画像规则 → 反复体验效果。
4. **发布应用**。界面化配置只有发布后才对 API 生效。
5. 复制控制台「API 接入」页自动生成的参考代码进行集成。

内容来源共三类（智能纪要额外支持「实时转写」）：

- **音频文件**：mp3、wav、m4a、wma、aac、ogg、amr、flac、aiff；视频 mp4、wmv、m4v、flv、rmvb、dat、mov、mkv、webm、avi、mpeg、3gp、ogg。**单文件 ≤ 6 GB**。
- **通义听悟任务**：填入历史已完成任务的 TaskID，复用转写结果节省成本。
- **对话内容**：按 `发言人1：内容` / `销售：内容` 格式逐行录入。

### 3.2 SDK

| SDK | 最低版本要求 |
| --- | --- |
| Python（离线） | DashScope ≥ 1.24.1，Python ≥ 3.9 |
| Python（实时） | DashScope ≥ 1.24.4 |
| Java（离线） | DashScope ≥ 2.21.1 |
| Java（实时） | DashScope ≥ 2.21.7 |

Python 通过 `TingWu.call(model, user_defined_input, parameters, api_key)` 调用；Java 使用 `TingWuParam.builder()` 构造参数。参考 [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md)、[服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) 及对应的 realtime 文档。

前端可用开源 JS SDK 快速搭建智能纪要 Demo（文件处理、实时录音、纪要二次 AI 整理），见 [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md)。该项目的依赖包**未发布到公共 npm 仓库**，二次开发或发布需自行重命名包名。

### 3.3 异步结果的两种获取方式

- **主动轮询** `GetTask`；
- **回调通知**：支持 HTTP 回调与阿里云 EventBridge 两种方式，二者 `data` 字段结构与通知节奏一致。使用 EventBridge 需先开通并授权。

> **注意**：回调**仅对 SDK/API 提交的任务触发**，在百炼控制台提交的任务不会触发回调；另外控制台产生的 `dataId` 不允许 SDK 调用（错误码 `Agent.InputInvalidDataId`）。详见 [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)。

### 3.4 RAM 子账号授权

需要**两侧同时授权**才能调用：

1. RAM 控制台：为子账号添加 `AliyunTingwuFullAccess` 权限策略；
2. 百炼控制台「权限管理」：添加 RAM 用户/角色，并为其配置权限（如管理员）。

步骤见 [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md)。

## 四、计费

| 子 Agent | 音频处理 | 纯文本处理 |
| --- | --- | --- |
| 汽车销售服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 通用服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 购车客户画像 | 转写 0.6 + 线索/试驾意向/一句话画像 0.064 + 详细关注点分析 0.13（元/小时，按需叠加） | 线索类 0.95、详细关注点 1.9（元/千次） |
| 工业生产指令转写 | — | 1.9 元/千次 |
| 智能纪要 | ASR 0.6；每项大模型能力 0.064；多模态 PPT 0.64；实时翻译 4 / 离线翻译 0.5（元/小时） | 0.95 元/千次 |

计量口径：

- 音频按秒折算：`(实际录音秒数 / 3600) × 单价`，账号下所有录音时长汇总出账。
- 文本按次：**每 150 tokens 计 1 次，不足 150 也计 1 次**（400 tokens = 3 次）。
- 智能纪要的大模型能力**分别可选、独立计费、叠加计算**（如关键词 + 章节速览 = 0.064 + 0.064 = 0.128 元/小时）；多个自定义 Prompt 同样叠加。

### 特惠 ASR 资源包

可购买特价 ASR 资源包抵扣转写时长，规格从 350 小时（210 元，0.6 元/小时）到 900 万小时（0.028 元/小时）不等。要点：

- 可抵扣**汽车销售服务洞察、购车客户画像、通用服务洞察、智能纪要**四个 Agent 的转写时长，**不能抵扣工业语音指令的转写次数**；
- 有效期 **3 个月，不支持退款**；
- 模型为 Paraformer-v2 / Paraformer-realtime-v2 的定制版，**支持热词但无法效果调优**，建议先买 350 小时验证效果；
- 离线转写走 Batch 方式，**24 小时内返回结果**；
- 需在项目详情中勾选「使用特惠转写资源包」才生效。

详见 [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)。

> **注意**：该文档的价格表中，2,000,000 小时档单价（0.03990 元/小时）高于 1,500,000 小时档（0.03520 元/小时），不符合「量大价优」的递减规律；另有两行总价写作「15,1200 元」「25,2000 元」，疑为排版错误。下单前请以购买页实际价格为准。

## 五、限制与注意事项

**鉴权与安全**

- API Key 必须配置到环境变量，禁止硬编码或提交到代码仓库。
- 面向第三方临时授权或高风险操作场景，建议使用**临时鉴权 Token（有效期 60 秒）**，用法是把 Authorization 中的 API Key 替换为该 Token。

**输入约束**

- 单文件 ≤ 6 GB；文本每行必须为 `发言人: 内容` 格式，否则报 `Agent.InputTextFormatError`。
- `fileUrl` / `text` / `dataId` **三者互斥且必选其一**。
- `dataId` 必须属于同一账号、同一应用与模型，否则报越权或不匹配错误。
- 实时接口采样率仅支持 16000 Hz；工业指令单条音频最长 60s。

**应用状态**

- 应用必须**已发布**才能被 API 调用（`Agent.AppNotPublished`）；`model` 与 `appId` 必须匹配（`Agent.ModelNotCompatibleWithAppId`）。
- 欠费（`BIL.UserArrears`）或未开通服务（`BIL.ServiceNotActivate`）会直接拒绝请求。

完整错误码对照见 [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md)。

> **注意**：关于历史任务复用范围，各文档表述不一致——汽车销售服务洞察与通用服务洞察的使用指南写的是「**当前应用**历史已完成的转写任务 ID」，而购车客户画像的使用指南写的是「通义听悟 Agent 历史已完成的转写任务 ID」。结合错误码 `Agent.InputDataIdNotMatchAppOrModel`（dataId 与应用或模型不匹配）判断，实际应按**同应用、同模型**约束处理，跨 Agent 复用 TaskID 不可靠。

## 来源文档

- [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md) · [官网](https://help.aliyun.com/zh/model-studio/product-introduction-2)
- [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tingwu-agent)
- [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-ram-agent)
- [汽车销售服务洞察](../../raw/_short/tingwu-automotive-service-insights-94d0acc8e49a880f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights)
- [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/purchase-and-use-discount-asr)
- [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-overview)
- [业务流程](../../raw/_short/tingwu-automotive-service-insights-process-6b48f7163c15b3c4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-process)
- [使用指南](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-guidelines)
- [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-create-task)
- [API参考](../../raw/_short/tingwu-automotive-service-insights-api-86d5370ec77024c9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api)
- [GetTask - 查询汽车销售服务洞察任务状态和结果](../../raw/_short/tingwu-automotive-service-insights-api-get-task-67ae4401f0d3ed1a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-get-task)
- [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile)
- [使用指南](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-guidelines)
- [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-overview)
- [业务流程](../../raw/_short/tingwu-automotive-customer-profile-process-7e2c6dcbe4b56a41.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-process)
- [API参考](../../raw/_short/tingwu-automotive-customer-profile-api-9e1f3b05a5915147.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api)
- [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-create-task)
- [GetTask - 查询购车客户画像任务状态和结果](../../raw/_short/tingwu-automotive-customer-profile-api-get-task-449bd77e22d5dfa9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-get-task)
- [通用服务洞察](../../raw/_short/tingwu-service-insights-658fd09d5945f4bb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights)
- [使用指南](../../raw/_short/tingwu-service-insights-guidelines-735725645b24ed82.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-guidelines)
- [业务流程](../../raw/_short/tingwu-service-insights-process-25e2f0065e5f77fd.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-process)
- [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-overview)
- [API参考](../../raw/_short/tingwu-service-insights-api-b25dc9a7a1218e0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api)
- [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-create-task)
- [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-get-task)
- [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction)
- [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-overview)
- [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-guidelines)
- [业务流程](../../raw/_short/tingwu-industrial-instruction-process-15964a505b13c244.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-process)
- [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api-websocket)
- [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting)
- [API参考](../../raw/_short/tingwu-industrial-instruction-api-99711776ad62e866.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api)
- [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview)
- [业务流程](../../raw/_short/tingwu-meeting-summary-process-861ccc8ce52c4e4e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-process)
- [使用指南](../../raw/_short/tingwu-meeting-summary-guidelines-d549decfef766374.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-guidelines)
- [API参考](../../raw/_short/tingwu-meeting-api-10399fd8fe3602ba.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api)
- [离线会议](../../raw/_short/tingwu-meeting-offline-api-usage-efc58e23392b0c0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-usage)
- [CreateTask - 创建离线会议纪要任务](../../raw/_short/tingwu-meeting-offline-api-create-task-02e8870239b7a8b2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-create-task)
- [GetTask - 获取离线会议纪要任务结果](../../raw/_short/tingwu-meeting-offline-api-get-task-ef55d4def8d24682.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-get-task)
- [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-create-task)
- [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-usage)
- [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-websocket)
- [GetTask - 查询实时会议纪要生成任务状态和结果](../../raw/_short/tingwu-meeting-api-get-task-b1c792d0c6f92109.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-get-task)
- [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) · [官网](https://help.aliyun.com/zh/model-studio/open-source-js-sdk)
- [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk)
- [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python)
- [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java)
- [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python-realtime)
- [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java-realtime)
- [最佳实践](../../raw/_short/tingwu-agent-best-practices-502511aa58255e97.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-best-practices)
- [听悟 Agent 常见问题](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-faq)
- [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-async-get-task-result)
- [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-error-information-query)


