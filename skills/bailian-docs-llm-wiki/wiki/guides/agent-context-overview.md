# agent context overview

Agent Context（阿里云百炼 **Connector**）是把企业系统与数据接入智能体的统一连接层：在控制台完成一次授权，外部系统的能力就被自动封装成工具，并通过 MCP 协议暴露给智能体。开发者无需逐个对接钉钉、语雀、OSS、数据库和各类 SaaS 接口，只需在客户端配置一个业务空间级别的 MCP 地址即可调用全部已连接的工具。Connector 目前处于 **Beta** 阶段，App 列表与能力仍在扩充，详见 [Connector](../../raw/application-user-guide/agent-context/overview.md)。

## 分层模型

理解以下几层关系后，所有操作都是同一套模式（见 [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md)）：

| 层 | 含义 | 关键点 |
| --- | --- | --- |
| App | 可连接的系统类型（控制台 Apps 页面的每张卡片） | 决定是否需要身份验证配置、生成哪些工具 |
| 身份验证配置 | 一套认证方式 + 凭证的定义 | 与 App 绑定；一个配置可被多个连接复用，一个连接只能选一个配置 |
| 连接器 | App 下的一个连接实例 | 名称、描述、状态（已连接/已过期）、凭证或存储配置；类型创建后不可改 |
| 工具 | 连接器暴露给智能体的能力单元 | 连接成功后**自动生成**，不能手动增删或改参数 |
| MCP | 对外服务协议 | 一个地址覆盖当前业务空间下全部已连接 App 的工具 |
| 业务空间 | 资源隔离边界 | 连接器、类目、文件、API Key 均归属某个空间，跨空间不可见 |

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) 中「直接连接」的 App 清单只列了文件、表格、OSS 与三种数据库，未包含钉钉系列、邮箱、云效、腾讯文档；这些 App 同样不需要身份验证配置，完整清单以 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) 和控制台实际显示为准。

## 支持的 App 与接入方式

按「连接前要做什么」分四类：

| 类别 | App | 连接前准备 | 生成的工具 |
| --- | --- | --- | --- |
| 需身份验证配置 | Salesforce on Alibaba Cloud（OAuth 2.0）、MaxCompute（OAuth 2.0）、语雀（API Key） | 先建身份验证配置，连接时下拉选择 | 由 App 决定，详情页查看 |
| 平台托管 | 文件连接器、表格连接器 | 无需外部凭证，填名称/描述/存储位置 | 文件：搜索文件、获取文件；表格：获取表结构 |
| 阿里云资源 | OSS；MySQL、PostgreSQL、PolarDB-X 2.0 | OSS：服务关联角色授权 + Bucket 打标签；数据库：DMS 录入数据源 + SLR 授权 | 访问 Bucket 文件 / 查询数据库 |
| 单字段或授权窗口 | 钉钉文档/表格/AI 表格/待办/日历/机器人消息（6 个）、QQ 邮箱、网易邮箱、云效、腾讯文档 | 钉钉：含 `?key=` 的完整 MCP 接入地址；邮箱：地址 + 授权码；云效/腾讯文档：浏览器内授权确认 | 由对方系统能力决定 |

> **注意**：[Connector](../../raw/application-user-guide/agent-context/overview.md) 概述称「连接 20 类系统」，而 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) 实际列出 19 个 App。Beta 阶段数量会变动，规划时以控制台 Apps 页面为准。

按钮差异容易踩坑：需身份验证配置的 App 与平台托管/阿里云资源类是 **确认/确定**，钉钉系列与邮箱系列是 **提交**，云效与腾讯文档不弹对话框而是新开授权窗口。

### 与知识库的取舍

- 需要从大量文档中语义归纳答案 → 知识库（拉取、切片、建向量索引）。
- 需要在业务系统里查一条记录、写一份文档、发一条消息 → Connector（实时访问原系统，权限随授权账号继承）。两者可并用。

> **注意**：概述与核心概念强调 Connector「不拉取、不切片、不建索引」，但文件连接器与表格连接器实际会把数据副本上传到平台托管存储并解析（OSS 批量导入同样产生副本）。"不产生副本"仅适用于 OSS 连接器、数据库、语雀、钉钉等实时访问型 App，见 [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md)。

## 关键参数

### MCP 接入

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

- `{workspaceId}`：业务空间 ID，形如 `llm-xxxxxxxxxxxx`，决定可访问哪个空间的数据。
- 鉴权头：`Authorization: Bearer <DashScope API-Key>`，Key 必须属于连接器所在业务空间。
- 路径版本号是 `v2`；新增/删除连接器无需改地址，客户端刷新即可看到最新工具列表。

客户端配置示例（支持 MCP 的客户端，如 Qoder、千问办公）：

```json
{
  "mcpServers": {
    "bailian-connector": {
      "url": "https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp",
      "headers": { "Authorization": "Bearer sk-xxxxxxxx" }
    }
  }
}
```

### 连接器通用字段

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| 连接器名称 | 是 | ≤ 64 字符，创建后可改 |
| 连接器描述 | 否 | 直接影响智能体是否选择该工具，务必写明数据内容与适用场景 |
| 存储位置 | 是（托管类） | 目前仅「使用平台存储」 |

钉钉系列与邮箱系列的对话框没有名称/描述字段，名称由平台生成后可改。

### 自动生成的工具入参

| App | 工具 | 入参 |
| --- | --- | --- |
| 文件连接器 | 搜索文件 | `keyWord`（string，必填，按**标题**关键词）；`maxCount`（integer，可选，默认 5，最大 10） |
| 文件连接器 | 获取文件 | `fileId`（string，必填） |
| 表格连接器 | 获取表结构 | `tableId`（string，可选）；`fuzzyTableName`（string，可选，模糊匹配表名） |

两者均返回下载链接 / schema，而非正文语义检索结果或数据行。

### 身份验证配置字段

| App | 方法 | 必填 | 可选 |
| --- | --- | --- | --- |
| Salesforce on Alibaba Cloud | OAuth 2.0 | 组织域名（`xxx.my.salesforce.com`）、Client ID（Consumer Key）、Client Secret | — |
| MaxCompute | OAuth 2.0 | 无 | Scope |
| 语雀 | API Key | 语雀 Token（个人设置 → Token，需会员权益） | 配置名称 |

Salesforce External Client App 的 Callback URL 必须完全一致：

```text
https://connector.aliyuncs.com/api/v1/bailian/connector/runtime/oauth/callback
```

OAuth Scopes 至少包含 `api`、`web`、`refresh_token, offline_access`。详见 [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md)。

## 使用方式

最短路径（约 10 分钟，见 [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md)）：

1. **准备**：阿里云账号并开通百炼、业务空间 ID、该空间下的 DashScope API Key、一个支持 MCP 的客户端。RAM 用户需主账号先授权。
2. **创建连接**：Apps → 目标 App → 连接。托管类填名称/描述/存储位置；需配置的 App 先建身份验证配置（可从连接对话框的下拉框直接跳转创建，会预选当前 App）。
3. **确认工具**：进入 App 详情页，「已连接的用户」看实例与状态，「可用的工具」展开看入参出参。
4. **导入数据**（仅托管类）：新建类目 → 导入数据（本地上传或 OSS 导入）→ 等待解析完成，可配置解析方式与标签。
5. **接入客户端**：配置上面的 MCP 地址与鉴权头，或使用一键安装。
6. **首次调用**：让智能体搜索文件并核对返回的下载链接。

数据库路径额外要求：先在 DMS 录入实例 → 连接时选「从 DMS 导入数据源」→ 首次会弹 SLR 授权（`AliyunServiceRoleForSFMAccessRDS`、`AliyunServiceRoleForAccessDMS`）→ 单选 1 个数据源 → 填数据库地址与端口。PostgreSQL 需 `wal_level=logical`；建议单独创建只读账号。**执行 SQL 查询仅在通过 DMS 导入数据源的方式下支持**，见 [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md)。

> **注意**：[Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) 描述数据库连接对话框只含名称、描述与数据来源，而 [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) 的连接步骤还要求填写数据库地址与端口。以控制台实际字段为准。

## 配额与限制

平台托管存储由文件连接器与表格连接器**共用**一份额度；OSS、数据库、语雀等实时访问型不占用（见 [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md)）。

| 项 | 限制 |
| --- | --- |
| 文件数量 / 容量 | 200,000 个 / 1 TB，限时免费，可工单扩容 |
| 类目数量 | 500 个 / 业务空间，可工单扩容 |
| 单文件标签数 | 100 个；单标签 ≤ 32 字符；总长度 ≤ 700 字符 |
| 批量查询文件 | 20 个 / 次 |
| 文件查看窗口 | 仅展示最近 90 天内导入的文件（不删除） |
| 会话文件 | `categoryType=SESSION_FILE` 最长保留 7 天 |
| 不支持直接导入 | JSON、CSV、YAML → 先转 XLSX/XLS 走表格连接器 |
| 连接器名称 | ≤ 64 字符 |

能力边界：连接器只能在控制台卡片上删除；不支持删除数据集合；连接器类型创建后不可更改；知识库创建后其数据来源只读，更换需重建知识库。类目仅用于组织与限定检索范围，**不承载权限控制**，数据隔离请用不同业务空间。

费用：托管存储限时免费；OSS 下行流量按 OSS 计费单独收取；大模型类解析器与智能体模型调用按相应模型计费。

## 注意事项与排查

- **凭证轮转**：对方系统换密钥/Token 后，正确做法是新建身份验证配置 → 用新配置重建连接 → 验证后删除旧连接。不要在对方系统删除仍在使用的 OAuth 应用，会导致全部相关连接立即中断且无法通过重新授权恢复。
- **删除连接不可撤销**，依赖它的智能体与客户端立刻失去工具，运行中的任务可能报错；删除连接不会删除身份验证配置。
- **钉钉接入地址**必须包含 `?key=`，每个 App 各一个地址不能共用；地址等同密码，泄露后在钉钉市场「重置服务」并重建连接。
- **邮箱授权码**不是登录密码；QQ 修改密码后旧授权码失效，163 授权码只显示一次。
- **OSS Bucket 不出现在下拉列表**：依次检查服务关联角色是否初始化、Bucket 是否有 `bailian-datahub-access=read` 标签、账号是否有读权限。报错有时指向跨域配置，实际多为标签问题。OSS 批量导入的对象路径必须含 Bucket 名（`my-bucket/docs/`），否则报错 10041495。
- **MCP 401**：鉴权头缺失或 Key 无效/过期，格式须为 `Bearer <API-Key>`，换 Key 后重启客户端；**404**：路径应为 `/api/v2/connector/mcp`；**工具列表为空**：该空间尚无连接，或配置的空间 ID 与连接器所在空间不一致。
- **解析慢**：高峰时段可能数小时，避免重复提交同一批文件，大批量导入安排在非高峰；扫描件改用自定义解析设置。
- **文件搜索只匹配标题关键词**，不做正文语义检索；需要内容归纳请走知识库。

更多条目见 [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md)。

> **注意**：[OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) 的前置条件中列有「已开通向量检索服务」，与 Connector 不做向量索引的定位不符，疑为旧版数据连接遗留描述；实际连接失败时优先按服务关联角色与 Bucket 标签排查。

## 旧版数据连接迁移

旧版数据连接需迁移后才能在新版 Connector 控制台管理。入口：Connector 控制台 → **数据连接迁移**，逐条核对名称/连接器 ID（`conn_file_xxxxxxxx` 等）/类型后单击迁移，完成后到 Apps 页面确认计数、连接器状态与工具。

- 迁移不改变数据本身，已导入文件、类目与同步规则继续可用；按业务空间逐个处理。
- 标记「不支持迁移」的条目（如系统默认创建的连接器）需在新版手动重建并重新导入/配置同步规则。
- 迁移后需确认：连接器状态、工具试调、智能体技能引用、工作流节点指向、同步规则启用状态。

> **注意**：一键迁移入口开放至 **2026 年 9 月 30 日**，逾期只能手动重建（重新创建连接器、重新导入数据、重新配置同步规则），成本显著更高。建议先迁移一个非关键连接器验证影响面，再批量处理，详见 [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md)。

## 来源文档

- [Connector](../../raw/application-user-guide/agent-context/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/overview)
- [开始使用](../../raw/application-user-guide/agent-context/overview/connector-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/connector-start-using)
- [身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-guide)
- [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/concepts)
- [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-overview)
- [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/create-config)
- [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oauth)
- [连接的账户](../../raw/application-user-guide/agent-context/overview/auth-guide/connected-accounts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/connected-accounts)
- [API Key 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/api-key)
- [连接 Apps](../../raw/application-user-guide/agent-context/overview/apps-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-guide)
- [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/file)
- [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-overview)
- [表格连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/table.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/table)
- [语雀](../../raw/application-user-guide/agent-context/overview/apps-guide/yuque.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yuque)
- [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/dingtalk)
- [QQ邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/qq-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/qq-mail)
- [云效](../../raw/application-user-guide/agent-context/overview/apps-guide/yunxiao.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yunxiao)
- [网易邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/netease-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/netease-mail)
- [腾讯文档](../../raw/application-user-guide/agent-context/overview/apps-guide/tencent-docs.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/tencent-docs)
- [OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oss)
- [Salesforce on Alibaba Cloud](../../raw/application-user-guide/agent-context/overview/apps-guide/salesforce.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/salesforce)
- [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/database)
- [MaxCompute](../../raw/application-user-guide/agent-context/overview/apps-guide/maxcompute.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/maxcompute)
- [参考](../../raw/application-user-guide/agent-context/overview/reference-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/reference-overview)
- [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/migration)
- [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/faq)
- [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/limits)


