# 业务空间与多租户隔离

业务空间（Workspace）是百炼平台进行模型授权、用户管理、资源隔离和账单分账的最小单元，也是绝大多数 API 的寻址边界。一个业务空间不能跨地域存在，其内的 API Key、知识库、Agent、MCP 服务、素材库等资源默认互不可见于其他空间，从而在同一阿里云主账号下实现多业务、多团队的租户级隔离。

## 一、核心模型

| 维度 | 说明 |
| --- | --- |
| 归属 | 隶属于单个阿里云主账号 + 单个地域，不可跨地域 |
| 数量上限 | 单主账号最多 20 个（含默认业务空间） |
| 默认业务空间 | 可调用全部标准模型，**不支持模型级限流/授权限制** |
| 子业务空间 | 只能调用超级管理员已授权的模型，可逐模型设置权限与限流 |
| 标识形态 | `ws_xxxxxxxxxxxx`（Managed Agents / MCP / Skill）、`llm-xxxxxxxxxxxx`（长期记忆 / 应用组件 OpenAPI）、`c160c841..._p_efm`（妙笔 AgentKey）——不同产品线格式不同，需按对应控制台页面获取 |

获取方式：控制台右上角工作空间下拉菜单复制 ID；长期记忆与应用组件类接口在「业务空间管理」页面的 **API Host** 列查看完整域名。当前多数 OpenAPI 未提供枚举业务空间的接口，需在控制台预先获取并写入配置。

## 二、角色与权限边界

| 角色 | 作用范围 |
| --- | --- |
| 超级管理员（主账号或持 `AliyunBailianFullAccess` 的 RAM 用户） | 跨空间管理用户、模型授权与限流、API Key；开启 AI 安全护栏 |
| 业务空间管理员 | 仅本空间内的用户权限、页面可见性、API Key |
| 普通用户 | 使用被授权的空间、页面与资源 |

RAM 用户调用 API 需同时满足两点：**授予对应 RAM 策略**（如 `AliyunBailianDataFullAccess`、`AliyunBailianFullAccess`）**且加入目标业务空间**。控制台角色与 OpenAPI 的 RAM 策略是两套独立体系，缺一不可。

## 三、在各场景中的使用方式

### 1. 模型推理接入（Base URL 隔离）

业务空间直接体现在接入域名上，形成物理层面的流量隔离：

```text
# 共享域名：存量调用，支持跨业务空间 Key
https://dashscope.aliyuncs.com/compatible-mode/v1

# 业务空间专属域名：生产推荐，更高吞吐、更低时延，仅限本空间 Key
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1

# PrivateLink 私网域名
https://{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com
```

**API Key、地域、Base URL、计费方案四者必须匹配**，跨地域或跨计费方案混用返回 401。调优后的模型只能用其所在业务空间的 API Key 调用。

### 2. 应用类 API（路径 / 域名寻址）

| 产品线 | 隔离载体 | 示例 |
| --- | --- | --- |
| Managed Agents | 域名中的 `workspace_id` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio` |
| Knowledge（RAG）API | 域名中的 `workspace_id` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/...` |
| 长期记忆 | 域名中的 `WorkspaceId` | `.../api/v2/apps/memory/` |
| MCP / Skill API | 域名中的 `workspace_id` | `.../api/v1/mcp/servers`、`.../api/v1/skills` |
| 应用组件 OpenAPI（bailian 2023-12-29） | 路径参数 `WorkspaceId` | `POST /{WorkspaceId}/datacenter/category/` |
| 轻应用（QuanMiaoLightApp） | 路径参数 `workspaceId` | `POST /{workspaceId}/quanmiao/lightapp/...` |
| 妙笔素材库（AiMiaoBi） | 请求参数 `AgentKey` | 所有接口必填，用于隔离素材数据 |

一个 API Key 可访问其归属空间下的全部资源；身份信息缺失或空间不匹配时，典型错误为 `401 WORKSPACE_ID_ILLEGAL`、`403 AccessDenied`。

### 3. 模型管理与配额

模型限额分为**账号级**与**业务空间级**两层，通过 `GET/POST /api/v1/models/limits` 查询与设置 QPM/TPM；模型授权通过 `/api/v1/models/permissions` 逐模型控制推理、微调、部署权限。限流时间单位支持 1s～60s。默认业务空间无法设置模型级限制。

### 4. 空间内的二级隔离

业务空间之下还可继续细分租户：

- **长期记忆**：`user_id`（必填）做用户级隔离，`project_id` 做项目级二级隔离，`memory_library_id` 区分记忆库。
- **妙笔素材库**：`ShareAttr=0` 个人私有 / `1` 空间内共享；`BothSavePrivateAndShare` 可同时写入两库。
- **知识库 / 类目**：每个业务空间最多 500 个类目，文件与切片均归属该空间。

## 四、关键参数与限制速查

| 项目 | 限制 |
| --- | --- |
| 业务空间数量 | 单主账号 ≤ 20（含默认空间） |
| API Key 数量 | 按**账号 + 地域**计，≤ 50 个（不按业务空间计） |
| 自定义权限可选模型 | ≤ 30 个，且限于该空间已授权模型 |
| IP 白名单 | ≤ 50 条地址/网段，逗号分隔；IPv6 仅华北2（北京）支持 |
| 临时 API Key | `st-` 前缀，1～1800 秒，默认 60 秒 |
| 类目数量 | 每业务空间 ≤ 500 |
| 支持地域 | 业务空间不跨地域；Managed Agents / MCP / Skill / 长期记忆当前主要支持 `cn-beijing` |

## 五、生命周期与运维注意事项

- **移出业务空间**：该空间下的 API Key 失效，重新加入后恢复。
- **删除 API Key**：立即失效不可恢复；但**不会终止已提交的异步任务**，任务仍执行并计费，需手动取消。
- **删除 RAM 用户**：2026-03-25 之前创建的 Key 会被级联删除且不可恢复；该日期及之后创建的 Key 不受影响，必须单独清点回收。
- **新建 Key 不继承**旧 Key 的权限范围与预算配置，轮换后需重新配置。
- **创建 API Key** 需超级管理员或业务空间管理员角色；自动化可调用 ModelStudio OpenAPI `CreateApiKey` / `ListApiKeys`（AccessKey 鉴权）。

## 六、开发者最佳实践

1. **一业务一空间一 Key**：按业务线拆分业务空间，配合自定义权限（IP 白名单 + 模型范围）收窄凭证爆炸半径。
2. **生产走专属域名**：使用 `{WorkspaceId}.{region}.maas.aliyuncs.com` 获得流量隔离与更优吞吐；高安全场景叠加 PrivateLink，并在业务空间高级配置中关联私网连接。
3. **配置外置**：将 `DASHSCOPE_API_KEY` 与 Workspace ID / Base URL 一并放入环境变量或密钥管理服务，避免硬编码；客户端场景改用临时 Key。
4. **分账与止损**：以业务空间为账单分账单元，为高风险 Key 设独立月度预算并开启「达到预算后立即停止」（返回 429），配合模型监控告警。
5. **审计定位**：用量页面可按 API Key 分组回看（小时粒度 7 天 / 天粒度 31 天）；操作审计中北京地域服务名为 `BailianControl`，其他地域为 `SFM`。

## 关联主题页

- [preparations](../api/preparations.md)
- [security and compliance](../guides/security-and-compliance.md)
- [managed agents api](../api/managed-agents-api.md)
- [rag api](../api/rag-api.md)
- [long term memory new](../api/long-term-memory-new.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful pen material library](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library.md)
- [agent development api quanmiaolightapp 2024 08 01 dir other](../guides/agent-development-api-quanmiaolightapp-2024-08-01-dir-other.md)
- [model management](../api/model-management.md)
- [application component api reference](../api/application-component-api-reference.md)


