# agent development tongyi deepsearch

通义深度搜索是百炼平台提供的面向复杂研究任务的高级智能体应用，具备多轮推理与全局规划能力，可调用互联网搜索、知识库检索、代码解释等工具对任务进行拆解与分析，并输出结构化研究报告。开发者可通过控制台配置应用后，使用 DashScope HTTP API 进行集成调用。本文汇总其功能场景、关键参数、API 使用方式及限制事项。

## 支持的场景与功能

根据 [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) 的产品说明，当前支持两类场景：

| 场景 | 说明 | 计费（按次） |
| --- | --- | --- |
| 通用行业 | 跨领域交叉分析，适应多种主题 | 0.35 元/次 |
| 法律行业 | 接入法律专业数据源，含"法律研究"和"法律阅卷"两种策略 | 0.75 元/次 |

新用户开通享有 **30 次免费额度**（所有场景共用），超出后按量计费。**控制台配置页面的测试同样计入调用次数**。

### 通用场景可配置能力

- **互联网检索**：标准版本（Max 效果优先 / Turbo 速度优先）或自定义版本（限定时间范围、最多 20 个网站白名单、recall 数量、网页读取开关）。网站白名单为"优先"检索，无匹配时会扩展到全网。
- **自有知识库**：接入非百炼的外部知识库，需通过服务测试验证。
- **百炼知识库**：选择已创建的百炼知识库，需认真填写知识库描述以便模型理解。
- **code_interpret**：提升复杂计算问题效果。
- **动态文件解析**：对话时上传本地文件作为临时上下文，单次最多 10 个文件，单文件 ≤10MB，支持 .docx/.doc/.pdf/.txt/.md 等格式。
- **生成配置**：开启后对话结束生成报告文件（Markdown/HTML/PDF）。

### 法律场景

- **法律研究**：对案件或判决内容深度分析，生成研究报告。
- **法律阅卷**：解析上传的案件文件（支持文件夹），提取关键要素并进行判决分析。案件检索与法条检索默认开启且**不可关闭**，数据源持续自动更新。

详细配置步骤见 [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md)。

## API 使用方式

所有接口基于 DashScope HTTP 协议，接入地址为 `https://dashscope.aliyuncs.com/api/v2/apps/`（华北2-北京，暂无 VPC 接入地址）。鉴权使用百炼 API Key（Bearer Token）。

> **注意**：[API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 中提到"邀测期间仅默认业务空间的 API Key 有调用权限"，该限制可能随产品正式开放而变化，请以控制台实际状态为准。

### API 目录

| 接口 | 路径 | 用途 |
| --- | --- | --- |
| 生成对话 | `POST /deep-search-agent/chat/completions` | 核心对话接口，流式返回研究过程与结果 |
| 上传文件 | `/deep-search-agent/file/lease/apply` → OSS PUT → `/file/parse/submit` → `/file/parse/status` | 动态文件注入（四步流程） |
| 对话文件管理 | `/deep-search-agent/session/files/{upsert,delete,list}` | 按 session_id 维护文件目录树（仅法律阅卷） |
| 生成报告导出 | `POST /deep-search-agent/file/expose` | 获取 md/html/pdf 报告下载链接 |
| 对接自有知识库 | 用户自建 HTTP POST 接口 | 通用场景外部知识库接入规范 |

### 生成对话关键参数

参考 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md)：

```json
{
    "stream": true,
    "input": {
        "messages": [{"role": "user", "content": "你的研究问题"}]
    },
    "parameters": {
        "agent_options": {
            "agent_id": "aid-xxx",
            "agent_version": "beta",
            "session_files": ["file_session_xxx"]
        }
    }
}
```

- `stream` **必须为 true**，当前版本仅支持流式响应，传 false 或不传会直接失败。
- `agent_id` / `agent_version` 从控制台"我的应用"页面获取，应用需先**发布**才能通过 API 调用。
- `session_files` 可选，最多传入 10 个已解析完成的文件 ID。

流式返回中通过 `output.choices[].message.extra` 的 `group`（planning/generating）、`step`（planning/thinking/reporting/generating/tool_calling_{工具名}）、`step_change`（如 plan_start、tool_return 等）字段追踪执行阶段。开启输出报告时，尾包 `content` 为数组，包含 `file_path`、`md_file_url`、`html_file_url`；PDF 需再调用报告导出接口（`writing_result_type` 可选 html、html_url、md、md_url、pdf_url）。

> **注意**：`step_change` 字段可能缺失（模型原因或空包），文档建议以持久化的 `step` 字段为准做状态判断。另外 API 概览中写作 `sessions_files`，而生成对话与上传文件文档均为 `session_files`，实际参数名应以 `session_files` 为准。

### 文件上传流程

1. `POST /file/lease/apply`：传入文件名、MD5、大小，获取 `lease_id`、OSS 预签名 URL 及上传 headers。
2. 客户端自行 `PUT` 文件到预签名 URL（需携带返回的 `Content-Type` 和 `x-bailian-extra` headers）。
3. `POST /file/parse/submit`：用 `lease_id` 提交解析，获得 `file_id`。
4. `POST /file/parse/status`：轮询状态，**必须等到 `FILE_IS_READY` 才能用于问答**。中间状态包括 INIT、PARSING、PARSE_SUCCESS、SAFE_CHECKING、INDEX_BUILDING 等，失败态有 PARSE_FAILED、SAFE_CHECK_FAILED、INDEX_BUILDING_FAILED，另有 FILE_EXPIRED（文件过期）。

### 对接自有知识库规范

自建接口需满足（详见 [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md)）：

- HTTP POST + JSON，请求头带 `Authorization`。
- 请求体：`rid`（请求ID）、`query`（查询文本）、`num`（召回数 1~100）、可选 `page`、`debug`。
- 响应：`status=0` 表示成功，`data.docs[]` 必含 `id`、`title`、`url`、`snippet`，可选 `content`、`timestamp` 等。
- **超时上限 3000ms**；可用判定为 HTTP 200 且 status=0。
- 自建数据按账号+应用维度隔离，仅供模型规划生成使用，平台不做存储。

## 限制与注意事项

- **仅流式**：对话接口不支持非流式调用。
- **文件限制**：单次对话最多 10 个文件，单文件 ≤10MB；文件必须处于 `FILE_IS_READY` 状态。
- **场景专属能力**：对话文件管理（session 目录树）仅限法律阅卷；自有知识库对接仅限通用场景。
- **计费**：控制台测试与 API 调用均计次，调试时注意消耗免费额度。
- **常见错误码**（完整列表见 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)）：
  - `LoadConfig.Error`（400）：检查应用是否已发布、agent_id/agent_version 是否正确。
  - `ProcessTimeout.Error`（400）：内部执行超时，建议重试。
  - `File.NotFound`（404）：检查文件参数。
  - `InternalError`（500）：保留 request_id 联系技术支持。

## 来源文档

- [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deepsearch)
- [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deep-search-introduction)
- [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-reference)
- [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-overview)
- [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-service-access-point)
- [API目录](../../raw/_short/deepsearch-api-list-4bc7d6c6b2be60ff.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-list)
- [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-file-upload)
- [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-session-file-management)
- [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-chat-generate)
- [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) · [官网](https://help.aliyun.com/zh/model-studio/docking-self-built-database)
- [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-report-export)
- [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-error-code)


