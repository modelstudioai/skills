# agent development tongyi deepsearch

通义深度搜索是百炼应用广场提供的官方智能体应用，面向复杂研究任务，具备多轮推理与全局规划能力，可调用互联网搜索、知识库、代码解释器等工具完成任务拆解、检索分析并输出研究报告。开发者可在控制台完成应用配置与发布，再通过 DashScope HTTP 接口（`/api/v2/apps/deep-search-agent/...`）以流式方式调用。本文汇总其场景能力、配置参数、API 用法与限制。

## 场景与能力

根据 [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md)，产品划分为两类场景：

| 场景 | 说明 | 计费（单次调用） |
| --- | --- | --- |
| 通用行业 | 覆盖领域广泛，支持跨领域交叉分析 | 0.35 元/次 |
| 法律行业 | 接入法律数据源，含「法律研究」与「法律阅卷」两种策略 | 0.75 元/次 |

- 新用户开通赠送 **30 次免费额度（所有场景共用）**，超出后按量计费。
- **控制台配置页面的测试同样计次并产生费用**，与 API 调用等价。

法律场景细分：
- **法律研究**：对案件或判决内容做深度分析，生成研究报告。
- **法律阅卷**：解析上传的案件文件，提取关键要素并做判决分析；其中「案件检索」「法条检索」默认开启且**不可关闭**，数据源持续自动更新。

## 控制台配置的关键参数

参见 [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md)。流程为：应用广场 → 免费开通 → 我的应用（新增应用、获取应用 key）→ 配置 → 测试 → **发布**（发布后才能通过 API 正式调用）。

### 通用场景

| 配置项 | 说明 |
| --- | --- |
| 互联网检索 | 开启后支持实时全网检索 |
| 检索策略 - 标准版本 | `Max`：效果优先，检索更深更全、耗时更长；`Turbo`：速度优先，适合实时性要求高的场景 |
| 检索策略 - 自定义版本 | 可限定检索时间范围；限定网站范围（**最多 20 个**，自动去重，优先站内检索，无匹配则扩展全网）；配置 recall 数量（越高越全但更耗时）；网页读取开关（结果更详细但更耗时） |
| 自有知识库 | 接入非百炼知识库，需填写名称、描述、服务地址、授权信息，并通过「服务测试」 |
| 百炼知识库 | 选择已创建的百炼知识库，**知识库描述需认真填写**，直接影响模型对知识库的理解与选用 |
| code_interpret | 开启后提升复杂计算类问题效果 |
| 动态文件解析 | 支持随 query 上传本地文件作为临时上下文；**单次对话最多 10 个文件，单文件 ≤ 10MB**，支持 .docx/.doc/.pdf/.txt/.md 等 |
| 生成配置 | 开启「输出报告」后对话结束会生成报告文件；关闭则不生成 |

### 法律场景

选择「法律研究」或「法律阅卷」策略。法律阅卷支持上传多个文件及文件夹，可在「查看上传文件」中拖拽移动、文件夹收纳、查看详情与删除。

测试界面会展示 chat 内容、计划规划、思考过程、检索过程、工具调用过程；右侧报告区支持「预览」与「代码」（Markdown 原文）两种模式，并提供文件下载。

## API 使用方式

### 接入点与鉴权

依据 [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md)，当前仅提供华北2（北京）`cn-beijing`：

```
https://dashscope.aliyuncs.com/api/v2/apps/
```

无 VPC 接入地址。请求头使用 `Authorization: Bearer <DASHSCOPE_API_KEY>`、`Content-Type: application/json`。

> **注意**：[API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 中仍写有「邀测期间，仅百炼**默认业务空间**所属的 API Key 有调用权限」，而产品介绍与操作指南已描述面向所有用户免费开通并按量计费。该邀测限制可能已过时，若使用非默认业务空间的 API Key 报 `NotFound`/权限错误，可先切换默认业务空间 Key 验证。

### 接口清单

| 接口 | 路径（相对 `/api/v2/apps`） | 适用范围 |
| --- | --- | --- |
| 生成对话 | `POST /deep-search-agent/chat/completions` | 全部场景 |
| 申请上传凭证 | `POST /deep-search-agent/file/lease/apply` | 动态文件解析 |
| 提交文件解析 | `POST /deep-search-agent/file/parse/submit` | 动态文件解析 |
| 查询解析状态 | `POST /deep-search-agent/file/parse/status` | 动态文件解析 |
| 更新 session 文件 | `POST /deep-search-agent/session/files/upsert` | **仅法律阅卷** |
| 删除 session 文件 | `POST /deep-search-agent/session/files/delete` | **仅法律阅卷** |
| 获取 session 文件 | `POST /deep-search-agent/session/files/list` | **仅法律阅卷** |
| 报告导出 | `POST /deep-search-agent/file/expose` | 开启输出报告时 |
| 对接自有知识库 | 由开发者自行实现的 HTTP POST 接口 | **仅通用场景** |

### 生成对话

核心请求参数（详见 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md)）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `stream` | 是 | **必须为 `true`**，当前版本仅支持流式响应；传 `false` 或不传会失败 |
| `input.messages[].role` | 是 | `user` / `assistant` |
| `input.messages[].content` | 是 | 消息内容 |
| `input.request_id` | 否 | 业务自定义请求 ID |
| `parameters.agent_options.agent_id` | 是 | 应用 ID |
| `parameters.agent_options.agent_version` | 是 | 应用版本（如 `beta`） |
| `parameters.agent_options.session_files` | 否 | 动态文件 ID 列表，**最多 10 个** |

> **注意**：文档正文强调 `stream` 必填且必须为 `true`，但同页的「请求示例」JSON 中并未包含 `stream` 字段。以参数表为准，实际调用请显式传 `"stream": true`。

响应为 SSE（`data: {...}`），关键字段：

- `output.choices[].message.content`：文本；**开启输出报告时尾包为 `array[object]`**，元素 `type` 包括 `file_path`（报告存储路径，用于后续导出 PDF 或再次获取下载链接）、`md_file_url`、`html_file_url`。
- `output.choices[].message.reasoning_content`：思考内容；`content` 为空时可回退取最后一轮深度思考的该字段。
- `output.choices[].message.tool_calls`：工具名与参数；`additional_kwargs.extra_json` 携带工具结构化返回。
- `output.choices[].message.extra`：步骤状态，含 `group` / `step` / `step_change`。
- `output.choices[].finish_reason`：仅尾包为 `stop`。
- `usage`：`input_tokens` / `output_tokens` / `total_tokens`。

**流式状态机**（用于前端渲染研究过程）：

- `group`：`planning`（规划阶段，有 start/end 事件）、`generating`（报告写作阶段，无 start/end 事件，`step` 仅 `thinking`/`generating`，不调用工具）。
- `step`：`planning`、`thinking`、`reporting`（法律场景特有）、`generating`、`tool_calling`、`tool_calling_{工具名}`。
- `step_change`：`plan_start/plan_end`、`think_start/think_end`、`report_start/report_end`、`generation_start/generation_end`，以及工具三段式 `tool_call_start` → `tool_calling`（此时才有完整 name/arguments）→ `tool_return`（携带结构化结果）。

实现建议：**优先依赖持久化的 `step` 字段**而非 `step_change`；空包时 `step`/`step_change`/`group` 可能缺失，需做空值兜底。

> **注意**：返回参数表将用量定义为 `output.usage`，但同页返回示例中 `usage` 位于响应顶层。解析时建议同时兼容 `output.usage` 与顶层 `usage`。

### 动态文件上传与注入

完整链路见 [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md)：

1. `file/lease/apply`：传 `file_name`、`file_md5`、`file_size`，返回 `lease_id`、`pre_signed_url` 与上传所需 `headers`（含 `Content-Type`、`x-bailian-extra`）。
2. 客户端自行 `PUT` 文件到 `pre_signed_url`，**必须原样带上返回的 headers**：

```python
import requests
from http import HTTPStatus

headers = {
    "Content-Type": result["headers"]["Content-Type"],
    "x-bailian-extra": result["headers"]["x-bailian-extra"],
}
with open(file_path, "rb") as f:
    resp = requests.put(result["pre_signed_url"], data=f, headers=headers)
    assert resp.status_code == HTTPStatus.OK
```

3. `file/parse/submit`：传 `lease_id`，返回 `file_id`（形如 `file_session_xxx`）。
4. `file/parse/status`：传 `file_ids` 轮询状态，**必须等到 `FILE_IS_READY` 才能用于问答**。状态流转：`INIT` → `PARSING` → `PARSE_SUCCESS`/`PARSE_FAILED` → `SAFE_CHECKING` → `INDEX_BUILDING` → `INDEX_BUILD_SUCCESS` → `FILE_IS_READY`；异常态包括 `SAFE_CHECK_FAILED`、`INDEX_BUILDING_FAILED`、`INDEX_DELETED`、`FILE_EXPIRED`。
5. 将 `file_id` 填入生成对话的 `parameters.agent_options.session_files`。

以上文件类接口的 `parameters` 均传空对象 `{}`。

### 对话文件目录树（法律阅卷）

[对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) 提供按 `session_id` 维护目录树的能力，用于增强模型对多文件结构的理解：

- `upsert`：基于**已解析成功**的 `file_id` 自行构建目录树，每项需 `file_id`、`file_name`、`file_path`（完整路径，如 `评测/测试文档.txt`）、`type`（`file`/`dir`）、`index_order`。
- `delete`：按 `session_id` + `file_ids` 删除。
- `list`：按 `session_id` 分页查询，返回 `total` 与 `files`。

### 报告导出

[生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) 用尾包中的 `file_path` 换取报告内容或下载链接：

```json
{
  "input": {
    "writing_result_path": "msearch/agents/files/upload/5c81a***7da1151",
    "writing_result_type": "html_url"
  },
  "parameters": {}
}
```

`writing_result_type` 可选 `html`、`html_url`、`md`、`md_url`、`pdf_url`（默认 `html_url`）。返回 `output.result[]`，含 `type` 与 `text`（内容或带签名的 URL）。

> **注意**：该文档参数表将 `request_id` 定义在 `input.request_id` 下，但同页 Python/Java 调用示例把 `request_id` 放在了请求体顶层。建议按参数表放入 `input` 内。

### 对接自有知识库

[对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) 规定了开发者需实现的检索接口规范（HTTP POST，路径自定义，`Authorization` 鉴权）：

- 请求体：`rid`（请求 ID，必填）、`query`（必填）、`num`（召回数量，**1~100**，必填）、`page`（1~100，可选）、`debug`（默认 false）。
- 响应体：`rid`、`status`（**0 表示成功**）、`message`、`data.total`、`data.docs[]`；doc 必填 `id`、`title`、`url`、`snippet`，可选 `content`、`timestamp`/`timestamp_format`、`hostname`、`hostlogo`，字段可扩展。
- **最大容忍超时 3000ms**；可用判定为 HTTP 200 且 `status == 0`。
- 自建数据按「账号 + 应用」维度隔离，仅用于模型规划生成，**不做存储**。

在控制台配置时需填写知识库名称、描述、服务地址与授权信息，并通过「服务测试」后保存。

## 限制与注意事项

- **仅流式**：生成对话不支持非流式；`stream=false` 直接失败。
- **必须先发布应用**：未发布或 `agent_id`/`agent_version` 错误会返回 `LoadConfig.Error`。
- **文件上限**：单次对话最多 10 个文件、单文件 ≤ 10MB；`session_files` 同样最多 10 个 ID；文件需 `FILE_IS_READY` 且注意 `FILE_EXPIRED` 过期态。
- **能力场景绑定**：对话文件管理仅法律阅卷可用；自有知识库对接仅通用场景可用。
- **网站白名单是「优先」而非「限定」**：自定义检索最多 20 个站点，无匹配时仍会扩展全网检索，不能当作硬性范围隔离使用。
- **测试即计费**：控制台调试与 API 调用同样计次，免费额度 30 次为全场景共享。
- **地域单一**：目前只有 `cn-beijing` 公网接入点，无 VPC 地址，跨地域调用需考虑网络时延。
- **超时重试**：`ProcessTimeout.Error` 表示内部执行超时，建议重试；重试会再次计次。

## 常见错误码

摘自 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)：

| HTTP | code | 排查方向 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 字段名、类型是否符合规范 |
| 400 | `LoadConfig.Error` | 应用发布状态、`agent_id`、`agent_version` |
| 400 | `FileConversion.Error` | PDF 等导出转换失败，检查参数与权限 |
| 400 | `ProcessTimeout.Error` | 内部执行超时，可重试 |
| 400 | `InternalInterface.Error` | 内部接口异常（自建知识库不可用时也可能触发） |
| 404 | `NotFound` / `File.NotFound` / `RequestPath.NotFound` | 资源/文件不存在或无权限、路径含异常字符 |
| 500 | `InternalError` | 携带 `request_id` 联系技术支持 |

## 来源文档

- [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deep-search-introduction)
- [官方应用-通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-deepsearch)
- [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-guide)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-reference)
- [服务接入节点](../../raw/_short/deepsearch-service-access-point-8d930fda60702a82.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-service-access-point)
- [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-overview)
- [API目录](../../raw/_short/deepsearch-api-list-4bc7d6c6b2be60ff.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-api-list)
- [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-chat-generate)
- [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-file-upload)
- [对话文件管理](../../raw/_short/deepsearch-session-file-management-91e30822081bf1b8.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-session-file-management)
- [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-error-code)
- [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) · [官网](https://help.aliyun.com/zh/model-studio/docking-self-built-database)
- [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md) · [官网](https://help.aliyun.com/zh/model-studio/deepsearch-report-export)


