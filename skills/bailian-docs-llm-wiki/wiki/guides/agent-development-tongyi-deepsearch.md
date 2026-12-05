# agent development tongyi deepsearch

通义深度搜索是百炼应用广场提供的官方智能体应用，面向复杂研究任务，具备多轮推理与全局规划能力，可调用互联网检索、知识库、代码解释器等工具对任务进行拆解与分析，并输出结构化研究报告。开发者可在控制台完成开通、配置与测试，发布后通过 DashScope HTTP 接口（`/api/v2/apps/deep-search-agent/...`）集成到自己的业务中。本文汇总其功能范围、关键参数、API 使用方式与限制事项。

## 一、能力与适用场景

根据 [通义深度搜索](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/tongyi-deep-search-introduction.md) 的产品说明，当前提供两类场景：

| 场景 | 说明 | 典型用户 |
| --- | --- | --- |
| 通用行业 | 覆盖领域广，支持跨领域交叉分析 | 研究人员、市场分析师、产品经理、内容创作者等 |
| 法律行业 | 接入案件库与官方法条数据，保证专业性与合规性 | 律师、法务、合规官、法学研究者 |

法律场景下进一步分为两种策略：

- **法律研究**：对案件或判决内容做深度分析，生成研究报告。
- **法律阅卷**：解析上传的案件文件，提取关键要素并做判决分析；其中「案件检索」与「法条检索」默认开启且**不可关闭**。

### 计费

按调用次数计费，**控制台配置页面的测试同样计次**。

| 计费项 | 单价 | 免费额度 |
| --- | --- | --- |
| 深度搜索通用行业 | 0.35 元/次 | 所有场景合计 30 次 |
| 深度搜索法律行业 | 0.75 元/次 | 同上 |

## 二、应用配置要点

完整流程见 [操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md)：应用广场 → 免费开通 → 我的应用（新增应用、获取应用 key）→ 配置 → 测试 → 发布。

### 通用场景可配置项

1. **互联网检索**
   - *标准版本*：`Max`（效果优先，检索更深、更全面，耗时长）/ `Turbo`（速度优先，适合实时性要求高的场景）。
   - *自定义版本*：可限定检索时间范围；限定网站范围（最多 20 个，自动去重，**优先**站内检索，无匹配时扩展到全网）；配置 recall 数量（越大越全但更耗时）；网页读取开关（结果更详细但耗时增加）。
2. **自有知识库**：填写名称、描述、服务地址、授权信息，通过「服务测试」后保存，接口规范见下文第五节。
3. **百炼知识库**：选择已在百炼控制台创建的知识库，需认真填写知识库描述以便模型理解。
4. **code_interpret**：提升复杂计算类问题效果。
5. **动态文件解析**：随 query 上传本地文件作为临时上下文，单次对话最多 10 个文件、单文件 ≤ 10 MB，支持 `.docx/.doc/.pdf/.txt/.md` 等格式。
6. **生成配置**：开启「输出报告」后对话结束会生成报告文件，关闭则不生成。

> **注意**：[操作指南](../../raw/application-user-guide/agent-development/application-gallery/tongyi-deepsearch/deepsearch-guide.md) 中通用场景的配置项编号从「5. 动态文件解析」直接跳到「7. 生成配置」，缺失第 6 项，属文档编号断层，实际以控制台界面为准。

## 三、API 接入

### 鉴权与接入点

依据 [API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md)，所有接口走 DashScope HTTP 协议，请求头携带 `Authorization: Bearer <DASHSCOPE_API_KEY>`。

- 公网接入地址：`https://dashscope.aliyuncs.com/api/v2/apps/`（华北2·北京，`cn-beijing`），暂无 VPC 接入地址。
- 邀测期间仅百炼**默认业务空间**所属的 API Key 有调用权限。

### 接口一览

| 接口 | 路径（相对 `/api/v2/apps`） | 用途 |
| --- | --- | --- |
| 生成对话 | `/deep-search-agent/chat/completions` | 场景化对话、研究、写作 |
| 上传文件 | `/deep-search-agent/file/lease/apply`、`/file/parse/submit`、`/file/parse/status` | 动态文件凭证、解析提交与状态查询 |
| 对话文件管理 | `/deep-search-agent/session/files/upsert`、`/delete`、`/list` | 按 `session_id` 维护文件目录树（**仅法律阅卷**） |
| 生成报告导出 | `/deep-search-agent/file/expose` | 获取 md/html/pdf 报告 |
| 对接自有知识库 | 由开发者自行实现 | 供应用回调检索（**仅通用场景**） |

### 生成对话关键参数

详见 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md)。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `stream` | 是 | **必须为 `true`**，当前版本仅支持流式响应，传 `false` 或不传会失败 |
| `input.messages[].role` / `.content` | 是 | 角色枚举 `user`、`assistant` |
| `parameters.agent_options.agent_id` | 是 | 应用 ID |
| `parameters.agent_options.agent_version` | 是 | 应用版本（示例中为 `beta`） |
| `parameters.agent_options.session_files` | 否 | 动态文件 ID 列表，最多 10 个 |

```json
{
  "input": { "messages": [{ "role": "user", "content": "现在日期" }] },
  "parameters": {
    "agent_options": { "agent_id": "aid-xxx", "agent_version": "beta" }
  }
}
```

**流式事件解析**：通过 `output.choices[].message.extra` 中的 `group` / `step` / `step_change` 判断执行阶段。

- `group`：`planning`（规划）、`generating`（报告生成，无 start/end 事件，不调用工具）。
- `step`：`planning`、`thinking`、`reporting`（法律场景特有）、`generating`、`tool_calling`、`tool_calling_{工具名}`。
- 事件成对出现：`plan_start/plan_end`、`think_start/think_end`、`report_start/report_end`、`generation_start/generation_end`；工具调用为 `tool_call_start` → `tool_calling`（此时才有完整 name/arguments）→ `tool_return`（携带结构化返回，位于 `additional_kwargs.extra_json`）。
- 尾包 `finish_reason` 为 `stop`；开启输出报告时 `content` 变为 `array[object]`，包含 `file_path`（用于后续导出）、`md_file_url`、`html_file_url`。

> **注意**：`step_change` 与空包中的 `step`/`group` 字段可能缺失，文档明确建议**以持久化的 `step` 字段为准**做状态机判断，不要依赖 `step_change` 单独驱动逻辑。

> **注意**：动态文件参数名在文档间不一致——[API概览](../../raw/_short/deepsearch-api-overview-50cb82acfb22bff2.md) 写作 `parameters.agent_options.sessions_files`，而 [生成对话](../../raw/_short/deepsearch-chat-generate-3775a86df9d9adf9.md) 与 [上传文件](../../raw/_short/deepsearch-file-upload-d36aeb54983e414c.md) 均为 `session_files`。请以接口详情页的 `session_files` 为准。

### 动态文件上传三步流程

1. `POST /deep-search-agent/file/lease/apply`：传入 `file_name`、`file_md5`、`file_size`，返回 `lease_id`、`pre_signed_url` 及上传所需 `headers`（含 `Content-Type`、`x-bailian-extra`）。
2. **端侧自行上传**：用返回的 headers 对 `pre_signed_url` 发起 `PUT`，把文件二进制写入 OSS。此步不经百炼服务端。
3. `POST /deep-search-agent/file/parse/submit`：用 `lease_id` 提交解析，得到 `file_id`；再轮询 `POST /deep-search-agent/file/parse/status`。

文件状态流转：`INIT → PARSING → PARSE_SUCCESS → SAFE_CHECKING → INDEX_BUILDING → INDEX_BUILD_SUCCESS → FILE_IS_READY`。**必须等到 `FILE_IS_READY` 才能用于问答**；异常态包括 `PARSE_FAILED`、`SAFE_CHECK_FAILED`、`INDEX_BUILDING_FAILED`、`INDEX_DELETED`、`FILE_EXPIRED`。

### 对话文件管理（法律阅卷）

按 `session_id` 维护目录树，`upsert` 需提供已解析成功的 `file_id`、`file_name`、`file_path`（完整路径）、`type`（`file`/`dir`）、`index_order`；`delete` 传 `file_ids`；`list` 支持 `page_number`/`page_size` 分页。目录结构由开发者自行构建，用于增强模型对文件的理解。

### 报告导出

`POST /deep-search-agent/file/expose`，入参 `writing_result_path`（取自对话尾包的 `file_path`）与 `writing_result_type`，可选值：`html`、`html_url`、`md`、`md_url`、`pdf_url`，默认 `html_url`。返回带签名的下载链接。Python/Java 调用示例见 [生成报告导出](../../raw/_short/deepsearch-report-export-6a85e1bbc120444e.md)。

## 四、对接自有知识库

仅适用于通用场景。开发者按 [对接自建库](../../raw/_short/docking-self-built-database-3a2f84f08c821f32.md) 的规范实现一个 HTTP POST 接口，由深度搜索应用反向调用。

- 请求头：`Authorization`（鉴权）、`Content-Type: application/json`。
- 请求体：`rid`（请求 ID）、`query`（查询文本）、`num`（召回数 1~100）、`page`（页码 1~100，可选）、`debug`（默认 false）。
- 响应体：`status` 为 `0` 表示成功；`data.docs[]` 必含 `id`、`title`、`url`、`snippet`，可选 `content`、`timestamp`/`timestamp_format`、`hostname`、`hostlogo`。

约束：**最大容忍超时 3000 ms**；可用判定为 HTTP 200 且 `status == 0`；自建数据按「账号 + 应用」维度隔离，仅供模型规划生成使用，平台不做存储。

## 五、错误码与排查

摘自 [错误码-通义深度搜索](../../raw/_short/deepsearch-error-code-178ef800ea6e99e0.md)：

| HTTP | code | 常见原因与处理 |
| --- | --- | --- |
| 400 | `InvalidParameter` / `ParamValue.Error` | 参数字段或类型不符合规范 |
| 400 | `LoadConfig.Error` | 应用未发布，或 `agent_id`/`agent_version` 配置错误 |
| 400 | `InternalInterface.Error` | 内部接口异常，检查已注册的自有知识库接口是否可用 |
| 400 | `FileConversion.Error` | PDF 转换/保存失败，检查参数权限 |
| 400 | `ProcessTimeout.Error` | 内部执行超时，建议重试 |
| 404 | `NotFound` / `RequestPath.NotFound` / `File.NotFound` | 资源、路径或文件不存在，检查 URL 与文件参数 |
| 500 | `InternalError` | 未知异常，携 `request_id` 联系技术支持 |

## 六、限制与注意事项清单

- 仅支持流式对话（`stream=true`），非流式请求直接失败。
- 单次对话动态文件上限 10 个、单文件 10 MB；自定义检索站点上限 20 个。
- 文件必须处于 `FILE_IS_READY` 才可参与问答，注意 `FILE_EXPIRED` 过期态。
- 会话文件目录树能力**仅法律阅卷**可用；自有知识库对接**仅通用场景**可用。
- 法律阅卷的案件检索、法条检索不可关闭。
- 控制台测试计入调用次数并产生费用，联调阶段注意免费额度（共 30 次）消耗。
- 邀测期 API Key 必须属于默认业务空间；目前仅提供北京公网接入点，无 VPC 地址。
- 自建知识库需在 3 s 内返回，超时会被判定不可用。

> **注意**：部分原始文档存在截断（如上传文件的解析状态返回示例、生成对话的报告尾包示例、对话文件管理与报告导出的调用示例），且个别 JSON 示例缺少逗号（如 `"message": "Success"` 后直接跟 `"output"`）。落地实现时请以线上接口实际返回为准，不要直接复制文档片段作为测试固件。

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


