---
source_url: https://help.aliyun.com/zh/model-studio/parse/integration-overview
---

# 服务渠道

通过 REST API、CLI、Agent Skill 或 MCP Server 接入 ParseX，提交解析和字段抽取任务并查询结果。

<a id="接入方式对比"></a>

## 接入方式对比

| 渠道 | 类型 | 适用场景 | 说明 |
| --- | --- | --- | --- |
| **REST API** | REST | 自有后端服务 | DashScope HTTP 接口 |
| **CLI** | 命令行 | 本地调试 / 脚本 | `bailian-cli`，用 `bl parsex` 提交和查询任务 |
| **Agent Skill** | 技能包 | Qoder / Claude Code / Codex | 以技能包形式接入，AI 编码工具自动加载 |
| [**MCP Server**](#h-parsex-mcp-server) | Streamable HTTP | 支持 MCP 的 AI 助手 | 在对话中调用解析和字段抽取工具，查询任务结果 |

<a id="rest-api"></a>

## REST API

所有文档解析与信息抽取能力通过 DashScope API 提供，服务地址为：

<a id="code-block"></a>

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

鉴权方式使用百炼的 API-KEY：

<a id="code-block-2"></a>

```text
Authorization: Bearer <DASHSCOPE_API_KEY>
```

API Key 在[**控制台 API Key 页**](../../../model-api-reference/preparations/get-api-key.md)创建，系统根据 API Key 自动路由到对应业务空间

| 接口 | 方法 | 业务路径 | 用途 |
| --- | --- | --- | --- |
| 解析任务提交 | `POST` | `/api/v2/apps/parse-x/parse/submit` | 提交 Parse 任务 |
| 解析任务查询 | `POST` | `/api/v2/apps/parse-x/parse/result` | 查询 Parse 状态、结果或分片 |
| 抽取任务提交 | `POST` | `/api/v2/apps/parse-x/extract/submit` | 提交 Extract 任务 |
| 抽取任务查询 | `POST` | `/api/v2/apps/parse-x/extract/result` | 查询 Extract 状态与结果 |

完整接口列表见 [**API 参考**](../../../application-api-reference/api-overview.md)。

<a id="cli"></a>

## CLI

阿里云百炼 CLI 把 ParseX 的解析与字段抽取封装为命令。安装与鉴权见[安装与鉴权](../../../cli/getting-started/installation.md)，操作步骤和示例见[使用 CLI](integration-overview/cli.md)。

<a id="code-block-3"></a>

```bash
bl parsex parse submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --output-file-format markdown --output json
bl parsex parse result --workspace-id <workspace-id> --biz-id <parse-biz-id> --follow --output json
```

完整参数见 [ParseX 命令参考](../../../cli/capabilities/agent-infrastructure/parsex.md)。

<a id="agent-skill"></a>

## **Agent Skill**

> 在终端中执行命令安装，请确保已安装 [Node.js](https://nodejs.org/) (≥18) 和 [skills](https://www.npmjs.com/package/skills/v/1.5.12) (≥1.5.12)

支持Agent：qoder、qwen-code、claude-code、openclaw、codex、cursor、gemini-cli、github-copilot

项目安装：

<a id="code-block-4"></a>

```text
npx skills add https://github.com/aliyun/alibabacloud-aiops-skills --skill alibabacloud-parse-x
```

全局安装：

<a id="code-block-5"></a>

```text
npx skills add https://github.com/aliyun/alibabacloud-aiops-skills --skill alibabacloud-parse-x -g
```

详情见 [ParseX Skill](https://www.skills.sh/aliyun/alibabacloud-aiops-skills/alibabacloud-parse-x)。

<a id="mcp-server"></a>

<a id="h-parsex-mcp-server"></a>

## MCP Server

ParseX 提供基于 Streamable HTTP 的 MCP（模型上下文协议）服务。接入后，您可以在对话中让 AI 助手解析文档、抽取字段并查询结果。

<a id="配置客户端"></a>

### 配置客户端

1.  在华北2（北京）获取[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 和该业务空间的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。
2.  打开 [ParseX 服务渠道](https://bailian.console.aliyun.com/cn-beijing/parsex/service-channels)，单击 **MCP Server**，复制对应客户端的配置。也可以使用下方示例。
3.  将 URL 中的 `${workspaceId}` 整体替换为业务空间 ID。按客户端说明配置 API Key。请勿将包含实际 API Key 的配置提交到代码仓库。

<a id="sec-tabs"></a>

<a id="qoder-qoderwork"></a>

<a id="qoder-qoderwork-h4"></a>

#### Qoder / QoderWork

在 Qoder 的 MCP 设置中添加以下配置，将 `${DASHSCOPE_API_KEY}` 整体替换为实际 API Key。在 QoderWork 中手动添加连接器时，选择 **Streamable HTTP**，填写相同的服务名称、地址和 `Authorization` 请求头。

<a id="code-block-6"></a>

```json
{
  "mcpServers": {
    "parse-x-mcp-server": {
      "type": "streamableHttp",
      "url": "https://${workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/mcp",
      "headers": {
        "Authorization": "Bearer ${DASHSCOPE_API_KEY}"
      }
    }
  }
}
```

<a id="claude-code"></a>

<a id="claude-code-h4"></a>

#### Claude Code

在启动 Claude Code 前，将环境变量 `DASHSCOPE_API_KEY` 设为实际 API Key。例如，在 Bash 或 Zsh 中执行 `export DASHSCOPE_API_KEY="<API Key>"`。将以下配置添加到项目根目录的 `.mcp.json`，保留 `${DASHSCOPE_API_KEY}` 以引用该变量。

<a id="code-block-7"></a>

```json
{
  "mcpServers": {
    "parse-x-mcp-server": {
      "type": "http",
      "url": "https://${workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/mcp",
      "headers": {
        "Authorization": "Bearer ${DASHSCOPE_API_KEY}"
      }
    }
  }
}
```

<a id="codex"></a>

<a id="codex-h4"></a>

#### Codex

在启动 Codex 前，将环境变量 `DASHSCOPE_API_KEY` 设为实际 API Key。例如，在 Bash 或 Zsh 中执行 `export DASHSCOPE_API_KEY="<API Key>"`。在 `~/.codex/config.toml` 中添加以下配置，`bearer_token_env_var` 填写环境变量名。

<a id="code-block-8"></a>

```toml
[mcp_servers.parse-x-mcp-server]
url = "https://${workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/mcp"
bearer_token_env_var = "DASHSCOPE_API_KEY"
```

<a id="验证连接并调用工具"></a>

### 验证连接并调用工具

保存配置并连接到 `parse-x-mcp-server` 后，检查客户端的工具列表中是否包含以下四个工具。

| 工具 | 用途 |
| --- | --- |
| `submit_parse_task` | 提交文档或音视频解析任务，支持单文件和离线批量解析。 |
| `get_parse_result` | 使用解析任务的 `biz_id` 查询解析结果。 |
| `submit_extract_task` | 提交字段抽取任务，支持单文档、复用已有解析结果和离线批量抽取。 |
| `get_extract_result` | 使用抽取任务的 `biz_id` 查询抽取结果。 |

单文件任务通过 `file_url` 指定文件地址，提交后返回 `biz_id`。离线批量任务通过 `batch_job_url` 指定任务清单地址，提交后返回 `biz_id_list`。使用每个任务的 `biz_id` 分别查询结果。

例如，将 `<文件 URL>` 替换为 ParseX 可访问的 PDF 地址，然后向 AI 助手发送以下请求。

> 请用 ParseX 解析 `<文件 URL>`，根据返回的任务 ID 查询进度，完成后展示解析结果。

如需复用已有解析结果抽取字段，调用 `submit_extract_task` 时，将解析任务的 `biz_id` 传给 `parsed_file_biz_id`，并省略 `file_url`。如果同时传入 `file_url`，ParseX 会重新解析该 URL 指向的文档。
