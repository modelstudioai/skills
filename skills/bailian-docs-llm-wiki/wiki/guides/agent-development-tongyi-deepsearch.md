# agent development tongyi deepsearch

通义深度搜索是百炼应用广场提供的官方智能体应用，面向复杂研究任务，具备多轮推理与全局规划能力，可调用互联网检索、知识库、代码解释、文件解析等工具完成任务拆解与分析，并输出结构化研究报告。开发者可在控制台完成开通、配置、测试与发布，再通过 DashScope HTTP 接口（`/api/v2/apps/deep-search-agent/*`）集成到自己的业务中。本页汇总场景能力、关键配置参数、API 调用方式与限制事项，细节以 [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) 下的各篇原文为准。

## 一、能力与适用场景

| 场景 | 说明 | 典型用户 |
| --- | --- | --- |
| 通用行业 | 覆盖领域广，支持跨领域交叉分析 | 研究人员、市场分析师、产品经理、内容创作者 |
| 法律行业 | 接入官方法条与案件库，保证专业性与合规性 | 律师、法务、合规官、法学研究者 |

法律场景下有两种研究策略：

- **法律研究**：对案件或判决内容做深度分析，生成详细研究报告。
- **法律阅卷**：解析上传的案件文件（支持文件夹），提取关键要素并做判决分析；其中「案件检索」「法条检索」默认开启且**不可关闭**。

计费按调用次数结算，**控制台配置页测试同样计次**：

| 计费项 | 单价 | 免费额度 |
| --- | --- | --- |
| 深度搜索通用行业 | 0.35 元/次 | 所有场景共计 30 次 |
| 深度搜索法律行业 | 0.75 元/次 | 同上 |

详见 [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md)。

## 二、关键配置参数

配置项在应用配置页设置，发布后由 API 侧的 `agent_id` + `agent_version` 引用。完整说明见 [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md)。

### 通用场景

| 配置项 | 可选值 / 约束 |
| --- | --- |
| 互联网检索 | 开关；开启后支持实时全网检索 |
| 检索策略 - 标准版本 | `Max`（效果优先，检索更深、耗时长）/ `Turbo`（速度优先，适合实时性要求高的场景） |
| 检索策略 - 自定义版本 | 限定时间范围；限定网站范围（最多 20 个，自动去重，**优先**站内检索，无匹配则扩展全网）；recall 数量（越大越全、越慢）；网页读取开关（更详细但更耗时） |
| 自有知识库 | 填写名称、描述、服务地址、授权信息，需通过「服务测试」后保存 |
| 百炼知识库 | 选择已创建的百炼知识库，**知识库描述需认真填写**，直接影响模型理解 |
| code_interpret | 开关；提升复杂计算类问题效果 |
| 动态文件解析 | 开关；单次对话最多 10 个文件，单文件 ≤ 10 MB，支持 `.docx/.doc/.pdf/.txt/.md` 等 |
| 生成配置 | 「输出报告」开关；关闭则不产出报告文件 |

### 法律场景

仅需选择研究策略（法律研究 / 法律阅卷），检索信源固定为官方法条库与案件库并持续自动更新。

## 三、使用方式

### 3.1 控制台流程

1. 应用广场 → 通义深度搜索卡片 → **免费开通**。
2. **我的应用** → 新增应用 → 进入配置页设置上述参数。
3. 输入 query 测试：对话框会展示计划规划、思考过程、检索过程、工具调用等步骤；右侧报告区支持「预览」与「代码」（Markdown 原文）两种模式，可下载文件。
4. 点击**发布**后方可通过 API 正式调用。

> **注意**：配置页面的测试调用也会计入使用量并产生费用，调试阶段请留意免费额度消耗。

### 3.2 接入点与鉴权

- 公网接入地址：`https://dashscope.aliyuncs.com/api/v2/apps/`（华北2·北京，`cn-beijing`，暂无 VPC 接入地址）。
- 请求头：`Authorization: Bearer <DASHSCOPE_API_KEY>`、`Content-Type: application/json`。
- 所有接口均为 DashScope HTTP 协议、POST 方法。

> **注意**：[API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 中仍保留「邀测期间仅百炼**默认业务空间**所属 API Key 有调用权限」的表述，而产品介绍与操作指南已给出公开开通与按量计费流程，两处口径不一致。若使用非默认业务空间的 Key 报 `NotFound` / `LoadConfig.Error`，请先切换到默认业务空间的 API Key 验证。

### 3.3 API 一览

| 接口 | 路径（相对 `/api/v2/apps`） | 用途 |
| --- | --- | --- |
| 生成对话 | `/deep-search-agent/chat/completions` | 场景化对话、研究、写作 |
| 申请上传凭证 | `/deep-search-agent/file/lease/apply` | 获取 OSS 预签名地址与 headers |
| 提交文件解析 | `/deep-search-agent/file/parse/submit` | 用 `lease_id` 换取 `file_id` |
| 查询解析状态 | `/deep-search-agent/file/parse/status` | 轮询文件是否就绪 |
| 更新会话文件树 | `/deep-search-agent/session/files/upsert` | 仅法律阅卷场景 |
| 删除会话文件 | `/deep-search-agent/session/files/delete` | 仅法律阅卷场景 |
| 获取会话文件树 | `/deep-search-agent/session/files/list` | 仅法律阅卷场景，支持分页 |
| 报告导出 | `/deep-search-agent/file/expose` | 获取 md/html/pdf 内容或下载链接 |

### 3.4 生成对话

核心请求参数（摘自 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `stream` | bool | 是 | **必须为 `true`**，当前版本仅支持流式响应 |
| `input.messages[].role` | str | 是 | `user` / `assistant` |
| `input.messages[].content` | str | 是 | 用户输入 |
| `input.request_id` | str | 否 | 业务自定义请求 ID |
| `parameters.agent_options.agent_id` | str | 是 | 应用 ID |
| `parameters.agent_options.agent_version` | str | 是 | 应用版本（如 `beta`） |
| `parameters.agent_options.session_files` | array[str] | 否 | 动态文件 ID 列表，最多 10 个 |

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

**流式事件解析**：每个 SSE 包在 `output.choices[].message.extra` 中携带执行状态，建议以持久化字段 `step` 为主判断依据。

- `group`：`planning`（规划阶段，含 start/end 事件）、`generating`（报告写作阶段，无 start/end 事件，不调用工具）。
- `step`：`planning` / `thinking` / `reporting`（法律场景特有）/ `generating` / `tool_calling` / `tool_calling_{工具名}`。
- `step_change`：`plan_start|plan_end`、`think_start|think_end`、`report_start|report_end`、`generation_start|generation_end`、`tool_call_start`（开始收集调用信息，尚无 name/arguments）、`tool_calling`（抛出完整工具参数）、`tool_return`（携带结构化工具返回，位于 `additional_kwargs.extra_json`）。
- 尾包 `finish_reason = stop`；开启输出报告时 `message.content` 变为 `array[object]`，包含 `file_path`（用于后续导出）、`md_file_url`、`html_file_url`。
- `output.usage` 提供 `input_tokens` / `output_tokens` / `total_tokens`。

> **注意**：空包情况下 `step`、`step_change`、`group` 可能缺失，`step_change` 也可能因模型原因不存在；解析逻辑必须做空值兜底，不要依赖 `step_change` 做状态机唯一驱动。另外原文请求示例中未包含 `stream` 字段，与「必须填 true」的参数说明冲突，实际调用请显式传 `stream: true`。

### 3.5 动态文件上传（三步 + 轮询）

参考 [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md)：

1. `file/lease/apply`：传 `file_name`、`file_md5`、`file_size`，返回 `lease_id`、`pre_signed_url`、`headers`。
2. 端侧自行 `PUT` 文件到 `pre_signed_url`，**必须原样带上返回的 `Content-Type` 与 `x-bailian-extra` 头**。
3. `file/parse/submit`：传 `lease_id`，返回 `file_id`。
4. `file/parse/status`：传 `file_ids` 轮询，状态流转为 `INIT → PARSING → PARSE_SUCCESS → SAFE_CHECKING → INDEX_BUILDING → INDEX_BUILD_SUCCESS → FILE_IS_READY`；失败态包括 `PARSE_FAILED`、`SAFE_CHECK_FAILED`、`INDEX_BUILDING_FAILED`，另有 `INDEX_DELETED`、`FILE_EXPIRED`。

**只有 `FILE_IS_READY` 才能用于问答**，随后把 `file_id` 放入 `session_files` 发起对话。

### 3.6 会话文件目录树（法律阅卷）

[对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) 提供 `upsert` / `delete` / `list` 三个接口，按 `session_id` 维护目录树。`upsert` 需自行构建每个节点的 `file_id`、`file_name`、`file_path`（完整路径）、`type`（`file` / `dir`）、`index_order`；`list` 支持 `page_number` / `page_size`。该能力**仅适用于法律阅卷场景**。

### 3.7 报告导出

`file/expose` 传入对话尾包给出的 `writing_result_path`，`writing_result_type` 可选 `html`、`html_url`、`md`、`md_url`、`pdf_url`（默认 `html_url`），返回内容或带签名的下载链接。Python / Java 完整示例见 [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md)。

### 3.8 对接自有知识库

仅通用场景可用。你需要实现一个 HTTP POST 接口供深度搜索回调，规范见 [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md)：

- 请求头：`Authorization`、`Content-Type: application/json`。
- 请求体：`rid`（请求 ID）、`query`、`num`（召回数 1~100）、`page`（1~100，可选）、`debug`（默认 false）。
- 响应体：`rid`、`status`（**0 表示成功**）、`message`、`data.total`、`data.docs[]`；doc 必填 `id`、`title`、`url`、`snippet`，可选 `content`、`timestamp` / `timestamp_format`、`hostname`、`hostlogo`。
- 约束：**最大容忍超时 3000 ms**；可用判定为 HTTP 200 且 `status = 0`；数据按账号 + 应用维度隔离，仅供模型规划生成使用，不做存储。

## 四、限制与注意事项

- **仅流式**：`chat/completions` 不支持 `stream: false`，否则请求失败。
- **文件限制**：单次对话最多 10 个文件、单文件 ≤ 10 MB；必须等到 `FILE_IS_READY`；文件存在 `FILE_EXPIRED` 过期态，长期会话需重新上传。
- **站点白名单是软约束**：自定义检索限定的最多 20 个网站为「优先」而非「排他」，无匹配时会扩展到全网，不能当作合规隔离手段。
- **性能取舍**：`Max`、更高 recall、开启网页读取都会显著增加 RT；对实时性敏感的场景选 `Turbo` 并关闭网页读取。
- **场景能力不通用**：会话文件目录树仅法律阅卷可用；自有知识库对接仅通用场景可用；法律场景的案件/法条检索不可关闭。
- **发布后才可调用**：未发布或 `agent_id` / `agent_version` 不匹配会返回 `LoadConfig.Error`。
- **区域限制**：目前仅 `cn-beijing` 公网接入，无 VPC 地址。

常见错误码（完整表见 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)）：

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 字段缺失或类型不符文档规范 |
| 400 | `LoadConfig.Error` | 应用未发布、`agent_id`/`agent_version` 错误 |
| 400 | `InternalInterface.Error` | 注册的自有知识库接口不可用 |
| 400 | `ProcessTimeout.Error` | 内部执行超时，建议重试 |
| 400 | `FileConversion.Error` | PDF 转换/保存失败，检查权限 |
| 404 | `NotFound` / `RequestPath.NotFound` / `File.NotFound` | 路径、资源权限或文件参数错误 |
| 500 | `InternalError` | 携 `request_id` 联系技术支持 |

> **注意**：部分原文示例存在笔误，直接复制会解析失败——`file/expose` 的 Python/Java 示例把 `request_id` 放在 body 顶层，而参数表要求置于 `input` 内；会话文件管理的返回示例缺少 JSON 逗号，且 `output.result` 在参数表中为 `array[object]`、示例中却是对象。请以参数表为准编写序列化/反序列化逻辑，并对 `result` 做数组与对象两种形态的兼容处理。

## 来源文档

- [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deepsearch)
- [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deep-search-introduction)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-reference)
- [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-guide)
- [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-overview)
- [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-service-access-point)
- [API目录](../../raw/_short/deepsearch-api-list-4bc7d6c6b2be60ff.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-list)
- [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-chat-generate)
- [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-file-upload)
- [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-session-file-management)
- [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-report-export)
- [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) · [官网](https://help.aliyun.com/zh/model-studio/docking-self-built-database)
- [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-error-code)


