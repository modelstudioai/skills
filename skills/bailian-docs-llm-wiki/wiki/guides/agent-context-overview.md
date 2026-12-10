# agent context overview

Connector 是阿里云百炼把企业系统与数据接入智能体的统一连接层：在控制台完成一次授权，外部系统的能力就被封装成标准工具，通过 MCP 协议暴露给智能体调用。它不拉取数据、不切片建索引，多数 App 在工具被调用时实时访问原系统；只有文件/表格连接器把数据副本托管在平台。本页汇总核心概念、支持的 App、关键参数、MCP 接入方式与配额限制，供开发者快速定位所需文档。

> **注意**：Connector 目前处于 Beta 阶段，App 列表与各 App 的连接能力仍在扩充，控制台可能出现文档未覆盖的 App，以页面实际显示为准（见 [Connector](../../raw/application-user-guide/agent-context/overview.md)）。

## 核心概念与层级关系

理解五层模型后，所有操作都是同一套流程的组合（详见 [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md)）：

| 概念 | 含义 |
| --- | --- |
| App | 可连接的系统类型，对应 Apps 页面的一张卡片（如钉钉文档、MySQL），不是某次具体连接 |
| 身份验证配置 | 一套认证方式与凭证的定义，与 App 绑定；一个配置可被多个连接器共享，一个连接器只能选一个配置 |
| 连接器 | App 下的连接实例，保存凭证或存储配置；创建后类型不可更改 |
| 工具 | 连接器暴露给智能体的能力单元，按 App 类型自动生成，不能手动增删 |
| MCP | 对外服务协议，一个业务空间级地址即可访问该空间下全部已连接 App 的工具 |

业务空间是资源隔离边界：连接器、类目、文件、API Key 都归属某个业务空间，跨空间不可见。

**与知识库的取舍**：需要从大量文档中归纳答案用知识库（拉取 + 切片 + 向量检索）；需要在业务系统里查一条记录、写一份文档、发一条消息用 Connector。两者可以并用。

## 支持的 App 与接入方式

完整清单见 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md)。按连接前的准备动作分为四类：

### 需要先建身份验证配置（3 个）

| App | 身份验证方法 | 需要准备 |
| --- | --- | --- |
| Salesforce on Alibaba Cloud | OAuth 2.0 | 组织域名、External Client App 的 Client ID / Client Secret |
| MaxCompute | OAuth 2.0 | 无需凭证，仅可选 Scope |
| 语雀 | API Key | 语雀个人访问令牌（需会员权益） |

判断方法：单击 App 卡片的 **连接**，若对话框只有一个 **选择身份验证配置** 下拉框，即属于这一类。

### 直接连接

| App | 连接时填什么 | 自动生成的工具 |
| --- | --- | --- |
| 文件连接器 | 名称、描述、存储位置（仅平台存储） | 搜索文件、获取文件 |
| 表格连接器 | 同上 | 获取表结构 |
| OSS | 名称、描述、存储 Bucket + 服务关联角色授权 | 访问 Bucket 文件的工具 |
| MySQL / PostgreSQL / PolarDB-X 2.0 | 名称、描述，从 DMS 导入数据源 + 地址端口 | 查询数据库的工具 |

### 单字段 / 双字段直连

- **钉钉系列**（钉钉文档、钉钉表格、钉钉AI表格、钉钉待办、钉钉日历、钉钉机器人消息）：只填一个含密钥的 MCP 接入地址，形如 `https://mcp-gw.dingtalk.com/server/xxx?key=yyy`，必须包含 `?key=`。每个 App 各需一个地址，不能共用。按钮是 **提交**。
- **QQ邮箱 / 网易邮箱**：只填邮箱地址与授权码（非登录密码，需在邮箱设置开启 IMAP/SMTP 后生成），加密存储。无名称/描述字段，名称由平台生成后可改。按钮是 **提交**。

### 授权窗口连接（无需准备凭证）

- **云效**：浏览器已登录云效且账号在目标组织内，新窗口确认授权 `bailian-connector-runtime`，可读取 Codeup 代码库、分支、文件、提交、合并请求。
- **腾讯文档**：在 `docs.qq.com` 授权窗口登录并同意，覆盖文档读取、创建编辑与管理。

## 关键参数

### 通用字段

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| 连接器名称 | 是（钉钉/邮箱除外） | 最多 64 字符，创建后可改 |
| 连接器描述 | 否 | 直接影响智能体选择工具的准确度，建议写明数据内容与适用场景 |
| 配置名称 | 否 | 区分同一 App 下多个身份验证配置，建议标明环境/用途 |

### 自动生成工具的入参

| 工具 | 入参 |
| --- | --- |
| 搜索文件（文件连接器） | `keyWord`（string，必填，标题关键词）；`maxCount`（integer，可选，默认 5，最大 10） |
| 获取文件（文件连接器） | `fileId`（string，必填） |
| 获取表结构（表格连接器） | `tableId`（string）、`fuzzyTableName`（string，支持模糊匹配），均非必填 |

其余 App 的工具数量与参数由 App（或服务提供方）决定，在 App 详情页 **可用的工具** 区域展开查看入参出参。

### OAuth 回调与 Scope

Salesforce External Client App 的 Callback URL 必须完全一致：

```text
https://connector.aliyuncs.com/api/v1/bailian/connector/runtime/oauth/callback
```

OAuth Scopes 至少勾选 `api`、`web`、`refresh_token, offline_access`。组织域名填自己组织的地址（`xxx.my.salesforce.com`），不是 `login.salesforce.com`，沙箱与生产域名不同。MaxCompute 的 OAuth 配置只有可选 Scope，可直接完成。

### OSS 与数据库的前置开关

- OSS Bucket 必须打标签 `bailian-datahub-access=read`，并完成服务关联角色初始化，否则 Bucket 不出现在下拉列表。
- 数据库需先在 DMS 录入实例；首次导入会要求开通 `AliyunServiceRoleForSFMAccessRDS` 与 `AliyunServiceRoleForAccessDMS`。PostgreSQL 需 `wal_level=logical`；PolarDB-X 2.0 需实例地域支持私网访问。执行 SQL 查询仅在「从 DMS 导入数据源」方式下支持。

## 使用方式

### 最短路径（约 10 分钟）

以文件连接器跑通全流程，步骤见 [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md)：创建连接 → 确认自动生成的工具 → 新建类目并导入文件、等待解析 → 配置 MCP 接入客户端 → 首次调用并核对下载链接。

前置条件：已开通百炼的阿里云账号、业务空间及其 ID（形如 `llm-xxxxxxxxxxxx`）、属于该空间的 DashScope API Key、一个支持 MCP 的客户端（如 Qoder、千问办公）。RAM 用户需主账号先完成授权。

### MCP 接入

业务空间级地址，新增或删除连接器无需改配置，客户端刷新即可看到最新工具列表：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

鉴权请求头格式为 `Bearer <API-Key>`。常见错误对照（详见 [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md)）：

| 现象 | 原因 |
| --- | --- |
| 401 | 请求头缺失或 API Key 无效/过期；换 Key 后需重启客户端 |
| 404 | 路径写错，注意版本号是 `v2` |
| 已连接但工具列表为空 | 该空间下无任何已连接 App，或配置中的业务空间 ID 与建连接器的空间不一致 |
| 工具调用突然失败 | 连接器凭证过期，状态变为「已过期」，需重新授权 |

### 凭证轮转的标准做法

对方系统更换密钥/Token 后，原配置失效、相关连接一并失败。处理方式统一为：**新建身份验证配置填入新凭证 → 用新配置重建连接 → 确认可用后删除旧连接**。不要在对方系统删除仍在使用的 OAuth 应用，那会让所有相关连接立刻中断且无法通过重新授权恢复。删除连接不会删除身份验证配置。

## 限制和注意事项

### 平台托管存储配额

仅对文件/表格连接器生效，两者共用额度；OSS、数据库、语雀等数据留在原系统，不占用（详见 [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md)）。

| 项 | 限制 |
| --- | --- |
| 文件数量 / 容量 | 200,000 个 / 1 TB，限时免费，超出需工单扩容 |
| 类目数量 | 500 个 / 业务空间，可扩容 |
| 单文件标签数 / 单标签长度 / 标签总长度 | 100 个 / 32 字符 / 700 字符 |
| 批量按 ID 查询文件 | 20 个 / 次 |
| 文件查看窗口 | 仅展示最近 90 天内导入的文件，超期不展示但不删除 |
| 会话文件（`categoryType=SESSION_FILE`） | 最长保留 7 天 |
| 不支持直接导入 | JSON、CSV、YAML，需先转 XLSX/XLS 走表格连接器 |

### 能力边界

- 连接器类型创建后不可修改，只能新建；删除不可撤销，依赖它的智能体/客户端会立刻失去工具。
- 平台暂不支持删除数据集合；知识库创建后数据来源只读，更换需重建知识库。
- 类目仅用于组织与限定检索范围，**不承载权限控制**；需要隔离数据访问请用不同业务空间。
- 文件连接器的「搜索文件」按标题关键词匹配，不做正文语义检索；需要内容归纳请改用知识库。
- 表格连接器是导入时的快照，数据持续变化时用数据库连接器。

### 费用

平台托管存储限时免费，但以下费用独立计算：OSS 下行流量费（频繁实时读取同一 Bucket 时明显，可考虑一次性导入平台）、大模型类文档解析器与智能体模型调用费用。

### 旧版数据连接迁移

旧版数据连接需迁移后才能在新版 Connector 控制台管理，一键迁移入口开放至 **2026 年 9 月 30 日**，逾期需手动重建连接器、重导数据、重配同步规则。迁移不改变数据本身，按业务空间逐个处理；标记「不支持迁移」的条目（如系统默认创建的连接器）需新建同类型连接器。流程与检查清单见 [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md)。

> **注意**：[Connector](../../raw/application-user-guide/agent-context/overview.md) 概述称「连接 20 类系统」，而 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) 实际列出的 App 为 18 个（含钉钉 6 个、数据库 3 个）。Beta 期间数量口径不一致，规划时以控制台 Apps 页面为准。

> **注意**：文件连接器与表格连接器的文档均声明「最大 200,000 个文件、1 TB」，容易被理解为各自独立额度；[配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) 明确两者**共用同一份**额度，按合计容量规划。

> **注意**：OSS 连接器的前置条件包含「已开通向量检索服务」，但 Connector 本身不做切片与向量索引（见核心概念）。该项疑为沿用旧版数据连接的依赖描述，遇到授权/列表异常时优先核对服务关联角色与 Bucket 标签，再确认此依赖是否仍必需。

## 来源文档

- [Connector](../../raw/application-user-guide/agent-context/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/overview)
- [开始使用](../../raw/application-user-guide/agent-context/overview/connector-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/connector-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/concepts)
- [身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-guide)
- [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-overview)
- [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oauth)
- [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/create-config)
- [连接 Apps](../../raw/application-user-guide/agent-context/overview/apps-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-guide)
- [连接的账户](../../raw/application-user-guide/agent-context/overview/auth-guide/connected-accounts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/connected-accounts)
- [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-overview)
- [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/file)
- [表格连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/table.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/table)
- [语雀](../../raw/application-user-guide/agent-context/overview/apps-guide/yuque.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yuque)
- [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/dingtalk)
- [QQ邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/qq-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/qq-mail)
- [网易邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/netease-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/netease-mail)
- [云效](../../raw/application-user-guide/agent-context/overview/apps-guide/yunxiao.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yunxiao)
- [腾讯文档](../../raw/application-user-guide/agent-context/overview/apps-guide/tencent-docs.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/tencent-docs)
- [Salesforce on Alibaba Cloud](../../raw/application-user-guide/agent-context/overview/apps-guide/salesforce.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/salesforce)
- [MaxCompute](../../raw/application-user-guide/agent-context/overview/apps-guide/maxcompute.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/maxcompute)
- [OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oss)
- [参考](../../raw/application-user-guide/agent-context/overview/reference-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/reference-overview)
- [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/database)
- [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/migration)
- [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/limits)
- [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/faq)
- [API Key 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/api-key)


