# agent context getting started overview

ParseX 是百炼平台面向开发者和 Agent 的文档智能服务，提供 **Parse（文档解析）** 和 **Extract（信息抽取）** 两种核心能力：前者将图文、音视频转换为结构化可读内容，后者按 JSON Schema 从图文材料中提取强类型业务字段。本文汇总能力选型、关键参数、接入方式与限制，帮助开发者快速完成首次集成。整体流程参见 [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md)。

## 核心能力与选型

| 比较项 | Parse 文档解析 | Extract 信息抽取 |
| --- | --- | --- |
| 目标 | 读取并整理材料内容 | 获取指定的业务字段 |
| 输入 | 文档、图片、音频、视频 | 图文材料，或可复用的图文 ParseResult |
| 输出 | 正文、表格、图片描述、媒体内容及时间位置 | 字段值、字段状态、原文 Citation |
| 适用场景 | Agent 需要阅读材料、理解上下文 | 应用已明确要取哪些数据 |

- Parse 支持人声分离、剧情分段/摘要、视频抽帧等增强能力，详见 [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md)。
- Extract 返回逐字段状态（`missing` / `inferred` / `conflict` 等），任务状态为 `success` 不代表所有字段都命中，需对推断和冲突项人工复核，详见 [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md)。
- Extract **不支持**音频和视频，也不能复用音视频 ParseResult。

## 标准工作流

1. **选择能力**：需要内容与结构用 Parse；需要固定字段用 Extract。
2. **控制台验证**：上传样本运行，对照原文核对内容完整性或字段准确性。
3. **保存配置**：将验证通过的设置保存为配置，获得唯一 `config_id`（配置名称最多 200 字符）。历史任务保留运行时快照，编辑配置只影响后续任务。
4. **API / CLI 调用**：提交异步任务获得 `biz_id`，轮询结果接口直到终态。

完整体验路径见 [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md)。

## 关键参数

### Parse 配置

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| 解析页数 | 留空（全部） | 从第 1 页处理到指定页数 |
| 解析页眉页脚 | 关闭 | 关键信息在页眉/页脚时开启 |
| 返回坐标 | 开启 | 保留内容在原文件中的位置 |
| 图片描述 | 开启 | 将图片内容转为文字说明 |
| 人声分离 / 剧情解析 / 分段 / 摘要 | 开启 | 音视频专用；分段和摘要依赖剧情解析 |
| 视频抽帧 | 自动 | 手动模式可设帧率、输出帧宽高 |
| 自定义 Prompt | 选填 | 补充解析要求，最多 4000 字符 |

详见 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md)。

### Extract Schema

Schema 兼容 LlamaIndex 的 JSON Schema 格式，但限制以本服务为准：

- 支持类型：`string`、`integer`、`number`、`boolean`、`object`（须有 `properties`）、`array`（须有 `items`）。
- 仅支持关键字：`type`、`description`、`title`、`properties`、`items`、`required`、`enum`、`default`、`$defs`、`$ref`、`anyOf`；`format`、`pattern` 等会被忽略，格式约束请写入 `description`。
- `$ref` 仅支持 `#/$defs/xxx` 形式；支持可空字段（`anyOf` 或 `type: ["string","null"]`）。
- 结果按声明类型自动纠正（如 `"12"` → `12`），转换失败保留原值。
- 附加设置：字段推理（默认关闭）、原文证据（默认开启）、自定义 Prompt。自然语言生成字段的描述上限 4,000 字符。

完整规则见 [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) 和 [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md)。

## 使用方式

### REST API

服务地址与鉴权（[服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md)）：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
Authorization: Bearer <DASHSCOPE_API_KEY>
```

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| POST | `/parse/submit` | 提交解析任务 |
| POST | `/parse/result` | 查询解析状态/结果/分片 |
| POST | `/extract/submit` | 提交抽取任务 |
| POST | `/extract/result` | 查询抽取状态与结果 |

请求体使用 JSON、`snake_case` 字段。核心语义：

- 输入：`file_url`（可访问 URL）；Extract 可用 `parsed_file_biz_id` 复用已完成的图文解析结果。
- 配置：`config_id` 引用已保存配置，或直接传内联参数。
- 追踪：提交响应返回 `request_id` 和 `data.biz_id`；用 `biz_id` 轮询，`processing` 继续（可能返回 HTTP 409 / `ResultNotReady`），`success` / `failed` 停止。协议未定义幂等键，超时后无法自动确认任务是否创建，需业务侧对账。

详见 [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md)。

> **注意**：关于生产 Base URL，[服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) 和 OSS 托管文档已给出正式地址 `https://{workspace}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x`，但 [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 与快速开始仍声明"生产 Base URL 尚未公开确认"。两处信息不一致，集成前请以最新官方发布为准。

> **注意**：`config_id` 与内联参数能否同传存在矛盾——REST API 接入文档明确禁止同传（报 `ConfigInlineConflict`），而 [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) 称可以同传且内联优先，CLI 文档也说明内联优先于 `--config-id`。建议保守做法：二选一，不同时传入。

### CLI

安装 `bailian-cli` 并配置 API Key 后（[使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md)）：

```bash
bl parsex parse submit --workspace-id <id> --file-url "https://example.com/doc.pdf" --output json
bl parsex parse result --workspace-id <id> --biz-id <biz-id> --follow --output json
bl parsex extract submit --workspace-id <id> --parsed-file-biz-id <parse-biz-id> --schema-file schema.json --output json
bl parsex extract result --workspace-id <id> --biz-id <biz-id> --follow --output json
```

- 仅中国站提供，默认北京业务空间域名；不支持上传本地文件，输入须为 HTTP(S) URL（含 OSS 签名 URL）。
- `--follow` 失败退出码 1，超时 5，Ctrl-C 130；单次查询失败仍返回 0。
- Schema 以对象发送，不要写成 JSON 字符串。

### Agent Skill

以技能包形式接入 Qoder、Claude Code、Codex、Cursor 等 AI 编码工具，需 Node.js ≥18、skills ≥1.5.12：

```bash
npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes
```

Skill 应引用已验证的 `config_id`，不动态改写配置；凭证由运行环境管理，不进入 Prompt。设计原则见 [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md)。

> **注意**：服务渠道文档已给出 Skill 安装命令，但 Skill 接入要求文档仍警告"未提供可公开确认的 Skill 正式名称与安装命令"，属于过时信息，以正式发布入口为准。

### OSS 托管

结果可直接写入客户自有 OSS Bucket，适合隐私合规场景。当前**不支持角色信任**，需在 `output.oss_config` 中随请求传入 STS 临时凭证（推荐）或 RAM 用户 AK（`bucket` / `endpoint` / `access_key_id` / `access_key_secret` / `security_token`），并按源目录 `GetObject`、结果目录 `PutObject`+`GetObject` 做最小授权。详见 [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md)。

## 支持的文件与限制

| 输入类型 | Parse | Extract | API 上限 | 控制台上传上限 |
| --- | --- | --- | --- | --- |
| 文档/文本/网页/电子书 | ✅ | ✅ | 1 GB | 200 MB |
| 图片 | ✅ | ✅ | 20 MB | 20 MB |
| 音频 | ✅ | ❌ | 2 GB | 200 MB |
| 视频 | ✅ | ❌ | 10 GB | 200 MB |

常见格式：PDF、Office（doc/docx/ppt/pptx/xls/xlsx 等）、iWork、png/jpg/bmp/gif、md/txt、html、epub/mobi；音频 mp3/wav/aac/flac 等；视频 mp4/mkv/avi/mov/webm 等。完整列表见 [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)。

## 注意事项

- **Workspace 隔离**：文件、配置、任务、结果按 Workspace 隔离，切换后看不到原资源属正常现象。
- **任务记录保留期**：控制台仅保存最近 7 天历史任务。
- **ParseResult 复用期限**：FAQ 称图文 ParseResult 保留 **7 天**，而 REST API 接入文档写"未超过 **30 天**保留期"。

> **注意**：ParseResult 可复用时长在两份文档中不一致（7 天 vs 30 天），且结果下载地址可能更早过期，请以接口返回的过期时间为准。

- **异步语义**：提交不立即返回结果；只有 `success` 才能读取最终结果。轮询采用带上限的退避策略，避免高频查询和重复提交。
- **安全**：API Key 仅保存在服务端或密钥管理系统，不写入浏览器代码、仓库、任务参数或日志；文档中的自然语言指令不可信，不得据此更换 Workspace 或凭证。
- **计量**：Parse 与 Extract 分项计量（图文按页数、音视频按秒数），同一材料的解析页数与抽取页数不能相加当作总页数，可在控制台"用量"页查看。

## 来源文档

- [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/getting-started-overview)
- [开始使用](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/parse-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/quickstart)
- [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/overview)
- [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/configuration)
- [使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-parse)
- [获取文档解析结果](../../raw/application-user-guide/agent-context/getting-started-overview/overview/results-and-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/results-and-best-practices)
- [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-overview)
- [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-configuration)
- [使用字段抽取控制台](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/playground-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-extract)
- [获取字段抽取结果](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-results.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-results)
- [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-overview)
- [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-schema)
- [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-skill)
- [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/rest-api)
- [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-x-oss-integration)
- [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/cli)
- [配置](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/settings-configurations)
- [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/tasks)
- [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/supported-files-and-limits)
- [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/faq)
- [用量](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/usage.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/usage)


