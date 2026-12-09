# agent development tongyi deepsearch

通义深度搜索是百炼应用广场提供的官方智能体应用，面向复杂研究任务，具备多轮推理与全局规划能力，可调用互联网检索、知识库、代码解释等工具对任务进行拆解与分析，并输出研究报告。它不是可直接调用的基础模型，而是以 `agent_id` + `agent_version` 标识的应用型服务，通过 DashScope HTTP v2 接口对外提供能力。本文汇总其场景配置、API 调用方式与限制，供集成开发参考。

## 支持的场景与功能

根据 [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md)，当前提供两类行业场景：

| 场景 | 说明 | 单次价格 |
| --- | --- | --- |
| 通用行业 | 覆盖领域广，支持跨领域交叉分析 | 0.35 元/次 |
| 法律行业 | 接入官方案件库与法条库，保证专业性与合规性 | 0.75 元/次 |

新用户开通共享 **30 次免费额度**（所有场景合计），超出后按次计费。**控制台配置页面的测试同样计次**。

### 通用场景可配置项

参见 [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md)：

- **互联网检索**
  - 标准版本：`Max`（效果优先，检索更深、耗时长）/ `Turbo`（速度优先，适合实时性要求高的场景）。
  - 自定义版本：可限定时间范围、限定网站（最多 20 个，优先命中该范围，无匹配时回退全网）、设置 recall 数量、开关网页读取。
- **自有知识库**：接入非百炼的外部检索服务，需填写名称、描述、服务地址、授权信息并通过"服务测试"。
- **百炼知识库**：选择已在百炼控制台创建的知识库；知识库描述会参与模型理解，需认真填写。
- **code_interpret**：提升复杂计算类问题效果。
- **动态文件解析**：随 query 上传本地文件作为临时上下文，单次对话最多 10 个文件、单文件 ≤ 10 MB，支持 `.docx/.doc/.pdf/.txt/.md` 等格式。
- **生成配置**：开启后对话结束会产出报告文件（Markdown / HTML，可导出 PDF）。

### 法律场景策略

- **法律研究**：对案件或判决内容做深度分析并生成研究报告。
- **法律阅卷**：解析上传的案件文件（支持文件夹），提取关键要素并做判决分析。其中**案件检索**与**法条检索**默认开启且不可关闭，数据源持续自动更新。

## API 使用方式

### 鉴权与接入点

- 使用百炼 API Key，请求头 `Authorization: Bearer <DASHSCOPE_API_KEY>`。
- 公网接入地址：`https://dashscope.aliyuncs.com/api/v2/apps/`（地域 `cn-beijing`，暂无 VPC 接入地址）。

> **注意**：[API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 中仍保留"邀测期间仅百炼**默认业务空间**所属 API Key 有调用权限"的表述，而产品介绍已给出公开计费标准。若使用非默认业务空间的 Key 报 `NotFound` / 权限错误，请先切换默认业务空间验证。

### 接口清单

| 接口 | 路径（相对 `/api/v2/apps`） | 用途 |
| --- | --- | --- |
| 生成对话 | `POST /deep-search-agent/chat/completions` | 场景化对话、研究、写作 |
| 申请上传凭证 | `POST /deep-search-agent/file/lease/apply` | 获取 OSS 预签名地址与 headers |
| 提交文件解析 | `POST /deep-search-agent/file/parse/submit` | 用 `lease_id` 换取 `file_id` |
| 查询解析状态 | `POST /deep-search-agent/file/parse/status` | 轮询文件是否就绪 |
| 更新会话文件树 | `POST /deep-search-agent/session/files/upsert` | 仅法律阅卷 |
| 删除会话文件 | `POST /deep-search-agent/session/files/delete` | 仅法律阅卷 |
| 获取会话文件树 | `POST /deep-search-agent/session/files/list` | 仅法律阅卷，支持分页 |
| 报告导出 | `POST /deep-search-agent/file/expose` | 获取 md/html/pdf 内容或下载链接 |

### 生成对话的关键参数

详见 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md)。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `stream` | 是 | **必须为 `true`**，当前版本仅支持流式响应；传 `false` 或不传会失败 |
| `input.messages[].role` | 是 | `user` / `assistant` |
| `input.messages[].content` | 是 | 消息内容 |
| `input.request_id` | 否 | 业务自定义请求 ID，会在 output 中回传 |
| `parameters.agent_options.agent_id` | 是 | 应用 ID（形如 `aid-xxx`） |
| `parameters.agent_options.agent_version` | 是 | 应用版本（如 `beta`），需先发布应用 |
| `parameters.agent_options.session_files` | 否 | 动态文件 ID 列表，最多 10 个 |

最小请求体：

```json
{
  "stream": true,
  "input": {
    "messages": [{ "role": "user", "content": "现在日期" }]
  },
  "parameters": {
    "agent_options": { "agent_id": "aid-xxx", "agent_version": "beta" }
  }
}
```

### 流式返回与步骤事件

响应为 SSE（`data: {...}`），核心字段位于 `output.choices[].message`：

- `content`：文本内容；**开启输出报告后尾包的 `content` 为 `array[object]`**，元素 `type` 含义：
  - `file_path`：报告存储路径，用于后续导出 PDF 或重新获取下载链接；
  - `md_file_url` / `html_file_url`：对应格式下载链接。
- `reasoning_content`：思考内容；当 `content` 为空时可回退取最后一轮深度思考内容。
- `tool_calls[]`：`name`、`arguments`；工具返回的结构化信息在 `additional_kwargs.extra_json`。
- `extra`：步骤状态，含 `group` / `step` / `step_change`。
- `finish_reason`：仅尾包为 `stop`。
- `usage`：`input_tokens` / `output_tokens` / `total_tokens`（仅供参考，计费按次）。

执行阶段与事件对应关系：

| group | step | 事件序列 |
| --- | --- | --- |
| `planning` | `planning` / `thinking` / `tool_calling[_工具名]` / `reporting`（法律特有） | `plan_start/end`、`think_start/end`、`report_start/end`、`tool_call_start → tool_calling → tool_return` |
| `generating` | `thinking` / `generating` | 无 start/end 事件，不调用工具 |

实现建议：

- 以持久化的 `step` 作为状态判断依据，`step_change` 可能缺失；空包时 `step`、`step_change`、`group` 均可能不存在。
- `tool_call_start` 阶段尚未拿到工具名与参数，需等到 `tool_calling` 事件才能读取完整 `tool_calls`。

### 动态文件注入流程

1. `file/lease/apply`：传 `file_name`、`file_md5`、`file_size`，得到 `lease_id`、`pre_signed_url`、`headers`。
2. 客户端自行 `PUT` 文件到 `pre_signed_url`，**必须原样带上返回的 `Content-Type` 与 `x-bailian-extra` 头**。
3. `file/parse/submit`：用 `lease_id` 换 `file_id`。
4. `file/parse/status`：轮询直到状态为 `FILE_IS_READY` 才可发起问答。中间状态包括 `INIT`、`PARSING`、`PARSE_SUCCESS`、`SAFE_CHECKING`、`INDEX_BUILDING` 等；失败态有 `PARSE_FAILED`、`SAFE_CHECK_FAILED`、`INDEX_BUILDING_FAILED`，另有 `FILE_EXPIRED`、`INDEX_DELETED`。
5. 将 `file_id` 放入 `session_files` 发起对话；法律阅卷场景可再用 `session/files/upsert` 按 `session_id` 构建目录树（需提供 `file_path`、`type`=`file`/`dir`、`index_order`）。

### 报告导出

`file/expose` 传入对话尾包给出的 `writing_result_path`，`writing_result_type` 可选 `html`、`html_url`、`md`、`md_url`、`pdf_url`（默认 `html_url`）。返回 `output.result[]` 中的 `text` 即内容或带签名的下载 URL。

### 对接自有知识库

自建服务需实现 HTTP POST 接口，规范见 [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md)：

- 请求头：`Authorization`、`Content-Type: application/json`。
- 请求体：`rid`（请求 ID）、`query`、`num`（召回数 1~100）必填；`page`（1~100）、`debug` 可选。
- 响应体：`rid`、`status`（**0 表示成功**）、`message`、`data.docs[]`；doc 必填 `id`、`title`、`url`、`snippet`，可选 `content`、`timestamp`/`timestamp_format`、`hostname`、`hostlogo`。
- **超时上限 3000 ms**；可用判定为 HTTP 200 且 `status == 0`。
- 自建数据按账号 + 应用维度隔离，仅用于模型规划生成，不做存储。

> **注意**：自有知识库接口的成功码是 `status = 0`，与深度搜索平台接口的 `code = "200"` 不同，实现时不要混用。该能力仅适用于通用场景。

## 限制与注意事项

- 仅支持流式对话（`stream=true`），无同步返回模式。
- 单次对话动态文件 ≤ 10 个、单文件 ≤ 10 MB；自定义检索站点 ≤ 20 个。
- 应用必须先在控制台**发布**，否则调用会返回 `LoadConfig.Error`。
- 控制台测试与 API 调用同样计次，调试阶段注意消耗免费额度。
- 法律阅卷的案件检索、法条检索不可关闭；`session/files/*` 系列接口仅法律阅卷可用。
- 目前仅提供华北2（北京）公网接入点，无 VPC 地址。

常见错误码（完整列表见 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)）：

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 字段名、类型不符合规范 |
| 400 | `LoadConfig.Error` | 应用未发布，或 `agent_id`/`agent_version` 错误 |
| 400 | `ProcessTimeout.Error` | 内部执行超时，建议重试 |
| 400 | `InternalInterface.Error` | 注册的自建知识库接口不可用 |
| 400 | `FileConversion.Error` | PDF 导出/保存失败，检查权限 |
| 404 | `NotFound` / `File.NotFound` / `RequestPath.NotFound` | 资源、文件不存在或无权限，检查路径与参数 |
| 500 | `InternalError` | 保留 `request_id` 提交排查 |

## 来源文档

- [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deepsearch)
- [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deep-search-introduction)
- [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-reference)
- [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-overview)
- [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-service-access-point)
- [API目录](../../raw/_short/deepsearch-api-list-4bc7d6c6b2be60ff.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-list)
- [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-chat-generate)
- [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-file-upload)
- [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-session-file-management)
- [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-report-export)
- [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) · [官网](https://help.aliyun.com/zh/model-studio/docking-self-built-database)
- [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-error-code)


