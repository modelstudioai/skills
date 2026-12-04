---
source_url: https://help.aliyun.com/zh/model-studio/cli/mcp-skill
---

# MCP & Skill

阿里云百炼 CLI 编排 MCP 服务与管理技能注册表的命令速查。

在终端编排 MCP 服务与管理技能注册表：列出已激活的 MCP 服务、查看服务详情与调用工具、把 MCP 服务注册进 Agent 原生配置，以及搜索、安装、更新与移除技能。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl mcp call --help`。本文命令明细以 bl 2.14.0 为基准核实。

<a id="mcp-编排"></a>

## MCP 编排

在各功能页也可查看对应用法，见 [MCP 服务](../../../application-user-guide/agent-store/model-context-protocol/mcp-introduction.md)。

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

<a id="bl-mcp-tools"></a>

### bl mcp tools

列出 MCP 服务器提供的工具（tools/list）。需要 API Key 鉴权。

**语法**

<a id="code-block-5"></a>

```bash
bl mcp tools --server <code> [--url <url>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--server <code>` | string | 是 | 来自 `mcp list` 的 Server Code（例如 market-cmapi00073529） |
| `--url <url>` | string | 否 | 覆盖 MCP Endpoint URL（非百炼）。先尝试 Streamable HTTP，再在同一 URL 上回退到传统 SSE。 |

**示例**：列出指定 MCP 服务器提供的工具

<a id="code-block-6"></a>

```bash
bl mcp tools --server market-cmapi00073529
```

<a id="bl-mcp-call"></a>

### bl mcp call

调用 MCP 服务器上的工具（tools/call）。需要 API Key 鉴权。

**语法**

<a id="code-block-7"></a>

```bash
bl mcp call --target <server.tool> [--arg k=v ...] [--json '{...}'] [--url <url>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--target <server.tool>` | string | 是 | 由点号连接的 Server Code 和工具名称，例如 market-cmapi00073529.SmartStockSelection |
| `--arg <kv>` | array | 否 | 工具参数（可重复）。值会优先按 JSON 解析，否则作为字符串。 |
| `--json <obj>` | string | 否 | 完整的 JSON 参数对象；与 --arg 合并（--arg 优先）。 |
| `--query <text>` | string | 否 | \--arg query=<text> 的快捷方式（与许多 DashScope MCP 工具一致）。 |
| `--url <url>` | string | 否 | 覆盖 MCP Endpoint URL（非百炼）。先尝试 Streamable HTTP，再在同一 URL 上回退到传统 SSE。 |

**示例**：调用指定 MCP 服务器上的工具并执行查询

<a id="code-block-8"></a>

```bash
bl mcp call --target market-cmapi00073529.SmartStockSelection --query "筛选 ROE 大于 15% 的消费股"
```

<a id="agent-原生注册"></a>

## Agent 原生注册

<a id="bl-mcp-connect"></a>

### bl mcp connect

将百炼 MCP 服务注册到 Agent 的原生配置中。需要 API Key 鉴权。默认会开通所需的未启用 MCP 服务，可能产生费用。

**语法**

<a id="code-block-9"></a>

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

<a id="code-block-10"></a>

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

<a id="code-block-11"></a>

```bash
bl mcp disconnect --server <code> --agent <agent|all>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--server <code>` | string | 是 | connect 时使用的百炼 MCP Server Code |
| `--agent <agent>` | string | 是 | 目标 Agent：codex、claude-code、cursor、qoder、qoderwork、qwenwork、qwen-code、gemini、opencode、openclaw、deepseek-harness、zcode、workbuddy、pi，或 all |

**示例**：移除指定 Agent 上注册的 MCP 服务

<a id="code-block-12"></a>

```bash
bl mcp disconnect --server TextGenerateImage --agent cursor
```

-   如果注册项在 connect 后被修改，CLI 会保留该配置并报告冲突。

<a id="技能管理"></a>

## 技能管理

在各功能页也可查看对应用法，见 [Skill](../../../application-user-guide/agent-store/skill/introduction-to-skill.md)。

<a id="bl-skill-init"></a>

### bl skill init

安装全部 bailian-\* Skill（用于新环境的一次性初始化）。无需鉴权。

**语法**

<a id="code-block-13"></a>

```bash
bl skill init
```

该命令仅支持全局参数。

-   获取 Registry 索引并安装名称以 `bailian-` 开头的所有 Skill。
-   等价于：`bl skill add --all`（筛选为 `bailian-*` Skill）。

<a id="bl-skill-add"></a>

### bl skill add

将百炼 Skill Registry 中的 Skill 安装到本地 Agent。默认会开通所需的未启用 MCP 服务，可能产生费用。

**语法**

<a id="code-block-14"></a>

```bash
bl skill add (--all | --name <name,...> | --code <code,...>) [--agent <agent|all>] [--scope user|project] [--skill-version <version>] [--with-mcp <bool>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--all` | switch | 否 | 安装公共 OSS Registry 中的全部 Skill |
| `--name <name,...>` | string | 否 | 公共 OSS Registry 中的 Skill 名称，以逗号分隔 |
| `--code <code,...>` | string | 否 | 云端 OpenAPI Skill Code（由 `bl skill search` 返回），以逗号分隔 |
| `--source <oss\|cloud>` | string | 否 | Skill 目录来源：oss 为公共注册表，cloud 为工作空间 OpenAPI |
| `--agent <agent>` | string | 否 | 目标 Agent ID，或 all |
| `--scope <user\|project>` | string | 否 | 安装范围（默认 user） |
| `--skill-version <version>` | string | 否 | 安装并固定此版本 |
| `--with-mcp <bool>` | boolean | 否 | 读取 SKILL.md 旁的 mcp-config.json 并激活未启用的依赖服务（默认 true）。设为 false 时仅安装 Skill。 |

**示例**：安装 Skill Registry 中的全部技能到本地

<a id="code-block-15"></a>

```bash
bl skill add --all
```

<a id="bl-skill-search"></a>

### bl skill search

搜索云端 Skill 并显示其本地安装状态。需要 API Key 鉴权。

**语法**

<a id="code-block-16"></a>

```bash
bl skill search [--keyword <text>] [--type official|private] [--page <n>] [--page-size <n>] [--limit <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--keyword <text>` | string | 否 | 按 Skill 名称和描述搜索 |
| `--type <type>` | string | 否 | 按来源筛选：official、private（默认两者） |
| `--page <n>` | number | 否 | 起始页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页结果数（1–100，默认：30） |
| `--limit <n>` | number | 否 | 跨页最大结果数（默认一页） |

**示例**：搜索官方 Skill

<a id="code-block-17"></a>

```bash
bl skill search --keyword pdf --type official
```

<a id="bl-skill-list"></a>

### bl skill list

列出 Registry Skill，并与本地安装结果比较。默认使用云端目录。

**语法**

<a id="code-block-18"></a>

```bash
bl skill list [--source oss|cloud] [--name <name,...>] [--code <code,...>] [--agent <agent|all>] [--scope user|project] [--status <s,...>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--source <oss\|cloud>` | string | 否 | Skill 目录来源：oss 为公共注册表，cloud 为工作空间 OpenAPI（默认 cloud） |
| `--name <name,...>` | string | 否 | 公共 OSS Registry 中的 Skill 名称，以逗号分隔 |
| `--code <code,...>` | string | 否 | 云端 OpenAPI Skill Code，以逗号分隔 |
| `--agent <agent>` | string | 否 | 目标 Agent ID，或 all |
| `--scope <user\|project>` | string | 否 | 安装范围（默认 user） |
| `--status <s,...>` | string | 否 | 按安装状态筛选，以逗号分隔 |

**示例**：输出 JSON 格式的技能列表信息

<a id="code-block-19"></a>

```bash
bl skill list --output json
```

-   STATUS：installed | outdated | not-installed | missing（Lock 中存在但目录已删除）| untracked（目录存在但未被管理）
-   原有 OSS 脚本请改用 `bl skill list --source oss`。

<a id="bl-skill-update"></a>

### bl skill update

将已安装的 Skill 更新到 Registry 最新版本。默认使用云端目录。

**语法**

<a id="code-block-20"></a>

```bash
bl skill update [--all] [--name <name,...>] [--code <code,...>] [--agent <agent|all>] [--scope user|project] [--diff]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--all` | switch | 否 | 更新当前范围内全部已安装的公共 OSS Skill |
| `--name <name,...>` | string | 否 | 要更新的公共 OSS Skill 名称，以逗号分隔 |
| `--code <code,...>` | string | 否 | 要更新的云端 Skill Code，以逗号分隔 |
| `--source <oss\|cloud>` | string | 否 | Skill 目录来源：oss 为公共注册表，cloud 为工作空间 OpenAPI |
| `--agent <agent>` | string | 否 | 目标 Agent ID，或 all |
| `--scope <user\|project>` | string | 否 | 安装范围（默认 user） |
| `--diff` | switch | 否 | 显示变更文件，或在预览中显示待下载内容 |

**示例**：更新全部已安装的技能至最新版本

<a id="code-block-21"></a>

```bash
bl skill update --all
```

-   未指定选择器时，更新当前范围内已安装的云端 Skill。原有 OSS 脚本请改用 `bl skill update --all`。

<a id="bl-skill-remove"></a>

### bl skill remove

移除本地已安装的 Skill（不修改 Registry）。无需鉴权。

**语法**

<a id="code-block-22"></a>

```bash
bl skill remove --name <all|name,...>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <all\|name,...>` | string | 是 | 要移除的 Skill：all 或以逗号分隔的 Skill 名称 |

**示例**：移除本地指定名称的技能

<a id="code-block-23"></a>

```bash
bl skill remove --name spark-video
```
