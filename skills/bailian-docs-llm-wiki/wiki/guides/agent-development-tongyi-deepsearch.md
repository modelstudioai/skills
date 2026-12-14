# agent development tongyi deepsearch

通义深度搜索是阿里云百炼平台提供的高级智能体应用，专为复杂研究任务设计，具备多轮推理、全局规划及互联网实时检索能力。该应用支持通用行业与法律行业两大场景，通过 API 或控制台配置即可接入自有知识库、动态文件解析及代码解释器等功能，最终生成包含思考过程、检索步骤及结构化报告的深度搜索结果。

## 核心功能与适用场景

通义深度搜索主要划分为**通用行业**和**法律行业**两个垂直场景，不同场景下的配置项和能力有所差异。

*   **通用行业**：适用于研究人员、市场分析师等广泛用户群体。支持跨领域交叉分析，可配置互联网检索策略（标准版 Max/Turbo 或自定义版）、接入百炼知识库或自建知识库、开启 Code Interpreter 以及动态文件解析。
*   **法律行业**：专为律师、法务人员设计。除了基础检索外，默认开启案件检索和法条检索，并支持“法律阅卷”模式，允许上传多个文件或文件夹进行关键要素提取和判决分析。

在 [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) 中可以看到，该产品提供了从产品介绍到 API 参考的完整文档体系，开发者需根据具体业务需求选择对应的场景配置。

## 关键参数与配置指南

### 1. 检索策略配置
在通用场景下，互联网检索配置分为标准版本和自定义版本：
*   **标准版本**：
    *   **Max 版本**：效果优先，检索更深入，结果更全面，但响应时间较长。
    *   **Turbo 版本**：速度优先，适合对实时性要求高的场景。
*   **自定义版本**：支持限定检索时间范围、指定网站范围（最多 20 个，优先匹配后扩展全网）、调整 Recall 数量以及开关网页读取功能。

### 2. 知识库接入
*   **百炼知识库**：直接选择已创建的知识库，需填写准确的描述以辅助模型理解。
*   **自有知识库**：支持接入非百炼的外部知识库。需在控制台配置服务地址、授权信息并通过测试。对接规范详见 [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md)，接口需遵循 HTTP+POST 协议，请求头包含 `Authorization` 和 `Content-Type`，最大容忍超时为 3000ms。

### 3. 动态文件解析
开启此功能后，可在对话中上传本地文件作为临时上下文。
*   **限制**：单次对话最多上传 10 个文件，单文件大小不超过 10MB。
*   **格式**：支持 .docx, .doc, .pdf, .txt, .md 等常见文档格式。
*   **流程**：需先调用文件上传凭证接口获取预签名 URL，上传文件后提交解析任务，并轮询状态直至变为 `FILE_IS_READY` 方可用于问答。

## API 使用方式

所有接口均基于 DashScope HTTP 协议，服务接入节点目前仅支持华北 2（北京）地域，公网地址为 `https://dashscope.aliyuncs.com/api/v2/apps/`。调用前需获取 API Key，且邀测期间仅百炼**默认业务空间**所属的 API Key 有权限。

### 核心接口列表

| 接口名称 | 路径示例 | 说明 |
| :--- | :--- | :--- |
| **生成对话** | `/deep-search-agent/chat/completions` | 主交互接口，必须设置 `stream: true`。需传入 `agent_id` 和 `agent_version`。 |
| **上传文件** | `/deep-search-agent/file/lease/apply` <br> `/deep-search-agent/file/parse/submit` | 分步完成文件上传与解析，返回 `file_id` 供对话接口使用。 |
| **报告导出** | `/deep-search-agent/file/expose` | 获取生成的 Markdown、HTML 或 PDF 报告链接。 |
| **会话文件管理** | `/deep-search-agent/session/files/upsert` | 仅适用于**法律阅卷场景**，用于维护 session 维度的文件目录树。 |

### 生成对话关键参数
在调用 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) 接口时，需注意以下细节：
*   **流式响应**：`stream` 参数必须为 `true`，否则请求失败。
*   **消息结构**：`input.messages` 数组中包含 `role` (user/assistant) 和 `content`。
*   **工具调用状态**：返回数据中的 `output.choices[].message.extra` 字段包含执行阶段 (`group`)、当前步骤 (`step`) 和步骤变化事件 (`step_change`)。开发者应优先使用持久化的 `step` 标志来判断进度，因为 `step_change` 可能因模型原因缺失。
*   **报告生成**：当开启输出报告时，尾包会返回 `file_path`、`md_file_url` 和 `html_file_url`，可用于后续下载或二次处理。

## 限制与注意事项

1.  **计费规则**：新用户享有 30 次免费调用额度，超出后按量计费。通用行业 0.35 元/次，法律行业 0.75 元/次。**注意**：在控制台配置页面的测试也会计算使用量并产生费用，请保持账户余额充足。
2.  **权限限制**：目前 API 调用仅限百炼默认业务空间的 API Key，其他业务空间可能无法访问。
3.  **法律场景特殊性**：对话文件管理接口（更新、删除、获取 session 文件）仅适用于法律阅卷场景，通用场景不支持此目录树维护功能。
4.  **错误处理**：遇到 `ProcessTimeout.Error` 建议重试；遇到 `LoadConfig.Error` 请检查 `agent_id` 和 `agent_version` 是否正确发布。详细错误码定义可参考 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)。
5.  **数据安全**：接入自有知识库时，数据按账号和应用维度隔离，仅用于模型规划生成，不进行存储。

## 来源文档

- [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deepsearch)
- [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-guide)
- [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deep-search-introduction)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-reference)
- [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-service-access-point)
- [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-overview)
- [API目录](../../raw/_short/deepsearch-api-list-4bc7d6c6b2be60ff.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-list)
- [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-chat-generate)
- [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-file-upload)
- [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-session-file-management)
- [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) · [官网](https://help.aliyun.com/zh/model-studio/docking-self-built-database)
- [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-error-code)
- [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-report-export)


