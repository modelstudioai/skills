# agent context overview

Agent Context（Connector）是阿里云百炼把企业系统与数据接入智能体的统一连接层：在控制台完成一次授权，对应系统的能力就被自动封装成工具，通过 MCP 协议暴露给智能体调用。与知识库不同，Connector 默认不拉取、不切片、不建索引，工具被调用时实时访问原系统；只有文件/表格连接器这类平台托管型 App 会把数据副本存入平台。本文汇总核心概念、可连接的 App、关键参数、接入方式与配额限制，详见 [Connector](../../raw/application-user-guide/agent-context/overview.md)。

> **注意**：Connector 目前处于 Beta 阶段。概览文档称"连接 20 类系统"，而 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) 实际列出 19 个 App，且明确说明控制台可能出现文档未覆盖的 App。以控制台 **Apps** 页面实际显示为准。

## 核心概念

层级关系为：App → 身份验证配置（可选）→ 连接器 → 工具 → MCP。详见 [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md)。

| 概念 | 说明 |
| --- | --- |
| App | 可连接的系统类型（Apps 页面的每张卡片），如钉钉文档、语雀、MySQL |
| 身份验证配置 | 一套认证方式与凭证的定义，与 App 绑定；一个配置可被多个连接器复用，一个连接器只能选一个配置 |
| 连接器 | App 下的一个连接实例，保存凭证或存储配置；同一 App 可建多个（环境隔离、内容分区、账号区分） |
| 工具 | 连接建立后按 App 类型**自动生成**，不可手动增删；在 App 详情页「可用的工具」查看入参出参 |
| MCP | 对外服务协议，一个业务空间级地址即可访问该空间下全部已连接 App 的工具 |
| 业务空间 | 资源隔离边界，连接器、类目、文件、API Key 均归属某个空间，跨空间不可见 |

**与知识库的取舍**：需要从大量文档中语义归纳答案 → 知识库；需要在业务系统里查记录、写文档、发消息 → Connector。两者可并用。注意文件连接器的「搜索文件」只按**标题关键词**匹配，不做正文语义检索。

## 支持的 App 与接入方式

按连接前的准备方式分为四类：

| 类别 | App | 接入方式 / 需要准备 |
| --- | --- | --- |
| 需要身份验证配置 | Salesforce on Alibaba Cloud（OAuth 2.0）、MaxCompute（OAuth 2.0）、语雀（API Key） | 先建配置，连接时从下拉框选择 |
| 平台托管 | 文件连接器、表格连接器 | 填名称/描述，存储位置仅「使用平台存储」 |
| 阿里云资源 | OSS；MySQL、PostgreSQL、PolarDB-X 2.0 | OSS 需服务关联角色授权 + Bucket 打标签；数据库需在 DMS 录入数据源后导入 |
| 直填凭证 / 授权窗口 | 钉钉文档、钉钉表格、钉钉AI表格、钉钉待办、钉钉日历、钉钉机器人消息；QQ邮箱、网易邮箱；云效、腾讯文档 | 钉钉填含 `?key=` 的完整 MCP 接入地址；邮箱填地址+授权码；云效/腾讯文档走独立授权窗口 |

> **注意**：[核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) 中的「直接连接」分类只列了文件、表格、OSS 与三种数据库，未覆盖钉钉系列、邮箱系列和授权窗口类 App；后者的对话框字段与按钮（**提交** 而非 **确认**）以 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) 及各 App 页为准。

### 身份验证要点

- **OAuth 2.0**（Salesforce、MaxCompute）：Salesforce 必填组织域名（`xxx.my.salesforce.com`，非 `login.salesforce.com`）、Client ID / Client Secret（来自 External Client App）。Callback URL 必须完全一致：
  ```text
  https://connector.aliyuncs.com/api/v1/bailian/connector/runtime/oauth/callback
  ```
  OAuth Scopes 至少包含 `api`、`web`、`refresh_token, offline_access`。MaxCompute 无需任何凭证，仅一个可选 `Scope`。
- **API Key**（仅语雀）：填语雀个人设置 → Token 生成的个人访问令牌，需会员权益，Token 只完整展示一次。权限在创建时确定、事后不可改，只读场景不要勾写入权限。
- 钉钉接入地址、邮箱授权码、语雀 Token 均等同密码，平台加密存储且不回显；泄露后在来源系统重置并**重建连接**。

## 关键参数

### 连接器通用字段

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| 连接器名称 | 是 | 最多 64 字符，创建后可改；钉钉/邮箱/授权窗口类由平台生成 |
| 连接器描述 | 否 | 影响智能体是否选择该工具，建议写明数据内容与适用场景 |
| 存储位置 / 存储 Bucket / 数据来源 | 视 App | 托管类仅平台存储；OSS 选 Bucket；数据库从 DMS 单选 1 个数据源 |
| 连接器类型 | — | 创建后不可更改 |

### 平台托管类工具入参

| App | 工具 | 入参 |
| --- | --- | --- |
| 文件连接器 | 搜索文件 | `keyWord`（string，必填，标题关键词）；`maxCount`（integer，可选，默认 5，最大 10） |
| 文件连接器 | 获取文件 | `fileId`（string，必填） |
| 表格连接器 | 获取表结构 | `tableId`（string，可选）；`fuzzyTableName`（string，可选，模糊匹配表名） |

其余 App 的工具数量与参数由来源系统决定，以 App 详情页展开的入参出参为准。

### MCP 接入参数

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

- `{workspaceId}`：业务空间 ID，形如 `llm-xxxxxxxxxxxx`。
- 鉴权请求头：`Authorization: Bearer <DashScope API-Key>`，Key 必须属于连接器所在业务空间。
- 地址是业务空间级的：新增/删除连接器无需改配置，客户端刷新即可看到最新工具列表。

## 使用方式

以文件连接器为例（约 10 分钟，见 [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md)）：

1. **前置**：已开通百炼的阿里云账号、业务空间及其 ID、该空间的 DashScope API Key、一个支持 MCP 的客户端（如 Qoder、千问办公）。RAM 用户需主账号先授权。
2. **创建连接**：Apps → 目标 App → **连接**，填名称与描述（需配置的 App 先建身份验证配置）。
3. **确认工具**：进入 App 详情页，查看「已连接的用户」与「可用的工具」。
4. **导入数据**（托管类）：新建类目 → **导入数据** → 本地上传或 OSS 导入 → 选择解析方式与标签 → 等待解析完成。
5. **接入客户端**：在客户端配置上述 MCP 地址与 `Bearer` 鉴权头（或使用一键安装）。
6. **首次调用**：让智能体搜索文件并核对返回的下载链接。

OSS 批量导入的对象路径必须包含 Bucket 名，如 `my-bucket/docs/`（目录）或 `my-bucket/docs/foo.md`（单文件）；`/docs/` 为错误写法。Bucket 需打标签 `bailian-datahub-access=read`，该标签同时用于 OSS 连接器。

## 配额与限制

平台托管存储由文件与表格连接器**共用**一份额度，OSS/数据库/语雀等不占用。完整清单见 [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md)。

| 项 | 限制 |
| --- | --- |
| 文件数量 / 容量 | 200,000 个 / 1 TB，限时免费，超出需工单扩容 |
| 类目数量 | 500 个 / 业务空间，可工单扩容 |
| 标签 | 单文件最多 100 个；单标签 ≤ 32 字符；总长度 ≤ 700 字符 |
| 批量查询文件 | 20 个 / 次 |
| 文件查看窗口 | 仅展示最近 90 天导入的文件（超期不展示但不删除） |
| 会话文件 | `categoryType=SESSION_FILE` 最长保留 7 天 |
| 格式 | 文件支持 PDF/Word/Markdown/TXT；表格支持 XLSX/XLS；**不支持直接导入 JSON、CSV、YAML**，需先转 XLSX/XLS |
| 能力边界 | 连接器只能在控制台卡片删除；不支持删除数据集合；连接器类型不可改；知识库关联的数据来源创建后只读 |

费用方面：托管存储限时免费，但 OSS 下行流量按 OSS 计费单独收取，文档解析与模型调用按对应模型计费。

## 注意事项与排查

- **凭证失效**：连接器状态变为「已过期」后工具调用失败。统一处理方式是**新建身份验证配置 → 用新配置重建连接 → 验证后删除旧连接**；切勿在来源系统删除仍在使用的 OAuth 应用。
- **删除连接不可撤销**，依赖它的智能体/客户端会立刻失去工具；删除连接不会删除身份验证配置。云效等还需在来源系统侧撤销 `bailian-connector-runtime` 授权。
- **MCP 401**：鉴权头缺失或 Key 无效/过期，格式须为 `Bearer <API-Key>`，换 Key 后重启客户端。**404**：路径须为 `/api/v2/connector/mcp`（注意 `v2`）。**工具列表为空**：该空间尚无连接器，或配置中的业务空间 ID 与连接器所在空间不一致。
- **OSS Bucket 不出现在下拉列表**：依次检查服务关联角色是否初始化、标签是否为 `bailian-datahub-access=read`、账号是否有读权限。报错有时指向跨域配置，实际多为标签问题（导入报错 `10041495` 同理）。
- **数据库**：PostgreSQL 需 `wal_level=logical`；PolarDB-X 2.0 需地域支持私网；首次导入需开通 `AliyunServiceRoleForSFMAccessRDS` 与 `AliyunServiceRoleForAccessDMS`；执行 SQL 查询仅在 DMS 导入方式下支持。建议单独创建只读账号。
- **解析耗时**：高峰时段可能数小时，避免重复提交同一批文件；扫描件改用自定义解析设置。
- **数据隔离**：类目不承载权限控制，需要隔离访问时使用不同业务空间，并控制成员与 API Key 分发范围。

更多见 [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md)。

## 旧版数据连接迁移

旧版数据连接需迁移后才能在新版 Connector 控制台管理。迁移不改变数据本身，已导入文件、类目与同步规则继续可用；系统默认创建的连接器可能标记为「不支持迁移」，需手动新建并重导数据。迁移按业务空间逐个进行，完成后需核对连接器状态、工具、智能体技能与工作流节点、同步规则。

> **注意**：一键迁移入口开放至 **2026 年 9 月 30 日**，逾期只能手动重建。详见 [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md)。

## 来源文档

- [Connector](../../raw/application-user-guide/agent-context/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/overview)
- [开始使用](../../raw/application-user-guide/agent-context/overview/connector-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/connector-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/concepts)
- [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-overview)
- [身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-guide)
- [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/create-config)
- [API Key 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/api-key)
- [连接的账户](../../raw/application-user-guide/agent-context/overview/auth-guide/connected-accounts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/connected-accounts)
- [连接 Apps](../../raw/application-user-guide/agent-context/overview/apps-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-guide)
- [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oauth)
- [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-overview)
- [表格连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/table.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/table)
- [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/file)
- [语雀](../../raw/application-user-guide/agent-context/overview/apps-guide/yuque.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yuque)
- [QQ邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/qq-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/qq-mail)
- [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/dingtalk)
- [云效](../../raw/application-user-guide/agent-context/overview/apps-guide/yunxiao.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yunxiao)
- [网易邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/netease-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/netease-mail)
- [腾讯文档](../../raw/application-user-guide/agent-context/overview/apps-guide/tencent-docs.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/tencent-docs)
- [OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oss)
- [Salesforce on Alibaba Cloud](../../raw/application-user-guide/agent-context/overview/apps-guide/salesforce.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/salesforce)
- [MaxCompute](../../raw/application-user-guide/agent-context/overview/apps-guide/maxcompute.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/maxcompute)
- [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/database)
- [参考](../../raw/application-user-guide/agent-context/overview/reference-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/reference-overview)
- [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/limits)
- [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/migration)
- [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/faq)


