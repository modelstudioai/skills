# agent context overview

Agent Context（控制台产品名为 **Connector**）是百炼把企业系统与数据接入智能体的统一连接层：在控制台完成一次授权，外部系统的能力就被自动封装成标准工具，通过 MCP 协议暴露给智能体调用。它与知识库的定位不同——Connector 不做切片和向量索引，而是在工具被调用时直接访问原系统（平台托管的文件/表格除外）。本文汇总核心模型、支持的 App、关键参数、接入方式与配额限制，供开发者快速对接。

> **注意**：Connector 目前处于 **Beta** 阶段，App 列表与工具能力持续扩充，控制台实际显示优先于文档。详见 [Connector](../../raw/application-user-guide/agent-context/overview.md)。

## 核心模型

层级关系为：**App → 身份验证配置（可选）→ 连接器 → 工具 → MCP**，全部资源以**业务空间**为隔离边界，跨空间不可见。

| 概念 | 说明 |
| --- | --- |
| App | 可连接的系统类型（控制台 Apps 页面的每张卡片），如钉钉文档、语雀、MySQL |
| 身份验证配置 | 一套认证方式与凭证的定义，与 App 绑定；一个配置可被多个连接器复用，一个连接器只能选一个配置 |
| 连接器 | App 下的一个连接实例，保存凭证或存储配置；同一 App 可建多个（环境隔离、内容分区、账号区分） |
| 工具 | 连接建立后按 App 类型**自动生成**，不可手动增删；入参出参在 App 详情页「可用的工具」查看 |
| MCP | 对外服务协议，一个业务空间级地址即可访问该空间下全部已连接 App 的工具 |

详见 [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md)。

## 支持的 App 与接入方式

按「连接前是否需要先建身份验证配置」划分，这是接入前最关键的判断。

### 需要身份验证配置（3 个）

| App | 认证方法 | 需要准备 |
| --- | --- | --- |
| Salesforce on Alibaba Cloud | OAuth 2.0 | 组织域名（`xxx.my.salesforce.com`）、External Client App 的 Client ID / Client Secret |
| MaxCompute | OAuth 2.0 | 无需凭证，仅可选 Scope |
| 语雀 | API Key | 语雀个人访问令牌（需会员权益，仅创建时完整展示一次） |

Salesforce 侧 External Client App 的 **Callback URL** 必须完全一致：

```text
https://connector.aliyuncs.com/api/v1/bailian/connector/runtime/oauth/callback
```

OAuth Scopes 至少勾选 `api`、`web`、`refresh_token, offline_access`。字段与排查见 [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md)。

### 直接连接

| 类别 | App | 连接时填什么 |
| --- | --- | --- |
| 平台托管 | 文件连接器、表格连接器 | 名称、描述、存储位置（仅「使用平台存储」） |
| 对象存储 | OSS | 名称、描述、存储 Bucket；需先「立即授权」初始化服务关联角色 |
| 数据库 | MySQL、PostgreSQL、PolarDB-X 2.0 | 名称、描述 + 从 DMS 导入数据源 + 数据库地址/端口 |
| 钉钉系列 | 钉钉文档 / 表格 / AI 表格 / 待办 / 日历 / 机器人消息 | 仅一个字段：含 `?key=` 的完整 MCP StreamableHttp URL，按钮为**提交** |
| 邮箱 | QQ邮箱、网易邮箱（163） | 邮箱地址 + 授权码（需开启 IMAP/SMTP），按钮为**提交** |
| 授权窗口 | 云效、腾讯文档 | 无需凭证，新开独立窗口在对方系统确认授权 |

完整清单与准备条件见 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md)。

> **注意**：概览页称「连接 20 类系统」，而 Apps 目录当前枚举约 19 个 App，且明确说明可能出现文档未覆盖的 App。以控制台 Apps 页面实际显示为准，不要在代码中硬编码 App 数量或列表。

## 关键参数

### 通用字段

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| 连接器名称 | 是（钉钉/邮箱/授权窗口类除外，由平台生成后可改） | 最多 64 字符，创建后可修改 |
| 连接器描述 | 否 | 直接影响智能体是否选择该工具，建议写明数据内容与适用场景 |
| 连接器类型 | — | 创建后不可更改 |
| 状态 | — | `已连接` / `已过期`（凭证失效，工具调用会失败） |

### 自动生成工具的入参

文件连接器固定 2 个工具，表格连接器 1 个：

| 工具 | 入参 |
| --- | --- |
| 搜索文件 | `keyWord`（string，必填，按**文件标题**关键词匹配）；`maxCount`（integer，可选，默认 5，最大 10） |
| 获取文件 | `fileId`（string，必填） |
| 获取表结构 | `tableId`（string，可选）；`fuzzyTableName`（string，可选，支持模糊匹配） |

其余 App 的工具数量与参数由服务提供方决定，需在 App 详情页展开查看。参见 [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md) 与 [表格连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/table.md)。

### MCP 接入地址

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

- 鉴权头：`Authorization: Bearer <DashScope API-Key>`，Key 必须属于连接器所在业务空间。
- 地址是**业务空间级**的：新增/删除连接器无需改配置，客户端刷新即可拿到最新工具列表。
- `401` → 请求头缺失或 Key 无效（换 Key 后需重启客户端）；`404` → 路径写错，注意版本号是 `v2`；工具列表为空 → 该空间下无任何已连接 App，或 workspaceId 与建连空间不一致。

## 使用方式

最小可跑通路径（约 10 分钟，以文件连接器为例，见 [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md)）：

1. **前置**：开通百炼、获取业务空间 ID（`llm-xxxxxxxxxxxx`）、创建 DashScope API Key、准备一个支持 MCP 的客户端（如 Qoder）。RAM 用户需主账号先授权。
2. **创建连接**：Apps → 目标 App → 连接 → 填名称/描述（或选择身份验证配置）→ 确认。
3. **确认工具**：App 详情页查看「已连接的用户」与「可用的工具」。
4. **导入数据**（仅托管类）：新建类目 → 导入数据 → 等待解析完成。
5. **接入客户端**：配置上述 MCP 地址与 API Key，发起首次调用。

需要身份验证配置的 App，可在连接对话框的下拉框中直接点「创建身份验证配置」跳转创建（会新开页面，保存后回到 Apps 重新打开对话框即可选到）。

数据导入方式：
- **本地上传**：可选默认或自定义解析（扫描件建议用面向图片型文档的解析方式），可配置标签。
- **OSS 批量导入**：需服务关联角色授权 + Bucket 打标签 `bailian-datahub-access=read`；对象路径**必须含 Bucket 名**，如 `my-bucket/docs/`（`/docs/` 为错误写法）。此方式会把副本存入平台。

> **注意**：核心概念页强调 Connector「不拉取、不切片、不建索引，调用时直接访问原系统」，但文件/表格连接器实际是上传副本并由平台解析托管，OSS 批量导入同样产生副本。该表述仅适用于语雀、OSS 连接器、数据库、Salesforce 等实时访问型 App，规划数据时效性时需区分。

## 配额与限制

平台托管存储由文件连接器与表格连接器**共用**一份额度；OSS、数据库、语雀等不占用。

| 项 | 限制 |
| --- | --- |
| 文件数量 / 容量 | 200,000 个 / 1 TB，限时免费，超出需工单扩容 |
| 类目数量 | 500 个 / 业务空间（可扩容） |
| 单文件标签数 | 100 个；单标签 ≤ 32 字符，全部标签总长 ≤ 700 字符 |
| 批量查询文件 | 20 个 / 次 |
| 文件查看窗口 | 仅展示最近 90 天内导入的文件（超期不展示但不删除） |
| 会话文件 | `categoryType=SESSION_FILE` 最长保留 7 天 |
| 不支持直接导入 | JSON、CSV、YAML，需先转 XLSX / XLS |
| 不支持的操作 | 修改连接器类型、恢复已删除连接、删除数据集合、修改知识库已关联的数据来源 |

详见 [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md)。

**费用**：托管存储限时免费；OSS 下行流量按 OSS 计费单独收取（频繁实时读取时明显）；大模型解析器与模型调用按各自计费规则收取。

## 注意事项

- **描述即路由信号**：连接器描述过泛会导致智能体误选或漏选工具，写清「存了什么 + 什么场景用」。
- **检索能力边界**：搜索文件只按标题关键词匹配，不做正文语义检索；需要归纳文档内容时改用知识库 + 知识检索。获取表结构只返回字段定义，不返回数据行。
- **类目不承载权限**：类目仅用于组织与限定范围，数据隔离必须用不同业务空间。
- **凭证轮转**：对方系统换密钥后，新建身份验证配置 → 用新配置重建连接 → 验证后删旧连接。**不要在对方系统删除仍在使用的 OAuth 应用**，会导致全部相关连接立刻中断且无法通过重新授权恢复。
- **删除不可撤销**：删除连接后依赖它的智能体/客户端立即失去工具，运行中任务可能报错；删除连接不会删除身份验证配置。
- **最小权限**：语雀只读场景不勾写权限；数据库建议单独建只读账号；钉钉 MCP URL 中的 `key`、邮箱授权码等同密码，禁止贴入仓库/工单。
- **数据库**：执行 SQL 查询仅在「从 DMS 导入数据源」方式下支持；PostgreSQL 需 `wal_level=logical`；首次导入需开通 `AliyunServiceRoleForSFMAccessRDS` 与 `AliyunServiceRoleForAccessDMS` 两个服务关联角色（RAM 用户需主账号授权）。
- **解析耗时**：高峰时段解析可能数小时，避免重复提交同一批文件，大批量导入安排在非高峰。
- **OSS Bucket 不出现在下拉列表**：依次核对服务关联角色、`bailian-datahub-access=read` 标签、账号读权限；报错有时指向跨域配置，实际多为标签问题。

> **注意**：[OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) 的前置条件列出「已开通向量检索服务」，但同页与其他文档均说明 OSS 连接器为实时读取、不建索引。该项疑为旧版数据连接遗留描述，接入时以控制台实际校验为准。

> **注意**：文件连接器文档中的标签更新模式表仅列出 `OVERWRITE`（全量替换）一种，原文在此处截断，其他模式（如追加）未给出。使用标签更新接口前请以 API 参考或控制台实际选项确认。

## 旧版数据连接迁移

旧版控制台创建的数据连接需迁移后才能在新版 Connector 控制台管理。入口：Connector 控制台 → **数据连接迁移**，逐条点击「迁移」，迁移不改变已导入文件、类目与同步规则。

- 系统默认创建等部分连接器标记为**不支持迁移**，需在新版新建同类型连接器并重新导入/配置。
- 迁移按业务空间进行，多空间需逐个处理；迁移后需验证连接器状态、工具试调、智能体技能引用、工作流节点与同步规则。

> **注意**：一键迁移入口开放至 **2026 年 9 月 30 日**，逾期只能手动重建（重新建连接器、重新导入数据、重新配置同步规则）。详见 [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md)。

## 来源文档

- [开始使用](../../raw/application-user-guide/agent-context/overview/connector-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/connector-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/quickstart)
- [Connector](../../raw/application-user-guide/agent-context/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/overview)
- [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/concepts)
- [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-overview)
- [身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-guide)
- [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/create-config)
- [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oauth)
- [API Key 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/api-key)
- [连接的账户](../../raw/application-user-guide/agent-context/overview/auth-guide/connected-accounts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/connected-accounts)
- [连接 Apps](../../raw/application-user-guide/agent-context/overview/apps-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-guide)
- [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/file)
- [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-overview)
- [表格连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/table.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/table)
- [语雀](../../raw/application-user-guide/agent-context/overview/apps-guide/yuque.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yuque)
- [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/dingtalk)
- [QQ邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/qq-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/qq-mail)
- [网易邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/netease-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/netease-mail)
- [云效](../../raw/application-user-guide/agent-context/overview/apps-guide/yunxiao.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yunxiao)
- [Salesforce on Alibaba Cloud](../../raw/application-user-guide/agent-context/overview/apps-guide/salesforce.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/salesforce)
- [腾讯文档](../../raw/application-user-guide/agent-context/overview/apps-guide/tencent-docs.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/tencent-docs)
- [MaxCompute](../../raw/application-user-guide/agent-context/overview/apps-guide/maxcompute.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/maxcompute)
- [OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oss)
- [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/database)
- [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/migration)
- [参考](../../raw/application-user-guide/agent-context/overview/reference-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/reference-overview)
- [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/limits)
- [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/faq)


