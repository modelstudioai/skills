# agent context overview

阿里云百炼 Connector 是连接企业系统与智能体的统一中间层，通过 MCP 协议将钉钉、语雀、数据库等外部系统的能力封装为标准工具。开发者只需在控制台完成一次授权或配置，即可让智能体实时访问企业内部数据，无需手动编写接口封装或维护复杂的数据同步逻辑。

## 核心概念与架构

Connector 的运作基于 App、身份验证配置、连接器和工具四个层级。理解这些概念有助于正确配置数据接入流程。

*   **App**：代表一类可连接的外部系统（如 MySQL、钉钉文档）。部分 App 需要预先创建身份验证配置，而文件连接器等则可直接连接。
*   **身份验证配置**：定义认证方式（OAuth 2.0 或 API Key）和凭证。同一 App 下的多个连接器可复用一套配置，实现凭证集中管理。详见 [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md)。
*   **连接器**：App 下的具体连接实例，保存访问特定资源所需的凭证或存储配置。每个连接器自动生成对应的工具供智能体调用。
*   **MCP 服务**：Connector 对外提供服务的标准协议。客户端只需配置一个业务空间级别的 MCP 地址，即可动态获取该空间下所有已连接 App 的工具列表。

> **注意**：Connector 目前处于 Beta 阶段，支持的 App 列表和功能仍在持续扩充中。旧版数据连接的一键迁移入口将于 **2026 年 9 月 30 日** 关闭，请在此之前完成迁移。

## 支持的模型与功能

Connector 支持连接超过 20 类企业系统，主要分为以下几类：

1.  **平台托管型**：
    *   **文件连接器**：托管 PDF、Word、Markdown 等非结构化文档，生成“搜索文件”和“获取文件”工具。
    *   **表格连接器**：托管 XLSX、XLS 等结构化数据，生成“获取表结构”工具。
    *   此类连接器数据存储在阿里云百炼平台，限时免费额度为 1 TB 或 200,000 个文件。

2.  **实时连接型**：
    *   **数据库**：支持 MySQL、PostgreSQL、PolarDB-X 2.0。数据保留在原库，智能体通过生成的 SQL 查询工具实时访问。需先在 DMS 中录入数据源。
    *   **OSS**：直接访问对象存储中的文件，不产生副本。需配置 Bucket 标签 `bailian-datahub-access=read`。
    *   **SaaS 应用**：包括 Salesforce on Alibaba Cloud、MaxCompute、语雀、钉钉系列（文档、表格、待办等）、云效、腾讯文档及主流邮箱（QQ、网易）。

3.  **能力边界**：
    *   Connector 不做语义检索索引构建，而是通过工具调用直接访问原系统或平台托管数据。若需从大量文档中归纳答案，建议结合知识库使用；若需在业务系统中执行读写操作（如查记录、发消息），应使用 Connector。

## 关键参数与配置

### MCP 接入地址
所有兼容 MCP 协议的客户端（如 Qoder、千问办公）均可通过以下地址接入当前业务空间的工具：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

*   `{workspaceId}`：阿里云百炼业务空间 ID，形如 `llm-xxxxxxxxxxxx`。
*   **鉴权**：请求头需包含 `Authorization: Bearer <DashScope-API-Key>`。API Key 必须属于该业务空间。

### 身份验证方法
不同 App 采用不同的认证机制，配置时需严格遵循：

| App 类型 | 认证方法 | 关键参数/要求 |
| :--- | :--- | :--- |
| Salesforce / MaxCompute | OAuth 2.0 | Salesforce 需配置 External Client App 及回调 URL；MaxCompute 仅需可选 Scope。 |
| 语雀 | API Key | 需语雀会员账户生成的个人访问令牌。 |
| 钉钉系列 | MCP 网关地址 | 需从钉钉 AI 应用服务市场获取含密钥的 StreamableHttp URL。 |
| QQ/网易邮箱 | IMAP/SMTP 授权码 | 需在邮箱设置中开启服务并生成专用授权码。 |
| 数据库/OSS/文件/表格 | 直接配置 | 数据库需 DMS 录入；OSS 需服务关联角色授权及标签；文件/表格仅需名称与描述。 |

详细配置步骤请参考 [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md)。

## 使用方式

### 1. 快速开始（以文件连接器为例）
1.  **创建连接**：在控制台 Apps 页面选择“文件连接器”，填写名称与描述（描述会影响智能体调用准确度），确认存储位置。
2.  **导入数据**：新建类目，上传本地文件或从 OSS 批量导入。等待解析完成。
3.  **接入客户端**：在支持 MCP 的客户端中配置上述 MCP 地址及 API Key。
4.  **调用工具**：智能体自动发现“搜索文件”等工具，用户提问时自动触发调用。

### 2. 多环境隔离
*   **业务空间隔离**：不同项目建议使用独立的业务空间，从而拥有独立的 MCP 地址和 API Key，确保数据权限隔离。
*   **连接器命名规范**：在同一 App 下创建多个连接器时（如测试库与生产库），务必在名称和描述中明确区分用途，避免智能体误调。

### 3. 凭证轮转与维护
*   **过期处理**：当连接器状态变为“已过期”时，需在对方系统重新生成凭证（如 Token 或授权码），并在百炼控制台更新身份验证配置或重建连接。
*   **删除影响**：删除连接器会立即断开智能体对该数据的访问，但不会删除底层原始数据或身份验证配置本身。

## 限制与注意事项

*   **文件格式限制**：文件连接器不支持直接导入 JSON、CSV、YAML。需转换为 XLSX/XLS 后通过表格连接器导入，或转为 PDF/Word 后通过文件连接器导入。
*   **查看时效**：平台托管的文件仅支持查看最近 90 天内导入的记录，超时后不再展示但不删除。会话文件（SESSION_FILE）最长保留 7 天。
*   **性能与费用**：
    *   从 OSS 实时读取数据会产生 OSS 下行流量费。高频访问场景建议评估是否改为导入平台托管存储。
    *   大表查询可能因数据量过大导致校验失败，建议限定查询范围或使用分区表。
*   **安全建议**：
    *   API Key 和 OAuth 凭证等同于密码，严禁泄露至代码仓库或聊天群。
    *   RAM 用户需主账号预先授权才能使用 Connector 相关功能。
    *   对于敏感数据，建议创建独立的只读账号进行连接，最小化权限暴露面。

更多故障排查信息，请参阅 [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md)。

## 来源文档

- [开始使用](../../raw/application-user-guide/agent-context/overview/connector-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/connector-start-using)
- [Connector](../../raw/application-user-guide/agent-context/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/overview)
- [身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-guide)
- [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/concepts)
- [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/quickstart)
- [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-overview)
- [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oauth)
- [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/create-config)
- [API Key 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/api-key)
- [连接的账户](../../raw/application-user-guide/agent-context/overview/auth-guide/connected-accounts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/connected-accounts)
- [连接 Apps](../../raw/application-user-guide/agent-context/overview/apps-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-guide)
- [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/file)
- [语雀](../../raw/application-user-guide/agent-context/overview/apps-guide/yuque.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yuque)
- [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-overview)
- [表格连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/table.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/table)
- [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/dingtalk)
- [QQ邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/qq-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/qq-mail)
- [网易邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/netease-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/netease-mail)
- [云效](../../raw/application-user-guide/agent-context/overview/apps-guide/yunxiao.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yunxiao)
- [OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oss)
- [腾讯文档](../../raw/application-user-guide/agent-context/overview/apps-guide/tencent-docs.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/tencent-docs)
- [Salesforce on Alibaba Cloud](../../raw/application-user-guide/agent-context/overview/apps-guide/salesforce.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/salesforce)
- [MaxCompute](../../raw/application-user-guide/agent-context/overview/apps-guide/maxcompute.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/maxcompute)
- [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/database)
- [参考](../../raw/application-user-guide/agent-context/overview/reference-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/reference-overview)
- [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/migration)
- [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/limits)
- [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/faq)


