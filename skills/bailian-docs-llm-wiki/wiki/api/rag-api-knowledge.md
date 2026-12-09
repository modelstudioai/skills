# rag api knowledge

百炼平台的知识检索与问答 API 属于 DashScope 应用网关体系，提供两个核心接口：**知识检索**（跨知识库联合语义检索）和**知识问答**（基于知识库的流式智能问答）。两者均通过 HTTP REST 调用，使用 API Key Bearer 鉴权，适用于需要 RAG 能力的开发者集成场景。

## 接口概览

| 接口 | 路径 | 用途 |
| --- | --- | --- |
| [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) | `POST /api/v1/indices/knowledge/search` | 跨多个知识库执行联合语义检索，返回按相关性排序的切片 |
| [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) | `POST /api/v2/apps/knowledge/chat` | 基于知识库的智能问答，SSE 流式输出规划→工具调用→生成三阶段 |

详细接口列表与鉴权说明见 [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

## 鉴权与 Base URL

所有请求须携带：

```
Authorization: Bearer <API-Key>
Host: {workspaceId}.cn-beijing.maas.aliyuncs.com
```

- **API Key**：在控制台 [API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key) 获取。
- **workspaceId**：业务空间 ID，在控制台[业务空间管理](https://bailian.console.aliyun.com/cn-beijing?tab=globalset#/efm/business_management)获取。

## 前置条件

- **知识检索**：须在控制台创建并发布知识检索服务，获取 `agent_id`。检索策略（多库权重、混排模型等）预先配置在服务实例中，调用方只传检索意图。
- **知识问答**：须在控制台创建并发布知识问答服务，获取 `agent_id`。未发布时返回 Agent 未发布错误。

## 关键参数

### 知识检索请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `agent_id` | string | 是 | 已发布的知识检索服务 ID |
| `query` | string | 条件必填 | 文本检索意图，与 `images` 至少传一个 |
| `images` | array\<string\> | 条件必填 | 图片 URL 数组，支持多模态检索 |
| `kb_search_configs` | array\<object\> | 否 | 按知识库设置过滤条件，每个元素含 `id`（知识库 ID）和 `search_filters` |

`search_filters` 支持三种过滤维度：`doc_id`（文档 ID）、`tags`（标签）、自定义 meta 字段（支持 `gte`/`lte`/`like` 等操作符及嵌套 OR 分组）。非结构化知识库仅允许 `tags` 和 `meta` 两种 key。

### 知识问答请求参数

请求体分 `input` / `parameters` / `stream` 三部分：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `input.messages` | array\<object\> | 是 | 对话消息列表，含 `role`（user/assistant）和 `content` |
| `parameters.agent_options.agent_id` | string | 是 | 问答服务应用 ID |
| `parameters.agent_options.session_files` | array\<string\> | 否 | 临时文件 ID 列表，最多 10 个 |
| `parameters.agent_options.enable_cache_control` | boolean | 否 | 开启显式上下文缓存，默认 false |
| `parameters.agent_options.kb_search_configs` | array\<object\> | 否 | 按知识库设置标签过滤 |
| `stream` | boolean | 是 | **必须为 true**，当前仅支持流式响应 |

> **注意**：知识问答接口不保存对话状态，每次请求需传入完整 `messages` 历史。建议限制历史长度（如最近 10 轮），避免超出模型上下文窗口。

## 知识问答的执行阶段与工具

问答接口通过 SSE 流式输出，依次经历三个阶段：

| 阶段 (group) | 步骤 (step) | 说明 |
| --- | --- | --- |
| planning | planning | 规划中，content 为规划文本流 |
| planning | tool_calling | 工具调用，抛出 `tool_calls` 及工具返回结果 |
| generating | generating | 最终回答文本流，尾包 `finish_reason` 为 `stop` |

可用工具包括：

| 工具名 | 功能 |
| --- | --- |
| `semantic_search` | 知识库语义搜索 |
| `obtain_file` | 获取文件完整内容 |
| `execute_sql` | NL2SQL 查询（结构化知识库） |
| `section_browse` | 章节预览（前 300 字） |
| `section_peruse` | 章节精读（完整内容） |

工具返回结果位于 `tool_return` 帧的 `additional_kwargs.extra_json.docs` 中。一次请求可串联多个工具调用。

## 上下文缓存

知识问答支持隐式和显式两种 KV Cache 模式，同一请求只生效一种：

| 对比项 | 隐式缓存 | 显式缓存 |
| --- | --- | --- |
| 启用方式 | 模型支持则默认生效 | `enable_cache_control: true` |
| 命中确定性 | 不确定 | 前缀一致即命中 |
| 创建计费 | 输入单价 100% | 输入单价 125% |
| 命中计费 | 输入单价 20% | 输入单价 10% |
| 有效期 | 系统定期清理 | 5 分钟，命中后重置 |
| 最小长度 | 1024 Token | 1024 Token |

**推荐开启显式缓存的场景**：单请求内多次检索与思考（收益最稳定）、多轮连续对话、长 System Prompt / 大表结构、对延迟敏感的业务。

**不建议开启的场景**：一次性短问答、前缀不足 1024 Token、请求间隔超 5 分钟的低频调用。

> **注意**：qwen3.6-plus 不支持隐式缓存，若服务运行在该模型上且未开启 `enable_cache_control`，将完全没有缓存生效（`cached_tokens` 始终为 0）。其他模型不开启时仍有隐式缓存兜底。

## 知识检索响应结构

响应以 `success` 字段判断成功与否：

```json
{
  "success": true,
  "request_id": "xxx",
  "data": {
    "total": 5,
    "cost_time": 120,
    "nodes": [
      {
        "score": 0.92,
        "text": "文档名: xxx\n标题: xxx\n正文: ...",
        "metadata": {
          "doc_id": "file_abc",
          "doc_name": "产品手册.pdf",
          "pipeline_id": "kb_001",
          "content": "切片正文..."
        }
      }
    ]
  }
}
```

`metadata` 中以 `_` 开头的字段为内部打分字段，版本间可能变化，不要写入业务逻辑。

## Wiki 检索

知识库开启 Wiki 后，系统自动创建 Wiki 检索服务。使用同一 `/api/v1/indices/knowledge/search` 接口，但 `agent_id` 须为 Wiki 类型的检索服务 ID。

与向量检索的差异：
- `query` 必填，不支持空串
- 不支持 `doc_id`、`tags` 过滤；`search_filters` 仅支持 `page_type`、`folder_id`、`category_path`
- 返回 `metadata.source_type` 为 `WIKI_PAGE`，`text` 由标题和摘要组成，不保证完整正文

## 限流规则

按实例绑定的知识库（pipeline）维度限流，绑定多个知识库时取最低并发能力：

| 知识库版本 | 限流 |
| --- | --- |
| 标准版 | 1 QPS（每 10 秒最多 10 次请求） |
| 旗舰版 | 按 RCU 配置，1 RCU = 50 QPS |

触发限流返回 HTTP 429，错误码 `THROTTLING.pipelineQPSLimit`。

## 常见错误与注意事项

| 错误码 | 场景 |
| --- | --- |
| `InvalidParameter` | 参数缺失或无效（agent_id/query 缺失、kb_id 未绑定、filters 超限等） |
| `InvalidApiKey` | API Key 无效或缺失 |
| `RagAgentGroupNotExist` | agent_id 不存在或误传了知识库 ID |
| `WikiNotEnabled` | 绑定的知识库未开启 Wiki |
| `ParamValue.Error` | 知识问答中 kb_search_configs 的 id 未绑定到当前服务 |

**开发要点**：
1. `agent_id` 是服务 ID，不是知识库 ID（`pipeline_id`），混淆会报 `RagAgentGroupNotExist`。
2. 知识检索的 `search_filters` 在线条件与服务预设条件按 AND 关系合并，不会替换。
3. 知识问答的 `search_filters` 必须放在 `kb_search_configs` 元素内，顶层传入会被忽略。
4. 非结构化知识库的 `tags` 值必须为数组，传标量可能返回空结果且不报错。
5. 知识检索响应始终校验 `success` 字段，而非仅依赖 HTTP 状态码。

## 来源文档

- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)


