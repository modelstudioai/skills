# agent context overview

阿里云百炼 Connector 是连接企业系统与智能体的统一中间层，通过 MCP 协议将外部数据源（如钉钉、语雀、数据库等）的能力封装为标准工具供智能体调用。它支持在控制台完成一次授权后自动生成工具，实现数据的实时访问与操作，无需手动编写接口封装或进行复杂的数据同步配置。

## 核心概念与架构

Connector 的模型由 App、身份验证配置、连接器、工具和 MCP 五个层级构成。理解这些概念之间的关系是使用 Connector 的基础。

*   **App**：代表一类可连接的外部系统类型（如 MySQL、钉钉文档），是控制台中的卡片单元。
*   **身份验证配置**：定义认证方式与凭证的蓝图。部分 App（如 Salesforce、MaxCompute、语雀）需要先创建此配置，以便多个连接复用同一套凭证；其余 App 则在连接时直接填写信息。详见 [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md)。
*   **连接器**：App 下的具体连接实例，保存访问该系统所需的凭证或存储配置。同一个 App 下可以创建多个连接器以隔离不同环境或账号。
*   **工具**：连接器暴露给智能体的能力单元。Connector 根据 App 类型自动生成工具（如“搜索文件”、“获取表结构”），用户无法手动增删。
*   **MCP**：Connector 对外提供服务的标准协议。客户端只需配置一个业务空间级别的 MCP 地址，即可访问该空间下所有已连接 App 的工具。

> **注意**：Connector 目前处于 Beta 阶段，支持的 App 列表和功能仍在持续扩充中。旧版数据连接的一键迁移入口将于 **2026 年 9 月 30 日** 关闭，请在此之前完成迁移。

## 支持的模型与功能

Connector 支持连接超过 20 类企业系统与数据源，主要分为以下几类：

### 1. 平台托管型
数据上传至阿里云百炼平台进行解析和托管，适合非结构化文档和静态表格。
*   **文件连接器**：支持 PDF、Word、Markdown 等格式。自动生成“搜索文件”和“获取文件”两个工具。不支持直接导入 JSON、CSV、YAML，需转换为 XLSX/XLS 后使用表格连接器。
*   **表格连接器**：支持 XLSX、XLS 格式。自动生成“获取表结构”工具。
*   **OSS 连接器**：直接访问阿里云对象存储 Bucket 中的文件，数据保留在原处，不产生副本。需为 Bucket 添加标签 `bailian-datahub-access=read`。

### 2. 数据库型
数据保留在原数据库中，智能体通过 SQL 实时查询。
*   **MySQL / PostgreSQL / PolarDB-X 2.0**：需先在 DMS 中录入数据源，然后在 Connector 中选择从 DMS 导入。执行 SQL 查询的能力仅在通过 DMS 导入的方式下支持。

### 3. SaaS 与企业应用型
通过 OAuth 2.0 或 API Key 连接第三方服务。
*   **语雀**：使用 API Key 认证，适合读取知识库内容。
*   **Salesforce on Alibaba Cloud**：使用 OAuth 2.0 认证，需创建 External Client App。
*   **MaxCompute**：使用 OAuth 2.0 认证，但无需填写凭证，仅可选授权范围。
*   **钉钉系列**：包括钉钉文档、表格、待办、日历等 6 个 App。需在钉钉 AI 应用服务市场获取含密钥的 MCP 接入地址。
*   **邮箱**：支持 QQ 邮箱和网易邮箱，通过 IMAP/SMTP 协议访问，需填写邮箱地址和授权码。
*   **云效 & 腾讯文档**：通过浏览器弹窗完成 OAuth 授权，无需预先准备凭证。

详细的功能特性与 Apps 目录可见 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md)。

## 关键参数与配置

在使用 Connector 时，以下参数对智能体的表现有直接影响：

| 参数/字段 | 说明 | 建议 |
| :--- | :--- | :--- |
| **连接器名称** | 区分同一 App 下的多个连接，最多 64 字符。 | 写具体，如“产品手册库”而非“连接器1”。 |
| **连接器描述** | 说明数据内容与用途，智能体参考此描述判断是否调用工具。 | **重要**：描述质量直接影响工具选择的准确度。应写明数据范围和适用场景。 |
| **存储位置** | 文件/表格连接器目前仅支持“使用平台存储”。 | 注意配额限制：最大 200,000 个文件，1 TB 存储额度。 |
| **类目 (Category)** | 文件/表格的组织单位，支持多级嵌套。 | 每个业务空间最多 500 个类目。按业务线、类型或时间划分有助于检索效率。 |
| **标签 (Tag)** | 用于限定检索范围的元数据。 | 单个文件最多 100 个标签，总长度不超过 700 字符。 |

关于配额与限制的详细信息，请参考 [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md)。

## 使用方式

### 1. 快速开始流程
1.  **创建连接**：在控制台 Apps 页面选择目标 App，填写名称与描述。若 App 需要身份验证，先创建配置再选用。
2.  **确认工具**：进入 App 详情页，查看自动生成的工具及其入参出参。
3.  **导入数据**（针对托管型）：新建类目并上传文件或表格，等待解析完成。
4.  **接入客户端**：在支持 MCP 的客户端（如 Qoder）中配置 MCP 地址。
    ```text
    https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
    ```
    其中 `{workspaceId}` 为业务空间 ID。
5.  **首次调用**：在智能体中提问，观察其是否正确调用工具。

### 2. 身份验证配置
对于 Salesforce、MaxCompute 和语雀，需单独管理身份验证配置：
*   **OAuth 2.0**：适用于 Salesforce 和 MaxCompute。需在对方系统中注册应用并获取 Client ID/Secret（Salesforce）或仅授权（MaxCompute）。回调 URL 必须严格匹配平台要求。
*   **API Key**：适用于语雀。需在语雀个人设置中生成 Token，注意 Token 权限范围及保密性。

具体步骤见 [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md)。

## 限制与注意事项

1.  **Beta 阶段稳定性**：功能与支持列表可能变动，生产环境使用前请充分测试。
2.  **数据隔离**：连接器、文件、API Key 均归属于特定业务空间，跨空间不可见。团队应按项目划分空间。
3.  **文件查看窗口**：平台托管的文件仅支持查看最近 90 天内导入的内容，超时后不再展示但不删除。
4.  **格式限制**：JSON、CSV、YAML 不能直接导入文件/表格连接器，需转换格式。
5.  **费用提示**：
    *   平台托管存储限时免费。
    *   OSS 连接器会产生 OSS 侧的下行流量费用。
    *   大模型解析器或智能体调用模型会产生相应的模型推理费用。
6.  **RAM 用户权限**：RAM 用户需主账号预先授权才能使用 Connector 及相关服务关联角色。
7.  **迁移截止**：旧版数据连接必须在 2026 年 9 月 30 日前迁移至新版 Connector，否则需手动重建。

## 来源文档

- [Connector](../../raw/application-user-guide/agent-context/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/overview)
- [开始使用](../../raw/application-user-guide/agent-context/overview/connector-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/connector-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/quickstart)
- [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-overview)
- [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/concepts)
- [身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-guide)
- [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/create-config)
- [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oauth)
- [API Key 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/api-key)
- [连接的账户](../../raw/application-user-guide/agent-context/overview/auth-guide/connected-accounts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/connected-accounts)
- [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-overview)
- [连接 Apps](../../raw/application-user-guide/agent-context/overview/apps-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-guide)
- [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/file)
- [语雀](../../raw/application-user-guide/agent-context/overview/apps-guide/yuque.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yuque)
- [表格连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/table.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/table)
- [QQ邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/qq-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/qq-mail)
- [网易邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/netease-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/netease-mail)
- [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/dingtalk)
- [腾讯文档](../../raw/application-user-guide/agent-context/overview/apps-guide/tencent-docs.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/tencent-docs)
- [云效](../../raw/application-user-guide/agent-context/overview/apps-guide/yunxiao.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yunxiao)
- [Salesforce on Alibaba Cloud](../../raw/application-user-guide/agent-context/overview/apps-guide/salesforce.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/salesforce)
- [OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oss)
- [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/database)
- [MaxCompute](../../raw/application-user-guide/agent-context/overview/apps-guide/maxcompute.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/maxcompute)
- [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/limits)
- [参考](../../raw/application-user-guide/agent-context/overview/reference-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/reference-overview)
- [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/migration)
- [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/faq)


