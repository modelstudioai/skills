---
source_url: https://help.aliyun.com/zh/model-studio/cli/parsex
---

# ParseX 文档解析

阿里云百炼 CLI 提交 ParseX 文档与音视频解析、字段抽取并查询结果的命令速查。

`bl parsex` 提交文档或音视频解析任务，按 JSON Schema 从文档或已有解析结果中抽取字段，并查询解析与抽取结果。

> **说明**
>
> ParseX 使用业务空间专属 API 和普通 API Key。通过 `--workspace-id`、`BAILIAN_WORKSPACE_ID` 或 Profile 中的 `workspace_id` 指定业务空间。服务可用性取决于业务空间和开通状态。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl parsex parse submit --help`。提交类命令立即返回 `data.biz_id`，不会等待任务完成；使用对应的 `result --follow` 等待结果。本文命令以 `bl 2.8.5` 为基准；本地文件上传与 `--console-*` 参数以 bl 2.28.0 为基准核实。

在各功能页也可查看对应用法，见 [使用 CLI](../../../application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md)。

<a id="快速开始"></a>

## 快速开始

<a id="code-block"></a>

```bash
bl parsex parse submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --file-name document.pdf --output-file-format markdown --output json
bl parsex parse result --workspace-id <workspace-id> --biz-id <parse-biz-id> --follow --output json
bl parsex extract submit --workspace-id <workspace-id> --parsed-file-biz-id <parse-biz-id> --schema-file schema.json --output json
bl parsex extract result --workspace-id <workspace-id> --biz-id <extract-biz-id> --follow --output json
```

<a id="文档解析"></a>

## 文档解析

<a id="bl-parsex-parse-submit"></a>

### bl parsex parse submit

提交 ParseX 文档或媒体解析任务。需要 API Key 鉴权。

**语法**

<a id="code-block-2"></a>

```bash
bl parsex parse submit --file-url <url-or-path> [--workspace-id <id>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file-url <url-or-path>` | string | 是 | HTTP(S) 地址或本地路径（本地上传需要控制台登录） |
| `--file-name <name>` | string | 否 | 文件名，与 `--file-name-extension` 二选一 |
| `--file-name-extension <extension>` | string | 否 | 文件扩展名，例如 pdf |
| `--config-id <id>` | string | 否 | 已保存的 ParseX 配置 ID |
| `--processing-file <path>` | string | 否 | API `processing` 字段的 JSON 对象文件 |
| `--oss-config-file <path>` | string | 否 | OSS 凭证 JSON 文件；提交时文件中还需包含 `bucket` 和 `endpoint` |
| `--output-file-format <markdown>` | array | 否 | 结果文件格式（markdown） |
| `--layout-table-format <markdown\|html>` | string | 否 | Markdown 结果中的表格格式 |
| `--console-region <region>` | string | 否 | 控制台网关地域，例如 cn-beijing、ap-southeast-1 |
| `--console-site <site>` | string | 否 | 控制台站点：domestic、international |
| `--console-switch-agent <uid>` | number | 否 | 委托访问时切换的 Agent UID |
| `--workspace-id <id>` | string | 否 | 业务空间 ID（也可设置 BAILIAN\_WORKSPACE\_ID） |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：提交文档解析并输出 JSON

<a id="code-block-3"></a>

```bash
bl parsex parse submit --file-url "https://example.com/document.pdf" --file-name document.pdf --workspace-id ws-example --output json
```

**示例**：上传本地文件并解析为 Markdown

<a id="code-block-4"></a>

```bash
bl parsex parse submit --file-url "./document.pdf" --workspace-id ws-example --output-file-format markdown
```

**示例**：使用处理配置并指定 Markdown 输出

<a id="code-block-5"></a>

```bash
bl parsex parse submit --file-url "https://example.com/document.pdf" --processing-file processing.json --output-file-format markdown --workspace-id ws-example
```

`processing.json` 示例：

<a id="code-block-6"></a>

```json
{"doc_processing_config":{"page_index":"1-10","layout_position":true}}
```

**示例**：预览提交参数

<a id="code-block-7"></a>

```bash
bl parsex parse submit --file-url "https://example.com/video.mp4" --config-id config-example --dry-run
```

-   输入可以是可访问的 HTTP(S) 地址（包括带签名的 OSS URL），或本地路径（例如 `./document.pdf`）。ParseX 不接受 `oss://` 地址；`--oss-config-file` 仅用于输出。
-   本地路径上传需要控制台登录（`bl auth login --oauth`）。CLI 将文件上传到控制台 OSS，再把下载地址提交给指定的 ParseX 端点；提交后不会自动删除 OSS 中的文件。
-   提交时仅在完成上传后发送一次 ParseX 请求，返回 `data.biz_id` 后不等待任务完成，也不自动重试。
-   内联 `processing` 配置优先于 `--config-id`。解析音视频时，可通过 `media_processing_config` 配置说话人分离、摘要和抽帧。
-   `--dry-run` 跳过上传且不发送业务请求，并脱敏 OSS 凭证和 URL 查询参数。

<a id="bl-parsex-parse-result"></a>

### bl parsex parse result

查询 ParseX 解析状态、结果或结果分片。需要 API Key 鉴权。

**语法**

<a id="code-block-8"></a>

```bash
bl parsex parse result --biz-id <id> [--follow] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--biz-id <id>` | string | 是 | 对应提交命令返回的 `biz_id` |
| `--follow` | switch | 否 | 轮询直到成功或失败（Ctrl-C 只停止本地轮询） |
| `--interval <seconds>` | number | 否 | 轮询间隔，1–3600 秒（默认：2；仅 `--follow`） |
| `--poll-timeout <seconds>` | number | 否 | 总轮询时限，1–86400 秒（默认：600；仅 `--follow`） |
| `--step-start <n>` | number | 否 | 版式或媒体分片的起始偏移（服务端默认：0） |
| `--step-size <n>` | number | 否 | 分片大小（服务端默认：0） |
| `--oss-config-file <path>` | string | 否 | OSS 凭证 JSON 文件 |
| `--workspace-id <id>` | string | 否 | API Endpoint URL 使用的 Workspace ID（也可设置 BAILIAN\_WORKSPACE\_ID） |

**示例**：查询解析结果

<a id="code-block-9"></a>

```bash
bl parsex parse result --biz-id biz-example --workspace-id ws-example
```

**示例**：等待解析完成并输出 JSON

<a id="code-block-10"></a>

```bash
bl parsex parse result --biz-id biz-example --follow --poll-timeout 600 --output json
```

-   单次查询保留完整 API 响应，任务失败也返回退出码 0。
-   `--follow` 在 stdout 输出一次终态响应，进度写入 stderr；失败退出码 1，超时 5，Ctrl-C 130。
-   使用同一个 `biz_id` 可以恢复查询；本地停止不会取消远端任务。
-   `ResultNotReady` 只在 `--follow` 时继续轮询。
-   `--timeout` 控制单次 HTTP 请求，`--poll-timeout` 控制整个轮询过程。
-   `--follow` 只等待当前分片所在任务完成，不会收集全部分片。需要继续获取版式或媒体分段时，自行递增 `--step-start`。
-   输出文件 URL 可能在全部分片获取完成后才出现。

<a id="字段抽取"></a>

## 字段抽取

<a id="bl-parsex-extract-submit"></a>

### bl parsex extract submit

提交 ParseX 结构化字段抽取。需要 API Key 鉴权。

**语法**

<a id="code-block-11"></a>

```bash
bl parsex extract submit (--file-url <url-or-path> | --parsed-file-biz-id <id>) (--schema-file <path> | --processing-file <path> | --config-id <id>) [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file-url <url-or-path>` | string | 否 | HTTP(S) 地址或本地路径（本地上传需要控制台登录），与 `--parsed-file-biz-id` 二选一 |
| `--file-name <name>` | string | 否 | 文件名，与 `--file-name-extension` 二选一 |
| `--file-name-extension <extension>` | string | 否 | 文件扩展名，例如 pdf |
| `--config-id <id>` | string | 否 | 已保存的 ParseX 配置 ID |
| `--processing-file <path>` | string | 否 | API `processing` 字段的 JSON 对象文件 |
| `--parsed-file-biz-id <id>` | string | 否 | 要复用的已完成解析任务的 `biz_id`，与 `--file-url` 二选一 |
| `--schema-file <path>` | string | 否 | JSON Schema 对象文件，替代 `--processing-file` |
| `--user-prompt <text>` | string | 否 | 抽取指令，与 `--schema-file` 配合使用 |
| `--citation-required <boolean>` | boolean | 否 | 是否返回原文引用（与 `--schema-file` 配合；服务端默认：`true`） |
| `--allow-inference <boolean>` | boolean | 否 | 是否允许推断（与 `--schema-file` 配合；服务端默认：`false`） |
| `--oss-config-file <path>` | string | 否 | OSS 凭证 JSON 文件；提交时文件中还需包含 `bucket` 和 `endpoint` |
| `--console-region <region>` | string | 否 | 控制台网关地域，例如 cn-beijing、ap-southeast-1 |
| `--console-site <site>` | string | 否 | 控制台站点：domestic、international |
| `--console-switch-agent <uid>` | number | 否 | 委托访问时切换的 Agent UID |
| `--workspace-id <id>` | string | 否 | 业务空间 ID（也可设置 BAILIAN\_WORKSPACE\_ID） |

**示例**：从文档抽取字段

<a id="code-block-12"></a>

```bash
bl parsex extract submit --file-url "https://example.com/contract.pdf" --schema-file schema.json --workspace-id ws-example
```

**示例**：上传本地文件并抽取字段

<a id="code-block-13"></a>

```bash
bl parsex extract submit --file-url "./contract.pdf" --schema-file schema.json --workspace-id ws-example
```

`schema.json` 示例：

<a id="code-block-14"></a>

```json
{"type":"object","properties":{"title":{"type":"string"}}}
```

**示例**：复用解析结果，返回原文引用并关闭推断

<a id="code-block-15"></a>

```bash
bl parsex extract submit --parsed-file-biz-id parse-example --schema-file schema.json --citation-required true --allow-inference false --workspace-id ws-example
```

**示例**：使用已保存的配置

<a id="code-block-16"></a>

```bash
bl parsex extract submit --file-url "https://example.com/contract.pdf" --config-id config-example --output json
```

-   提交后仅在上传完成后发送一次 ParseX 请求，返回 `data.biz_id` 后不等待抽取完成，也不自动重试。使用 `extract result --follow` 查询。
-   使用 `--file-url` 时，可传入可访问的 HTTP(S) 地址（包括带签名的 OSS URL）或本地路径（例如 `./contract.pdf`）。ParseX 不接受 `oss://` 地址；`--oss-config-file` 仅用于输出。
-   本地路径上传需要控制台登录（`bl auth login --oauth`）。CLI 将文件上传到控制台 OSS，再把下载地址提交给指定的 ParseX 端点；提交后不会自动删除 OSS 中的文件。
-   内联 `processing` 配置优先于 `--config-id`。Schema 以 JSON 对象发送，不要写成 JSON 字符串。
-   抽取不支持音视频。复用的解析结果仍需在服务端保留期内。
-   `--dry-run` 跳过上传且不发送业务请求。

<a id="bl-parsex-extract-result"></a>

### bl parsex extract result

查询 ParseX 抽取状态、字段和引用。需要 API Key 鉴权。

**语法**

<a id="code-block-17"></a>

```bash
bl parsex extract result --biz-id <id> [--follow] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--biz-id <id>` | string | 是 | 对应提交命令返回的 `biz_id` |
| `--follow` | switch | 否 | 轮询直到成功或失败（Ctrl-C 只停止本地轮询） |
| `--interval <seconds>` | number | 否 | 轮询间隔，1–3600 秒（默认：2；仅 `--follow`） |
| `--poll-timeout <seconds>` | number | 否 | 总轮询时限，1–86400 秒（默认：600；仅 `--follow`） |
| `--oss-config-file <path>` | string | 否 | OSS 凭证 JSON 文件 |
| `--workspace-id <id>` | string | 否 | API Endpoint URL 使用的 Workspace ID（也可设置 BAILIAN\_WORKSPACE\_ID） |

**示例**：查询抽取结果

<a id="code-block-18"></a>

```bash
bl parsex extract result --biz-id biz-example --workspace-id ws-example
```

**示例**：等待抽取完成并输出 JSON

<a id="code-block-19"></a>

```bash
bl parsex extract result --biz-id biz-example --follow --poll-timeout 600 --output json
```

-   单次查询保留完整 API 响应，任务失败也返回退出码 0。
-   `--follow` 在 stdout 输出一次终态响应，进度写入 stderr；失败退出码 1，超时 5，Ctrl-C 130。
-   使用同一个 `biz_id` 可以恢复查询；本地停止不会取消远端任务。

<a id="相关说明"></a>

## 相关说明

-   使用 `--base-url` 覆盖 Endpoint 源站时，CLI 会丢弃其中的路径。`cn-beijing.pre-maas.aliyuncs.com` 的业务空间主机使用 `pre-parse-x`。
-   服务端保留解析结果的时间有限，需要复用时及时抽取。
