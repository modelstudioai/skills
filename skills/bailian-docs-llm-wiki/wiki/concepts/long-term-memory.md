# 长期记忆（Memory）

长期记忆是百炼平台提供的跨会话持久化信息服务：从对话中自动抽取关键事实、可复用技能与用户画像并存储，在后续会话中按语义相似度检索召回并注入模型上下文。它以「记忆库」为存储容器，以 `user_id` 等维度做隔离，支持多应用共享同一份记忆。

## 核心概念

| 术语 | 说明 |
| --- | --- |
| 记忆库（Memory Library / Memory Store） | 记忆的存储容器，可被多个应用共享 |
| 记忆实体 | 隔离维度，通常为终端用户的 `user_id` |
| 记忆片段（MemoryNode / Memory） | 一条具体的记忆内容 |
| 记忆规则 | 定义抽取、存储与检索行为，决定抽取哪一类记忆 |
| Rerank | 对初步召回结果重排序，提升检索精度 |

### 三种记忆类型

- **事实记忆（observation）**：从对话中自动提取的关键事件与信息片段，适合动态事件信息。检索默认只覆盖这一类。
- **用户画像**：基于自定义模板 `profile_schema` 抽取的结构化属性，适合固定用户属性；写入时传入模板 ID 才触发抽取。
- **技能记忆（skill）**：从可复用轨迹中归纳的任务方法（名称、描述、内容），用于相似任务复用，可通过 `GetSkillExport` 导出。

> 部分早期概念文档只列出「事实记忆 + 用户画像」两类，功能页与控制台已包含技能记忆，以功能页为准。

### Pro / Lite 策略版本

- **Pro**：开启 Rerank，检索质量更高，适合准确性优先场景。
- **Lite**：跳过重排序，成本更低，适合高频调用。
- Add 的版本由事实记忆规则的 `plan_version` 决定（创建规则时选择）；Search 的版本由请求参数 `plan_version` 独立控制，不传默认 Pro。修改规则的 `plan_version` 仅影响新写入的记忆。

## 在百炼平台的不同使用场景

平台存在三套形态不同的记忆能力，接入前先确认目标：

| 场景 | 形态 | 入口 |
| --- | --- | --- |
| Agent 上下文 · 记忆库（推荐） | 语义抽取 + 向量检索的 REST API | 业务空间专属域名 `/api/v2/apps/memory/` |
| Managed Agents · Memory Store | 带路径的文件树存储，Agent 用文件工具读写 | `$AGENTSTUDIO_URL` 下的 `/memory_stores` |
| Flow Agent · 长期记忆（旧） | 记忆体 + 记忆片段，随应用调用引用 | 阿里云 OpenAPI `bailian.{regionId}.aliyuncs.com` |

### 1. Agent 上下文中的记忆库

Memory 是 Agent 上下文四大模块之一（Knowledge、Memory、Connector、ParseX）。分工上，Knowledge 面向静态领域知识，Memory 面向动态积累的用户与会话状态，两者互补而非替代。典型流程：写入 → 查看 → 检索，全程使用同一 `user_id`。

```bash
# 写入（自动抽取事实）
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"每天上午9点提醒我喝水"}],"user_id":"user_001"}'

# 语义检索
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/memory_nodes/search \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"我需要做什么？"}],"top_k":10,"min_score":0.3}'
```

接口分两组：记忆管理（`AddMemory`、`AddMemoryAsync`、`GetEvent`、`ListMemory`、`SearchMemory`、`GetMemoryNode`、`GetSkillExport`、`UpdateMemory`、`DeleteMemory`）与用户画像（`CreateProfileSchema`、`ListProfileSchemas`、`GetProfileSchema`、`UpdateProfileSchema`、`GetUserProfile`）。

### 2. Managed Agents 的 Memory Store

面向托管智能体的文件式记忆：创建会话时挂载记忆库，Agent 通过文件工具读写记忆文件，内容跨会话保留，每次写入生成不可变版本快照。三层资源：

| 资源 | type | ID 前缀 |
| --- | --- | --- |
| Memory Store | `memory_store` | `memstore_xxx` |
| Memory | `memory` | `mem_xxx` |
| Memory Version | `memory_version` | `memver_xxx` |

注意更新 Store / Memory、归档、擦除正文均使用 `POST`（含子路径），只有删除 Memory 用 `DELETE`。版本支持 `redact` 擦除正文，可用于合规清理。

### 3. Flow Agent 的长期记忆（旧）

先 `CreateMemory` 创建记忆体拿到 `memoryId`，调用智能体应用时传入该 ID，系统据对话记录自动生成 MemoryNode，也可 `CreateMemoryNode` 手动写入。**引用非自动**——不传 `memoryId` 则记忆不生效。该组接口属阿里云 OpenAPI，采用 AccessKey 签名（`ACS3-HMAC-SHA256`），不支持 `Authorization: Bearer`；RAM 权限点形如 `sfm:CreateMemory`、`sfm:ListMemoryNodes`。此组接口尚不支持通过 API 管理用户画像（需控制台操作），新项目建议优先评估新版记忆库。

### 4. 多模态交互与 CLI

- 多模态开发套件（WebSocket / AOQ / HTTP-SSE）将长期记忆作为配套 OpenAPI 提供，配合 `client_info.user_id` 标识终端用户，实现语音对话中的跨会话记忆。
- 百炼 CLI（`bl` / `bailian`）把 Memory 封装为结构化工具调用，供 Claude Code、Qwen Code 等 Agent 框架直接调度。

## 关键参数与配置

### 接入准备（新版记忆库）

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"  # SDK 用，末尾不带 /
pip install agentscope-runtime
```

- 先在控制台记忆库页面点击**立即开通**；API Key 必须属于同一业务空间。
- `{WorkspaceId}` 形如 `llm-xxxxxxxxxxxx`，在「业务空间管理」页复制 API Host 获取。
- 仅 HTTPS，UTF-8 JSON；写入/检索 `POST`，列表 `GET`，更新 `PATCH`，删除 `DELETE`。成功响应公共字段仅 `request_id`，失败含 `code`、`message`。
- SDK 未设置 `MEMORY_SERVICE_ENDPOINT` 时不会自动推导地址；`agentscope-runtime` 依赖 `mcp.server.fastmcp`，mcp 2.x 环境需 `pip install agentscope-runtime "mcp<2"`。

### 写入参数（AddMemory / AddMemoryAsync）

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `user_id` | 是 | 子用户 ID，记忆隔离主键 |
| `messages` / `custom_content` | 二选一 | 传 `custom_content` 直接保存原文，不再抽取 |
| `memory_library_id` | 否 | 不传使用默认记忆库 |
| `project_id` | 否 | 二级隔离；异步接口中与 `project_ids` 互斥 |
| `project_ids` | 否 | 仅异步接口，最多 5 个，不能与 `custom_content` 同传 |
| `profile_schema` | 否 | 画像模板 ID，传入才触发画像抽取 |

隔离层级：`user_id` → `memory_library_id` → `project_id`。`content` 支持 `text` / `image_url` 数组，但**仅具备多模态能力的项目会解析图片**。异步写入返回 `event_id`，用 `GetEvent` 查询进度。

### 检索与分页

- 检索：`messages`、`top_k`、`min_score`、`plan_version`（默认 Pro）。
- 列表分页：`page_num`（从 1 开始）、`page_size`（默认 10）。

### Memory Store 关键字段

- Store：`name`（1–255 字符，必填）、`description`、`metadata`、`archived_at`；列表支持 `include_archived`、`limit`（1–100，默认 20）、`page`。
- Memory：`path`（必须以 `/` 开头）、`content`（UTF-8，**最大 102400 bytes**）、`content_sha256`（条件更新的乐观锁）。
-

## 关联主题页

- [long term memory new](../api/long-term-memory-new.md)
- [agent context memory library overview](../guides/agent-context-memory-library-overview.md)
- [agent context](../guides/agent-context.md)
- [managed agents api memory store api](../api/managed-agents-api-memory-store-api.md)
- [flow agent api](../api/flow-agent-api.md)
- [agent development multimodal api references](../guides/agent-development-multimodal-api-references.md)
- [cli getting started](../guides/cli-getting-started.md)


