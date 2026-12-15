# agent development tongyi deepsearch

通义深度搜索是面向复杂研究任务的高级智能体系统，具备多轮推理、全局规划及互联网检索能力。它支持通用行业与法律行业两大场景，能够精细化拆解任务并生成结构化研究报告。开发者可通过百炼控制台配置应用，或使用 DashScope API 进行集成调用。

## 核心功能与适用场景

通义深度搜索主要覆盖两类应用场景，不同场景在计费策略和功能侧重上有所区别：

*   **通用行业**：适用于研究人员、市场分析师等广泛用户群体。支持跨领域交叉分析，可接入实时互联网信息、自有知识库及百炼知识库。
*   **法律行业**：专为律师、法务人员设计。提供“法律研究”和“法律阅卷”两种模式，内置最新案件库与国家官方法条检索，确保专业性与合规性。

详细的功能列表与计量计费标准请参考 [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md)。

## 关键配置参数

在百炼控制台的应用配置页面，开发者需根据业务需求调整以下核心参数：

### 1. 检索策略配置
*   **版本选择**：
    *   **Max 版本**：效果优先，检索更深入，适合对结果全面性要求高的场景，但响应时间较长。
    *   **Turbo 版本**：速度优先，适合对实时性（RT）敏感的场景。
*   **自定义选项**：支持限定检索时间范围、指定网站白名单（最多20个）、调整 Recall 数量以及开启网页读取开关。

### 2. 知识库接入
*   **百炼知识库**：直接选择已创建的知识库，需填写准确的描述以辅助模型理解。
*   **自有知识库**：支持通过 HTTP+POST 协议对接外部数据库。需配置服务地址、授权信息及测试连通性。具体接口规范见 [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md)。

### 3. 其他增强功能
*   **Code Interpret**：开启后可提升复杂计算问题的处理效果。
*   **动态文件解析**：支持上传本地文件作为临时上下文。单次对话最多上传 10 个文件，单文件大小不超过 10MB，支持 `.docx`, `.pdf`, `.txt` 等格式。
*   **生成配置**：控制是否在对话结束后自动生成报告文件。

完整的操作指南与界面配置说明请参见 [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md)。

## API 使用方式

所有接口均基于 DashScope HTTP 协议提供服务，当前仅支持华北2（北京）地域接入。

### 鉴权与基础信息
*   **API Key**：需获取百炼默认业务空间的 API Key。
*   **Endpoint**：`https://dashscope.aliyuncs.com/api/v2/apps/`

### 核心接口流程

#### 1. 生成对话 (Chat Completions)
这是主交互接口，用于发起深度搜索请求。
*   **路径**：`POST /deep-search-agent/chat/completions`
*   **关键参数**：
    *   `stream`: **必须为 true**，当前版本仅支持流式响应。
    *   `parameters.agent_options.agent_id`: 应用 ID。
    *   `parameters.agent_options.agent_version`: 应用版本。
    *   `parameters.agent_options.session_files`: 可选，传入已上传文件的 ID 列表。
*   **返回结构**：包含 `output.choices` 数组，其中 `message.extra` 字段提供了详细的执行阶段状态（如 `planning`, `thinking`, `tool_calling`），便于前端展示进度。

#### 2. 文件上传与管理
若需使用动态文件解析功能，需先完成文件上传流程：
1.  **申请凭证**：调用 `/file/lease/apply` 获取 OSS 预签名 URL 和 `lease_id`。
2.  **上传文件**：客户端直接向预签名 URL 发送 PUT 请求上传文件内容。
3.  **提交解析**：调用 `/file/parse/submit` 触发解析任务，获取 `file_id`。
4.  **查询状态**：轮询 `/file/parse/status` 直到状态变为 `FILE_IS_READY`。

#### 3. 报告导出
对话结束后，若开启了报告生成，可通过 `/file/expose` 接口获取 Markdown、HTML 或 PDF 格式的下载链接。

> **注意**：在配置页面的测试行为同样会消耗免费额度或产生费用，请在正式开发前评估成本。新用户享有 30 次免费调用额度，超出后按量计费（通用行业 0.35元/次，法律行业 0.75元/次）。

## 限制与注意事项

1.  **流式响应强制要求**：调用生成对话接口时，`stream` 参数必须设置为 `true`，否则请求将失败。
2.  **文件解析等待机制**：在使用动态文件解析时，必须轮询文件状态直至 `FILE_IS_READY` 才能发起问答，否则可能导致上下文缺失。
3.  **法律场景特有约束**：
    *   “法律阅卷”场景下的案件检索和法条检索默认开启且不可关闭。
    *   对话文件管理接口（更新/删除/获取 Session 文件）仅适用于法律阅卷场景。
4.  **超时设置**：对接自有知识库时，最大容忍超时时间为 3000ms，服务可用判定条件为 HTTP 200 且返回数据中 `status` 为 `0`。
5.  **错误排查**：遇到 `InternalError` 或 `Unclassified.Error` 时，建议记录 `request_id` 联系技术支持；遇到 `ProcessTimeout.Error` 建议重试。更多错误码定义可参考 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)。

## 来源文档

- [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deepsearch)
- [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deep-search-introduction)
- [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-guide)
- [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-reference)
- [API目录](../../raw/_short/deepsearch-api-list-4bc7d6c6b2be60ff.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-list)
- [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-service-access-point)
- [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-chat-generate)
- [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-report-export)
- [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-file-upload)
- [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-session-file-management)
- [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-error-code)
- [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) · [官网](https://help.aliyun.com/zh/model-studio/docking-self-built-database)


