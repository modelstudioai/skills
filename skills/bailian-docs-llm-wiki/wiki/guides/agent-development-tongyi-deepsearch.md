# agent development tongyi deepsearch

通义深度搜索是百炼应用广场提供的官方智能体应用，面向复杂研究任务，具备多轮推理与全局规划能力，可调用互联网搜索、知识库、代码解释、文档解析等工具完成任务拆解与研究，并输出 md/html/pdf 报告。开发者在控制台完成应用开通与配置后发布应用，即可通过 DashScope HTTP 接口（`agent_id` + `agent_version`）以流式方式调用。本文汇总其场景能力、关键配置参数、API 调用链路与限制事项，产品定位见 [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md)。

## 一、场景与能力

| 场景 | 说明 | 单价 |
| --- | --- | --- |
| 通用行业 | 跨领域交叉分析，支持互联网检索、自有/百炼知识库、code_interpret、动态文件解析 | 0.35 元/次 |
| 法律行业 | 法律研究、法律阅卷；接入官方法条与案件库 | 0.75 元/次 |

- 新用户开通共赠送 **30 次**免费额度（所有场景合计），超出后按次计费。
- **配置页面的测试调用同样计次计费**，与 API 调用一致。
- 法律场景细分为两种策略：
  - **法律研究**：对案件或判决内容做深度分析并生成研究报告。
  - **法律阅卷**：解析上传的案件文件（支持文件夹），提取关键要素并做判决分析；其中「案件检索」「法条检索」默认开启且**不可关闭**。

## 二、应用开通与关键配置

流程：应用广场 → 通义深度搜索卡片 → 免费开通 → 我的应用（新增应用）→ 配置 → 测试 → **发布**。未发布的应用无法通过 API 加载配置（对应错误码 `LoadConfig.Error`）。完整步骤见 [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md)。

### 通用场景配置项

| 配置 | 可选值 / 约束 |
| --- | --- |
| 互联网检索策略 | 标准版本（Max：效果优先、耗时长；Turbo：速度优先）或自定义版本 |
| 自定义检索 | 限定时间范围；限定网站范围（最多 20 个，自动去重，**优先**站内检索，无匹配则扩展全网）；recall 数量（越高越全、越慢）；网页读取开关（更详细、更慢） |
| 自有知识库 | 填写名称、描述、服务地址、授权信息，需通过「服务测试」后保存 |
| 百炼知识库 | 选择已创建的百炼知识库，并认真填写知识库描述以便模型理解 |
| code_interpret | 开启后提升复杂计算类问题效果 |
| 动态文件解析 | 单次对话最多 10 个文件，单文件 ≤ 10 MB，支持 .docx/.doc/.pdf/.txt/.md 等 |
| 生成配置 | 开启「输出报告」后对话结束生成报告文件，关闭则不生成 |

## 三、API 使用方式

### 3.1 鉴权与接入点

- 协议：DashScope HTTP，需先获取 API Key，请求头 `Authorization: Bearer <API_KEY>`、`Content-Type: application/json`。
- 公网接入地址：`https://dashscope.aliyuncs.com/api/v2/apps/`（华北2·北京，`cn-beijing`，**无 VPC 接入地址**），见 [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md)。

> **注意**：[API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 说明「邀测期间仅百炼**默认业务空间**所属的 API Key 有调用权限」，使用子业务空间 API Key 会返回 404/NotFound 类错误。该限制随邀测阶段变化，以最新官方说明为准。

### 3.2 接口一览

| 接口 | 路径（相对 `/api/v2/apps/`） | 适用范围 |
| --- | --- | --- |
| 生成对话 | `POST deep-search-agent/chat/completions` | 全部 |
| 申请上传凭证 | `POST deep-search-agent/file/lease/apply` | 动态文件解析 |
| 提交文件解析 | `POST deep-search-agent/file/parse/submit` | 动态文件解析 |
| 查询解析状态 | `POST deep-search-agent/file/parse/status` | 动态文件解析 |
| 更新会话文件树 | `POST deep-search-agent/session/files/upsert` | **仅法律阅卷** |
| 删除会话文件 | `POST deep-search-agent/session/files/delete` | **仅法律阅卷** |
| 获取会话文件树 | `POST deep-search-agent/session/files/list` | **仅法律阅卷** |
| 报告导出 | `POST deep-search-agent/file/expose` | 开启输出报告 |
| 自有知识库对接 | 由开发者自行实现的 HTTP POST 服务 | **仅通用场景** |

### 3.3 生成对话

关键请求参数（详见 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md)）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `stream` | 是 | **必须为 `true`**，当前版本仅支持流式；传 `false` 或不传将失败 |
| `input.messages[].role` / `.content` | 是 | role 取 `user`/`assistant` |
| `input.request_id` | 否 | 业务自定义请求 ID |
| `parameters.agent_options.agent_id` | 是 | 应用 ID（如 `aid-xxx`） |
| `parameters.agent_options.agent_version` | 是 | 应用版本（如 `beta`） |
| `parameters.agent_options.session_files` | 否 | 动态文件 ID 列表，最多 10 个 |

> **注意**：官方「请求示例」JSON 中未包含 `stream` 字段，与参数表「必须填 true」的说明不一致。实际调用请显式传 `"stream": true`。

响应为 SSE 流（`data: {...}`），核心字段：

- `output.choices[].message.content`：文本；**开启输出报告时尾包为 `array[object]`**，元素 `type` 含义：
  - `file_path`：文件存储路径，用于后续导出 pdf / 重新获取下载链接；
  - `md_file_url`、`html_file_url`：md / html 下载链接。
- `reasoning_content`：思考内容；`content` 为空时可回退取最后一轮深度思考的该字段。
- `tool_calls[].name` / `.arguments`、`additional_kwargs.extra_json`：工具调用及结构化返回。
- `message.extra`：步骤状态，含 `group` / `step` / `step_change`。
- `finish_reason`：仅尾包为 `stop`；`usage` 提供 input/output/total tokens。

**步骤状态机**（用于前端渲染研究过程）：

- `group`：`planning`（规划，有 start/end 事件）、`generating`（写作，无 start/end，step 仅 `thinking`/`generating`，不调用工具）。
- `step`：`planning`、`thinking`、`reporting`（法律场景特有）、`generating`、`tool_calling`、`tool_calling_{工具名}`。
- `step_change`：`plan_start/end`、`think_start/end`、`report_start/end`、`generation_start/end`；工具调用为 `tool_call_start` → `tool_calling`（此时才有完整 name/arguments）→ `tool_return`（携带结构化结果）。
- 实现建议：**优先依赖持久化的 `step`**，`step_change` 可能缺失；空包时 `step`/`step_change`/`group` 均可能不存在。

### 3.4 动态文件上传链路

四步流程（见 [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md)）：

1. `file/lease/apply`：传 `file_name`、`file_md5`、`file_size`，返回 `lease_id`、`pre_signed_url`、`headers`。
2. 端侧自行 `PUT` 文件到 `pre_signed_url`，必须携带返回的 `Content-Type` 与 `x-bailian-extra` 头。
3. `file/parse/submit`：传 `lease_id`，返回 `file_id`（形如 `file_session_xxx`）。
4. `file/parse/status`：传 `file_ids` 轮询状态，**必须等到 `FILE_IS_READY` 才能用于问答**。

状态流转：`INIT` → `PARSING` → `PARSE_SUCCESS`/`PARSE_FAILED`；索引阶段 `SAFE_CHECKING`/`SAFE_CHECK_FAILED`、`INDEX_BUILDING`/`INDEX_BUILD_SUCCESS`/`INDEX_BUILDING_FAILED`、`INDEX_DELETED`、`FILE_IS_READY`、`FILE_EXPIRED`。

拿到 `file_id` 后通过 `parameters.agent_options.session_files` 注入对话。

### 3.5 会话文件目录树（法律阅卷）

按 `session_id` 维护目录树，`upsert` 需自行基于已解析成功的 `file_id` 构建 `file_name`、`file_path`（完整路径）、`type`（`file`/`dir`）、`index_order`；`delete` 传 `file_ids`；`list` 支持 `page_number`/`page_size` 分页。三个接口的 `parameters` 均留空 `{}`。

> **注意**：[对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) 中 `output.result` 在参数表标注为 `array[object]`（`result[0].status`），但返回示例为对象 `{"status": true}`；`list` 接口的 `result` 则为对象。解析响应时建议做兼容处理。

### 3.6 报告导出

`POST deep-search-agent/file/expose`，入参 `input.writing_result_path`（取尾包 `file_path`）与 `input.writing_result_type`，可选 `html`、`html_url`、`md`、`md_url`、`pdf_url`，返回 `output.result[].text`（内容或带签名的下载 URL）。Python/Java 示例见 [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md)。

> **注意**：该接口文档将 `writing_result_type` 标为「必须」同时给出默认值 `html_url`；示例代码把 `request_id` 放在 body 顶层，而参数表定义为 `input.request_id`。建议按参数表将 `request_id` 放入 `input`，并显式指定 `writing_result_type`。

### 3.7 对接自有知识库

开发者需实现一个 HTTP POST 服务供深度搜索调用（仅通用场景），规范见 [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md)：

- 请求头：`Authorization`、`Content-Type: application/json`。
- 请求体：`rid`（请求 ID）、`query`、`num`（召回数 1~100）必填；`page`（1~100）、`debug`（默认 false）可选。
- 响应：`rid`、`status`（**0 表示成功**）、`message`、`data.total`、`data.docs[]`；doc 必填 `id`、`title`、`url`、`snippet`，可选 `content`、`timestamp`/`timestamp_format`、`hostname`、`hostlogo`，字段可扩展。
- **超时上限 3000 ms**；可用判定为 HTTP 200 且 `status == 0`。
- 自建数据按「账号 + 应用」维度隔离，仅用于模型规划生成，不做存储。

## 四、限制与注意事项

- 仅支持流式对话（`stream=true`）；仅北京地域公网接入，无 VPC 地址。
- 动态文件：单次对话 ≤ 10 个文件、单文件 ≤ 10 MB；自定义检索网站 ≤ 20 个。
- 会话文件目录树能力**仅法律阅卷**可用；自有知识库对接**仅通用场景**可用。
- 法律阅卷的案件检索、法条检索不可关闭。
- 控制台测试也会计费，调试阶段注意免费额度（30 次）消耗。
- 报告下载链接为带签名的临时地址，过期后用 `file_path` 重新调用 `file/expose` 获取。
- 自建知识库需满足 3 s 超时约束，否则会触发内部接口错误。

## 五、常见错误码

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 参数字段、类型不符合规范 |
| 400 | `LoadConfig.Error` | 应用未发布，或 `agent_id`/`agent_version` 错误 |
| 400 | `InternalInterface.Error` | 注册的自建接口不可用 |
| 400 | `FileConversion.Error` | pdf 转换/保存失败，检查权限 |
| 400 | `ProcessTimeout.Error` | 内部执行超时，建议重试 |
| 404 | `NotFound` / `RequestPath.NotFound` / `File.NotFound` | 路径、资源权限（含非默认业务空间 API Key）、文件参数 |
| 500 | `InternalError` | 携 request_id 联系技术支持 |

完整列表见 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)。

## 来源文档

- [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deepsearch)
- [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deep-search-introduction)
- [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-overview)
- [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-reference)
- [API目录](../../raw/_short/deepsearch-api-list-4bc7d6c6b2be60ff.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-list)
- [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-service-access-point)
- [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-chat-generate)
- [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-session-file-management)
- [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-report-export)
- [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-file-upload)
- [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) · [官网](https://help.aliyun.com/zh/model-studio/docking-self-built-database)
- [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-error-code)


