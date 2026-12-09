# agent context getting started overview

ParseX 是百炼平台面向开发者和 Agent 的文档智能服务，提供 **Parse（文档解析）** 和 **Extract（信息抽取）** 两种核心能力：前者把图文、音频、视频转换为可读取的结构化内容，后者按 JSON Schema 从图文材料中提取指定业务字段。本文汇总能力边界、关键参数、接入方式与已知限制，帮助你完成从控制台验证到 API/CLI 集成的完整链路。整体定位见 [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md)。

## 一、能力选择：Parse 还是 Extract

| 比较项 | Parse 文档解析 | Extract 信息抽取 |
| --- | --- | --- |
| 目标 | 读取并整理材料内容 | 获得你指定的字段值 |
| 输入 | 文档、图片、音频、视频 | 仅图文材料，或可复用的图文 ParseResult |
| 需要定义 | 解析范围、图片/媒体处理选项 | 字段名、类型、说明（Schema） |
| 输出 | 正文、表格、图片描述、媒体内容与时间位置 | 字段值 + 字段状态 + 原文 Citation |
| 适用判断 | Agent 需要阅读材料、理解上下文 | 应用已明确要取哪些数据 |

典型组合：先用 Parse 解析合同全文，再用 Extract 复用该 ParseResult 抽取金额、期限等字段，最后由 Agent 按业务规则核验。详见 [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) 与 [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md)。

## 二、支持的输入格式与大小限制

**Parse 支持格式**

- 文档：`.pdf` `.doc` `.docx` `.rtf` `.pages` `.ppt` `.pptx` `.key` `.xls` `.xlsx` `.xlsm` `.csv` `.numbers`
- 图片：`.png` `.jpg` `.jpeg` `.bmp` `.gif`
- 文本 / 网页 / 电子书：`.md` `.markdown` `.txt` `.html` `.htm` `.epub` `.mobi`
- 音频：`.mp3` `.wav` `.aac` `.amr` `.flac` `.ogg` `.opus` `.wma`
- 视频：`.mp4` `.mkv` `.avi` `.mov` `.wmv` `.flv` `.mpeg` `.webm`

**Extract** 支持上述图文类格式，**不支持音频和视频**，也不能复用音视频 ParseResult。

**单文件大小上限**

| 输入类型 | API | 控制台上传 |
| --- | --- | --- |
| 文档 / 文本 / 网页 / 电子书 | 1 GB | 200 MB |
| 图片 | 20 MB | 20 MB |
| 音频 | 2 GB | 200 MB |
| 视频 | 10 GB | 200 MB |

完整清单见 [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)。

## 三、关键参数

### Parse 配置项

| 设置 | 默认 | 说明 |
| --- | --- | --- |
| 解析页数 | 留空（全部） | 填写 N 表示处理第 1～N 页 |
| 解析页眉页脚 | 关闭 | 编号、版本在页眉页脚时开启 |
| 返回坐标 | 开启 | 保留内容在原文件中的位置 |
| 图片描述 | 开启 | 将图片内容转为文字说明 |
| 人声分离 / 剧情解析 / 剧情分段 / 剧情摘要 | 均开启 | 音视频专用；分段与摘要依赖剧情解析同时开启 |
| 视频抽帧 | 自动 | 手动模式可设 `抽帧帧率`、`输出帧图像宽/高` |
| 输出解析结果 | 多选 | 控制生成的结果文件（如 Markdown 文件） |
| 表格输出格式 | HTML / Markdown | 控制表格表达方式 |
| 自定义 Prompt | 选填 | 最多 4000 字符 |

注意区分：结果区的 Markdown / JSON 是**查看方式**，输出设置控制的是**输出内容**。参数细节见 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md)。

### Extract Schema 规则

`schema` 为必传参数，兼容 LlamaIndex 的 JSON Schema 格式，但限制以本服务文档为准。

- **支持类型**：`string` `integer` `number` `boolean` `object`（须有 `properties`）`array`（须有 `items`）
- **支持关键字**：`type` `description` `title` `properties` `items` `required` `enum` `default` `$defs` `$ref` `anyOf`
- **不支持**：`format` `pattern` `minLength` `minItems` 等会被忽略；日期等格式约束请写进 `description`
- `$ref` 仅支持 `#/$defs/xxx` 形式
- 可空字段用 `anyOf: [{type:"string"},{type:"null"}]` 或 `type: ["string","null"]`
- 建议顶层显式写 `"type": "object"`，避免被按旧版描述串格式解析
- 结果会按声明类型自动纠正（如 `"12"` → `12`），转换失败保留原值；`object`/`array` 不做转换

```json
{
  "type": "object",
  "properties": {
    "report_period": {
      "type": "string",
      "description": "报告注明的统计期间，保留原文写法"
    },
    "budget_commitment_rate": {
      "type": "string",
      "description": "报告期间的预算承诺占用率，保留原文百分比写法"
    }
  }
}
```

其他抽取开关：**字段推理**（默认关闭，推断值需复核）、**原文证据**（默认开启，返回来源页码）、**自定义 Prompt**（补充统一口径要求）。自然语言生成字段的输入上限为 4,000 个 Unicode 字符。规则详见 [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) 和 [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md)。

### 标识符语义

| 标识 | 含义 | 用途 |
| --- | --- | --- |
| `config_id` | 已保存的配置 ID | 复用解析/抽取规则 |
| `biz_id` | 异步业务任务 ID | 查询结果，提交后需持久化 |
| `request_id` | 单次 API 请求 ID | 排错时与错误码一起提供 |
| `parsed_file_biz_id` | 可复用的图文 ParseResult | Extract 免二次解析的输入 |

`biz_id` 不是 `config_id`，也不要用 `request_id` 代替 `parsed_file_biz_id`。

## 四、使用方式

### 标准工作流

1. 按需求选择 Parse 或 Extract；
2. 在控制台上传真实样本运行，对照原文核对内容完整性 / 字段值与来源页码；
3. 验证通过后「保存配置」，记录 `config_id`（配置名称最多 200 字符）；
4. 通过 REST API 或 CLI 复用配置发起调用；
5. 在「任务记录」查看状态、配置快照与用量。

控制台操作路径见 [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md)。编辑配置只影响后续任务，历史任务以运行时快照为准。

### REST API

服务地址与鉴权：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
Authorization: Bearer <DASHSCOPE_API_KEY>
Content-Type: application/json
```

| 方法 | 业务路径 | 用途 |
| --- | --- | --- |
| POST | `/parse/submit` | 提交解析任务 |
| POST | `/parse/result` | 查询解析状态、结果或分片 |
| POST | `/extract/submit` | 提交抽取任务 |
| POST | `/extract/result` | 查询抽取状态与结果 |

请求体使用 JSON 与 `snake_case`。调用流程：提交 → 保存 `request_id` 与 `data.biz_id` → 轮询 `result`，`processing` 继续退避重试，`success` / `failed` 停止。结果未就绪可能返回 HTTP `409` + `ResultNotReady`，应继续查询原 `biz_id`，不要重复提交。API Key 只保存在服务端或密钥管理系统。

> **注意**：关于生产入口是否可用，文档存在不一致。[服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) 与 OSS 托管文档已给出正式域名 `...maas.aliyuncs.com/api/v2/apps/parse-x`，而 [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 仍声明「生产 Base URL 尚未公开确认」，要求等待正式发布后再调用。集成前请以最新官方公告和服务方确认为准，不要使用预发地址（`pre-maas` / `pre-parse-x`）替代生产入口。

### CLI

前提：已安装 `bailian-cli` 并配置 API Key，指定业务空间（`--workspace-id` / `BAILIAN_WORKSPACE_ID` / 配置项 `workspace_id`）。**CLI 不支持上传本地文件**，输入必须是可访问的 HTTP(S) URL（含带签名的 OSS URL）。

```bash
bl parsex parse submit --workspace-id <ws> --file-url "https://example.com/document.pdf" \
  --file-name document.pdf --output-file-format markdown --output json
bl parsex parse result --workspace-id <ws> --biz-id <parse-biz-id> --follow --output json

bl parsex extract submit --workspace-id <ws> --parsed-file-biz-id <parse-biz-id> \
  --schema-file schema.json --output json
bl parsex extract result --workspace-id <ws> --biz-id <extract-biz-id> --follow --output json
```

退出码：单次查询即使任务失败也返回 0；`--follow` 失败返回 1，超时 5，Ctrl-C 130。Schema 以对象发送，不要写成 JSON 字符串。详见 [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md)。

### Agent Skill

以技能包形式接入 AI 编码工具，支持 qoder、qwen-code、claude-code、openclaw、codex、cursor、gemini-cli、github-copilot。需 Node.js ≥ 18、skills ≥ 1.5.12：

```bash
npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes      # 项目安装
npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes -g   # 全局安装
```

> **注意**：[Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) 声明「当前无可公开确认的 Skill 名称、发布地址与安装命令」，与服务渠道页给出的安装命令冲突。使用前请向服务方核实发布状态与来源。设计上 Skill 应引用已验证的 `config_id`，不得在调用时用自然语言覆盖已保存配置，凭证不进入 Prompt。

### OSS 托管（结果落到自有 Bucket）

适合有隐私、合规、权限管控要求的场景。当前接口**不支持角色信任**，需随请求传入 STS 临时凭证或 RAM 用户 AK：`output.oss_config` 中的 `bucket` / `endpoint` / `access_key_id` / `access_key_secret` / `security_token`。

最小权限建议：源目录 `oss:GetObject`，结果目录 `oss:PutObject` + `oss:GetObject`。推荐使用 STS `AssumeRole` 换取临时凭证，并注意 `Expiration`，过期需重新换取。详见 [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md)。

## 五、限制与注意事项

**config_id 与内联参数的冲突行为存在文档矛盾**

> **注意**：[REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 明确要求二选一，同时传入会报 `ConfigInlineConflict`；而 [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) 称「两个都传时优先取内联参数」，CLI 文档也写明「内联的处理配置优先于 `--config-id`」。稳妥做法是**每次调用只传一种处理定义**；需要变更规则时新建配置并切换 ID，而不是叠加内联参数。

**结果保留期不一致**

> **注意**：REST API 接入文档提到复用 ParseResult 需「未超过 30 天保留期」，常见问题则称「当前可复用的图文 ParseResult 保留 7 天」，任务记录页也说明「只保存最近 7 天的历史任务」。请按更保守的 7 天规划复用逻辑，并以接口返回的过期时间为准；结果下载地址可能更早失效。

**其他要点**

- **异步语义**：提交只返回 `biz_id`，必须轮询到 `success` 才能取最终结果；不要把 `processing` 或局部字段当作终态。
- **无幂等保证**：公开协议未定义幂等键、去重规则或按 `request_id` 检索任务的端点。提交超时且无响应时无法自动确认任务是否创建，需走业务对账；结果查询请使用带上限的退避策略。
- **字段状态不等于任务失败**：`missing`（未找到）、`inferred`（推断）、`conflict`（原文存在冲突候选）出现时任务仍可为 `success`。合同、财务等场景应对这些状态设置人工复核，并同时核对来源页码与实际正文，而非仅凭页面跳转判断准确。
- **Workspace 隔离**：文件、配置、任务、结果按 Workspace 隔离，切换后看不到原资源属正常现象。
- **地域限制**：ParseX 目前仅在中国站提供，CLI 默认使用北京业务空间域名，可用性取决于业务空间开通状态。
- **计量口径**：Parse 与 Extract 分项记录（图文按页、音视频按秒）。同一份材料分别用于两种能力时会产生两条计量，不能相加当作上传文件总页数。可在控制台「用量」页查看总览、分类汇总与每日明细。

## 来源文档

- [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/getting-started-overview)
- [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/quickstart)
- [开始使用](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/parse-start-using)
- [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/overview)
- [使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-parse)
- [获取文档解析结果](../../raw/application-user-guide/agent-context/getting-started-overview/overview/results-and-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/results-and-best-practices)
- [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/configuration)
- [使用字段抽取控制台](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/playground-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-extract)
- [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-overview)
- [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-configuration)
- [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-schema)
- [获取字段抽取结果](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-results.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-results)
- [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-overview)
- [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/rest-api)
- [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-x-oss-integration)
- [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-skill)
- [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/cli)
- [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/tasks)
- [配置](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/settings-configurations)
- [用量](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/usage.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/usage)
- [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/supported-files-and-limits)
- [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/faq)


