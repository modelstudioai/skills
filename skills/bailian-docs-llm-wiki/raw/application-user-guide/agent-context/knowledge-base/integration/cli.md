---
source_url: https://help.aliyun.com/zh/model-studio/rag/cli
---

# 使用 CLI 调用检索和问答服务

在终端调用已发布的检索或问答服务。

阿里云百炼 CLI（`bailian-cli`）把知识库检索与问答封装为命令，便于在终端或 Agent 中调度。

此处的 CLI 命令适用于 aliyun.com 账号。在[**服务渠道**](https://bailian.console.aliyun.com/cn-beijing/rag/channel)查看安装命令。只有知识库 ID 时可[通过 HTTP 直接检索](../../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md)。

<a id="命令"></a>

<a id="h-ragcli-commands"></a>

## 命令

| 能力 | 命令 | 说明 | 常用参数 |
| --- | --- | --- | --- |
| 语义检索 | `bl knowledge search` | 调用检索服务进行语义检索 | `--query` 查询内容、`--agent-id` 检索服务 ID |
| RAG 问答 | `bl knowledge chat` | 调用问答服务进行 RAG 问答，支持流式输出 | `--message` 消息内容、`--agent-id` 问答服务 ID |

需要初始化知识库或同步本地目录时，使用 `bl knowledge init`、`bl knowledge doc sync` 或 `bl knowledge doc import`；完整参数见 [Knowledge（原 RAG） 命令参考](../../../../cli/capabilities/agent-infrastructure/rag.md)。

<a id="示例"></a>

<a id="h-ragcli-examples"></a>

## 示例

下方先使用检索服务。需要问答时，请另外[发布问答服务](../service/rag-knowledge-qa.md)并复制其 ID。

<a id="前置条件"></a>

<a id="h-ragchannels-cli-prereq"></a>

### 前置条件

-   按[安装指南](../../../../cli/getting-started/installation.md)安装百炼 CLI。使用 npm 安装时，需 Node.js 18.17.0 或更高版本。
-   已创建至少一个知识库，且包含已解析完成的文档
-   已获取 [API Key](../../../../application-api-reference/rag-api/rag-api-authentication.md)

<a id="上手步骤"></a>

<a id="h-ragchannels-cli-steps"></a>

### 上手步骤

1.  **设置 API Key**
    
    将 API Key 存为环境变量，后续命令会自动读取：
    
    <a id="code-block"></a>
    
    ```bash
    export DASHSCOPE_API_KEY="YOUR_API_KEY"
    ```
    
2.  **获取知识检索服务 ID**
    
    在控制台 [**Agent → Knowledge → 知识检索**](https://bailian.console.aliyun.com/cn-beijing/rag/retrieval/list) 页面，创建并发布知识检索服务，复制页面上的服务 ID（如 `YOUR_SERVICE_ID`），并确认所属业务空间 ID（如 `YOUR_WORKSPACE_ID`）。
    
3.  **运行第一次检索**
    
    使用 `bl knowledge search` 调用已发布的知识检索服务：
    
    <a id="code-block-2"></a>
    
    ```bash
    bl knowledge search \
      --agent-id "YOUR_SERVICE_ID" \
      --workspace-id "YOUR_WORKSPACE_ID" \
      --query "你的问题"
    ```
    
    命令会输出检索到的文档切片及相关性分数。
    

<a id="策略配置与在线过滤"></a>

<a id="h-ragchannels-cli-rerank"></a>

## 策略配置与在线过滤

阿里云百炼 CLI 2.5.0 起已移除旧的 `bl knowledge retrieve` 命令。多库权重、路由和重排序等策略由 `--agent-id` 对应的知识检索服务配置驱动；如需在单次调用中追加文档/标签过滤条件，可通过 `--kb-search-configs-file` 传入 JSON 配置文件：

<a id="code-block-3"></a>

```bash
bl knowledge search \
  --agent-id "YOUR_SERVICE_ID" \
  --workspace-id "YOUR_WORKSPACE_ID" \
  --query "阿里云百炼" \
  --kb-search-configs-file ./kb-search-configs.json
```

完整命令与参数说明见[百炼 CLI Knowledge 命令参考](../../../../cli/capabilities/agent-infrastructure/rag.md)。

<a id="核对参数"></a>

<a id="h-ragchannels-cli-params"></a>

## 核对参数

用 `bl knowledge search --help` 核对当前版本的检索参数。`--agent-id` 指定已发布的检索服务，`--workspace-id` 指定业务空间。问答使用[问答服务](../service/rag-knowledge-qa.md)的 ID。

<a id="用问答服务验证回答"></a>

<a id="chat-example"></a>

## 用问答服务验证回答

把占位值换成问答服务 ID 和所属业务空间 ID。

<a id="code-block-4"></a>

```bash
bl knowledge chat --message "如何配置切片策略？" --agent-id "YOUR_QA_SERVICE_ID" --workspace-id "YOUR_WORKSPACE_ID"
```

将返回的答案与原文核对。参数说明见 `bl knowledge chat --help`。要让智能体直接使用这些能力，请[安装 Skill](agent-cli.md)。
