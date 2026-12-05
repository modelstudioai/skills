# agent development official application tingwu agent

通义听悟 Agent 是百炼应用广场中的一组官方音视频智能分析应用，将语音识别（ASR）与千问系列大模型/SFT 洞察模型组合为可直接调用的服务。它包含汽车销售服务洞察、购车客户画像、通用服务洞察、工业生产指令转写、智能纪要五个子 Agent，统一通过 DashScope HTTP 接口（离线任务）和 WebSocket 接口（实时流式）接入。开发者在控制台创建并发布应用后，用 `appId` + `model` 即可发起任务，无需自行编排 ASR 与大模型链路。

## 一、子 Agent 与 model 取值

所有离线任务共用同一个接入地址，靠 `model` 字段区分业务类型：

| 子 Agent | `model` 取值 | 主要能力 |
| --- | --- | --- |
| 汽车销售服务洞察 | `tingwu-automotive-service-insights` | 电话邀约/门店接待/试乘试驾/售后全流程质检，汽车领域 ASR + SFT 洞察模型 |
| 购车客户画像 | `tingwu-automotive-customer-profile` | 车型配置、乘坐体验、用车成本、竞品反馈等关注点画像；线索评分、试驾意向评分 |
| 通用服务洞察 | `tingwu-service-insights` | 电销、地推、门店、售后、客服、工单等通用场景质检 |
| 工业生产指令转写 | `tingwu-industrial-instruction` | 工业专业术语指令纠错，仅走 WebSocket 实时协议 |
| 智能纪要 | `tingwu-meeting` | 章节速览、全文摘要、发言总结、要点回顾、思维导图、关键词、待办、口语书面化、PPT 提取、自定义 Prompt |

各子 Agent 的定位与功能清单见 [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md)，完整文档目录见 [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md)。

### 可选转写模型

内容来源为音频文件时，控制台可选择：

- 汽车领域模型（中/英/粤）
- `paraformer-v2`（中/英/日/韩/粤）
- `paraformer-8k-v2`（中文，电话 8k 场景）
- 教育领域模型（中/英）

音频类型分两类：**电话录音或 16K 及以上单声道**、**16K 及以上多声道（车载设备录制）**。

> **注意**：[产品概述（工业生产指令转写）](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) 的"大模型驱动"优势段落中混入了"实时监测销售关键环节""提升潜在客户转化率"等汽车销售文案，与工业指令场景不符，疑为文档复制残留；同文档声称支持德/法/俄/意/西等语种，而智能纪要产品概述列出的转写语种为中/英/粤/日/韩/德/法/俄，两处语种范围不一致，实际以控制台可选项为准。

## 二、使用方式

### 1. 开通与授权

1. 开通通义听悟 Agent 服务（一次开通即可使用全系子 Agent）。
2. 获取 API Key 并配置到环境变量，禁止硬编码。临时/第三方调用场景可用有效期 60 秒的临时鉴权 Token 替换 API Key。
3. RAM 子账号需**双重授权**：RAM 控制台授予 `AliyunTingwuFullAccess`，同时在百炼控制台"权限管理"中添加该 RAM 用户并授予管理员权限。详见 [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md)。

### 2. 控制台流程

创建应用 → 调试配置（选择内容来源、转写模型、音频类型，制定洞察/画像规则）→ 体验效果 → **发布应用** → 参照"API 接入"页自动生成的参考代码开发。

> **注意**：应用未发布直接调用会返回 `Agent.AppNotPublished`；界面化配置只有在发布后才对 API 生效。

### 3. 离线任务 API（CreateTask / GetTask）

```http
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
Authorization: Bearer {api-key}
Content-Type: application/json
```

关键请求参数：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `model` | 是 | 业务类型，见上表 |
| `input.appId` | 是 | 控制台应用配置页获取 |
| `input.task` | 是 | 创建任务时为对应任务类型；查询时固定 `getTask` |
| `input.fileUrl` | 三选一 | 音视频文件的 OSS URL（带签名） |
| `input.text` | 三选一 | 对话文本，每行 `${发言人名称}: ${发言人内容}` |
| `input.dataId` | 三选一 | 复用已解析完成的任务 ID，节省转写费用 |

`fileUrl` / `text` / `dataId` **互斥且必选其一**。查询任务只需 `model` + `input.task=getTask` + `input.dataId`，返回 `output.status`：`0` 成功、`1` 进行中、`2` 失败（失败时读 `output.errorCode` / `errorMessage`）。参数细节参见 [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) 与 [GetTask - 查询任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md)。

### 4. 实时流式（WebSocket）

```http
wss://dashscope.aliyuncs.com/api-ws/v1/inference
Authorization: Bearer {api-key}
Upgrade: websocket
Connection: Upgrade
```

控制指令以 Text Frame 发送 JSON：`run-task` 开始转写、`finish-task` 结束，音频以 Binary Frame 推送。**必须严格遵循时序图顺序**，否则可能运行失败。协议见 [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) 和 [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md)。

智能纪要实时会议的完整链路（[实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md)）：

1. `CreateTask`（`input.type=realtime`）创建会议，拿到 `dataId`；
2. WebSocket 流式送音频，实时拿识别/翻译结果；断开连接即暂停，`dataId` 有效期 **24 小时**内可重连恢复；
3. 会议结束后**必须主动再调一次 `CreateTask`** 才会生成纪要，Agent 不会自动创建分析任务；
4. `GetTask` 轮询纪要状态与结果（与离线纪要查询接口一致）。

### 5. SDK

| SDK | 最低版本要求 |
| --- | --- |
| Python（离线，`TingWu.call`） | DashScope ≥ 1.24.1，Python ≥ 3.9 |
| Java（离线，`TingWuParam`） | DashScope ≥ 2.21.1 |
| Python 实时（`TingWuRealtime`） | DashScope ≥ 1.24.4 |
| Java 实时（`TingWuRealtimeParam`） | DashScope ≥ 2.21.7 |

安装与示例见 [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md)、[服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md)、[tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md)。前端可用开源 JS SDK 快速搭 Demo，见 [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md)（其依赖包未发布到公共 npm，二次发布需自行改名）。

### 6. 异步结果获取

除轮询 `GetTask` 外，可配置 HTTP 回调或阿里云 EventBridge 回调，两者 `data` 字段与通知节奏一致。注意：**仅 SDK/API 提交的任务触发回调，百炼控制台提交的任务不触发**。实现见 [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)。

## 三、计费要点

| 子 Agent | 音频处理 | 纯文本处理 |
| --- | --- | --- |
| 汽车销售服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 通用服务洞察 | 0.73 元/小时 | 1.9 元/千次 |
| 购车客户画像 | 转写 0.6 + 线索/试驾意向/一句话画像 0.064 + 详细关注点 0.13 元/小时 | 0.95 / 1.9 元/千次 |
| 工业生产指令转写 | — | 1.9 元/千次 |
| 智能纪要 | ASR 0.6；每项大模型能力 0.064；多模态 PPT 0.64；实时翻译 4 / 离线翻译 0.5 元/小时 | 0.95 元/千次 |

- 音频按秒累计：`(录音秒数 / 3600) × 单价`，账号下所有录音汇总出账。
- 纯文本按 token 计次：**每 150 tokens 记 1 次，不足 150 也记 1 次**（400 tokens = 3 次）。
- 智能纪要的大模型能力**按项叠加**，如关键词 + 章节速览 = 0.128 元/小时。

特惠 ASR 资源包（Paraformer-v2 / Paraformer-realtime-v2 定制版，支持热词、不可调优）可抵扣汽车销售服务洞察、购车客户画像、通用服务洞察、智能纪要四个 Agent 的转写时长，**不能抵扣工业语音指令转写次数**；有效期 3 个月、不支持退款、离线转写走 Batch 24 小时内返回。需在项目详情勾选"使用特惠转写资源包"才生效。规格与单价见 [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)。

> **注意**：特惠资源包价格表中 2,000,000 小时档单价（0.03990 元/小时）高于 1,500,000 小时档（0.03520 元/小时），不符合"量大价优"趋势；另有两档总价写作"15,1200 元""25,2000 元"，分隔位明显异常。采购前请以购买页实际报价核对。

## 四、限制与注意事项

**输入限制**

- 音频格式：mp3、wav、m4a、wma、aac、ogg、amr、flac、aiff；视频格式：mp4、wmv、m4v、flv、rmvb、dat、mov、mkv、webm、avi、mpeg、3gp、ogg。单文件 **≤ 6 GB**。
- 实时接口采样率**仅支持 16000 Hz**；流式音频格式 pcm、wav、mp3、opus、speex、aac、amr（opus/speex 需 ogg 封装，wav 需 pcm 编码）。
- 工业指令模型为一句话识别及翻译 V1.0，单次音频**最长 60 秒**。
- 工业指令集：每个最多 1000 行，每条 2–30 字符，仅中英文和数字、不支持符号；最多 10 个指令集，且在该账号所有工业指令应用间共享。上传格式 .xlsx/.xls/.csv/.txt。
- 应用数量：工业指令转写与智能纪要明确上限 100 个；其他子 Agent 文档仅写"支持创建多个应用"，未给出上限。

**调用约束**

- `dataId` 有账号与应用归属校验，跨账号/跨应用使用会报 `Agent.InputDataIdSSRF` 或 `Agent.InputDataIdNotMatchAppOrModel`。
- 来自百炼控制台的 `dataId` **不允许 SDK 调用**（`Agent.InputInvalidDataId`）。
- `model` 与 `appId` 必须匹配，否则 `Agent.ModelNotCompatibleWithAppId`。
- 文本输入必须逐行 `发言人: 内容`，否则 `Agent.InputTextFormatError`。
- 欠费 `BIL.UserArrears`、未开通 `BIL.ServiceNotActivate` 需先充值/开通。完整错误码见 [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md)。

> **注意**：关于历史 TaskID 的复用范围，[使用指南（汽车销售服务洞察）](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md) 与通用服务洞察、智能纪要写的是"**当前应用**历史已完成的转写任务 ID"，而 [使用指南（购车客户画像）](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) 写的是"通义听悟 Agent 历史已完成的转写任务 ID"（未限定当前应用）。结合错误码中的 dataId 与应用匹配校验，建议按"同应用内复用"实现，跨应用复用前先小流量验证。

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


