# rag api knowledge

百炼平台的知识检索与问答 API 属于 DashScope 应用网关体系，提供两个核心接口：**知识检索**（跨知识库联合语义检索）和**知识问答**（基于知识库的流式智能问答）。两者均通过 HTTP REST 调用，使用 API Key Bearer 鉴权，适用于需要在应用中集成 RAG 能力的开发者。

## 接口概览

| 接口 | 路径 | 用途 |
| --- | --- | --- |
| [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) | `POST /api/v1/indices/knowledge/search` | 跨多个知识库执行联合语义检索，返回按相关性排序的切片 |
| [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) | `POST /api/v2/apps/knowledge/chat` | 基于知识库的智能问答，SSE 流式输出规划→工具调用→生成三阶段结果 |

> **注意**：这两个接口属于 DashScope 应用网关，与 OpenAPI 体系的 RPC 接口（如 `CreateIndex`、`ListIndices`、`Retrieve`）不同，不要混用鉴权方式和 Base URL。详见[知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

## 鉴权与 Base URL

所有请求须满足：

- **Base URL**：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，其中 `{workspaceId}` 为业务空间 ID
- **请求头**：`Authorization: Bearer <API-Key>`
- API Key 在控制台 [API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key) 获取，业务空间 ID 在[业务空间管理](https://bailian.console.aliyun.com/cn-beijing?tab=globalset#/efm/business_management)获取

## 前置条件

两个接口都要求先在控制台创建并发布对应的服务实例，获取 `agent_id`：

- **知识检索**：在[知识检索服务页面](https://bailian.console.aliyun.com/cn-beijing/rag/retrieval/list)创建并发布，检索策略（多库权重、知识路由、混排模型等）预先配置在服务实例中
- **知识问答**：在[知识问答服务页面](https://bailian.console.aliyun.com/cn-beijing/rag/qa/list)创建并发布

未发布时调用会返回 Agent 未发布错误。`agent_id` 是服务实例 ID，**不是**知识库 ID（`pipeline_id`），误传会报 `RagAgentGroupNotExist`。

## 关键参数

### 知识检索

调用方仅需传入检索意图和服务 ID，其余策略由服务端 `agent_config` 控制：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `agent_id` | string | 是 | 已发布的知识检索服务 ID |
| `query` | string | 条件必填 | 文本检索意图，与 `images` 至少传一个 |
| `images` | array\<string\> | 条件必填 | 图片 URL 数组（须公网可访问），支持多模态检索 |
| `kb_search_configs` | array\<object\> | 否 | 按知识库指定运行时过滤条件 |

`kb_search_configs` 支持三种过滤维度：
- **doc_id**：按文档 ID 过滤，支持多值 IN
- **tags**：按标签过滤
- **自定义 meta 字段**：支持操作符（`gte`/`lte`/`like`）和嵌套 OR 分组

在线传入的 `search_filters` 会追加到离线配置末尾（AND 关系），而非替换。

### 知识问答

请求体分为 `input`、`parameters`、`stream` 三部分：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `input.messages` | array\<object\> | 是 | 完整对话历史（平台不保存状态） |
| `parameters.agent_options.agent_id` | string | 是 | 已发布的问答服务 ID |
| `parameters.agent_options.session_files` | array\<string\> | 否 | 临时文件 ID，最多 10 个 |
| `parameters.agent_options.enable_cache_control` | boolean | 否 | 开启显式上下文缓存，默认 false |
| `parameters.agent_options.kb_search_configs` | array\<object\> | 否 | 按知识库设置标签过滤 |
| `stream` | boolean | 是 | **必须为 true**，当前仅支持流式响应 |

问答接口的工具调用阶段可使用以下工具：

| 工具名 | 功能 |
| --- | --- |
| `semantic_search` | 知识库语义搜索 |
| `obtain_file` | 获取文件完整内容 |
| `execute_sql` | NL2SQL 查询结构化知识库 |
| `section_browse` | 章节预览（前 300 字） |
| `section_peruse` | 章节精读（完整内容） |

## 使用示例

### 知识检索（向量检索）

```python
import os, requests

resp = requests.post(
    "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search",
    headers={
        "Authorization": f"Bearer {os.getenv('DASHSCOPE_API_KEY')}",
        "Content-Type": "application/json",
    },
    json={
        "agent_id": "aid-xxxxxxxxxxxxxxxx",
        "query": "推荐一件适合秋冬的运动夹克",
        "kb_search_configs": [
            {"id": "kb_product_001", "search_filters": [{"tags": ["秋冬", "运动"]}]}
        ],
    },
)
data = resp.json()
if data["success"]:
    for node in data["data"]["nodes"]:
        print(node["score"], node["text"][:100])
```

### 知识问答（流式）

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "input": {"messages": [{"role": "user", "content": "这几款酒的产区分别是什么？"}]},
    "parameters": {"agent_options": {"agent_id": "aid-xxxxxxxxxxxxxxxx"}},
    "stream": true
  }'
```

响应为 SSE 流，依次经历 `planning` → `tool_calling` → `generating` 三个阶段。通过 `message.extra.step` 判断当前步骤，`generation_end` 帧的 `finish_reason` 为 `stop` 表示结束。

## Wiki 检索

知识库开启 Wiki 后，系统自动创建 Wiki 检索服务。使用同一知识检索接口，但 `agent_id` 需换成 Wiki 类型的服务 ID。与向量检索的差异：

- `query` 必填，不支持空串
- 不支持 `doc_id`、`tags` 和自定义元数据过滤
- `search_filters` 仅支持 `page_type`、`folder_id`、`category_path`
- 返回的 `text` 由标题和摘要组成，不保证完整正文

## 上下文缓存

知识问答接口支持两种缓存模式（同一请求只生效一种）：

| | 隐式缓存 | 显式缓存 |
| --- | --- | --- |
| 启用方式 | 模型支持则默认生效 | `enable_cache_control: true` |
| 命中确定性 | 不确定 | 前缀一致即命中 |
| 创建计费 | 输入单价 100% | 输入单价 125% |
| 命中计费 | 输入单价 20% | 输入单价 10% |
| 有效期 | 系统定期清理 | 5 分钟，命中后重置 |
| 最小长度 | 1024 Token | 1024 Token |

> **注意**：qwen3.6-plus 不支持隐式缓存。运行在该模型上的服务若不开启 `enable_cache_control`，将完全没有缓存生效（`cached_tokens` 始终为 0）。其他模型（qwen3.8-max、qwen3.8-flash、qwen4-max、qwen3.7-plus）同时支持两种缓存。

**推荐开启显式缓存的场景**：单请求内多次检索与思考、多轮连续对话、长 System Prompt / 大表结构场景。

**不建议开启的场景**：一次性短问答、前缀不足 1024 Token、请求间隔超 5 分钟的低频调用。

## 限流规则

两个接口共享相同的限流机制：

- 按实例绑定的知识库（pipeline）维度限流
- 绑定多个知识库时取最低并发能力
- **标准版**：1 QPS（表现为每 10 秒最多 10 次请求）
- **旗舰版**：按 RCU 配置，1 RCU = 50 QPS
- 触发限流返回 HTTP 429，错误码 `THROTTLING.pipelineQPSLimit`

## 限制与注意事项

1. **成功判定**：知识检索以响应体的 `success` 字段为准，不要仅依赖 HTTP 状态码；排查问题时提供 `request_id`
2. **多轮对话**：知识问答平台不保存对话状态，每次请求需传入完整 `messages` 历史，建议限制最近 10 轮
3. **过滤条件约束**：
   - `search_filters` 总字节数不超过 80,000 bytes
   - 非结构化知识库仅允许 `tags` 和 `meta` 两种 key，数组长度不超过 1,000
   - 知识问答中每个知识库的 `search_filters` 最多 20 个过滤条件
   - 可过滤字段须在知识库入卷时声明于 `index_config.fields`，否则过滤不生效
4. **内部字段**：知识检索响应中以 `_` 开头的 metadata 字段为内部打分用，版本间可能变化，不要写进业务逻辑
5. **标签过滤语义**：同一条件中多个标签为 OR 关系，多个条件之间为 AND 关系。`tags` 值必须为数组，传标量可能静默返回空结果

## 来源文档

- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)


