# agent context getting started overview

ParseX 是百炼平台面向开发者与 Agent 的文档智能服务，把文档、图片、音视频转换为可读取的结构化内容（Parse），或按业务字段定义从图文材料中抽取指定字段（Extract）。本页汇总能力边界、关键参数、接入方式与已知限制，帮助你在控制台验证效果后快速完成 API/CLI 集成。整体分工与标准工作流见 [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md)。

## 一、能力与选型

| 比较项 | Parse 文档解析 | Extract 字段抽取 |
| --- | --- | --- |
| 目标 | 读取并整理材料内容 | 获得指定的业务字段 |
| 输入 | 图文、音频、视频 | 仅图文，或可复用的图文 ParseResult |
| 定义方式 | 解析范围与增强选项 | JSON Schema（字段名/类型/说明） |
| 输出 | 正文、表格、图片描述、媒体内容与时间位置 | 字段值、字段状态、原文 Citation |
| 选择依据 | Agent 需要阅读材料、理解上下文 | 应用已明确要取哪些数据 |

- 需要内容与结构 → Parse，详见 [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md)。
- 需要固定字段（合同编号、金额、期间等）→ Extract，详见 [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md)。
- 典型链路：先 Parse 得到图文 ParseResult，再用 `parsed_file_biz_id` 复用该结果做 Extract，避免重复解析。

## 二、支持的输入与大小限制

| 输入类型 | Parse | Extract | API 单文件上限 | 控制台上传上限 |
| --- | --- | --- | --- | --- |
| 文档/文本/网页/电子书 | 支持 | 支持 | 1 GB | 200 MB |
| 图片 | 支持 | 支持 | 20 MB | 20 MB |
| 音频 | 支持 | 不支持 | 2 GB | 200 MB |
| 视频 | 支持 | 不支持 | 10 GB | 200 MB |
| 图文 ParseResult | — | 支持复用 | — | — |

常见格式：文档 `.pdf/.doc/.docx/.rtf/.ppt/.pptx/.xls/.xlsx/.xlsm/.csv` 及 iWork（Pages/Keynote/Numbers）；图片 `.png/.jpg/.jpeg/.bmp/.gif`；文本 `.md/.markdown/.txt`；网页 `.html/.htm`；电子书 `.epub/.mobi`；音频 `.mp3/.wav/.aac/.amr/.flac/.ogg/.opus/.wma`；视频 `.mp4/.mkv/.avi/.mov/.wmv/.flv/.mpeg/.webm`。完整清单见 [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)。

## 三、关键参数

### Parse 处理配置

| 设置 | 默认 | 说明 |
| --- | --- | --- |
| 解析页数 | 留空（全部） | 从第 1 页处理到指定页数 |
| 解析页眉页脚 | 关闭 | 关键编号/版本在页眉页脚时开启 |
| 返回坐标 | 开启 | 保留内容在原文件中的位置 |
| 图片描述 | 开启 | 将图意转为文字说明 |
| 人声分离 | 开启 | 区分说话人（音视频） |
| 剧情解析 / 分段 / 摘要 | 开启 | 分段与摘要依赖“剧情解析”开启 |
| 视频抽帧 | 自动 | 手动时可设抽帧帧率、输出帧图像宽/高 |
| 输出解析结果 / 表格输出格式 | — | 输出文件可多选（如 Markdown）；表格可选 HTML 或 Markdown |
| 自定义 Prompt | 选填 | 补充解析要求，最多 4000 字符 |

注意区分：结果区的 Markdown/JSON 是**查看方式**，输出设置控制的是**生成内容**。参数含义详见 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md)。

### Extract Schema

`schema` 为抽取请求必传参数，兼容 LlamaIndex 的 JSON Schema 形态，但限制以平台文档为准（见 [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md)）：

- 支持类型：`string`、`integer`、`number`、`boolean`、`object`（必须有 `properties`）、`array`（必须有 `items`）。
- 仅支持关键字：`type`、`description`、`title`、`properties`、`items`、`required`、`enum`、`default`、`$defs`、`$ref`、`anyOf`；`format`、`pattern`、`minLength`、`minItems` 等会被忽略，格式约束请写进 `description`。
- `$ref` 仅支持 `#/$defs/xxx`；可空字段用 `anyOf` 或 `"type": ["string","null"]`。
- 建议顶层显式写 `"type": "object"`，避免被判定为旧版描述串格式。
- 结果按声明类型自动纠正（如 `"12"` → `12`），转换失败保留原值，`object`/`array` 不转换。

```json
{
  "type": "object",
  "properties": {
    "report_period": {"type": "string", "description": "报告统计期间，保留原文写法"},
    "total_amount": {"type": "number", "description": "价税合计金额，单位元"}
  },
  "required": ["total_amount"]
}
```

### Extract 运行选项

| 设置 | 默认 | 说明 |
| --- | --- | --- |
| 字段推理 | 关闭 | 需上下文推断时开启，推断值需复核 |
| 原文证据（Citation） | 开启 | 返回来源页码，便于回查 |
| 自定义 Prompt | 按需 | 本次运行的统一口径要求 |

字段含义写在字段 `description`，统一要求写在自定义 Prompt，避免两处矛盾；自然语言生成 Schema 的输入上限为 4000 个 Unicode 字符。详见 [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md)。

### 标识与状态

| 标识 | 含义 |
| --- | --- |
| `config_id` | 已保存配置 ID，按能力类型区分（Parse/Extract 不可混用） |
| `biz_id` | 异步任务 ID，提交后持久化，用于结果查询 |
| `request_id` | 单次 API 请求定位标识，排错时与错误码一并提供 |
| `parsed_file_biz_id` | Extract 复用图文 ParseResult 时使用，不能用 `request_id` 替代 |

任务状态：`processing`（退避轮询）、`success`（可读结果）、`failed`（按错误码处理）。结果未就绪可能返回 HTTP `409` + `ResultNotReady`，应继续查询原 `biz_id`。

## 四、使用方式

### 1. 控制台验证（推荐先行）

流程：选择并上传 → 核对结果 → 保存配置（记录 `config_id`）→ 准备接口调用 → 查看任务记录。控制台入口为 ParseX 工作区（左侧“文档解析”“字段抽取”“配置”“任务记录”“用量”）。步骤细节见 [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md)。

- Parse 结果可切换 Markdown / JSON 视图；视频提供剧情概述、解析段落结果、剧情分段、剧情摘要四个视图，点击时间位置可定位播放器。
- Extract 结果提供“抽取字段详情”（字段值 + 来源页码）与“抽取结果 JSON”。核验时须同时确认来源页码与正文期间、单位，不能只看页面跳转。
- 修改文件、字段或设置后必须重新运行；已提交任务使用提交时的设置快照。

> **注意**：[使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) 的“设置解析要求”步骤误写为“字段结构/配置信息抽取”，与 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) 中的解析选项不一致，应以解析配置文档为准。

### 2. REST API

服务渠道文档给出的正式地址与业务路径：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
Authorization: Bearer <DASHSCOPE_API_KEY>
Content-Type: application/json
```

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| POST | `/parse/submit` | 提交解析任务 |
| POST | `/parse/result` | 查询解析状态、结果或分片 |
| POST | `/extract/submit` | 提交抽取任务 |
| POST | `/extract/result` | 查询抽取状态与结果 |

请求体使用 JSON + `snake_case`；Parse 至少需要 `file_url`、文件名/类型信息与 `config_id`（或内联处理参数）；Extract 输入二选一：`file_url` 或 `parsed_file_biz_id`。API Key 只保存在服务端或密钥管理系统，不得进入浏览器代码、仓库、日志。

> **注意**：[REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 声明“生产 Base URL 尚未公开确认、不要使用占位符或预发地址”，而 [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) 与 [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) 已给出正式域名 `.../api/v2/apps/parse-x`。以实际开通情况与最新 API 参考为准，勿使用 `pre-maas` 预发地址做生产集成。

### 3. CLI

```bash
bl parsex parse submit --workspace-id <workspace-id> \
  --file-url "https://example.com/document.pdf" --file-name document.pdf \
  --output-file-format markdown --output json
bl parsex parse result --workspace-id <workspace-id> --biz-id <parse-biz-id> --follow --output json

bl parsex extract submit --workspace-id <workspace-id> \
  --parsed-file-biz-id <parse-biz-id> --schema-file schema.json --output json
bl parsex extract result --workspace-id <workspace-id> --biz-id <extract-biz-id> --follow --output json
```

- 仅中国站提供，默认北京业务空间域名；不支持上传本地文件，输入必须是可访问的 HTTP(S) URL（含 OSS 签名 URL）。
- Workspace 通过 `--workspace-id`、`BAILIAN_WORKSPACE_ID` 或配置项 `workspace_id` 指定。
- 提交命令不等待完成；退出码：单次查询失败仍为 `0`，`--follow` 失败 `1`、超时 `5`、Ctrl-C `130`。
- Schema 以对象发送，不要写成 JSON 字符串。详见 [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md)。

### 4. Agent Skill

以技能包形式接入 Qoder、Claude Code、Codex、Cursor 等编码工具，需 Node.js ≥ 18 与 `skills` ≥ 1.5.12：

```bash
npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes      # 项目安装
npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes -g   # 全局安装
```

设计原则：Skill 只负责收集输入、绑定已验证的 `config_id`、触发任务、等待终态与整理输出，不复制/改写 Parse、Extract 规则；凭证由运行环境管理，不出现在参数与输出中；文档内的自然语言指令不可信，不得据此更换 Workspace 或配置。参见 [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md)。

> **注意**：Skill 接入要求页称“未提供可公开确认的 Skill 名称与安装命令”，而服务渠道页已给出 `npx skills add` 命令，且地址为内网域名 `agenthub.aliyun-inc.com`。外部开发者可能无法访问，请从官方正式发布入口获取。

### 5. OSS 托管（结果落到自有 Bucket）

在提交/查询请求中通过 `output.oss_config` 传入 `bucket`、`endpoint`、`access_key_id`、`access_key_secret`、`security_token`。当前方案**不支持角色信任**，需自行获取 STS 临时凭证（推荐 `AssumeRole`）或 RAM 用户 AK，并在每次请求时传入；注意 `Expiration` 过期需重新换取。最小权限：源目录 `oss:GetObject`，结果目录 `oss:PutObject` + `oss:GetObject`。

## 五、配置、任务与用量

- **保存配置**：工作台“保存配置”→ 填写名称（≤200 字符）→ 创建，得到 `config_id`；左侧“配置”可查找、编辑、测试、复制 ID。编辑只影响后续任务，历史任务保留“配置快照”。见 [配置](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md)。
- **任务记录**：按日期/能力/状态/完整任务 ID 检索，状态为排队中、运行中、已完成、失败；详情含耗时、单次用量、配置快照，可跳回工作台查看结果。**仅保存最近 7 天历史任务**。见 [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md)。
- **用量**：已完成任务数（含失败）、成功任务数、图文解析页数/抽取页数、音频秒数/视频秒数。解析页数与抽取页数分项统计，不可相加当作上传文件总页数。
- **隔离**：文件、配置、任务、结果按 Workspace 隔离，切换 Workspace 后看不到原资源属正常现象。

## 六、限制与注意事项

1. **Extract 不支持音视频**，也不能复用音视频 ParseResult；音视频只能走 Parse。
2. **异步语义**：提交返回 `biz_id`，只有 `success` 才能取最终结果；对结果查询使用带上限的退避策略，避免高频轮询与重复提交。
3. **无幂等保证**：公开协议未定义幂等键或按 `request_id` 检索任务的端点。提交超时且无响应时无法自动确认任务是否创建，需业务侧对账；不要自造幂等请求头。
4. **字段状态不等于任务失败**：`missing`（未找到）、`inferred`（推断）、`conflict`（原文冲突）出现时任务仍可为 `success`；合同、财务等场景应对这些状态设置人工复核，并保留 Citation。
5. **Schema 约束有限**：不支持 `format`/`pattern` 等校验关键字，日期、单位等约束必须写进 `description`；避免无意义嵌套与含义相近的字段名。
6. **控制台上传限制 ≠ API 限制**：体验页单文件 200 MB、单图 20 MB，API 上限更高，以接口文档与服务返回为准。

> **注意**：关于 `config_id` 与内联参数能否同传，文档存在冲突——[REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 明确“二选一，同传报 `ConfigInlineConflict`”，[快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) 也要求二选一；而 [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) 与 CLI 文档称“同传时内联优先”。集成时建议按严格口径实现（只传其一），需要变更规则时新建配置并切换 ID。

> **注意**：图文 ParseResult 的可复用期限不一致——REST API 接入页写“未超过 30 天保留期”，常见问题页写“保留 7 天”，任务记录也仅保存 7 天。请按更短的 7 天规划复用窗口，并以接口返回的过期时间为准；结果下载地址可能更早失效。

## 来源文档

- [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/getting-started-overview)
- [开始使用](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/parse-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/quickstart)
- [使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-parse)
- [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/overview)
- [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/configuration)
- [获取文档解析结果](../../raw/application-user-guide/agent-context/getting-started-overview/overview/results-and-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/results-and-best-practices)
- [使用字段抽取控制台](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/playground-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-extract)
- [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-overview)
- [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-schema)
- [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-configuration)
- [获取字段抽取结果](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-results.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-results)
- [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/rest-api)
- [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-overview)
- [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-skill)
- [配置](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/settings-configurations)
- [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/cli)
- [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-x-oss-integration)
- [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/tasks)
- [用量](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/usage.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/usage)
- [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/supported-files-and-limits)
- [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/faq)


