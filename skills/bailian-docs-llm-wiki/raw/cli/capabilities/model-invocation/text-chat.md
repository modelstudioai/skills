---
source_url: https://help.aliyun.com/zh/model-studio/cli/text-chat
---

# 文本对话与全模态

阿里云百炼 CLI 文本对话与 Omni 全模态交互的命令速查。

一条命令即可在终端调用阿里云百炼文本对话与全模态交互能力。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl text chat --help`。全部接受文件 URL 的参数也接受本地路径——CLI 会自动上传到临时存储（有效期 48 小时），无需手动托管为 URL。本文命令明细以 bl 2.8.4 为基准核实；`--batch` 地址优先级以 bl 2.23.0 为基准核实，默认模型与 `--enable-search` 白名单以 bl 2.24.0 为基准核实，翻译命令以 bl 2.25.0 为基准核实。

<a id="命令速查"></a>

## 命令速查

<a id="bl-text-chat"></a>

### bl text chat

发送文本模型请求（OpenAI 兼容，DashScope）。需要 API Key 鉴权。

**语法**

<a id="code-block"></a>

```bash
bl text chat --message <text> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--api <chat\|responses>` | string | 否 | 调用的 API（默认：chat） |
| `--model <model>` | string | 否 | 模型 ID（默认：qwen4-max） |
| `--message <text>` | array | 否 | 消息文本（可重复；可使用 role: 前缀指定角色），也可使用 --messages-file |
| `--messages-file <path>` | string | 否 | 包含 messages 数组的 JSON 文件（使用 - 从 stdin 读取） |
| `--system <text>` | string | 否 | 系统提示词 |
| `--max-tokens <n>` | number | 否 | 最大生成 Token 数（默认：4096） |
| `--temperature <n>` | number | 否 | 采样温度 (0.0, 2.0\] |
| `--top-p <n>` | number | 否 | 核采样阈值 |
| `--enable-search <true\|false>` | boolean | 否 | 启用模型内置联网搜索（仅 Chat Completions API；qwen4-max、qwen3.8-max 默认开启） |
| `--stream` | switch | 否 | 流式输出响应 Token（TTY 中默认开启） |
| `--tool <json-or-path>` | array | 否 | JSON 格式的工具定义或文件路径（可重复） |
| `--builtin-tool <web_search\|web_extractor\|code_interpreter\|web_search_image\|image_search>` | array | 否 | 启用 Responses 内置工具（可重复）。Responses 返回 tools\[\].type；Chat 仅映射 web\_search/code\_interpreter |
| `--enable-thinking [true\|false]` | boolean | 否 | 设置思考/推理模式；裸 flag 表示 true（模型支持由服务端定义） |
| `--thinking-budget <n>` | number | 否 | 思考过程最大 Token 数（默认：4096） |
| `--batch` | switch | 否 | 发送单次同步 Batch Chat 请求（非流式） |
| `--prime` | switch | 否 | 使用工作空间专属 Endpoint 的 Prime 模式 |
| `--workspace-id <id>` | string | 否 | 默认 Prime Endpoint 使用的 Workspace ID（也可设置 BAILIAN\_WORKSPACE\_ID） |

**示例**：发送文本消息请求模型回复

<a id="code-block-2"></a>

```bash
bl text chat --message "通义千问是什么？"
```

**示例**：发送同步 Batch Chat 请求

<a id="code-block-3"></a>

```bash
bl text chat --batch --model qwen-plus --message "你好" --timeout 3600
```

-   `--batch` 发送一次同步 Batch Chat 请求，即使在 TTY 中也强制非流式，不能与 `--prime`、`--api responses` 或 `--stream` 同时使用。`--message` 或 `--messages-file` 表示同一请求的对话上下文，不表示文件中的独立请求。
-   Batch Chat 请求总超时默认为 300 秒，`--timeout` 取值需为 60–3600 秒。文件批量推理使用 `batch create/get/download`，创建后返回任务 ID，不等待完成。
-   `--batch` 默认路由到 Batch 主机，优先于 `DASHSCOPE_BASE_URL` 和 Profile 中的地址；显式 `--base-url` 仍然优先，可用于指定 Batch Endpoint 或自定义代理。显式指定 Batch 或自定义代理地址时保留现有凭证；实时、国际站和 Token Plan Endpoint 仍被拒绝。不发生自动回退或 POST 重放。
-   Prime 模式必须显式指定模型，且当前仅支持 Chat Completions API。
-   Prime Endpoint：已配置的 --base-url、DASHSCOPE\_BASE\_URL 或 Profile base\_url 优先；否则按 --workspace-id、BAILIAN\_WORKSPACE\_ID、配置项 workspace\_id 解析工作空间。
-   `--enable-search` 映射为 Chat Completions 的 `enable_search` 参数，需要模型支持内置联网搜索；白名单模型（qwen4-max、qwen3.8-max）默认开启，可传 `--enable-search false` 显式关闭；Responses API 请改用 `--tool '{"type":"web_search"}'`。
-   `--builtin-tool` 启用 Responses 工具（web\_search、web\_extractor、code\_interpreter、web\_search\_image、image\_search）。Chat 仅映射 web\_search→enable\_search 和 code\_interpreter→enable\_code\_interpreter（强制流式；与 --no-stream 冲突）。--builtin-tool web\_extractor 会自动追加 web\_search；通过 --tool 路径不会自动追加伴随工具——裸 --tool {"type":"web\_extractor"} 需要显式提供 web\_search（或使用 --builtin-tool web\_extractor）。Responses code\_interpreter 不要求流式。省略 --enable-thinking 时，Responses web\_extractor/code\_interpreter 和 Chat code\_interpreter 默认 enable\_thinking=true（会计费推理 Token）；在 API 允许的情况下可传 --enable-thinking false 关闭。image\_search 需要 --image（或 messages-file input\_image）且必须使用 --api responses。工具调用详情仅在非流式 --output json 中返回（流式 JSON 只返回 { content }）：在 TTY 中使用 --no-stream --output json 获取 image\_search\_call 等结构化结果。web\_search\_image / image\_search 可能较慢——适当调大 --timeout；仅在需要渐进文本而非完整工具载荷时使用流式。图片最短边必须 >10px（服务端强制校验）。Token Plan 连接不会对这些工具做额外验证。

<a id="bl-text-translate"></a>

### bl text translate

使用 Qwen-MT 翻译文本（Chat Completions translation\_options）。需要 API Key 鉴权。

**语法**

<a id="code-block-4"></a>

```bash
bl text translate (--message <text> | --messages-file <path>) --target-lang <name> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | Qwen-MT 模型 ID（默认：qwen-mt-flash；可选 qwen-mt-plus、qwen-mt-flash、qwen-mt-lite，可带日期后缀） |
| `--message <text>` | array | 否 | 待翻译文本（可重复；按字面文本处理，不使用 role: 前缀；也可使用 --messages-file） |
| `--messages-file <path>` | string | 否 | 单次请求的 messages 数组（使用 - 从 stdin 读取；仅支持 user 角色） |
| `--source-lang <name>` | string | 否 | 翻译源语言（英文名称；默认：auto） |
| `--target-lang <name>` | string | 是 | 翻译目标语言（英文名称） |
| `--term <source=target>` | array | 否 | 术语对 source=target（可重复） |
| `--domain-hint <text>` | string | 否 | 英文翻译领域提示（映射为 domains） |
| `--max-tokens <n>` | number | 否 | 最大生成 Token 数（默认：4096） |
| `--temperature <n>` | number | 否 | 采样温度 (0.0, 2.0\] |
| `--top-p <n>` | number | 否 | 核采样阈值 |
| `--stream` | switch | 否 | 流式输出响应 Token（TTY 中默认开启） |

**示例**：翻译文本并预览请求

<a id="code-block-5"></a>

```bash
bl text translate --message "欢迎使用百炼。" --source-lang Chinese --target-lang English --term "百炼=Bailian" --dry-run --output json
```

**示例**：使用 qwen-mt-plus 流式翻译

<a id="code-block-6"></a>

```bash
bl text translate --model qwen-mt-plus --message "欢迎使用百炼。" --target-lang English --stream --output json
```

-   语言名称使用英文全称（例如 Chinese、English），不使用 zh、en 等语言代码。`--message` 按字面文本处理，角色检查仅适用于 `--messages-file`。不支持 `--api responses`、`--batch`、`--prime`、`--tool`、`--enable-search` 或思考相关参数。通用对话请使用 `text chat`。

<a id="bl-omni"></a>

### bl omni

支持文本输入与音频输出的多模态对话（Qwen-Omni）。需要 API Key 鉴权。

**语法**

<a id="code-block-7"></a>

```bash
bl omni --message <text> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--message <text>` | array | 否 | 消息文本（可重复；可使用 role: 前缀指定角色） |
| `--model <model>` | string | 否 | 模型 ID（默认：qwen3.8-omni-flash；需要音频输出且省略 `--model` 时自动切换为 qwen3.5-omni-plus） |
| `--system <text>` | string | 否 | 系统提示词 |
| `--image <url>` | array | 否 | 图片 URL 或本地文件（可重复） |
| `--audio <url>` | array | 否 | 音频 URL 或本地文件（.wav/.mp3/.amr/.aac/.m4a/.ogg/.3gp/.3gpp） |
| `--video <url>` | array | 否 | 视频文件 URL / 本地路径，或以逗号分隔的帧 URL |
| `--voice <voice>` | string | 否 | 输出音色 ID（默认：Tina）。使用 --list-voices 查看所有选项 |
| `--list-voices` | switch | 否 | 列出可用的输出音色并退出 |
| `--audio-format <fmt>` | string | 否 | 音频输出格式（默认：wav） |
| `--audio-out <path>` | string | 否 | 将音频保存到文件（默认：自动生成路径） |
| `--text-only` | switch | 否 | 仅输出文本，不生成音频 |
| `--max-tokens <n>` | number | 否 | 最大生成 Token 数 |
| `--temperature <n>` | number | 否 | 采样温度 (0.0, 2.0\] |

**示例**：预览可用音色列表

<a id="code-block-8"></a>

```bash
bl omni --list-voices
```

-   省略 `--model` 时默认使用 `qwen3.8-omni-flash`；需要音频输出且省略 `--model` 时自动切换为 `qwen3.5-omni-plus`，仅输出文本请加 `--text-only`。

<a id="bl-omni-translate"></a>

### bl omni translate

翻译文档、图片或音频文件（Qwen-MT-Uni）。需要 API Key 鉴权。

**语法**

<a id="code-block-9"></a>

```bash
bl omni translate --file <url-or-path> --target-lang <lang> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file <url-or-path>` | string | 是 | 文档、图片或音频的 URL 或本地文件 |
| `--target-lang <lang>` | string | 是 | 目标语言代码或名称 |
| `--source-lang <lang>` | string | 否 | 源语言（省略时自动检测；不要发送 auto） |
| `--format-hint <type>` | string | 否 | URL 没有扩展名时的格式提示（例如 pdf、image） |
| `--domain-hint <text>` | string | 否 | 英文领域提示，最多 200 个词（ext.domainHint） |
| `--term <source=target>` | array | 否 | 术语对 source=target（可重复；映射为 ext.glossary，最多 100 个；target 为空时保留原文） |
| `--sensitive <text>` | array | 否 | 完全匹配时保持不翻译的敏感短语（可重复；映射为 ext.sensitives，最多 50 个） |
| `--image-segment <bool>` | boolean | 否 | 跳过翻译图片主体上的文字（ext.config.imageSegment；仅图片） |
| `--out-dir <path>` | string | 否 | 下载目录 |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--poll-interval <seconds>` | number | 否 | 等待任务时的轮询间隔（默认：5） |

**示例**：预览翻译 PDF 文档

<a id="code-block-10"></a>

```bash
bl omni translate --file ./brochure.pdf --target-lang en --dry-run --output json
```

**示例**：翻译海报图片并指定术语和敏感短语

<a id="code-block-11"></a>

```bash
bl omni translate --file https://example.com/poster.png --target-lang en --term "应用程序接口=API" --sensitive "全场9折" --image-segment true --dry-run --output json
```

-   始终以异步方式提交。使用 `--async` 可立即返回任务 ID。任务状态为 SUCCEEDED 时仍须确认 `output.Success=true` 后再下载。使用 `video task get --task-id` 查询任务。
-   支持 pdf、docx、pptx、xlsx、txt、html、md、png、jpg、mp3、wav。视频和旧版 doc、ppt 会被拒绝。`--image-segment` 仅对图片输入生效。
