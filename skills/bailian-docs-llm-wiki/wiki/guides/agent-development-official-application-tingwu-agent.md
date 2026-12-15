# agent development official application tingwu agent

通义听悟 Agent 是阿里云百炼平台提供的官方应用系列，深度融合智能语音 AI 与千问大模型技术。它面向企业办公、在线教育、汽车销售及服务洞察、工业生产等垂直场景，提供高精度的音视频转写、语义分析及业务洞察解决方案。开发者可通过 API 或 SDK 快速集成，实现从录音采集到结构化数据输出的全流程自动化处理。

## 核心应用场景与功能

通义听悟 Agent 包含多个针对特定行业优化的子应用，各应用底层均基于 ASR（自动语音识别）和 LLM（大语言模型）技术，但侧重点不同：

### 1. 汽车销售服务洞察
针对汽车电话邀约、门店接待、试乘试驾及售后服务全流程进行质检与分析。
*   **功能特点**：检测服务流程规范性、业务要求执行情况及竞品应对策略。
*   **输入支持**：电话、手机、智能工牌、车载设备录音。
*   **模型优势**：使用汽车行业专用 ASR 和 SFT 微调后的洞察模型，确保专业术语识别准确率。
*   详见 [产品概述](../../raw/_short/tingwu-automotive-service-insights-overview-9dd67399a4a32ba1.md)。

### 2. 购车客户画像
通过分析销售与客户的全流程对话，构建多维度的客户画像。
*   **功能特点**：提取车型配置偏好、乘坐体验反馈、用车成本敏感度、竞品对比及订单优惠意向。
*   **模型优势**：采用强化语义理解与指令遵循的 `ccai-pro` 模型，输出高质量画像结果，辅助制定跟进策略。
*   详见 [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md)。

### 3. 通用服务洞察
适用于电销、地推、客服、工单等非汽车行业的通用服务场景。
*   **功能特点**：监控服务流程、沟通技巧、问题解决能力及合规性。
*   **模型优势**：使用通用 ASR 和 SFT 洞察模型，支持多语言识别与分析。

### 4. 工业生产指令转写
面向工业质检、设备操作等场景，对语音指令进行修正和标准化。
*   **功能特点**：支持自定义指令集（最多 1000 行/集），通过全链路大模型提升专业词汇和嘈杂环境下的识别准确率。
*   **交互方式**：主要推荐 WebSocket 实时协议，支持低延迟流式传输。
*   详见 [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md)。

### 5. 智能纪要
面向会议、访谈、课堂等场景的智能总结工具。
*   **功能特点**：支持章节速览、全文摘要、发言总结、思维导图、待办事项提取、PPT 内容提取及口语书面化。
*   **模式支持**：同时支持离线文件处理和实时流式转写。
*   详见 [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md)。

## 关键参数与接入方式

所有通义听悟 Agent 应用均通过 DashScope API 网关接入，统一入口为 `https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`。

### 通用请求结构
*   **Method**: POST
*   **Headers**:
    *   `Authorization`: Bearer {api-key}
    *   `Content-Type`: application/json
*   **Body Parameters**:
    *   `model`: 固定值，标识具体应用类型（如 `tingwu-automotive-service-insights`, `tingwu-meeting` 等）。
    *   `input`: 对象，包含任务具体内容。
        *   `fileUrl`: 音频/视频文件的 OSS URL（离线任务常用）。
        *   `text`: 直接传入的对话文本（格式需符合 `${发言人}: ${内容}`）。
        *   `dataId`: 已存在的转写任务 ID（用于复用转写结果以节省成本）。
        *   `appId`: 控制台创建的应用 ID，用于加载预设的配置规则。
        *   `task`: 任务类型，如 `createTask` 或 `getTask`。

### 异步任务处理
大部分分析任务为异步执行。开发者需先调用 `CreateTask` 获取 `dataId`，随后轮询 `GetTask` 接口查询状态。
*   **状态码**: `output.status` 为 `0` (成功), `1` (进行中), `2` (失败)。
*   **回调机制**: 支持配置 HTTP 回调或 EventBridge 事件总线来接收任务完成通知，避免频繁轮询。注意：仅 SDK/API 触发的任务支持回调，控制台提交的任务不触发。
*   详见 [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md)。

### SDK 支持
百炼平台提供了 Java 和 Python 的服务端 SDK，简化了鉴权和请求封装。
*   **Java SDK**: 需安装 DashScope SDK >= 2.21.1。
*   **Python SDK**: 需安装 DashScope SDK >= 1.24.1 (Python >= 3.9)。
*   **实时接口**: 针对工业指令和实时会议，SDK 提供了专门的 `TingWuRealtime` 类，支持 WebSocket 连接管理。

## 限制与注意事项

### 文件格式与大小
*   **音频格式**: mp3, wav, m4a, wma, aac, ogg, amr, flac, aiff。
*   **视频格式**: mp4, wmv, m4v, flv, rmvb, dat, mov, mkv, webm, avi, mpeg, 3gp, ogg。
*   **文件大小**: 单个文件不超过 6GB。
*   **采样率**: 工业指令转写目前仅支持 16000Hz 采样率。

### 计费说明
不同应用的计费维度略有差异，主要分为“音频文件处理”和“纯文本处理”。
*   **音频处理**: 通常按小时计费（例如汽车销售洞察约 0.73 元/小时，智能纪要 ASR 部分 0.6 元/小时）。
*   **文本处理**: 按 Token 量折算次数计费（每 150 tokens 计为 1 次，不足 150 也计 1 次）。
*   **特惠资源包**: 平台提供特惠 ASR 资源包，可用于抵扣部分应用的转写时长，但需注意其有效期（通常为 3 个月）且不支持退款。使用前需在项目详情中勾选“使用特惠转写资源包”。
*   详见 [特惠语音转写资源包购买及使用方法](../../raw/_short/purchase-and-use-discount-asr-95d076d7d18deb3a.md)。

> **注意**：
> 1. **API Key 安全**：严禁在代码中硬编码 API Key，建议通过环境变量配置。对于临时访问需求，推荐使用时效性短（60秒）的临时鉴权 Token。
> 2. **应用发布**：在控制台调试配置完成后，必须点击“发布应用”，否则 API 调用将报错 `Agent.AppNotPublished`。
> 3. **RAM 授权**：若使用子账号调用，需同时在 RAM 控制台授予 `AliyunTingwuFullAccess` 权限，并在百炼控制台添加用户并分配管理员权限。
> 4. **实时会议结束逻辑**：对于实时会议纪要，会议结束后系统**不会**自动生成分析任务，开发者必须主动再次调用 `CreateTask` 接口来触发纪要生成。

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
- [购车客户画像](../../raw/_short/tingwu-automotive-customer-profile-0424228aa91760cb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile)
- [CreateTask - 创建汽车销售服务洞察任务](../../raw/_short/tingwu-automotive-service-insights-api-create-ta-77b9055c58a323ad.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-create-task)
- [GetTask - 查询汽车销售服务洞察任务状态和结果](../../raw/_short/tingwu-automotive-service-insights-api-get-task-67ae4401f0d3ed1a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-service-insights-api-get-task)
- [使用指南](../../raw/_short/tingwu-automotive-customer-profile-guidelines-8f508d1e988faeaf.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-guidelines)
- [产品概述](../../raw/_short/tingwu-automotive-customer-profile-overview-98c501dceb9d8fac.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-overview)
- [业务流程](../../raw/_short/tingwu-automotive-customer-profile-process-7e2c6dcbe4b56a41.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-process)
- [CreateTask - 创建购车客户画像任务](../../raw/_short/tingwu-automotive-customer-profile-api-create-ta-2b88e2e8329e21d4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-create-task)
- [API参考](../../raw/_short/tingwu-automotive-customer-profile-api-9e1f3b05a5915147.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api)
- [GetTask - 查询购车客户画像任务状态和结果](../../raw/_short/tingwu-automotive-customer-profile-api-get-task-449bd77e22d5dfa9.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-automotive-customer-profile-api-get-task)
- [通用服务洞察](../../raw/_short/tingwu-service-insights-658fd09d5945f4bb.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights)
- [使用指南](../../raw/_short/tingwu-service-insights-guidelines-735725645b24ed82.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-guidelines)
- [产品概述](../../raw/_short/tingwu-service-insights-overview-db656f938cf969dc.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-overview)
- [API参考](../../raw/_short/tingwu-service-insights-api-b25dc9a7a1218e0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api)
- [业务流程](../../raw/_short/tingwu-service-insights-process-25e2f0065e5f77fd.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-process)
- [GetTask - 查询通用服务洞察任务状态和结果](../../raw/_short/tingwu-service-insights-api-get-task-ba6fe815df015d3e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-get-task)
- [工业生产指令转写](../../raw/_short/tingwu-industrial-instruction-f3c66ff19fb5101e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction)
- [CreateTask - 创建通用服务洞察任务](../../raw/_short/tingwu-service-insights-api-create-task-c2fe53a618e63bf0.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-service-insights-api-create-task)
- [业务流程](../../raw/_short/tingwu-industrial-instruction-process-15964a505b13c244.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-process)
- [使用指南](../../raw/_short/tingwu-industrial-instruction-guidelines-b514adbf5a1bf5c6.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-guidelines)
- [工业生产指令转写交互协议（WebSocket）](../../raw/_short/tingwu-industrial-instruction-api-websocket-9f6de500fdddf831.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api-websocket)
- [智能纪要](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-meeting.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting)
- [产品概述](../../raw/_short/tingwu-meeting-summary-overview-f27cc187f1fd3d8c.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-overview)
- [使用指南](../../raw/_short/tingwu-meeting-summary-guidelines-d549decfef766374.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-guidelines)
- [业务流程](../../raw/_short/tingwu-meeting-summary-process-861ccc8ce52c4e4e.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-summary-process)
- [API参考](../../raw/_short/tingwu-meeting-api-10399fd8fe3602ba.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api)
- [离线会议](../../raw/_short/tingwu-meeting-offline-api-usage-efc58e23392b0c0b.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-usage)
- [CreateTask - 创建离线会议纪要任务](../../raw/_short/tingwu-meeting-offline-api-create-task-02e8870239b7a8b2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-create-task)
- [API参考](../../raw/_short/tingwu-industrial-instruction-api-99711776ad62e866.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-api)
- [GetTask - 获取离线会议纪要任务结果](../../raw/_short/tingwu-meeting-offline-api-get-task-ef55d4def8d24682.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-offline-api-get-task)
- [CreateTask - 创建实时会议纪要任务](../../raw/_short/tingwu-meeting-api-create-task-8b71c3e55ca1ee33.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-create-task)
- [会议纪要实时音频转写交互协议（WebSocket）](../../raw/_short/tingwu-meeting-api-websocket-ce14257b938a4fd2.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-websocket)
- [GetTask - 查询实时会议纪要生成任务状态和结果](../../raw/_short/tingwu-meeting-api-get-task-b1c792d0c6f92109.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-get-task)
- [智能纪要前端应用示例](../../raw/_short/open-source-js-sdk-ceffd3d2eb282ed0.md) · [官网](https://help.aliyun.com/zh/model-studio/open-source-js-sdk)
- [SDK安装](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk)
- [服务端Java SDK](../../raw/_short/tingwu-sdk-java-c4f0279b3fc2de4f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java)
- [实时会议 - API调用方法介绍](../../raw/_short/tingwu-meeting-api-usage-bfedb8b7aed31f51.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-meeting-api-usage)
- [tingwu-sdk-java-realtime](../../raw/_short/tingwu-sdk-java-realtime-e093cab5ce7234d8.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-java-realtime)
- [服务端Python SDK](../../raw/_short/tingwu-sdk-python-88f62f3251581e01.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python)
- [tingwu-sdk-python-realtime](../../raw/_short/tingwu-sdk-python-realtime-212a4d3bcd9b53b4.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-sdk-python-realtime)
- [最佳实践](../../raw/_short/tingwu-agent-best-practices-502511aa58255e97.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-best-practices)
- [通过回调获取异步任务结果](../../raw/_short/tingwu-agent-async-get-task-result-d396a9be6553c7df.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-async-get-task-result)
- [Agent错误信息查询](../../raw/_short/tingwu-agent-error-information-query-d856534dd76bfb2f.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-agent-error-information-query)
- [听悟 Agent 常见问题](../../raw/application-user-guide/agent-development/application-gallery/official-application-tingwu-agent/tingwu-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-faq)
- [产品概述](../../raw/_short/tingwu-industrial-instruction-overview-f4ef00a8cc160d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/tingwu-industrial-instruction-overview)


