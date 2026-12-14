# agent development official application tingwu agent

通义听悟 Agent 是阿里云百炼平台提供的官方应用系列，深度融合智能语音 AI 与千问大模型技术。它面向企业办公、在线教育、销售服务洞察及垂直行业（如汽车、工业）场景，提供从音视频转写到深度语义分析的一站式解决方案。开发者可通过 API、SDK 或控制台低门槛接入，实现高精度的业务数据价值挖掘。

## 核心应用场景与功能

通义听悟 Agent 包含多个针对特定垂直领域的子应用，各应用基于不同的专用模型组合，以满足差异化需求：

*   **汽车销售服务洞察**：覆盖电话邀约、门店接待、试乘试驾等全流程。使用汽车领域专属 ASR 和 SFT 后的洞察模型，重点检测服务流程规范、竞品应对及销售技巧 [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md)。
*   **购车客户画像**：基于 ccai-pro 模型强化语义理解，分析客户在购车过程中的关注点（如车型配置、价格敏感度、售后期待），生成全方位用户画像以辅助销售策略 [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md)。
*   **通用服务洞察**：适用于电销、客服、工单等通用场景，通过通用 ASR 和 SFT 模型进行服务质量评估和风险识别 [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md)。
*   **工业生产指令转写**：专为高噪工业环境设计，支持多语言及专业术语识别，用于设备交互和质检指令修正，释放工人双手 [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md)。
*   **智能纪要**：面向会议、访谈等场景，提供章节速览、全文摘要、思维导图、待办事项提取及口语书面化等功能，支持实时与离线处理 [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md)。

## 关键参数与输入规范

所有 Agent 均通过统一的 DashScope API 接口调用，主要请求参数结构如下：

### 1. 基础请求头
*   `Authorization`: Bearer {api-key}
*   `Content-Type`: application/json

### 2. 核心业务参数 (`input`)
不同 Agent 的 `model` 字段固定值不同（如 `tingwu-automotive-service-insights`, `tingwu-meeting` 等）。内容来源通常支持以下三种互斥方式之一：
*   **fileUrl**: 音频或视频文件的 OSS URL 地址。
    *   支持格式：mp3, wav, m4a, wma, aac, ogg, amr, flac, aiff (音频)；mp4, wmv, mov, mkv, avi 等 (视频)。
    *   大小限制：单个文件不超过 6GB。
*   **text**: 直接传入对话文本。
    *   格式要求：每行必须遵循 `${发言人名称}: ${发言人内容}` 的结构。
*   **dataId**: 引用已完成的转写任务 ID，可节省重复转写的成本。

> **注意**：对于“工业生产指令转写”Agent，除了上述参数外，还需配置 `terminology`（指令集 ID）以提升专业词汇识别准确率。指令集需提前上传，每个指令集最多包含 1000 行指令，每条指令长度需在 2-30 字符之间 [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md)。

### 3. 转写模型选择
在控制台配置或 API 调用时，可根据场景选择特定的 ASR 模型：
*   **汽车领域模型**：中英粤，针对汽车术语优化。
*   **paraformer-v2**：中英日韩粤，通用高精度模型。
*   **paraformer-8k-v2**：中文，适用于电话录音等 8K 采样率场景。
*   **教育领域模型**：中英，针对教学场景优化。

## 使用方式与集成

### API 调用流程
大多数 Agent 采用异步任务模式：
1.  **CreateTask**: 提交音频文件或文本，创建分析任务，返回 `dataId`。
2.  **GetTask**: 轮询查询任务状态（0:成功, 1:进行中, 2:失败）并获取结果。
3.  **回调通知**：为避免频繁轮询，建议配置 HTTP 回调或 EventBridge 事件总线来接收任务完成通知 [最佳实践](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)。

### SDK 支持
百炼平台提供了 Java 和 Python 的服务端 SDK，简化了签名和请求构建过程：
*   **Python SDK**: 需安装 DashScope SDK >= 1.24.1，通过 `TingWu.py` 的 `call` 方法发起请求 [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md)。
*   **Java SDK**: 需安装 DashScope SDK >= 2.21.1，使用 `TingWuParam` 类配置参数 [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md)。
*   **实时接口**: 针对智能纪要和工业指令转写，提供 WebSocket 协议的实时流式传输 SDK，支持低延迟音频上传和结果推送。

### 前端集成
智能纪要 Agent 提供了开源 JS SDK，可用于快速搭建 Web 端的实时录音、转写展示及纪要整理界面 [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md)。

## 计费规则与资源包

各 Agent 的计费标准略有差异，主要分为“音频文件处理”和“纯文本处理”两类：

| Agent 类型 | 音频处理单价 | 文本处理单价 | 备注 |
| :--- | :--- | :--- | :--- |
| **汽车销售服务洞察** | 0.73 元/小时 | 1.9 元/千次 | 按实际录音秒数折算小时 |
| **购车客户画像** | 0.6 元/小时 (转写)<br>+ 0.064~0.13 元/小时 (分析) | 0.95~1.9 元/千次 | 分析费用根据具体功能模块叠加 |
| **通用服务洞察** | 0.73 元/小时 | 1.9 元/千次 | - |
| **智能纪要** | 0.6 元/小时 (ASR)<br>+ 0.064 元/小时 (大模型能力) | 0.95 元/千次 | 多项大模型能力独立计费，可叠加 |
| **工业生产指令转写** | - | 1.9 元/千次 | 主要依赖文本后处理逻辑 |

> **注意**：购买特惠 ASR 资源包（如 Paraformer-v2 定制版）仅适用于汽车销售服务洞察、购车客户画像、通用服务洞察和智能纪要四个 Agent，**无法抵扣**工业生产指令转写的费用 [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)。

## 权限与安全

*   **RAM 授权**：若使用子账号调用服务，需在 RAM 控制台授予 `AliyunTingwuFullAccess` 权限，并在百炼控制台的“权限管理”中添加该用户并分配相应角色 [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md)。
*   **API Key 安全**：严禁硬编码 API Key。建议使用环境变量存储密钥，或在临时测试场景中使用时效性为 60 秒的临时鉴权 Token。
*   **错误排查**：常见错误包括 `Arrearage`（欠费）、`AppNotPublished`（应用未发布）、`InputDataIdIllegal`（ID 非法）等，详细错误码对照表可在文档中查询 [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md)。

## 来源文档

- [官方应用-通义听悟Agent产品简介](../../raw/_short/product-introduction-2-c89a4eaaebfe829b.md) · [官网](https://help.aliyun.com/zh/model-studio/product-introduction-2)
- [RAM子账号使用方式和授权操作](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/agent-ram-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-ram-agent)
- [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/purchase-and-use-discount-asr)
- [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-overview)
- [官方应用-通义听悟Agent](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tingwu-agent)
- [业务流程](../../raw/_short/tingwu-automotive-service-insights-process-6b48f7163c15b3c4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-process)
- [API参考](../../raw/_short/tingwu-automotive-service-insights-api-86d5370ec77024c9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api)
- [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-create-task)
- [汽车销售服务洞察](../../raw/_short/tingwu-automotive-service-insights-94d0acc8e49a880f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights)
- [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile)
- [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-overview)
- [使用指南](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-guidelines)
- [业务流程](../../raw/_short/tingwu-automotive-customer-profile-process-7e2c6dcbe4b56a41.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-process)
- [API参考](../../raw/_short/tingwu-automotive-customer-profile-api-9e1f3b05a5915147.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api)
- [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-create-task)
- [GetTask - 查询购车客户画像任务状态和结果](../../raw/_short/tingwu-automotive-customer-profile-api-get-task-449bd77e22d5dfa9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-get-task)
- [通用服务洞察](../../raw/_short/tingwu-service-insights-658fd09d5945f4bb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights)
- [使用指南](../../raw/_short/tingwu-automotive-service-insights-guidelines-cb77cc0045970644.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-guidelines)
- [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-overview)
- [使用指南](../../raw/_short/tingwu-service-insights-guidelines-735725645b24ed82.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-guidelines)
- [业务流程](../../raw/_short/tingwu-service-insights-process-25e2f0065e5f77fd.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-process)
- [API参考](../../raw/_short/tingwu-service-insights-api-b25dc9a7a1218e0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api)
- [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-get-task)
- [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-create-task)
- [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-overview)
- [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction)
- [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-guidelines)
- [业务流程](../../raw/_short/tingwu-industrial-instruction-process-15964a505b13c244.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-process)
- [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api-websocket)
- [API参考](../../raw/_short/tingwu-industrial-instruction-api-99711776ad62e866.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api)
- [GetTask - 查询汽车销售服务洞察任务状态和结果](../../raw/_short/tingwu-automotive-service-insights-api-get-task-67ae4401f0d3ed1a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-get-task)
- [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview)
- [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting)
- [业务流程](../../raw/_short/tingwu-meeting-summary-process-861ccc8ce52c4e4e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-process)
- [使用指南](../../raw/_short/tingwu-meeting-summary-guidelines-d549decfef766374.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-guidelines)
- [API参考](../../raw/_short/tingwu-meeting-api-10399fd8fe3602ba.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api)
- [CreateTask - 创建离线会议纪要任务](../../raw/_short/tingwu-meeting-offline-api-create-task-02e8870239b7a8b2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-create-task)
- [离线会议](../../raw/_short/tingwu-meeting-offline-api-usage-efc58e23392b0c0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-usage)
- [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-usage)
- [GetTask - 获取离线会议纪要任务结果](../../raw/_short/tingwu-meeting-offline-api-get-task-ef55d4def8d24682.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-get-task)
- [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-create-task)
- [GetTask - 查询实时会议纪要生成任务状态和结果](../../raw/_short/tingwu-meeting-api-get-task-b1c792d0c6f92109.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-get-task)
- [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-websocket)
- [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) · [官网](https://help.aliyun.com/zh/model-studio/open-source-js-sdk)
- [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk)
- [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python)
- [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java)
- [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java-realtime)
- [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python-realtime)
- [最佳实践](../../raw/_short/tingwu-agent-best-practices-502511aa58255e97.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-best-practices)
- [听悟 Agent 常见问题](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-faq)
- [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-async-get-task-result)
- [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-error-information-query)


