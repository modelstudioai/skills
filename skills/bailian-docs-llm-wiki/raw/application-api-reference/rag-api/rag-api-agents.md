---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-agents
---

# 管理和发布服务 Agent

发布检索或问答服务后，使用对应的服务 ID 调用 Search 或 Chat。单库直检可直接用知识库 ID。

Knowledge（原RAG） Agent 是[知识检索](../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)（[`knowledge/search`](knowledge/knowledgesearch.md)）和[知识问答](../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md)（[`knowledge/chat`](knowledge/knowledgechat.md)）服务的运行主体，`agent_config` 承载检索策略。Agent 管理 API 支持通过代码完成 Agent 的创建、配置、发布、查询和删除，无需前往控制台手动操作。

只需[检索单个知识库](knowledge/rag-api-retrieve.md)时，无需创建 Agent。已有服务时，先[查服务 ID](rag-api-agents/rag-api-agent-list.md)，再[核对版本和配置](rag-api-agents/rag-api-agent-get.md)。

<a id="和运行时-api-的关系"></a>

<a id="h-ragapi-overview-runtime"></a>

## 和运行时 API 的关系

<a id="code-block"></a>

```text
管理 API（本组）                              运行时 API
┌───────────────────────────┐
│ create / update / deploy  │── 产出 agent_id ─▶ knowledge/search
│ list / get                │── 产出 agent_id ─▶ knowledge/chat
│ copy / delete             │
└───────────────────────────┘
```

先用管理 API 创建并发布 Agent，获取 `agent_id` 后，再用运行时 API 发起检索或问答。

<a id="生命周期"></a>

<a id="h-ragapi-overview-lifecycle"></a>

## 生命周期

<a id="code-block-2"></a>

```text
create
  └─▶ draft / beta
        ├─▶ update（编辑草稿配置）
        ├─▶ deploy ─▶ deployed（版本号自增）
        │             ├─ 仅改描述 ─▶ update（仅修改版本描述）
        │             ├─ 改配置 ─▶ update（编辑草稿配置）─▶ deploy 发布新版本
        │             ├─ copy ─▶ 新 Agent（draft / beta）
        │             └─ delete ─▶ deleted
        └─▶ delete ─▶ deleted
```

> **说明**
>
> `agent_config` 仅支持修改 `beta` 草稿版本。已发布版本仅能修改 `agent_version_desc` 字段；如需更新配置，须先通过 update 接口更新草稿，再通过 deploy 接口发布新版本。删除为软删除，接口幂等：重复删除不会报错。

<a id="api-列表"></a>

<a id="h-ragapi-overview-apis"></a>

## API 列表

所有端点均为 POST + JSON body，路径前缀 `/api/v1/indices/rag/app/`。

| 操作 | 端点 | 说明 |
| --- | --- | --- |
| [创建 Agent](rag-api-agents/rag-api-agent-create.md) | `POST /api/v1/indices/rag/app/create` | 创建新 Agent，初始状态 `draft` |
| [更新 Agent](rag-api-agents/rag-api-agent-update.md) | `POST /api/v1/indices/rag/app/update` | 更新名称、描述或草稿配置 |
| [发布 Agent](rag-api-agents/rag-api-agent-deploy.md) | `POST /api/v1/indices/rag/app/deploy` | 将 beta 草稿发布为新版本 |
| [删除 Agent](rag-api-agents/rag-api-agent-delete.md) | `POST /api/v1/indices/rag/app/delete` | 软删除，接口幂等 |
| [查询列表](rag-api-agents/rag-api-agent-list.md) | `POST /api/v1/indices/rag/app/list` | 分页查询当前租户下的 Agent |
| [查询详情](rag-api-agents/rag-api-agent-get.md) | `POST /api/v1/indices/rag/app/get` | 获取 Agent 完整信息，支持指定版本 |
| [复制 Agent](rag-api-agents/rag-api-agent-copy.md) | `POST /api/v1/indices/rag/app/copy` | 复制已有 Agent，生成新的草稿 |

<a id="场景"></a>

<a id="h-ragapi-overview-scene"></a>

## 场景

Agent 分为两种场景（`agent_scene`）：

| 场景 | 值 | 用途 | 对应运行时 API |
| --- | --- | --- | --- |
| 知识问答 | `chat` | 配置问答模型、引用、拒答等 | [`knowledge/chat`](knowledge/knowledgechat.md) |
| 知识检索 | `search` | 配置多库路由、混排、检索参数等 | [`knowledge/search`](knowledge/knowledgesearch.md) |

两种场景的 `agent_config` 结构不同，详见各接口文档。

> **说明**
>
> 对外使用 `chat`（内部映射为 `general`）；`search` 内外一致。

<a id="权限要求"></a>

<a id="h-ragapi-overview-permission"></a>

## 权限要求

写操作（create / update / deploy / delete / copy）需要对应的知识库权限，由[业务空间成员管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)中的角色决定：

| 操作 | 需要的权限 |
| --- | --- |
| create | 知识库-创建 |
| update | 知识库-修改 |
| deploy | 知识库-修改 |
| delete | 知识库-删除 |
| copy | 知识库-创建 |

拥有`知识库-操作(FullAccess)`权限可执行以上所有操作。调用返回 403 时，说明当前用户缺少对应权限，请联系业务空间管理员调整角色。读操作（list / get）仅需 API Key。
