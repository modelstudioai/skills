# agent development tongyi deepsearch

通义深度搜索是百炼应用广场提供的官方智能体应用，面向复杂研究任务，具备多轮推理与全局规划能力，可调用互联网检索、知识库、代码解释器等工具，对任务拆解后产出结构化研究报告。开发者可在控制台完成应用配置与发布，再通过 DashScope HTTP 接口（`/api/v2/apps/deep-search-agent/...`）集成到自己的业务中。本页汇总场景能力、配置项、API 参数与调用约束，细节以 [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) 与 [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 为准。

## 支持的场景与能力

| 场景 | 子策略 | 说明 |
| --- | --- | --- |
| 通用行业 | — | 跨领域交叉分析，支持互联网检索、自有/百炼知识库、code_interpret、动态文件解析 |
| 法律行业 | 法律研究 | 对案件或判决内容深度分析，输出研究报告 |
| 法律行业 | 法律阅卷 | 解析上传的案件文件（支持文件夹），提取关键要素并做判决分析；案件检索与法条检索默认开启且**不可关闭** |

工具能力开关（通用场景）：

- **互联网检索**：标准版（Max 效果优先 / Turbo 速度优先）或自定义版（时间范围、网站白名单、recall 数量、网页读取开关）。
- **自有知识库**：接入非百炼知识库，需填写名称、描述、服务地址、授权信息并通过"服务测试"。
- **百炼知识库**：选择已创建的知识库，知识库描述需认真填写以便模型理解。
- **code_interpret**：提升复杂计算类问题效果。
- **动态文件解析**：对话时上传本地文件作为临时上下文。
- **生成配置**：开启"输出报告"后对话结束会生成报告文件，关闭则不生成。

配置流程与界面说明见 [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md)。

## 使用方式

### 1. 开通、配置与发布

1. 控制台 → 应用广场 → 通义深度搜索 → **免费开通**。
2. **我的应用** → 新增应用 → 选择场景与策略、开启所需工具 → 测试。
3. 点击**发布**，记录应用管理页的 `agent_id` 与 `agent_version`（如 `beta`），API 调用必须携带。

> **注意**：配置页面的测试对话同样计入使用次数并产生费用，调试阶段请控制调用量。

### 2. 接入点与鉴权

- 公网接入地址：`https://dashscope.aliyuncs.com/api/v2/apps/`（华北2·北京，`cn-beijing`，无 VPC 地址）。
- 请求头：`Authorization: Bearer $DASHSCOPE_API_KEY`、`Content-Type: application/json`。
- 所有接口均为 HTTP POST，路径前缀 `/deep-search-agent/`。

> **注意**：[API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 中"邀测期间仅百炼**默认业务空间**的 API Key 有调用权限"属于邀测阶段限制；若已在控制台正式开通仍报 `NotFound`/权限错误，优先确认 API Key 所属业务空间。

### 3. 接口一览

| 接口 | 路径 | 适用范围 |
| --- | --- | --- |
| 生成对话 | `/deep-search-agent/chat/completions` | 全部场景 |
| 申请上传凭证 | `/deep-search-agent/file/lease/apply` | 开启动态文件解析 |
| 提交文件解析 | `/deep-search-agent/file/parse/submit` | 同上 |
| 查询解析状态 | `/deep-search-agent/file/parse/status` | 同上 |
| 更新 session 文件树 | `/deep-search-agent/session/files/upsert` | 仅法律阅卷 |
| 删除 session 文件 | `/deep-search-agent/session/files/delete` | 仅法律阅卷 |
| 获取 session 文件树 | `/deep-search-agent/session/files/list` | 仅法律阅卷 |
| 报告导出 | `/deep-search-agent/file/expose` | 开启输出报告 |

### 4. 生成对话关键参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `stream` | bool | 是 | **必须为 `true`**，当前仅支持流式；传 `false` 或不传会失败 |
| `input.messages[].role` | str | 是 | `user` / `assistant` |
| `input.messages[].content` | str | 是 | 用户问题或历史回复 |
| `input.request_id` | str | 否 | 业务自定义请求 ID |
| `parameters.agent_options.agent_id` | str | 是 | 应用 ID |
| `parameters.agent_options.agent_version` | str | 是 | 应用版本 |
| `parameters.agent_options.session_files` | array[str] | 否 | 动态文件 ID 列表，最多 10 个 |

响应中重点字段：`output.choices[].message.content`（开启报告时尾包为 `array[object]`）、`reasoning_content`（思考内容）、`tool_calls`（工具名与参数）、`additional_kwargs.extra_json`（工具结构化返回）、`extra`（步骤状态）、`finish_reason`（尾包为 `stop`）。完整字段见 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md)。

> **注意**：官方请求示例中未显式给出 `stream: true`，但参数表明确要求必填为 `true`，以参数表为准。另 [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 写作 `parameters.agent_options.sessions_files`（多了 s），[上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) 与生成对话文档均为 `session_files`，实现时请使用 `session_files`。

### 5. 流式步骤状态解析

`message.extra` 用于渲染"规划—思考—工具调用—生成"过程：

- `group`：`planning`（规划阶段，有 start/end）、`generating`（报告写作阶段，无 start/end，不调用工具）。
- `step`：`planning` / `thinking` / `reporting`（法律场景特有）/ `generating` / `tool_calling` / `tool_calling_{工具名}`。
- `step_change`：`plan_start|plan_end`、`think_start|think_end`、`report_start|report_end`、`generation_start|generation_end`、`tool_call_start`、`tool_calling`、`tool_return`。

工程建议：`step_change` 与空包中的 `step`/`group` 可能缺失，**以持久化的 `step` 字段为主判据**；`tool_call_start` 阶段拿不到工具名与参数，需等到 `tool_calling` 事件；`tool_return` 才携带结构化结果。

### 6. 动态文件注入流程

1. `file/lease/apply`：传 `file_name`、`file_md5`、`file_size`，返回 `lease_id`、`pre_signed_url`、上传所需 `headers`（含 `Content-Type`、`x-bailian-extra`）。
2. 客户端自行用返回的 headers 对 `pre_signed_url` 发起 **PUT** 上传原始文件（不经过百炼服务端）。
3. `file/parse/submit`：传 `lease_id`，返回 `file_id`（形如 `file_session_xxx`）。
4. `file/parse/status`：轮询 `file_ids`，状态链路为 `INIT → PARSING → PARSE_SUCCESS → SAFE_CHECKING → INDEX_BUILDING → INDEX_BUILD_SUCCESS → FILE_IS_READY`；**必须等到 `FILE_IS_READY` 才能问答**，失败态包括 `PARSE_FAILED`、`SAFE_CHECK_FAILED`、`INDEX_BUILDING_FAILED`、`FILE_EXPIRED`。
5. 将 `file_id` 放入 `parameters.agent_options.session_files` 发起对话。

法律阅卷场景可额外用 `session/files/upsert` 按 `session_id` 构建目录树（`file_id`、`file_name`、`file_path`、`type=file|dir`、`index_order`），提升模型对文件组织的理解；配套 `delete` 与分页 `list` 接口，详见 [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md)。

> **注意**：对话文件管理的返回参数表将 `output.result` 定义为 `array[object]`（`result[0].status`），但示例 JSON 中 `result` 为对象 `{"status": true}`，且示例存在缺少逗号的语法错误。解析响应时建议对两种结构做兼容。

### 7. 报告导出

对话尾包 `content` 中会给出三类元素：`file_path`（存储路径，用于二次导出）、`md_file_url`、`html_file_url`。使用 `file/expose` 接口按 `writing_result_path` + `writing_result_type` 获取内容或下载链接，取值范围 `html`、`html_url`、`md`、`md_url`、`pdf_url`（默认 `html_url`）。参见 [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md)。

> **注意**：该文档的 Python/Java 示例把 `request_id` 放在请求体顶层，而参数表规定为 `input.request_id`；示例还遗漏了必填的 `input` 外层结构一致性。以参数表为准构造请求体。

### 8. 对接自有知识库（仅通用场景）

由开发者提供 HTTP POST 接口，百炼侧调用：

- 请求头：`Authorization`（鉴权）、`Content-Type: application/json`。
- 请求体：`rid`（请求 ID）、`query`、`num`（召回数 1~100）、`page`（1~100，可选）、`debug`（可选）。
- 响应体：`rid`、`status`（**0 表示成功**）、`message`、`data.total`、`data.docs[]`，其中 `id`/`title`/`url`/`snippet` 必填，`content`、`timestamp`、`hostname`、`hostlogo` 等可选。
- 约束：**最大容忍超时 3000ms**；可用判定为 HTTP 200 且 `status=0`；自建数据按账号+应用维度隔离，仅用于模型规划生成，不做存储。

规范全文见 [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md)。

## 限制与注意事项

- **文件**：一次对话最多 10 个文件，单文件 ≤ 10MB，支持 `.docx/.doc/.pdf/.txt/.md` 等；API 侧 `session_files` 同样最多 10 个 ID。
- **网站白名单**：自定义检索最多 20 个网站，自动去重；命中不足时会**扩展到全网**检索，不能当作硬性范围隔离手段。
- **性能取舍**：Max 版本、提高 recall 数量、开启网页读取都会显著增加耗时；实时性敏感场景选 Turbo。
- **流式**：仅支持 SSE 流式，客户端需按 `data:` 分帧解析并容忍空包。
- **场景耦合**：`session/files/*` 仅法律阅卷可用；自有知识库对接仅通用场景可用；法律阅卷的案件/法条检索不可关闭。
- **发布依赖**：未发布或 `agent_id`/`agent_version` 错误会返回 `LoadConfig.Error`。

## 计费

按调用次数计费，**控制台测试与 API 调用均计次**；新用户共 30 次免费额度（所有场景合计）。

| 计费项 | 单价 |
| --- | --- |
| 深度搜索通用行业 | 0.35 元/次 |
| 深度搜索法律行业 | 0.75 元/次 |

## 常见错误码

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 字段名、类型不符合规范 |
| 400 | `LoadConfig.Error` | 应用未发布或 `agent_id`/`agent_version` 错误 |
| 400 | `InternalInterface.Error` | 自建知识库等注册接口不可用 |
| 400 | `FileConversion.Error` | PDF 转换/保存失败，检查权限 |
| 400 | `ProcessTimeout.Error` | 内部执行超时，建议重试 |
| 404 | `NotFound` / `File.NotFound` / `RequestPath.NotFound` | 路径、文件 ID、业务空间权限 |
| 500 | `InternalError` | 携 `request_id` 联系技术支持 |

完整列表见 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)。

## 来源文档

- [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deepsearch)
- [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-guide)
- [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deep-search-introduction)
- [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-reference)
- [API目录](../../raw/_short/deepsearch-api-list-4bc7d6c6b2be60ff.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-list)
- [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-service-access-point)
- [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-file-upload)
- [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-chat-generate)
- [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-session-file-management)
- [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-report-export)
- [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) · [官网](https://help.aliyun.com/zh/model-studio/docking-self-built-database)
- [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-error-code)


