# agent context overview

Agent Context（Connector）是阿里云百炼为企业系统与数据接入智能体提供的统一连接层。在控制台完成一次授权后，外部系统的能力会被自动封装为标准工具，通过 MCP 协议暴露给智能体调用，无需逐个编写接口封装。与知识库不同，Connector 不拉取、不切片、不建索引，而是在工具被调用时实时访问原系统（平台托管的文件/表格除外）。

> **注意**：Connector 目前处于 Beta 阶段，App 列表与各 App 的连接能力仍在持续扩充，控制台可能出现文档尚未覆盖的 App，以页面实际显示为准。详见 [Connector](../../raw/application-user-guide/agent-context/overview.md)。

## 核心概念

理解以下几层模型后，所有操作都会变得直观（完整说明见 [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md)）：

| 概念 | 说明 |
| --- | --- |
| App | 可连接的系统类型，对应控制台 Apps 页面的每张卡片，如钉钉文档、语雀、MySQL |
| 身份验证配置 | 一套认证方式与凭证的定义，一个配置可被多个连接器共享，一个连接器只能选一个配置 |
| 连接器 | App 下的一个连接实例，保存凭证或存储配置；同一 App 下可创建多个 |
| 工具 | 连接器暴露给智能体的能力单元，创建成功后按 App 类型自动生成，不可手动增删 |
| MCP | Connector 对外提供服务的协议，一个地址即可访问业务空间下全部已连接工具 |
| 业务空间 | 资源隔离边界，连接器、类目、文件、API Key 均归属某个空间，跨空间不可见 |

### 与知识库的区别

- **知识库**：把数据拉进平台，切片并建立向量索引，适合从大量文档中语义召回、归纳答案。
- **Connector**：深入各类 App 内部执行操作（查记录、写文档、发消息），不做检索。两者可以并用。

## 支持的 App 与接入方式

当前支持约 20 类系统，按接入方式分为四类（完整清单见 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md)）：

### 1. 需要身份验证配置的 App

先创建身份验证配置，再在连接对话框的下拉框中选用：

| App | 身份验证方法 | 需要准备 |
| --- | --- | --- |
| Salesforce on Alibaba Cloud | OAuth 2.0 | 组织域名、External Client App 的 Client ID / Client Secret |
| MaxCompute | OAuth 2.0 | 无需凭证，仅可选 Scope |
| 语雀 | API Key | 语雀 Token（需会员权益，只展示一次） |

### 2. 直接连接的 App

在连接对话框里一次填完，不经过身份验证配置层：

| App | 用途 | 连接时填写 |
| --- | --- | --- |
| 文件连接器 | 托管 PDF、Word、Markdown 等非结构化文档 | 名称、描述、存储位置（仅平台存储） |
| 表格连接器 | 托管 XLSX / XLS 结构化表格 | 同上 |
| OSS | 实时读取 Bucket 中的文件，不产生副本 | 名称 + 选择 Bucket，完成服务关联角色授权 |
| MySQL / PostgreSQL / PolarDB-X 2.0 | 实时查询业务数据库 | 名称 + 从 DMS 导入数据源 |

### 3. 特殊字段的 App

- **钉钉系列**（文档、表格、AI 表格、待办、日历、机器人消息，共 6 个）：只需粘贴钉钉 AI 应用服务市场签发的完整 MCP 接入地址（含 `?key=` 参数），每个 App 各需一个地址。见 [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md)。
- **QQ 邮箱 / 网易邮箱**：填邮箱地址 + 授权码（开启 IMAP/SMTP 服务后生成），加密存储。

### 4. 通过授权窗口连接的 App

不弹对话框，新开独立窗口在对方系统完成授权：**云效**（Codeup 代码库、分支、提交、合并请求）、**腾讯文档**（读取、创建、编辑在线文档）。前提是浏览器已登录对应账号。

## 关键参数

### MCP 接入地址

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

- 地址是**业务空间级别**的，新增或删除连接器不需要改配置，客户端刷新即可看到最新工具列表。
- 鉴权请求头格式为 `Bearer <API-Key>`，Key 须属于连接器所在业务空间。
- 路径版本号是 `v2`，写成其他版本会返回 404。

### 典型工具的入参

工具由 App 类型决定，以下为平台托管类连接器的固定工具（见 [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md)）：

| 工具 | 入参 |
| --- | --- |
| 搜索文件 | `keyWord`（string，必填）：标题关键词；`maxCount`（integer，可选）：默认 5，最大 10 |
| 获取文件 | `fileId`（string，必填） |
| 获取表结构 | `tableId`（string，可选）；`fuzzyTableName`（string，可选，支持模糊查询） |

> **注意**：搜索文件按**标题关键词**匹配，不做正文语义检索；获取表结构返回的是字段定义而非数据行。需要从文档内容归纳答案时，应把文件导入知识库并使用知识检索。

### 通用字段约束

- 连接器名称：最多 64 个字符，创建后可修改。
- 连接器描述：非必填，但**直接影响智能体选择工具的准确度**，建议写明数据内容与适用场景。
- 连接器类型：创建后不可更改，只能新建。

## 使用方式

### 快速开始（约 10 分钟）

以文件连接器为例走通完整流程（详见 [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md)）：

1. **创建连接**：Apps 页面 → 文件连接器 → 连接，填写名称与描述。
2. **确认工具**：进入详情页查看自动生成的「搜索文件」「获取文件」工具及入参出参。
3. **导入文件**：新建类目 → 导入数据（本地上传或 OSS 批量导入）→ 等待解析完成。
4. **接入客户端**：在支持 MCP 的客户端（如 Qoder、千问办公）配置上述 MCP 地址与 API Key。
5. **首次调用**：让智能体查找文件并核对下载链接。

前置条件：已开通百炼的阿里云账号、业务空间 ID（形如 `llm-xxxxxxxxxxxx`）、该空间的 DashScope API Key、支持 MCP 的客户端。RAM 用户需主账号先完成授权。

### 身份验证配置流程

两步向导：选择 App → 填写凭证（见 [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md)）。也可从连接对话框的下拉框直接跳转创建，控制台会预选当前 App。

Salesforce 的 OAuth 配置要点（见 [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md)）：

- Callback URL 必须精确设置为 `https://connector.aliyuncs.com/api/v1/bailian/connector/runtime/oauth/callback`。
- OAuth Scopes 至少勾选 `api`、`web`、`refresh_token, offline_access` 三项。
- 组织域名填自己组织的地址（`xxx.my.salesforce.com`），不是 `login.salesforce.com`，沙箱与生产域名不同。

### 凭证轮转

对方系统更换密钥后，标准处理方式为：**新建配置填入新凭证 → 用新配置重建连接 → 确认可用后删除旧连接**。

> **注意**：不要在对方系统直接删除仍在使用的 OAuth 应用，所有基于它的连接会立刻中断且无法通过重新授权恢复。

### 旧版数据连接迁移

旧版数据连接需迁移后才能在新版 Connector 控制台管理。迁移入口在 Connector 控制台左侧导航「数据连接迁移」，逐条点击迁移即可，数据本身不变。部分条目（如系统默认创建的连接器）标记为不支持迁移，需手动重建。

> **注意**：一键迁移入口开放至 **2026 年 9 月 30 日**，逾期需手动重建连接器、重新导入数据和同步规则。详见 [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md)。

## 限制和注意事项

### 配额（平台托管存储，文件与表格连接器共用）

| 项 | 限制 |
| --- | --- |
| 文件数量 | 最多 200,000 个 |
| 存储容量 | 1 TB（限时免费） |
| 类目数量 | 500 个 / 业务空间（可工单扩容） |
| 单文件标签数 | 100 个；单标签 ≤ 32 字符，总长 ≤ 700 字符 |
| 批量查询文件 | 20 个 / 次 |
| 文件查看窗口 | 仅展示最近 90 天内导入的文件（超期不展示但不删除） |
| 会话文件（`SESSION_FILE`） | 最长保留 7 天 |

OSS、数据库、语雀等连接器数据保留在原系统，不占用此额度。完整约束见 [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md)。

### 格式限制

- 文件连接器支持 PDF、Word、Markdown、TXT 等；表格连接器仅支持 XLSX / XLS。
- **JSON、CSV、YAML 不支持直接导入**，需先转换为 XLSX / XLS 再通过表格连接器导入。

### 能力边界

- 连接器类型创建后不可修改；删除不可撤销，依赖它的智能体和客户端会立刻失去对应工具。
- 平台暂不支持删除数据集合；知识库创建后数据来源只读，更换需重建知识库。
- 类目不承载权限控制，数据隔离请使用不同业务空间。
- OSS 访问要求 Bucket 带标签 `bailian-datahub-access=read`，缺失时报错信息可能误指向跨域配置，先核对标签。
- 数据库执行 SQL 的能力仅在通过 DMS 导入数据源的方式下支持；PostgreSQL 需 `wal_level=logical`；建议单独创建只读账号。

### 费用

平台托管存储限时免费，但以下费用独立计算：

- **OSS 下行流量费**：实时读取 Bucket 时由 OSS 按其计费规则收取，频繁读取时较明显。控制成本可改为一次性导入平台托管。
- **文档解析与模型调用**：使用大模型类解析器或智能体调用模型时按相应模型计费。

### 常见故障速查

| 现象 | 排查方向 |
| --- | --- |
| MCP 返回 401 | 请求头缺 `Bearer <API-Key>`，或 Key 无效/过期；换 Key 后需重启客户端 |
| MCP 返回 404 | 路径应为 `/api/v2/connector/mcp` |
| 已连接但工具列表为空 | 空间下无连接器，或客户端配置的空间 ID 与连接器所在空间不一致 |
| 工具调用突然失败 | 连接器凭证过期，状态变为「已过期」，需重新授权重建 |
| 解析耗时长/超时 | 高峰时段可能需数小时，勿重复提交，大批量安排在非高峰时段 |

更多问题见 [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md)。

## 来源文档

- [Connector](../../raw/application-user-guide/agent-context/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/overview)
- [开始使用](../../raw/application-user-guide/agent-context/overview/connector-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/connector-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/concepts)
- [身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-guide)
- [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oauth)
- [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-overview)
- [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/create-config)
- [API Key 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/api-key)
- [连接的账户](../../raw/application-user-guide/agent-context/overview/auth-guide/connected-accounts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/connected-accounts)
- [连接 Apps](../../raw/application-user-guide/agent-context/overview/apps-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-guide)
- [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-overview)
- [表格连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/table.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/table)
- [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/file)
- [QQ邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/qq-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/qq-mail)
- [网易邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/netease-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/netease-mail)
- [云效](../../raw/application-user-guide/agent-context/overview/apps-guide/yunxiao.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yunxiao)
- [腾讯文档](../../raw/application-user-guide/agent-context/overview/apps-guide/tencent-docs.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/tencent-docs)
- [Salesforce on Alibaba Cloud](../../raw/application-user-guide/agent-context/overview/apps-guide/salesforce.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/salesforce)
- [OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oss)
- [MaxCompute](../../raw/application-user-guide/agent-context/overview/apps-guide/maxcompute.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/maxcompute)
- [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/database)
- [参考](../../raw/application-user-guide/agent-context/overview/reference-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/reference-overview)
- [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/migration)
- [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/limits)
- [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/faq)
- [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/dingtalk)
- [语雀](../../raw/application-user-guide/agent-context/overview/apps-guide/yuque.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yuque)


