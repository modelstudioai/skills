---
source_url: https://help.aliyun.com/zh/model-studio/cli/mcp-skill
---

# MCP & Skill

阿里云百炼 CLI 编排 MCP 服务与管理技能注册表的命令速查。

在终端编排 MCP 服务与管理技能注册表：列出已激活的 MCP 服务、查看服务详情与调用工具、把 MCP 服务注册进 Agent 原生配置，以及搜索、安装、更新与移除技能。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl mcp call --help`。本文命令明细以 bl 2.29.0 为基准核实。

<a id="mcp-编排"></a>

## MCP 编排

在各功能页也可查看对应用法，见 [MCP 服务](../../../application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。

MCP 路由取决于模型地址和 Profile：若使用国际站官方模型地址，或未配置模型地址且 Profile 属于国际站，MCP 管理命令和 `bl mcp tool` 子命令会在发送请求前报错并提示改用北京工作空间。在这两种情况下，`bl mcp tools` 和 `bl mcp call` 须通过 `--url <endpoint>` 指定可信的 MCP 会话端点（该端点会收到 API Key）。国内站这两个命令默认使用模型 Base URL，北京默认路由与显式 `--base-url` 不变。

<a id="bl-mcp-list"></a>

### bl mcp list

列出百炼账号下已激活的 MCP 服务器及其本地 Agent 注册信息。需要 API Key 鉴权。

**语法**

<a id="code-block"></a>

```bash
bl mcp list [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <text>` | string | 否 | 按服务器名称筛选（子字符串匹配） |
| `--type <type>` | string | 否 | 服务器类型：OFFICIAL \| PRIVATE（默认：OFFICIAL） |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页结果数（默认：30） |

**示例**：按名称筛选并列出已激活的 MCP 服务器

<a id="code-block-2"></a>

```bash
bl mcp list --name finance
```

-   MCP OpenAPI 需要北京工作空间，可通过 `--workspace-id` 指定；国际站不支持该接口。

<a id="bl-mcp-get"></a>

### bl mcp get

查看 MCP 服务器的详情和工具定义。需要 API Key 鉴权。

**语法**

<a id="code-block-3"></a>

```bash
bl mcp get --server <code> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--server <code>` | string | 是 | 官方或自定义 MCP Server Code |

**示例**：查看指定 MCP 服务器详情

<a id="code-block-4"></a>

```bash
bl mcp get --server mcp-example
```

<a id="bl-mcp-activate"></a>

### bl mcp activate

激活官方 MCP 服务器，或使用已保存的配置启用自定义 MCP 服务器。需要 API Key 鉴权。

**语法**

<a id="code-block-5"></a>

```bash
bl mcp activate --server <code,...> [--no-browser] [--dry-run]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--server <code,...>` | string | 是 | 以逗号分隔的服务器 Code（最多 30 个不同服务器） |
| `--no-browser` | switch | 否 | 需要手动设置时打印控制台链接，不自动打开浏览器 |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：预览激活多个 MCP 服务器

<a id="code-block-6"></a>

```bash
bl mcp activate --server mcp-example,mcp-weather --dry-run
```

**示例**：激活指定 MCP 服务器

<a id="code-block-7"></a>

```bash
bl mcp activate --server mcp-example
```

-   OneKey 激活可能产生订单。状态为 `ACTIVATING` 表示部署仍在进行中；部署完成后使用 `bl mcp list` 查看服务器。

<a id="bl-mcp-deactivate"></a>

### bl mcp deactivate

停用官方 MCP 服务器，或停止自定义 MCP 服务器的部署。需要 API Key 鉴权。

**语法**

<a id="code-block-8"></a>

```bash
bl mcp deactivate --server <code,...> [--dry-run]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--server <code,...>` | string | 是 | 以逗号分隔的服务器 Code（最多 30 个不同服务器） |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：预览停用多个 MCP 服务器

<a id="code-block-9"></a>

```bash
bl mcp deactivate --server mcp-example,mcp-weather --dry-run
```

**示例**：停用指定 MCP 服务器

<a id="code-block-10"></a>

```bash
bl mcp deactivate --server mcp-example
```

-   停止服务器可能中断正在进行的调用。停止自定义服务器会保留其定义和已保存的配置。OneKey 服务器可能被服务端拒绝停用。

<a id="bl-mcp-create"></a>

### bl mcp create

创建并部署自定义 MCP 服务器。需要 API Key 鉴权。

**语法**

<a id="code-block-11"></a>

```bash
bl mcp create --name <text> --description <text> --mcp-type <type> --mcp-config <json|path> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--name <text>` | string | 是 | 服务器名称 |
| `--description <text>` | string | 是 | 服务器描述 |
| `--mcp-type <stdio\|http\|sse\|openapi>` | string | 是 | MCP 类型（不区分大小写） |
| `--mcp-config <json\|path>` | string | 是 | 完整 MCP 配置，支持 JSON 对象或 JSON 文件路径 |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：预览创建自定义 MCP 服务器

<a id="code-block-12"></a>

```bash
bl mcp create --name weather --description "Weather lookup" --mcp-type http --mcp-config '{"url":"https://mcp.example.com/mcp"}' --dry-run
```

**示例**：从配置文件创建自定义 MCP 服务器

<a id="code-block-13"></a>

```bash
bl mcp create --name weather --description "Weather lookup" --mcp-type http --mcp-config ./weather.json
```

-   部署自定义 MCP 服务器可能产生费用，包括 STDIO 类型产生的函数计算资源费用。

<a id="bl-mcp-update"></a>

### bl mcp update

更新自定义 MCP 服务器的元数据，或替换其配置。需要 API Key 鉴权。

**语法**

<a id="code-block-14"></a>

```bash
bl mcp update --server <code> [--name <text>] [--description <text>] [--mcp-type <type> --mcp-config <json|path>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--server <code>` | string | 是 | 自定义 MCP 服务器 Code |
| `--name <text>` | string | 否 | 服务器名称 |
| `--description <text>` | string | 否 | 服务器描述 |
| `--mcp-type <stdio\|http\|sse\|openapi>` | string | 否 | MCP 类型（不区分大小写） |
| `--mcp-config <json\|path>` | string | 否 | 完整 MCP 配置，支持 JSON 对象或 JSON 文件路径 |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：更新自定义 MCP 服务器名称

<a id="code-block-15"></a>

```bash
bl mcp update --server mcp-example --name weather-v2
```

**示例**：预览替换自定义 MCP 服务器配置

<a id="code-block-16"></a>

```bash
bl mcp update --server mcp-example --mcp-type sse --mcp-config ./weather.json --dry-run
```

-   部署自定义 MCP 服务器可能产生费用，包括 STDIO 类型产生的函数计算资源费用。
-   修改名称和描述无需重新部署即可生效。替换配置前请先停止实例，再重新部署。

<a id="bl-mcp-delete"></a>

### bl mcp delete

永久删除自定义 MCP 服务器。需要 API Key 鉴权。

**语法**

<a id="code-block-17"></a>

```bash
bl mcp delete --server <code> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--server <code>` | string | 是 | 自定义 MCP 服务器 Code |
| `--yes` | switch | 否 | 确认执行此高风险操作 |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

> **警告**
>
> 该操作会永久删除自定义 MCP 服务器，且无法撤销。

**示例**：预览删除自定义 MCP 服务器

<a id="code-block-18"></a>

```bash
bl mcp delete --server mcp-example --dry-run
```

**示例**：确认后删除自定义 MCP 服务器

<a id="code-block-19"></a>

```bash
bl mcp delete --server mcp-example --yes
```

-   删除不可逆。请使用 `bl mcp disconnect` 移除结果中列出的本地 Agent 注册。

<a id="bl-mcp-tools"></a>

### bl mcp tools

列出 MCP 服务器提供的工具（tools/list）。需要 API Key 鉴权。

**语法**

<a id="code-block-20"></a>

```bash
bl mcp tools --server <code> [--url <url>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--server <code>` | string | 是 | 来自 `mcp list` 的 Server Code（例如 market-cmapi00073529） |
| `--url <url>` | string | 否 | 可信的 MCP 会话端点，会收到 API Key。国际站必填。先尝试 Streamable HTTP，初始化返回 HTTP 404 或 405 时在同一 URL 上回退到传统 SSE。 |

**示例**：列出指定 MCP 服务器提供的工具

<a id="code-block-21"></a>

```bash
bl mcp tools --server market-cmapi00073529
```

<a id="bl-mcp-tool-list"></a>

### bl mcp tool list

通过 OpenAPI 列出百炼 MCP 服务器的工具及其输入 Schema。需要 API Key 鉴权。

**语法**

<a id="code-block-22"></a>

```bash
bl mcp tool list --server <code> [--dry-run]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--server <code>` | string | 是 | 官方或自定义 MCP 服务器 Code |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：列出指定 MCP 服务器的工具

<a id="code-block-23"></a>

```bash
bl mcp tool list --server mcp-example
```

**示例**：预览工具列表请求

<a id="code-block-24"></a>

```bash
bl mcp tool list --server mcp-example --dry-run
```

-   获取工具列表可能激活 OneKey 服务。`--dry-run` 仅在本地预览请求。

<a id="bl-mcp-tool-search"></a>

### bl mcp tool search

根据自然语言查询查找推荐的 MCP 工具。需要 API Key 鉴权。

**语法**

<a id="code-block-25"></a>

```bash
bl mcp tool search --query <text> [--limit <n>] [--dry-run]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--query <text>` | string | 是 | 描述希望工具执行的操作 |
| `--limit <n>` | number | 否 | 最多显示的结果数（默认：10） |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：预览查找订单查询工具

<a id="code-block-26"></a>

```bash
bl mcp tool search --query "look up an order" --dry-run
```

**示例**：查找订单查询工具并限制返回数量

<a id="code-block-27"></a>

```bash
bl mcp tool search --query "look up an order" --limit 5
```

-   请求推荐可能激活 OneKey 服务并产生订单。

<a id="bl-mcp-call"></a>

### bl mcp call

调用 MCP 服务器上的工具（tools/call）。需要 API Key 鉴权。

**语法**

<a id="code-block-28"></a>

```bash
bl mcp call --target <server.tool> [--arg k=v ...] [--json '{...}'] [--url <url>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--target <server.tool>` | string | 是 | 由点号连接的 Server Code 和工具名称，例如 market-cmapi00073529.SmartStockSelection |
| `--arg <kv>` | array | 否 | 工具参数（可重复）。值会优先按 JSON 解析，否则作为字符串。 |
| `--json <obj>` | string | 否 | 完整的 JSON 参数对象；与 --arg 合并（--arg 优先）。 |
| `--query <text>` | string | 否 | \--arg query=<text> 的快捷方式（与许多 DashScope MCP 工具一致）。 |
| `--url <url>` | string | 否 | 可信的 MCP 会话端点，会收到 API Key。国际站必填。先尝试 Streamable HTTP，初始化返回 HTTP 404 或 405 时在同一 URL 上回退到传统 SSE。 |

**示例**：调用指定 MCP 服务器上的工具并执行查询

<a id="code-block-29"></a>

```bash
bl mcp call --target market-cmapi00073529.SmartStockSelection --query "筛选 ROE 大于 15% 的消费股"
```

<a id="bl-mcp-tool-call"></a>

### bl mcp tool call

通过 OpenAPI 调用百炼 MCP 工具。需要 API Key 鉴权。

**语法**

<a id="code-block-30"></a>

```bash
bl mcp tool call --server <code> --tool <name> [--json '{...}'] [--arg k=v ...] [--query <text>] [--dry-run]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--server <code>` | string | 是 | 官方或自定义 MCP 服务器 Code |
| `--tool <name>` | string | 是 | 由 `tool list` 或 `tool search` 返回的工具名称 |
| `--json <obj>` | string | 否 | 基础工具参数，JSON 对象 |
| `--arg <k=v>` | array | 否 | 设置工具参数（可重复）。值会优先按 JSON 解析，并覆盖 `--json`。 |
| `--query <text>` | string | 否 | 应用 `--json` 和 `--arg` 后将 query 参数设为该文本 |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：预览调用 MCP 工具

<a id="code-block-31"></a>

```bash
bl mcp tool call --server mcp-example --tool getOrder --arg orderId=A123 --dry-run
```

**示例**：调用指定工作空间的 MCP 工具

<a id="code-block-32"></a>

```bash
bl mcp tool call --workspace-id ws-example --server mcp-example --tool getOrder --arg orderId=A123
```

-   `--dry-run` 仅在本地预览参数。调用工具可能激活 OneKey 服务。工具返回错误时会输出其内容并以退出码 1 结束。

<a id="agent-原生注册"></a>

## Agent 原生注册

<a id="bl-mcp-connect"></a>

### bl mcp connect

将百炼 MCP 服务注册到 Agent 的原生配置中。需要 API Key 鉴权。默认会开通所需的未启用 MCP 服务，可能产生费用。

**语法**

<a id="code-block-33"></a>

```bash
bl mcp connect --server <code> --transport <streamable-http|sse> --agent <agent|all> [--and-activate[=true|false]] [--dry-run]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--server <code>` | string | 是 | 百炼 MCP Server Code，例如 TextGenerateImage |
| `--transport <transport>` | string | 是 | 服务端提供的 MCP 传输协议：streamable-http 或 sse |
| `--agent <agent>` | string | 是 | 目标 Agent：codex、claude-code、cursor、qoder、qoderwork、qwenwork、qwen-code、gemini、opencode、openclaw、deepseek-harness、zcode、workbuddy、pi，或 all |
| `--and-activate [true\|false]` | boolean | 否 | 连接前自动开通未启用的服务（默认 true，开通可能产生费用）。设为 false 时仅连接已激活的服务。 |

**示例**：将 MCP 服务注册到指定 Agent 的原生配置中

<a id="code-block-34"></a>

```bash
bl mcp connect --server TextGenerateImage --transport streamable-http --agent cursor
```

-   本期固定注册官方 MCP 地址；模型 API 的 --base-url 不会改变 MCP 地址。
-   解析出的 API Key 会写入所选 Agent 的本地私有配置；CLI 不会覆盖非其管理的同名条目。
-   qoder、qoderwork、qwenwork 是彼此独立的产品。qwenwork 是千问办公（QwenWork）；qoderwork 是 Qoder Work。
-   workbuddy 覆盖 CodeBuddy / WorkBuddy。deepseek-harness 是 DeepSeek Harness，仅支持 streamable-http。

<a id="bl-mcp-disconnect"></a>

### bl mcp disconnect

移除此前由 bailian-cli 管理且未被修改的 MCP 注册。无需鉴权。

**语法**

<a id="code-block-35"></a>

```bash
bl mcp disconnect --server <code> --agent <agent|all>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--server <code>` | string | 是 | connect 时使用的百炼 MCP Server Code |
| `--agent <agent>` | string | 是 | 目标 Agent：codex、claude-code、cursor、qoder、qoderwork、qwenwork、qwen-code、gemini、opencode、openclaw、deepseek-harness、zcode、workbuddy、pi，或 all |

**示例**：移除指定 Agent 上注册的 MCP 服务

<a id="code-block-36"></a>

```bash
bl mcp disconnect --server TextGenerateImage --agent cursor
```

-   如果注册项在 connect 后被修改，CLI 会保留该配置并报告冲突。

<a id="技能管理"></a>

## 技能管理

在各功能页也可查看对应用法，见 [Skill](../../../application-user-guide/agent-store/skill/introduction-to-skill.md)。

-   默认情况下，`bl skill init`、`bl skill add` 和 `bl skill update` 会把 Skill 安装到 `~/.bailian/skills`，并链接到检测到的每个编程 Agent；执行 `bl config set --key skill_fanout --value false` 后只安装到 `~/.bailian/skills`，不链接 Agent。显式指定 `--agent <id>` 时仍会安装到该 Agent。
-   advisor 的文档 wiki 静默同步只更新 `~/.bailian/skills` 副本；需要链接到 Agent 时显式运行 `bl skill add --name bailian-docs-llm-wiki`。
-   官方 Skill 按任务索引命令手册与场景指南：`bailian-eval` 覆盖模型评测，`bailian-ops` 覆盖监控、日志、告警、限流、诊断与工单。eval、monitor、log、alert、doctor、ticket、quota 手册归入新 Skill，cmodel 手册归入 `bailian-finetune`；已安装 Skill 用 `bl skill update --source oss` 刷新。
-   任务缺少领域 Skill 时，Agent 先征得同意，再用 `bl skill add --name <skill> --agent <agent-id> --scope <scope>` 只安装所需 Skill；跳过安装时用 `bl ... --help` 继续。首次使用每个官方 Skill 时单独比对版本，更新前先询问，更新后复核。
-   千问办公（QwenWork）使用 `~/.qwenworkcn/skills`；用 `bl skill add --name bailian-protocol,bailian-gen --agent qwenwork` 可只安装到千问办公。自动分发时，CLI 保留千问办公独立安装的同名 Skill 并提示 `QWENWORK_SKILL_PRESERVED`。

> **说明**
>
> 已安装的 `bailian-gen` Skill 遇到 `AccessDenied.Unpurchased` 时，会在回复中给出[模型开通管理](https://bailian.console.aliyun.com/cn-beijing/settings/model-service-manage)链接，并等待确认模型已开通后再重试，不会自行更换模型或生成替代方案。

<a id="bl-skill-init"></a>

### bl skill init

安装全部 bailian-\* Skill（用于新环境的一次性初始化）。无需鉴权。

**语法**

<a id="code-block-37"></a>

```bash
bl skill init
```

该命令仅支持全局参数。

-   获取 Registry 索引并安装名称以 `bailian-` 开头的全部 Skill。
-   等价于：`bl skill add --all`（筛选为 `bailian-*` Skill）。
-   默认安装到 `~/.bailian/skills` 并链接到检测到的每个编程 Agent；`skill_fanout` 为 `false` 时只保留在 `~/.bailian/skills`。

<a id="bl-skill-add"></a>

### bl skill add

将百炼 Skill Registry 中的 Skill 安装到本地 Agent。默认会开通所需的未启用 MCP 服务，可能产生费用。

**语法**

<a id="code-block-38"></a>

```bash
bl skill add (--all | --name <name,...> | --code <code,...>) [--agent <agent|all>] [--scope user|project] [--skill-version <version>] [--with-mcp <bool>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--all` | switch | 否 | 安装公共 OSS Registry 中的全部 Skill |
| `--name <name,...>` | string | 否 | 公共 OSS Registry 中的 Skill 名称，以逗号分隔 |
| `--code <code,...>` | string | 否 | 由 `bl skill search --source store` 返回的 Skill Code，以逗号分隔 |
| `--source <oss\|store>` | string | 否 | Skill 目录来源：store 为北京工作空间端点的 Skill OpenAPI，oss 为公共注册表；国际站仅支持 oss |
| `--agent <agent>` | string | 否 | 目标 Agent ID，或 all |
| `--scope <user\|project>` | string | 否 | 安装范围（默认 user） |
| `--skill-version <version>` | string | 否 | 安装并固定此版本 |
| `--with-mcp <bool>` | boolean | 否 | 读取 SKILL.md 旁的 mcp-config.json 并激活未启用的依赖服务（默认 true）。设为 false 时仅安装 Skill。 |

**示例**：安装 Skill Registry 中的全部技能到本地

<a id="code-block-39"></a>

```bash
bl skill add --all
```

-   国际站执行 `--name` 或 `--all` 时仅安装公共 OSS Skill，不检查或开通 MCP 依赖；可用 `--with-mcp false` 抑制警告。
-   使用 `--dry-run` 可预览所选版本与开通的 MCP 服务。安装会开通未启用的依赖并可能产生费用；公共 OSS 包无需 API Key 即可安装，检查其声明的 MCP 服务需要百炼 API Key。
-   显式指定 `--agent <agent>` 时始终安装到该 Agent，不受 `skill_fanout` 开关影响。

<a id="bl-skill-get"></a>

### bl skill get

从公共 Registry 或 OpenAPI 获取 Skill 详情、已安装版本和路径。按来源需要 API Key 鉴权。

**语法**

<a id="code-block-40"></a>

```bash
bl skill get (--name <name> | --code <code>) [--with-mcp <bool>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--with-mcp <bool>` | boolean | 否 | 从最新版本包中读取声明的 MCP 服务器 Code（默认 true；清单缺失时为 null） |
| `--name <name>` | string | 否 | 公共 OSS Registry 中的 Skill 名称 |
| `--code <code>` | string | 否 | 由 `bl skill search` 返回的 OpenAPI skill\_code |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |

**示例**：查看公共 Registry 中的 Skill 详情

<a id="code-block-41"></a>

```bash
bl skill get --name bailian-cli
```

**示例**：查看云端 Skill 详情并关闭 MCP 声明读取

<a id="code-block-42"></a>

```bash
bl skill get --code skill_example --with-mcp false
```

<a id="bl-skill-search"></a>

### bl skill search

搜索工作空间或公共 OSS Registry 中的 Skill 并显示本地安装状态。按来源需要 API Key 鉴权。

**语法**

<a id="code-block-43"></a>

```bash
bl skill search [--source oss|store] [--keyword <text>] [--type official|private] [--page <n>] [--page-size <n>] [--limit <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--source <oss\|store>` | string | 否 | Skill 目录来源：store 为北京工作空间端点的 Skill OpenAPI，oss 为公共注册表；国际站仅支持 oss |
| `--keyword <text>` | string | 否 | 按 Skill 名称和描述搜索 |
| `--type <type>` | string | 否 | 按 Skill 类型筛选（不区分大小写）；私有 Skill 仅来自 store |
| `--page <n>` | number | 否 | 起始页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页结果数（1–100，默认：30） |
| `--limit <n>` | number | 否 | 跨页最大结果数（默认一页） |

**示例**：搜索官方 Skill

<a id="code-block-44"></a>

```bash
bl skill search --keyword pdf --type official
```

**示例**：搜索公共 OSS Registry 中的 Skill

<a id="code-block-45"></a>

```bash
bl skill search --source oss --keyword bailian
```

-   使用 `--source store` 搜索时，需使用工作空间端点和百炼 API Key；国际站默认使用公共 OSS Registry。OSS 结果请用 `skill_name` 配合 `--name` 获取或安装。
-   `page_start` 和 `page_end` 标识 10000 条记录窗口内请求的页；`installations` 列出已管理、缺失和未跟踪的位置。

<a id="bl-skill-list"></a>

### bl skill list

列出 Registry Skill，并与本地安装结果比较。北京默认合并 store 与 OSS 结果，国际站默认使用公共 OSS Registry。

**语法**

<a id="code-block-46"></a>

```bash
bl skill list [--source oss|store] [--name <name,...> | --code <code,...>] [--agent <agent|all>] [--scope user|project] [--status <s,...>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--source <oss\|store>` | string | 否 | Skill 目录来源：store 为北京工作空间端点的 Skill OpenAPI，oss 为公共注册表；国际站仅支持 oss |
| `--name <name,...>` | string | 否 | 公共 OSS Registry 中的 Skill 名称，以逗号分隔 |
| `--code <code,...>` | string | 否 | 由 `bl skill search --source store` 返回的 Skill Code，以逗号分隔 |
| `--agent <agent>` | string | 否 | 目标 Agent ID，或 all |
| `--scope <user\|project>` | string | 否 | 安装范围（默认 user） |
| `--status <s,...>` | string | 否 | 按安装状态筛选，以逗号分隔 |

**示例**：输出 JSON 格式的技能列表信息

<a id="code-block-47"></a>

```bash
bl skill list --output json
```

**示例**：以文本表格查看已安装和有更新的 Skill

<a id="code-block-48"></a>

```bash
bl skill list --status installed,outdated --output text
```

**示例**：仅列出 Skill OpenAPI 中的 Skill

<a id="code-block-49"></a>

```bash
bl skill list --source store
```

-   北京默认合并 store 与 OSS 结果：同名 Skill 保留独立行和安装状态，未跟踪路径只显示一次并标记为 `local`；仅查 OpenAPI 用 `--source store` 或 `--code`，仅查 OSS 用 `--source oss` 或 `--name`。
-   北京下 `--workspace-id` 选择 Skill API 使用的工作空间，即使配置了公共 DashScope 地址；国际站默认使用公共 OSS Registry。
-   JSON 输出中 `source` 值为 `store` 或 `oss`（原 `cloud`）；合并时 `registries.store` 与 `registries.oss` 分别给出两个目录的地址；`--status installed,outdated --output text` 的 `SOURCE` 列显示来源。
-   STATUS：installed | outdated | not-installed | missing（Lock 中存在但目录已删除）| untracked（本地文件但无 Lock 记录）
-   原有 OSS 脚本请改用 `bl skill list --source oss`。

<a id="bl-skill-update"></a>

### bl skill update

将已安装的 Skill 从其原始来源更新到最新版本。按来源需要 API Key 鉴权。

**语法**

<a id="code-block-50"></a>

```bash
bl skill update [--name <name,...> | --code <code,...> | --all] [--source oss|store] [--agent <agent|all>] [--scope user|project] [--diff]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--all` | switch | 否 | 更新当前范围内全部已安装的 Skill（默认） |
| `--name <name,...>` | string | 否 | 要更新的公共 OSS Skill 名称，以逗号分隔 |
| `--code <code,...>` | string | 否 | 要更新的 Skill Code（由 `bl skill search --source store` 返回），以逗号分隔 |
| `--source <oss\|store>` | string | 否 | Skill 目录来源：store 为北京工作空间端点的 Skill OpenAPI，oss 为公共注册表；国际站仅支持 oss |
| `--agent <agent>` | string | 否 | 目标 Agent ID，或 all |
| `--scope <user\|project>` | string | 否 | 安装范围（默认 user） |
| `--diff` | switch | 否 | 显示变更文件，或在预览中显示待下载内容 |

**示例**：更新全部已安装的技能至最新版本

<a id="code-block-51"></a>

```bash
bl skill update --all
```

**示例**：仅更新已安装的 OSS Skill

<a id="code-block-52"></a>

```bash
bl skill update --name all
```

-   文本输出列出每个上报 Agent 的状态、原因和安装路径；完整结构化报告请用 `--output json`。
-   默认与 `--all` 在北京同时更新 store 与 OSS Skill，存在 store 安装时需要 API Key；国际站仅更新 OSS Skill。仅更新 OSS 用 `--name all` 或 `--source oss`，仅更新 store 用 `--source store`。
-   其他 Skill 命令会从所选来源检查未固定版本的安装是否有更新，并在 stderr 提示可用更新；移除命令离线使用缓存的检查结果。
-   遵循 `skill_fanout` 开关：设为 `false` 时只更新 `~/.bailian/skills` 副本，不链接编程 Agent。

<a id="bl-skill-remove"></a>

### bl skill remove

移除本地已安装的 Skill（不修改 Registry）。无需鉴权。

**语法**

<a id="code-block-53"></a>

```bash
bl skill remove (--name <all|name,...> | --code <code,...>) [--source oss|store] [--agent <agent|all>] [--scope user|project]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <all\|name,...>` | string | 否 | 要移除的 Skill：all 或以逗号分隔的 Skill 名称 |
| `--code <code,...>` | string | 否 | 要移除的 Skill Code（由 `bl skill search --source store` 返回），以逗号分隔 |
| `--source <oss\|store>` | string | 否 | Skill 目录来源：store 为北京工作空间端点的 Skill OpenAPI，oss 为公共注册表；国际站仅支持 oss |
| `--agent <agent>` | string | 否 | 目标 Agent ID，或 all |
| `--scope <user\|project>` | string | 否 | 安装范围（默认 user） |

**示例**：移除本地指定名称的技能

<a id="code-block-54"></a>

```bash
bl skill remove --name spark-video
```

**示例**：移除本地全部技能

<a id="code-block-55"></a>

```bash
bl skill remove --name all
```
