# agent development tongyi deepsearch

通义深度搜索是百炼应用广场提供的官方智能体应用，面向复杂研究任务，具备多轮推理与全局规划能力，可调用互联网检索、知识库、代码解释、文件解析等工具完成任务拆解与分析，并输出结构化研究报告。开发者可在控制台完成开通、配置、测试与发布，再通过 DashScope HTTP 接口以流式方式集成到自己的业务中。本文汇总其场景能力、关键参数、API 使用方式与限制。

## 支持的场景与功能

根据 [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) 的产品说明，当前提供两类场景：

| 场景 | 能力 | 计费（单次调用） |
| --- | --- | --- |
| 通用行业 | 跨领域交叉分析，适应多种主题 | 0.35 元/次 |
| 法律行业 | 接入法律数据源，保证专业性与合规性 | 0.75 元/次 |

新用户开通共有 **30 次免费额度**（所有场景合计），超出后按量计费。

> **注意**：配置页面的测试对话同样计入使用次数并产生费用，调试阶段请预留额度或保持账户余额充足。

### 通用场景可配置项

- **互联网检索**：开启后支持实时全网检索。
  - 标准版本：`Max`（效果优先，检索更深、耗时更长）/ `Turbo`（速度优先）。
  - 自定义版本：限定检索时间范围；限定网站范围（最多 20 个，优先命中该范围，无匹配时扩展到全网，录入自动去重）；配置 recall 数量；网页读取开关（更详细但更慢）。
- **自有知识库**：接入非百炼的自建检索服务，需填写名称、描述、服务地址、授权信息并通过"服务测试"。
- **百炼知识库**：选择已在百炼控制台创建的知识库，需认真填写知识库描述以便模型理解。
- **code_interpret**：提升复杂计算类问题效果。
- **动态文件解析**：随 query 上传本地文件作为临时上下文。
- **生成配置**：开启后对话结束会产出报告文件，关闭则不生成。

### 法律场景策略

- **法律研究**：对案件或判决内容做深度分析并生成研究报告。
- **法律阅卷**：解析上传的案件文件，提取关键要素并做判决分析；其中**案件检索**与**法条检索**默认开启且不可关闭，数据源持续自动更新。

完整配置流程见 [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md)。

## 使用方式

### 1. 控制台开通与发布

1. 在百炼控制台「应用广场」进入通义深度搜索卡片，点击**免费开通**。
2. 在「我的应用」新增应用，进入配置页选择场景与工具项。
3. 在对话框测试：可查看计划规划、思考过程、检索过程、工具调用等步骤；右侧报告区支持「预览」与「代码」（Markdown 原文）两种模式并可下载。
4. 点击**发布**，获取 `agent_id` 与 `agent_version` 后即可通过 API 调用。

### 2. 接入点与鉴权

- 协议：DashScope HTTP，公网基址 `https://dashscope.aliyuncs.com/api/v2/apps/`（华北2·北京 `cn-beijing`，暂无 VPC 接入地址）。
- 鉴权：请求头 `Authorization: Bearer <DASHSCOPE_API_KEY>`。

> **注意**：[API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 标注为"邀测期间，仅百炼**默认业务空间**所属的 API Key 有调用权限"。若使用子业务空间的 Key 出现 `NotFound` / `LoadConfig.Error`，请先确认空间归属与最新开放状态。

### 3. API 目录

| 接口 | 路径（相对基址） | 用途 |
| --- | --- | --- |
| 生成对话 | `deep-search-agent/chat/completions` | 场景化对话、研究、写作 |
| 上传文件 | `deep-search-agent/file/lease/apply`、`file/parse/submit`、`file/parse/status` | 动态文档解析的文件注入 |
| 对话文件管理 | `deep-search-agent/session/files/upsert` / `delete` / `list` | 按 `session_id` 维护文件目录树（**仅法律阅卷**） |
| 生成报告导出 | `deep-search-agent/file/expose` | 获取 md / html / pdf 报告 |
| 对接自有知识库 | 用户自定义 HTTP POST 接口 | 自建检索源（**仅通用场景**） |

## 关键参数

### 生成对话

```http
POST /api/v2/apps/deep-search-agent/chat/completions
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `stream` | bool | 是 | **必须为 `true`**，当前仅支持流式响应；传 `false` 或不传将请求失败 |
| `input.messages[].role` | str | 是 | `user` / `assistant` |
| `input.messages[].content` | str | 是 | 消息内容 |
| `input.request_id` | str | 否 | 业务自定义请求 ID |
| `parameters.agent_options.agent_id` | str | 是 | 应用 ID |
| `parameters.agent_options.agent_version` | str | 是 | 应用版本（如 `beta`） |
| `parameters.agent_options.session_files` | array[str] | 否 | 动态文件 ID 列表，最多 10 个 |

最小请求体：

```json
{
  "stream": true,
  "input": { "messages": [{ "role": "user", "content": "现在日期" }] },
  "parameters": { "agent_options": { "agent_id": "aid-xxx", "agent_version": "beta" } }
}
```

返回为 SSE 流（`data: {...}`），核心字段位于 `output.choices[].message`：

- `content`：文本；**开启输出报告后尾包为 `array[object]`**，元素 `type` 含 `file_path`（用于后续导出 PDF / 重新获取下载链接）、`md_file_url`、`html_file_url`。
- `reasoning_content`：思考内容；`content` 为空时可回退取最后一轮深度思考内容。
- `tool_calls[].name` / `.arguments`：工具调用信息；`additional_kwargs.extra_json` 携带工具结构化返回。
- `extra`：步骤状态，含 `group`、`step`、`step_change`。
- `finish_reason`：仅尾包为 `stop`；`output.usage` 给出 input/output/total tokens。

**执行阶段与事件模型**（详见 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md)）：

- `group`：`planning`（规划，有 start/end 事件）、`generating`（报告写作，无 start/end，`step` 仅 `thinking`/`generating`，不调用工具）。
- `step`：`planning`、`thinking`、`reporting`（法律场景特有）、`generating`、`tool_calling`、`tool_calling_{工具名}`。
- `step_change`：`plan_start/end`、`think_start/end`、`report_start/end`、`generation_start/end`；工具调用为三段式 `tool_call_start` → `tool_calling`（此时才有完整 name/arguments）→ `tool_return`（携带结构化结果）。

> **注意**：由于模型原因 `step_change` 可能缺失，空包时 `step`/`step_change`/`group` 也可能不存在。客户端状态机应以持久化的 `step` 为主判据，并对字段缺失做容错。

### 上传文件（三步 + 轮询）

1. `file/lease/apply`：传 `file_name`、`file_md5`、`file_size`，返回 `lease_id`、`pre_signed_url`、上传所需 `headers`（含 `Content-Type`、`x-bailian-extra`）。
2. 端侧自行 `PUT` 文件到 `pre_signed_url`，必须带上返回的 headers。
3. `file/parse/submit`：传 `lease_id`，返回 `file_id`。
4. `file/parse/status`：传 `file_ids` 轮询状态，**必须等到 `FILE_IS_READY` 才能用于问答**。中间态包括 `INIT`/`PARSING`/`PARSE_SUCCESS`/`PARSE_FAILED`、`SAFE_CHECKING`/`SAFE_CHECK_FAILED`、`INDEX_BUILDING`/`INDEX_BUILD_SUCCESS`/`INDEX_BUILDING_FAILED`，以及 `INDEX_DELETED`、`FILE_EXPIRED`。

拿到 `file_id` 后填入 `parameters.agent_options.session_files` 即可参与对话；法律阅卷场景可再用 `session/files/upsert` 构建目录树（`file_id`、`file_name`、`file_path`、`type=file|dir`、`index_order`），并用 `delete` / `list`（支持 `page_number`、`page_size`）维护。

### 报告导出

```json
{
  "input": {
    "writing_result_path": "msearch/agents/files/upload/5c81a***7da1151",
    "writing_result_type": "html_url"
  },
  "parameters": {}
}
```

`writing_result_type` 可选 `html`、`html_url`、`md`、`md_url`、`pdf_url`；`writing_result_path` 取自对话尾包的 `file_path`。返回 `output.result[]` 中的 `text` 为内容或带签名的下载链接。

### 对接自有知识库

需自行实现 HTTP POST 接口，请求头带 `Authorization` 与 `Content-Type: application/json`。

- 请求体：`rid`（请求 ID）、`query`、`num`（召回数 1~100）必填；`page`（1~100）、`debug` 可选。
- 响应体：`rid`、`status`（**0 表示成功**）、`message`、`data.docs[]`；doc 必填 `id`、`title`、`url`、`snippet`，可选 `content`、`timestamp`/`timestamp_format`、`hostname`、`hostlogo`。
- 约束：**最大容忍超时 3000 ms**；可用判定为 HTTP 200 且 `status=0`；自建数据按账号+应用维度隔离，仅供模型规划生成使用，不做存储。

规范细节见 [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md)。

## 限制与注意事项

- **文件限制**：一次对话最多 10 个文件，单文件 ≤ 10 MB，支持 `.docx/.doc/.pdf/.txt/.md` 等格式；`session_files` 同样上限 10 个 ID。
- **场景专属能力**：`session/files/*` 仅法律阅卷可用；自有知识库对接仅通用场景可用。
- **流式强制**：对话接口不支持非流式；其余管理类接口 `parameters` 留空 `{}` 即可。
- **网站白名单是"优先"而非"排他"**：限定站点无匹配结果时会回落到全网检索，涉密/合规场景需自行评估。
- **性能取舍**：`Max`、更高 recall、网页读取开关都会显著增加耗时，实时性敏感场景选 `Turbo` 并关闭网页读取。

常见错误码（完整表见 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)）：

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 字段名、类型不符合规范 |
| 400 | `LoadConfig.Error` | 应用未发布，或 `agent_id`/`agent_version` 错误 |
| 400 | `ProcessTimeout.Error` | 内部执行超时，建议重试 |
| 400 | `FileConversion.Error` | PDF 转换/保存失败，检查权限 |
| 404 | `NotFound` / `RequestPath.NotFound` / `File.NotFound` | 路径、资源权限或文件参数错误 |
| 500 | `InternalError` | 携 `request_id` 联系技术支持 |

> **注意**：文档示例存在不一致——[生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) 的请求示例未包含 `stream` 字段，而参数表明确要求 `stream=true`；[上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) 的凭证申请示例中却出现 `"stream": false`。请以参数表为准：对话接口显式传 `stream: true`，文件类接口无需该字段。此外部分返回示例中 `result` 的对象/数组形态与参数表描述不完全一致，解析时建议做兼容处理。

## 来源文档

- [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deepsearch)
- [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deep-search-introduction)
- [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-overview)
- [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-reference)
- [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-service-access-point)
- [API目录](../../raw/_short/deepsearch-api-list-4bc7d6c6b2be60ff.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-list)
- [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-chat-generate)
- [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-report-export)
- [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-session-file-management)
- [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-file-upload)
- [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) · [官网](https://help.aliyun.com/zh/model-studio/docking-self-built-database)
- [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-error-code)


