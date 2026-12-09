# 业务空间与多租户隔离

业务空间（Workspace）是百炼平台进行资源隔离、权限管理和账单分账的最小管理单元。单个业务空间绑定一个地域，不能跨地域存在；空间内的模型授权、限流配额、API Key 和数据资产彼此独立，构成平台的多租户隔离边界。

## 核心特性

- **地域绑定**：每个业务空间归属一个地域（如 `cn-beijing`），各地域的默认业务空间也是相互独立的实体。
- **默认空间与非默认空间**：默认业务空间无法设置模型调用限制和限流，全部部署范围内模型均可调用、调优和部署；需要精细化控制时必须创建非默认业务空间。
- **最小分账单元**：账单按业务空间归集，可按空间设置月度预算与告警阈值。
- **资源命名唯一性**：部分资源在空间内要求名称唯一，例如知识库 `name`（1–20 字符）在业务空间内唯一。

## 在不同场景中的使用方式

### 1. API Endpoint 路由

几乎所有应用侧 API 都以业务空间 ID 作为域名前缀，请求天然被路由到对应空间的资源：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/...
```

| 模块 | Endpoint 示例 |
|------|--------------|
| MCP API | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/mcp/servers` |
| Skill API | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills` |
| RAG 知识库 | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/...` |
| 长期记忆 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/` |
| Managed Agents | `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio` |
| 模型管理 | `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/models/...` |

工作空间 ID 在控制台右上角工作空间菜单中复制；长期记忆等模块也可在「业务空间管理」页面的 **API Host** 列获取。ID 格式因模块而异（如 `llm-xxxxxxxxxxxx`、`ws_xxxxxxxxxxxx`），以控制台实际显示为准。身份信息缺失或无效时通常返回 `401 WORKSPACE_ID_ILLEGAL` 或 `403 AccessDenied`。

### 2. API Key 归属与鉴权

- 单个 API Key 只能归属**一个地域内的一个业务空间和一个用户**，不能转移给其他空间或用户。
- API Key 的可调用功能和模型限流与**归属业务空间**的权限保持一致，不受用户控制台页面权限的影响。
- 调用长期记忆等接口时，API Key 必须属于同一业务空间，否则鉴权失败。
- 将账号移出业务空间后其 RAM 账号 API Key 失效，重新加入后恢复。

### 3. 权限管理与角色体系

平台以业务空间为单位实施三级角色控制：

| 能力 | 超级管理员 | 业务空间管理员 | 普通用户 |
|------|-----------|---------------|---------|
| 模型调用/调优/部署授权与限流 | ✓ | ✗ | ✗ |
| 用户管理 / 页面权限 / API Key 管理 | ✓ | ✓ | ✗ |
| OpenAPI 接口权限 | 需主账号在 RAM 控制台授权 | — | — |

- **超级管理员**：阿里云主账号或拥有 `AliyunBailianFullAccess` 策略的 RAM 用户，可跨空间、跨地域统一管理。
- **业务空间管理员**：拥有该空间「权限管理」页面访问权限的 RAM 用户，自动获得空间内全部页面访问权限。
- 用户控制台权限只影响页面访问，**不影响** API Key 的调用能力。

### 4. 模型级隔离与限流

超级管理员可对非默认业务空间逐模型设置：

- **调用限制**：是否允许在该空间调用（控制台 & API），并配置请求数限流和 Token 限流；时间单位可选 1/2/3/5/10/30/60 秒，未设置时共享账号级总配额。
- **训练限制**：是否可调优及调优后部署。
- **部署限制**：是否可直接部署。

通过模型管理 API（`GET/POST /api/v1/models/limits`、`/api/v1/models/permissions`）可编程查询和调整空间级 RPM/TPM 配额与模型授权。API Key 自定义权限中的「访问模型范围」（最多 30 个模型）也受业务空间授权约束——空间未授权的模型，Key 层面无法放开。

### 5. 数据资产隔离

- **Skill**：`source=customer` 的自定义 Skill 归属当前主账号和工作空间，官方 Skill 全局只读。
- **知识库 / MCP / Agent / Session**：均创建在特定业务空间下，跨空间不可见。
- **长期记忆**：在空间隔离之下提供二级隔离——`user_id` 用于子用户级记忆隔离，`project_id` 用于项目级隔离（决定抽取 observation 还是 skill）。

### 6. 全妙（QuanMiao）PaaS 集成

调用全妙接口所需的 AgentKey 本质上是业务空间标识，在「更多」模块中获取，用于将 SaaS 能力绑定到指定空间。

## 关键参数与配置速查

| 项 | 说明 |
|----|------|
| `workspace_id` / `WorkspaceId` | Endpoint 域名前缀，控制台右上角或业务空间管理页获取 |
| `Authorization: Bearer <API_KEY>` | 统一鉴权头，Key 须归属目标空间 |
| 空间级限流 | 请求数 + Token 两个维度，时间窗 1/2/3/5/10/30/60 秒 |
| IP 白名单 | 华北2（北京）地域 API Key 支持，最多 50 个公网出口 IP/网段 |
| 预算与告警 | 可按账号 / 业务空间 / 单个 Key 设置月度预算 |
| `user_id` / `project_id` | 长期记忆的空间内二级隔离参数 |

## 生产环境最佳实践

**空间规划**：按环境或业务线拆分非默认空间，实现权限、限流和账单的天然隔离：

```text
project-dev-workspace     # 开发环境
project-test-workspace    # 测试环境
project-prod-workspace    # 生产环境
```

**凭证管理**：一业务一 Key，生产/测试/调试分离；新 Key 不会自动继承旧 Key 的权限与预算配置，轮换后需重新设置。注意 2026 年 3 月 25 日及之后创建的 API Key 在删除归属 RAM 用户后**不会级联删除**，人员离岗时需单独清点并删除其名下 Key。

**权限收敛**：需要模型限流或调用范围控制时，务必使用非默认业务空间；OpenAPI（应用数据、知识库、Prompt 工程、长期记忆）需主账号额外授予 `AliyunBailianDataFullAccess` 或 `AliyunBailianDataReadOnlyAccess`，这与空间权限是两套独立体系。

## 关联主题页

- [application permission management](../guides/application-permission-management.md)
- [security and compliance](../guides/security-and-compliance.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)
- [rag api rag api knowledge base](../api/rag-api-rag-api-knowledge-base.md)
- [long term memory new](../api/long-term-memory-new.md)
- [managed agents api](../api/managed-agents-api.md)
- [agent development quanmiao more](../guides/agent-development-quanmiao-more.md)
- [model management](../api/model-management.md)
- [token plan team edition](../guides/token-plan-team-edition.md)


