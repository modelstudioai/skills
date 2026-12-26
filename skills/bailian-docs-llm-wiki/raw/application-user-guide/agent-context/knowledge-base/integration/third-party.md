---
source_url: https://help.aliyun.com/zh/model-studio/rag/third-party
---

# 第三方平台接入

将 RAG 知识库接入 Dify、Coze、n8n、LangChain 等平台

先用[知识库 ID 直检](../../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md)或[检索服务 ID](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md)取得一条已知结果。接入第三方后使用同一问题，核对来源文档和切片。使用 MCP 时请准备[服务地址和认证信息](channels.md#h-ragchannels-mcp)。AgentScope 接入见[中间件示例](knowledge-as-memory.md)。

<a id="检查客户端接入方式"></a>

<a id="client-check"></a>

## 检查客户端接入方式

如果客户端只提供模型名称、API Key 和 OpenAI 兼容的 Base URL，请先确认它是否支持外部知识库、工具调用或 MCP。仅配置模型连接不会自动检索知识库。

-   支持 MCP 时，按[配置 MCP Server](channels.md#h-ragchannels-mcp)接入。
-   可以自定义 HTTP 请求时，在服务端[检索切片](../../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md)，再把相关片段作为上下文传给模型。
-   模型调用成功但检索失败时，先用[同一业务空间的凭证](../../../../application-api-reference/rag-api/rag-api-authentication.md)单独验证检索，再对比客户端的请求地址、请求头和响应中的错误码。

<a id="dify"></a>

<a id="h-ragthird-dify"></a>

## Dify

Dify 支持通过外部知识库（External Knowledge）接入。

1.  **获取 API 信息**
    
    在阿里云百炼控制台 [**服务渠道**](https://bailian.console.aliyun.com/cn-beijing/rag/channel) 页面，复制 Dash API 的 Endpoint 和 API Key。
    
2.  **配置 Dify**
    
    进入 Dify 的 **知识库** 设置，选择 **外部知识库**，填写：
    
    -   API Endpoint：DashScope 检索接口地址
    -   API Key：你的 DashScope API Key
    -   知识库 ID：目标知识库 ID
3.  **在工作流中使用**
    
    在 Dify 工作流或对话应用中，选择该外部知识库作为检索源。
    

<a id="coze"></a>

<a id="h-ragthird-coze"></a>

## Coze

Coze 支持通过 MCP 或自定义 API 插件接入。

**方式一：MCP 接入**

在 Coze 的 Bot 设置中添加 MCP 工具：

1.  选择 **添加 MCP 工具**
2.  填写 MCP Server URL 和认证信息（从控制台 [服务渠道](https://bailian.console.aliyun.com/cn-beijing/rag/channel) 页面获取）
3.  选择要暴露的检索 / 问答能力

**方式二：API 插件**

1.  在 Coze 中创建自定义插件
2.  配置 HTTP 请求指向 DashScope 检索接口
3.  直检时传入 `index_id`、`query` 和 `rerank_top_n`，将 `data.nodes` 映射为切片列表。调用检索服务时改用 `agent_id` 与 `query`。

<a id="n8n"></a>

<a id="h-ragthird-n8n"></a>

## n8n

n8n 可通过 HTTP Request 节点调用 Knowledge（原 RAG） 检索接口：

1.  添加 **HTTP Request** 节点
2.  方法选 POST，URL 填检索接口地址（见下方说明）
3.  在 Headers 中添加 `Authorization: Bearer <API-Key>`
4.  Body 填写检索参数

**两种接口可选：**

-   **知识搜索**（应用级，推荐）：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search`，参数为 `query` 和 `agent_id`，检索策略由知识检索服务配置驱动
-   **底层检索**：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve`，参数为 `index_id`、`query`、`rerank_top_n`，直接指定知识库 ID

<a id="langchain"></a>

<a id="h-ragthird-langchain"></a>

## LangChain

在 LangChain 中作为自定义 Retriever 使用：

<a id="code-block"></a>

```python
import requests

class DashScopeRetriever:
    def __init__(self, api_key, index_id):
        self.api_key = api_key
        self.index_id = index_id

    def get_relevant_documents(self, query):
        resp = requests.post(
            "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "index_id": self.index_id,
                "query": query,
                "rerank_top_n": 2,
            },
            timeout=45,
        )
        resp.raise_for_status()
        nodes = resp.json().get("data", {}).get("nodes", [])
        return [{"page_content": n["text"], "metadata": n.get("metadata", {})} for n in nodes]
```

> **说明**
>
> 以上代码为示例，实际使用时请添加错误处理和重试逻辑。

> **重要**
>
> 所有第三方接入的基础都是 DashScope API，完整接口文档见 [API 参考](../../../../application-api-reference/rag-api/rag-api-overview.md)。
