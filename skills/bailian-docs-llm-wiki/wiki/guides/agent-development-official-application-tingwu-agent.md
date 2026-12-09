# agent development official application tingwu agent

通义听悟 Agent 是百炼平台应用广场中的一组官方音视频智能分析应用，融合语音识别（ASR）与千问大模型能力，覆盖汽车销售服务洞察、购车客户画像、通用服务洞察、工业生产指令转写和智能纪要五个子 Agent。开发者通过控制台创建并发布应用后，使用 DashScope HTTP API 或 WebSocket 协议接入，支持 Java/Python SDK 及异步回调获取结果。整体产品结构与入口见 [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md) 和 [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md)。

## 子 Agent 与模型标识

调用时 `model` 字段固定为对应业务类型：

| 子 Agent | model 值 | 核心能力 | 接入方式 |
| --- | --- | --- | --- |
| 汽车销售服务洞察 | `tingwu-automotive-service-insights` | 电话邀约/门店接待/试驾/售后全流程质检，汽车领域 ASR + SFT 洞察模型 | HTTP CreateTask / GetTask |
| 购车客户画像 | `tingwu-automotive-customer-profile` | 线索评分、试驾意向评分、一句话画像、详细关注点分析，使用 ccai-pro 模型 | HTTP CreateTask / GetTask |
| 通用服务洞察 | `tingwu-service-insights` | 电销、客服、工单等场景服务质检，通用 ASR + SFT 洞察模型 | HTTP CreateTask / GetTask |
| 工业生产指令转写 | `tingwu-industrial-instruction` | 高噪环境语音指令识别与纠错，支持自定义指令集 | WebSocket 实时 |
| 智能纪要 | `tingwu-meeting` | 实时/离线转写、章节速览、摘要、待办、思维导图、PPT 提取、翻译 | HTTP + WebSocket |

### 可选转写模型（音频文件输入时）

洞察类与智能纪要 Agent 支持以下 ASR 模型（详见各使用指南，如 [使用指南（汽车销售服务洞察）](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md)）：

- 汽车领域模型（中英粤）
- paraformer-v2（中英日韩粤）
- paraformer-8k-v2（中文）
- 教育领域模型（中英）

音频类型分为「电话录音或 16K 及以上单声道」和「16K 及以上多声道（车载设备录制）」。工业指令转写使用「一句话识别及翻译 V1.0 模型」，单次最长 60s，支持中、英、粤、韩、日、德、法、俄、意、西十种语言或多语种自动识别。

## 关键参数

### HTTP 任务接口（洞察类 / 离线纪要）

统一接入地址与请求头：

```http
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
Authorization: Bearer {api-key}
Content-Type: application/json
```

CreateTask 主要参数（以 [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) 为例）：

| 参数 | 说明 |
| --- | --- |
| `model` | 业务类型，见上表 |
| `input.appId` | 必填，控制台应用配置页获取，应用须已发布 |
| `input.fileUrl` / `input.text` / `input.dataId` | 三选一互斥：音频 OSS 地址 / 对话文本 / 已完成转写任务 ID（复用可省转写费用） |
| `input.task` | 任务类型；GetTask 时固定为 `getTask` |

文本输入格式要求每行为 `${发言人名称}: ${发言人内容}`。GetTask 返回 `output.status`：`0` 成功、`1` 进行中、`2` 失败（失败时含 `errorCode`/`errorMessage`）。完整参数见 [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md)。

### WebSocket 实时接口（工业指令 / 实时会议）

接入地址 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`，建联需带 `Authorization: Bearer {api-key}` 及 WebSocket Upgrade 头。通过 Text Frame 发送 `run-task` / `finish-task` JSON 指令控制转写起止，必须严格遵循时序图调用。协议细节见 [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) 与 [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md)。

实时接口关键参数（SDK 层）：

- `appId`（必填）、`format`（必填，pcm/wav/mp3/opus/speex/aac/amr；opus/speex 需 ogg 封装，wav 需 pcm 编码）
- `sampleRate`：仅支持 16000 Hz
- `maxEndSilence`：最大静音时长（ms），超时判定一句话结束
- `terminology`：纠正指令集 ID（工业指令场景）

### 工业指令集限制

- 每个指令集最多 1000 行，每条指令 2–30 字符，仅支持中文、英文、数字，不支持符号
- 最多添加 10 个指令集，所有工业指令转写应用间共享
- 上传格式：.xlsx / .xls / .csv / .txt

## 使用方式

### 标准流程

1. **开通服务**：开通通义听悟 Agent 后即可使用全系子 Agent。
2. **创建应用**：在对应控制台页面创建应用（工业指令与智能纪要上限 100 个应用）。
3. **调试配置**：选择内容来源（音频文件 / 实时转写 / 历史 TaskID / 对话文本）、转写模型、洞察规则或画像规则，在线体验效果。
4. **发布应用**：界面化配置发布后才对 API 生效；未发布会报 `Agent.AppNotPublished`。
5. **API 接入**：控制台配置完成后自动生成参考代码。

### 实时会议调用链

按 [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md)：

1. CreateTask（`input.type=realtime`）创建会议，获取 `dataId`
2. WebSocket 流式传入音频，实时获取识别/翻译结果；断开连接即暂停，`dataId` 有效期 24h 内可重连恢复
3. 会议结束后**必须主动调用 CreateTask** 创建纪要分析任务，系统不会自动生成
4. GetTask 轮询纪要状态与结果（实时与离线纪要的 GetTask 接口一致）

### SDK

基于 DashScope SDK，版本要求见 [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) 等文档：

| SDK | 最低版本 |
| --- | --- |
| Java（离线） | DashScope ≥ 2.21.1 |
| Java（实时） | DashScope ≥ 2.21.7 |
| Python（离线） | DashScope ≥ 1.24.1，Python ≥ 3.9 |
| Python（实时） | DashScope ≥ 1.24.4 |

Java 使用 `TingWuParam` / `TingWuRealtimeParam` 构建参数；Python 通过 `TingWu.call()` 与 `TingWuRealtime`（回调式）调用。智能纪要另提供开源 JS SDK 前端 Demo（[智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md)），注意其依赖包未发布到公共 npm 仓库，二次开发需自行重命名包名。

### 异步结果获取

任务创建为异步接口，两种取结果方式（[通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)）：

- 主动轮询 GetTask
- 配置回调通知：HTTP 回调或阿里云 EventBridge（需先开通并授权），两者 `data` 字段与通知节奏一致

> **注意**：回调仅由 SDK/API 提交的任务触发，百炼控制台提交的任务不触发回调；且来自控制台的 `dataId` 不允许 SDK 调用（错误码 `Agent.InputInvalidDataId`）。

### RAM 子账号授权

需双重授权（[RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md)）：RAM 控制台授予 `AliyunTingwuFullAccess`，并在百炼控制台「权限管理」中添加该 RAM 用户并配置权限。

## 计费要点

| 项目 | 价格 |
| --- | --- |
| 汽车/通用服务洞察：音频处理 | 0.73 元/小时（按秒累计） |
| 购车客户画像：转写 | 0.6 元/小时 |
| 购车客户画像：线索评分/试驾意向/一句话画像 | 0.064 元/小时（文本 0.95 元/千次） |
| 购车客户画像：详细关注点分析 | 0.13 元/小时（文本 1.9 元/千次） |
| 智能纪要：ASR | 0.6 元/小时 |
| 智能纪要：各项大模型能力 | 各 0.064 元/小时，多能力叠加计费 |
| 智能纪要：PPT 提取+摘要 | 0.64 元/小时 |
| 智能纪要：实时翻译 / 离线翻译 | 4 / 0.5 元/小时 |
| 纯文本处理（洞察/工业指令） | 1.9 元/千次，每 150 tokens 计 1 次，不足也计 1 次 |

特惠 ASR 资源包（[特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)）：Paraformer-v2 / Paraformer-realtime-v2 定制版，支持热词但不可调优；有效期 3 个月、不支持退款；离线转写走 Batch，24 小时内返回；需在项目详情勾选「使用特惠转写资源包」生效。可抵扣四个 Agent 的转写时长，**不能抵扣工业语音指令的转写次数**。建议先购 350 小时验证效果再扩容。

> **注意**：特惠资源包价格表中 2,000,000 小时档单价（0.03990 元/小时）高于 1,500,000 小时档（0.03520 元/小时），与"量大更优惠"趋势不符，疑为原文数据错误，采购前请以购买页实际价格为准。

## 限制和注意事项

- **文件大小**：音视频文件不超过 6 GB；音频支持 mp3/wav/m4a/wma/aac/ogg/amr/flac/aiff，视频支持 mp4/wmv/m4v/flv/rmvb/dat/mov/mkv/webm/avi/mpeg/3gp/ogg。
- **鉴权安全**：API Key 应配置到环境变量，勿硬编码；临时调用场景可用时效 60 秒的临时鉴权 Token 直接替换 API Key。
- **dataId 校验**：`dataId` 必须属于同一账号、同一应用且与 model 匹配，否则报 `Agent.InputDataIdSSRF` / `Agent.InputDataIdNotMatchAppOrModel` 等错误，完整错误码见 [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md)。
- **实时采样率**：实时接口仅支持 16000 Hz。
- **欠费/未开通**：`BIL.UserArrears`（欠费）与 `BIL.ServiceNotActivate`（未开通）会直接拒绝请求。

> **注意**：[产品概述（工业生产指令转写）](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) 中"大模型驱动"一节的产品优势文案（销售转化、成交率等）与工业场景无关，疑为从汽车销售洞察文档复制的过时内容，请以功能描述与使用指南为准。

## 来源文档

- [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tingwu-agent)
- [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md) · [官网](https://help.aliyun.com/zh/model-studio/product-introduction-2)
- [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-ram-agent)
- [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/purchase-and-use-discount-asr)
- [汽车销售服务洞察](../../raw/_short/tingwu-automotive-service-insights-94d0acc8e49a880f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights)
- [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-overview)
- [使用指南](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-guidelines)
- [业务流程](../../raw/_short/tingwu-automotive-service-insights-process-6b48f7163c15b3c4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-process)
- [API参考](../../raw/_short/tingwu-automotive-service-insights-api-86d5370ec77024c9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api)
- [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-create-task)
- [GetTask - 查询汽车销售服务洞察任务状态和结果](../../raw/_short/tingwu-automotive-service-insights-api-get-task-67ae4401f0d3ed1a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-get-task)
- [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-overview)
- [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile)
- [业务流程](../../raw/_short/tingwu-automotive-customer-profile-process-7e2c6dcbe4b56a41.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-process)
- [使用指南](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-guidelines)
- [API参考](../../raw/_short/tingwu-automotive-customer-profile-api-9e1f3b05a5915147.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api)
- [GetTask - 查询购车客户画像任务状态和结果](../../raw/_short/tingwu-automotive-customer-profile-api-get-task-449bd77e22d5dfa9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-get-task)
- [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-create-task)
- [通用服务洞察](../../raw/_short/tingwu-service-insights-658fd09d5945f4bb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights)
- [业务流程](../../raw/_short/tingwu-service-insights-process-25e2f0065e5f77fd.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-process)
- [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-overview)
- [API参考](../../raw/_short/tingwu-service-insights-api-b25dc9a7a1218e0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api)
- [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-create-task)
- [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-get-task)
- [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction)
- [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-overview)
- [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-guidelines)
- [业务流程](../../raw/_short/tingwu-industrial-instruction-process-15964a505b13c244.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-process)
- [API参考](../../raw/_short/tingwu-industrial-instruction-api-99711776ad62e866.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api)
- [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api-websocket)
- [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting)
- [使用指南](../../raw/_short/tingwu-meeting-summary-guidelines-d549decfef766374.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-guidelines)
- [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview)
- [业务流程](../../raw/_short/tingwu-meeting-summary-process-861ccc8ce52c4e4e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-process)
- [API参考](../../raw/_short/tingwu-meeting-api-10399fd8fe3602ba.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api)
- [离线会议](../../raw/_short/tingwu-meeting-offline-api-usage-efc58e23392b0c0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-usage)
- [CreateTask - 创建离线会议纪要任务](../../raw/_short/tingwu-meeting-offline-api-create-task-02e8870239b7a8b2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-create-task)
- [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-usage)
- [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-create-task)
- [使用指南](../../raw/_short/tingwu-service-insights-guidelines-735725645b24ed82.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-guidelines)
- [GetTask - 查询实时会议纪要生成任务状态和结果](../../raw/_short/tingwu-meeting-api-get-task-b1c792d0c6f92109.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-get-task)
- [GetTask - 获取离线会议纪要任务结果](../../raw/_short/tingwu-meeting-offline-api-get-task-ef55d4def8d24682.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-get-task)
- [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk)
- [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java)
- [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-websocket)
- [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python)
- [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java-realtime)
- [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python-realtime)
- [最佳实践](../../raw/_short/tingwu-agent-best-practices-502511aa58255e97.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-best-practices)
- [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-async-get-task-result)
- [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-error-information-query)
- [听悟 Agent 常见问题](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-faq)
- [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) · [官网](https://help.aliyun.com/zh/model-studio/open-source-js-sdk)


