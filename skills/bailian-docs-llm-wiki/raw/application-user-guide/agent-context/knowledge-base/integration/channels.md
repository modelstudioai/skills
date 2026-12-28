---
source_url: https://help.aliyun.com/zh/model-studio/rag/channels
---

# 通过 MCP 或百炼应用访问知识库

将知识库接入 MCP 客户端、智能体或工作流，并区分文件工具与正文检索。

知识检索和问答服务发布后，可以通过多种渠道接入到你的应用中。在控制台 [**应用集成 → 服务渠道**](https://bailian.console.aliyun.com/cn-beijing/rag/channel) 页面，可以查看各渠道的接入信息和示例代码。

<a id="接入方式对比"></a>

<a id="h-ragchannels-compare"></a>

## 接入方式对比

[选择集成方式](../integration.md)。使用 MCP 客户端时，先[配置 MCP Server](#h-ragchannels-mcp)。百炼应用可[绑定知识库](#h-ragchannels-agent)或[调用文件工具](#h3-file-tools)。

<a id="rest-api"></a>

<a id="h-ragchannels-api"></a>

## REST API

用同一业务空间的 ID 构造请求域名，用 API Key 鉴权。[运行完整示例](rag-knowledge-base-api-guide.md)，或按调用目标选择[单库直检](../../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md)、[检索服务](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md)和[问答服务](../../../../application-api-reference/rag-api/knowledge/knowledgechat.md)。

<a id="mcp-server"></a>

<a id="h-ragchannels-mcp"></a>

## MCP Server

MCP（Model Context Protocol）是一种开放协议，让 AI 编码助手和 Agent 框架直接调用外部工具。接入 Knowledge（原 RAG） MCP Server 后，你的 AI 助手可以在对话中检索知识库内容。

<a id="前置条件"></a>

<a id="h-ragchannels-mcp-prereq"></a>

### 前置条件

-   已创建至少一个知识库，且包含已解析完成的文档
-   已获取 [API Key](../../../../application-api-reference/rag-api/rag-api-authentication.md)
-   已安装支持 MCP 协议的客户端（Qoder、Claude Code、Codex 等）

<a id="接入步骤"></a>

<a id="h-ragchannels-mcp-steps"></a>

### 接入步骤

1.  **获取 API Key**
    
    在[控制台 API Key 页](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)创建 API Key。建议将 API Key 存为环境变量：
    
    <a id="code-block"></a>
    
    ```bash
    export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
    ```
    
2.  **在客户端中添加 MCP Server**
    
    根据你使用的客户端，选择对应的配置方式：
    
    <a id="sec-tabs"></a>
    
    <a id="qoder-qoderwork"></a>
    
    <a id="qoder-qoderwork-h4"></a>
    
    #### Qoder / QoderWork
    
    打开 MCP 配置文件，添加以下内容：
    
    <a id="code-block-2"></a>
    
    ```json
    {
      "mcpServers": {
        "rag_mcp": {
          "type": "streamableHttp",
          "url": "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/mcp",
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
    
    在终端中执行：
    
    <a id="code-block-3"></a>
    
    ```bash
    claude mcp add --transport http rag-mcp-server \
      https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/mcp \
      --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
    ```
    
    <a id="codex"></a>
    
    <a id="codex-h4"></a>
    
    #### Codex
    
    在 Codex 配置文件中添加：
    
    <a id="code-block-4"></a>
    
    ```toml
    [mcp_servers.rag_mcp_server]
    url = "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/mcp"
    http_headers = {
        "Authorization" = "Bearer ${DASHSCOPE_API_KEY}"
    }
    ```
    
    Codex 0.120.0 及以上版本支持。
    
3.  **验证连接**
    
    配置完成后，在客户端中尝试调用知识库。例如在 Claude Code 中输入：
    
    > 帮我在知识库里搜索"如何创建知识库"
    
    如果 AI 助手成功调用了 `Retrieve` 工具并返回检索结果，说明接入成功。
    

<a id="连接信息"></a>

<a id="h-ragchannels-mcp-conn"></a>

### 连接信息

| 项 | 值 |
| --- | --- |
| 端点 | `https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/mcp` |
| 协议版本 | MCP 2024-11-05 |
| 传输方式 | Streamable HTTP（POST + GET SSE） |
| 鉴权 | `Authorization: Bearer <API-Key>` |

<a id="提供的工具-tools"></a>

<a id="h-ragchannels-mcp-tools"></a>

### 提供的工具（Tools）

| 工具名 | 功能 | 说明 |
| --- | --- | --- |
| `Retrieve` | 检索知识库 | 从指定知识库检索相关切片，支持混合检索和 Rerank |
| `ListIndices` | 查询知识库列表 | 分页获取当前业务空间下的知识库列表 |

`Retrieve` 的参数：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `IndexId` | string | 是 | — | 知识库索引 ID |
| `Query` | string | 是 | — | 查询文本，不能为空 |
| `DenseSimilarityTopK` | integer | 否 | 100 | 语义检索召回数量，范围 0–200 |
| `SparseSimilarityTopK` | integer | 否 | 100 | 关键词检索召回数量，范围 0–200 |
| `EnableReranking` | boolean | 否 | true | 是否启用重排序 |
| `Rerank.ModelName` | string | 否 | 沿用知识库配置 | 文档搜索类知识库支持 qwen3.7-text-rerank、qwen3-rerank 或 qwen3-rerank-hybrid |

> **警告**
>
> `DenseSimilarityTopK` 和 `SparseSimilarityTopK` 之和必须大于或等于该知识库当前生效的最大召回数量（控制台范围 1–20，API 范围 1–200），且不超过 400。例如，知识库的最大召回数量为 5 时，可将 `DenseSimilarityTopK` 设为 5、`SparseSimilarityTopK` 设为 0。

> **说明**
>
> 当 `EnableReranking` 为 `true` 且 `Rerank` 为空或省略时，检索沿用知识库的排序配置（包含排序模型、最大召回数量以及范围 0–1 的相似度阈值）。若知识库设为**不使用模型**，则不会调用排序模型。在 `Rerank` 对象中传入 `RerankMode`、`RerankMinScore`、`RerankTopN` 或 `RerankInstruct` 会返回错误。

`ListIndices` 的参数：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `pageNumber` | integer | 否 | 1 | 页码，从 1 开始 |
| `pageSize` | integer | 否 | 10 | 每页数量 |
| `indexName` | string | 否 | — | 按知识库名称前缀过滤 |

`ListIndices` 会返回各知识库配置的排序模型名称，例如 qwen3.7-text-rerank。

**支持的客户端：**

-   Qoder / QoderWork
-   Claude Code
-   Codex（0.120.0+）
-   其他支持 MCP 协议的客户端

<a id="cli"></a>

<a id="h-ragchannels-cli"></a>

## CLI

已发布服务可通过 [百炼 CLI](cli.md) 调用。请准备对应的服务 ID 和业务空间 ID。

-   <a id="h-ragchannels-cli-prereq"></a>
    
    [准备环境](cli.md#h-ragchannels-cli-prereq)
-   <a id="h-ragchannels-cli-steps"></a>
    
    [首次检索](cli.md#h-ragchannels-cli-steps)
-   <a id="h-ragchannels-cli-rerank"></a>
    
    [按标签过滤](cli.md#h-ragchannels-cli-rerank)
-   <a id="h-ragchannels-cli-params"></a>
    
    [核对命令参数](cli.md#h-ragchannels-cli-params)

<a id="agent-skill"></a>

<a id="h-ragchannels-skill"></a>

## Agent Skill

在 Qoder / Claude Code 等 AI 编码工具中，把知识库作为技能包接入。安装地址为 `https://skills.aliyun.com/skills/alibabacloud-bailian-rag-knowledgebase`，可在控制台 [**服务渠道 → Agent Skill**](https://bailian.console.aliyun.com/cn-beijing/rag/channel) 页面获取。

按[安装与验证步骤](agent-cli.md)配置凭证，重启客户端后试问一个问题，核对结果中的库名和文档名。

<a id="阿里云百炼-agent"></a>

<a id="h-ragchannels-agent"></a>

## 阿里云百炼 Agent

KnowledgeStudio 知识库可作为外部能力接入阿里云百炼智能体应用，支持两种绑定方式：

<a id="方式一-agent-绑定-推荐"></a>

<a id="h-ragchannels-agent-bind"></a>

### 方式一：Agent 绑定（推荐）

适用于新版智能体应用（Agent 2.0）。知识库作为智能体的一项技能，由智能体自主规划何时调用，与 MCP 等其他工具统一调度。

1.  在阿里云百炼控制台创建应用 → 智能体应用 → Agent 2.0
2.  在“知识库”区域选择“外部知识库 → KnowledgeStudio”
3.  粘贴 API Key 与知识库 ID，发布后即可调用

<a id="方式二-workflow-绑定"></a>

<a id="h-ragchannels-agent-workflow"></a>

### 方式二：Workflow 绑定

适用于阿里云百炼工作流应用。将复杂任务拆分为有序节点（大模型节点、意图分类、结束节点等），KnowledgeStudio 可作为“知识库检索节点”被工作流调用。

1.  在阿里云百炼控制台创建应用 → 工作流应用
2.  在画布拖入“知识库检索”节点，选择“KnowledgeStudio”作为检索源
3.  连接开始节点 / 大模型节点 / 结束节点，发布为应用

<a id="选型建议"></a>

<a id="h-ragchannels-agent-select"></a>

### 选型建议

| 方式 | 适用场景 |
| --- | --- |
| Agent 绑定 | 任务不固定、需多步推理、需要智能体自主决策。例如企业智能问答、复杂研究任务 |
| Workflow 绑定 | 流程固定、需严格控制执行顺序。例如报告生成、客服分流、诊断辅助 |

> **重要**
>
> 如果你的应用使用 Dify / Coze 等第三方平台构建，参考[第三方平台接入](third-party.md)获取详细的配置指南。

<a id="使用文件数据集工具"></a>

<a id="h3-file-tools"></a>

## 使用文件数据集工具

这两个工具按标题或 ID 查找文件并返回下载链接。若应用需要根据正文生成带引用的回答，请改用[知识问答服务](../service/rag-knowledge-qa.md)。

文件数据集创建成功后，系统自动生成以下 2 个工具：

<table><thead><tr><th><p>工具名称</p></th><th><p>功能说明</p></th><th><p>参数</p></th></tr></thead><tbody><tr><td><p><code>searchFile</code></p></td><td><p>根据文件标题的关键词,查询文件列表,返回文件的下载链接。</p></td><td><ul><li><p><code>keyWord</code>（string,必填）:文件标题的关键词。</p></li><li><p><code>maxCount</code>（int,可选）:返回文件数量,默认值为5,最大值为10。</p></li></ul></td></tr><tr><td><p><code>getFile</code></p></td><td><p>根据文件ID,获取文件,返回文件的下载链接。</p></td><td><ul><li><p><code>fileId</code>（string,必填）:文件ID。</p></li></ul></td></tr></tbody></table>

<a id="在智能体中使用数据集"></a>

<a id="h2-use-in-agent"></a>

## 在智能体中使用数据集

智能体可以调用工具查询和引用外部数据。请根据智能体配置页面显示的入口进行操作。

-   如果**工具**区域显示 **Connector**，请参见[Connector 概览](../../overview.md)。
-   如果**技能**区域显示**数据连接器**，请按以下步骤添加工具。

1.  在智能体配置页面左侧，单击**技能**，找到**数据连接器**区域。
    
2.  单击**数据连接器**区域的**+**按钮，在弹出的**选择数据连接器**对话框中：
    
    1.  浏览或搜索目标数据集，支持按数据集类型筛选。
    2.  单击目标数据集的**添加**按钮。

-   添加后，数据集的工具会自动显示在配置列表中。您可以单击工具右侧的设置按钮调整参数。
-   **发布**智能体，即可在对话中自动调用这些工具。

<a id="在工作流中使用数据集"></a>

<a id="h2-use-in-workflow"></a>

## 在工作流中使用数据集

如果工作流的**工具**分类下显示**数据连接器**，您可以添加该节点来查询外部数据，并将结果传递给下游节点。

1.  在工作流画布配置页面，展开左侧**节点库**，在**工具**分类下找到**数据连接器**，将其拖拽到画布中。
    
2.  在弹出的**选择数据连接器**对话框中：
    
    -   浏览或搜索目标数据集，支持按数据集类型（文件、表格、MySQL、PostgreSQL、语雀、OSS）筛选。
    -   展开数据集，选择要使用的工具（如 `searchFile`、`getFile`），然后单击**确定**。
3.  配置节点输入：在节点配置面板的**输入**区域，为工具参数设置引用方式，将上游节点的输出或内置变量映射到工具所需的参数（如 `fileId`）。
    
4.  连接节点：将数据连接器节点与上下游节点通过连线连接，确保数据流向正确。
    
5.  节点输出为 `result` 对象，包含 `content`（`Array<Object>`，返回内容）和 `isError`（`Boolean`，是否发生错误）两个字段，供下游节点引用。
    

> **说明**
>
> 工作流中每个数据连接器节点只能关联一个工具。如需使用同一数据集的多个工具，请添加多个数据连接器节点。
