# agent context overview

Connector 是阿里云百炼把企业系统与数据接入智能体的统一连接层：在控制台完成一次授权，外部系统的能力就被封装成标准工具，通过 MCP 协议暴露给智能体调用。它不拉取数据、不切片、不建索引（平台托管的文件/表格除外），调用时直接访问原系统，适合"查一条记录、写一份文档、发一条消息"这类需要深入业务系统的场景。本文汇总核心模型、支持的 App、关键参数、接入方式与配额限制，供开发者快速定位所需信息。

> **注意**：Connector 目前处于 Beta 阶段，App 列表与各 App 的连接能力仍在陆续开放，控制台实际显示可能超出本文覆盖范围，以页面为准。详见 [Connector](../../raw/application-user-guide/agent-context/overview.md)。

## 核心概念与层级关系

理解五层模型后，所有操作都会变得直观（完整说明见 [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md)）：

| 概念 | 含义 | 关键点 |
| --- | --- | --- |
| App | 可连接的系统类型，对应 Apps 页面的每张卡片 | 代表一类系统（如 MySQL），不是某次具体连接 |
| 身份验证配置 | 一套认证方式与凭证的定义（蓝图） | 一个配置可被多个连接器共享；一个连接器只能选一个配置；与 App 绑定，不可跨 App 复用 |
| 连接器 | App 下的一个连接实例 | 同一 App 可建多个（环境隔离、内容分区、账号区分）；创建后类型不可更改 |
| 工具 | 连接器暴露给智能体的能力单元 | 由 App 类型自动生成，不能手动增删或改参数 |
| MCP | Connector 对外提供服务的协议 | 地址为业务空间级别，新增/删除连接器无需改客户端配置 |

**业务空间**是资源隔离边界：连接器、类目、文件、API Key 都归属某个业务空间，跨空间不可见。MCP 地址中的 `{workspaceId}` 决定客户端能访问哪个空间的数据。类目不承载权限控制，需要隔离数据访问时用不同业务空间。

### 与知识库的取舍

| | Connector | 知识库 |
| --- | --- | --- |
| 数据处理 | 不拉取、不切片、不建索引，实时访问原系统 | 拉入平台，切片并建向量索引 |
| 数据源 | 各类企业系统，含 SaaS | 以导入的文档为主 |
| 能力 | App 内的各种操作，不做语义检索 | 语义检索召回 |

需要从大量文档归纳答案用知识库；需要在业务系统里读写用 Connector。两者可并用。

## 支持的 App 与接入方式

按"连接前要做什么"分为四类，这是接入前最关键的判断（清单见 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md)）。

### 需要先建身份验证配置（3 个）

| App | 身份验证方法 | 需要准备 |
| --- | --- | --- |
| Salesforce on Alibaba Cloud | OAuth 2.0 | 组织域名、External Client App 的 Client ID / Client Secret |
| MaxCompute | OAuth 2.0 | 无需凭证，仅可选 Scope |
| 语雀 | API Key | 语雀 Token（需会员权益） |

判断方法：单击卡片上的**连接**，若对话框只有一个**选择身份验证配置**下拉框，即属此类。

### 直接连接（对话框内一次填完）

| App | 用途 | 自动生成的工具 |
| --- | --- | --- |
| 文件连接器 | 托管 PDF / Word / Markdown / TXT | 搜索文件、获取文件 |
| 表格连接器 | 托管 XLSX / XLS | 获取表结构 |
| OSS | 实时读取 Bucket 文件，不产生副本 | 访问 Bucket 文件的工具 |
| MySQL / PostgreSQL / PolarDB-X 2.0 | 实时 SQL 查询 | 查询数据库的工具（先返回表结构） |

- 文件/表格连接器：**存储位置**只有"使用平台存储"一个选项。
- OSS：基于服务关联角色，无需 AccessKey；Bucket 必须打标签 `bailian-datahub-access=read`。
- 数据库：从 DMS 导入数据源，首次需开通 `AliyunServiceRoleForSFMAccessRDS` 与 `AliyunServiceRoleForAccessDMS` 两个服务关联角色；每次导入仅支持选 1 个数据源。PostgreSQL 需 `wal_level=logical`，PolarDB-X 2.0 需实例地域支持私网访问。**执行 SQL 查询的能力仅在 DMS 导入方式下支持**。

### 单字段 / 双字段直连（按钮是"提交"而非"确认"）

| App | 填写内容 |
| --- | --- |
| 钉钉文档、钉钉表格、钉钉AI表格、钉钉待办、钉钉日历、钉钉机器人消息 | 各一个含密钥的 MCP StreamableHttp URL，形如 `https://mcp-gw.dingtalk.com/server/xxx?key=yyy` |
| QQ邮箱 / 网易邮箱 | 邮箱地址 + 授权码（开启 IMAP/SMTP 后生成） |

钉钉地址在钉钉 AI 应用服务市场的 MCP 页签获取，**必须包含 `?key=` 参数**，6 个 App 各需独立地址，不能共用。邮箱与钉钉这两类对话框没有名称/描述字段，连接名由平台生成后可改名。

### 授权窗口连接（无需准备凭证）

| App | 前置条件 | 能力 |
| --- | --- | --- |
| 云效 | 浏览器已登录云效且账号在目标组织内 | Codeup 代码库、分支、文件、提交、合并请求 |
| 腾讯文档 | 浏览器可访问 `docs.qq.com` | 文档读取、创建编辑与管理 |

单击**连接**会新开独立窗口完成授权，需允许浏览器弹窗。授权用的是窗口中当前登录的账号，换账号要先切换登录状态。

## 关键参数

### MCP 接入地址

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

- 鉴权请求头：`Bearer <API-Key>`，Key 须属于连接器所在业务空间。
- 路径版本号是 `v2`，写成其他版本会返回 404。
- 一个地址即可访问该业务空间下全部已连接 App 的工具，客户端刷新后即可看到最新工具列表。

### 自动生成的工具入参

| 工具 | 入参 |
| --- | --- |
| 搜索文件（文件连接器） | `keyWord`（string，必填）标题关键词；`maxCount`（integer，可选）默认 5，最大 10 |
| 获取文件（文件连接器） | `fileId`（string，必填） |
| 获取表结构（表格连接器） | `tableId`（string）、`fuzzyTableName`（string，支持模糊匹配），两者均非必填 |

其余 App 的工具数量与参数由 App（或服务提供方）决定，在 App 详情页的**可用的工具**区域展开查看入参出参。

> **注意**：文件连接器的"搜索文件"按**标题关键词**匹配，不做正文语义检索；表格连接器的"获取表结构"返回字段定义而非数据行。需要正文语义召回时请把文件导入知识库并使用知识检索，不要指望这两个工具替代 RAG。

### 通用字段与 OAuth 配置

| 字段 | 约束 |
| --- | --- |
| 连接器名称 | 必填（部分 App 除外），最多 64 字符，创建后可改 |
| 连接器描述 | 可选，但**直接影响智能体选择工具的准确度**，应写明数据内容与适用场景 |
| 配置名称 | 可选，建议标明环境/用途，如"生产环境" |

Salesforce OAuth 关键配置（见 [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md)）：

- Callback URL 必须完全一致：`https://connector.aliyuncs.com/api/v1/bailian/connector/runtime/oauth/callback`
- OAuth Scopes 至少包含 `api`、`web`、`refresh_token, offline_access`
- 组织域名填自己组织的地址（`xxx.my.salesforce.com`），不是 `login.salesforce.com`；沙箱与生产域名不同

## 使用方式

### 最短路径（约 10 分钟）

以文件连接器跑通全流程，详细步骤见 [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md)：

1. **创建连接**：Apps → 文件连接器 → 连接，填名称与描述，存储位置选平台存储。
2. **确认工具**：进入 App 详情页，查看自动生成的搜索文件 / 获取文件。
3. **导入数据**：新建类目 → 导入数据 → 本地上传（或 OSS 批量导入）→ 等待解析完成。
4. **接入客户端**：在支持 MCP 的客户端（如 Qoder、千问办公）配置上述 MCP 地址与 API Key。
5. **首次调用**：让智能体查找文件并核对返回的下载链接。

前置条件：已开通百炼的阿里云账号、业务空间及其 ID（形如 `llm-xxxxxxxxxxxx`）、属于该空间的 DashScope API Key、一个支持 MCP 的客户端。RAM 用户需主账号先完成授权。

### 身份验证配置的两种入口

- 左侧导航 **身份验证配置** → 创建身份验证配置 → 选 App → 填凭证 → 完成。
- 或在 App 连接对话框展开下拉框，显示"暂无配置"时点击下方**创建身份验证配置**，控制台会新页面打开并预选当前 App。保存后回到 Apps 重新打开对话框即可选用。

### 数据导入的两条 OSS 路径

| 路径 | 数据位置 | 适用 |
| --- | --- | --- |
| OSS 连接器 | 保留在 OSS，实时读取 | 持续变化的 Bucket 内容 |
| 文件连接器的 OSS 批量导入 | 副本存入平台 | 一次性导入已有文件 |

OSS 导入的对象路径**必须包含 Bucket 名称**：`my-bucket/docs/` 表示目录下全部文件，`my-bucket/docs/foo.md` 表示单文件，`/docs/` 是错误写法。两条路径都要求服务关联角色已初始化且 Bucket 已打 `bailian-datahub-access=read` 标签。

### 凭证轮转的标准动作

Token 过期、密钥轮转或 OAuth 应用停用后，连接状态变为**已过期**，工具调用失败。处理方式统一为：在对方系统生成新凭证 → 新建身份验证配置 → 用新配置重建连接 → 确认可用后删除旧连接。

> **注意**：不要在对方系统删除仍在使用的 OAuth 应用，所有基于它的连接会立刻中断且无法通过重新授权恢复。删除连接不会删除身份验证配置，配置可继续复用。

## 限制与注意事项

### 配额（详见 配额与限制）

平台托管存储仅对文件/表格连接器生效，两者共用额度；OSS、数据库、语雀等不占用。

| 项 | 限制 |
| --- | --- |
| 文件数量 / 容量 | 200,000 个 / 1 TB，限时免费 |
| 类目数量 | 500 个 / 业务空间（可工单扩容） |
| 单文件标签数 | 100 个；单标签 ≤ 32 字符；总长度 ≤ 700 字符 |
| 批量查询文件 | 20 个 / 次 |
| 文件查看窗口 | 仅展示最近 90 天内导入的文件，超期不展示但不删除 |
| 会话文件 | `categoryType=SESSION_FILE` 最长保留 7 天 |
| 不支持直接导入 | JSON、CSV、YAML，需先转 XLSX / XLS |

### 能力边界

- 连接器类型创建后不可更改，只能新建。
- 删除连接不可撤销，依赖它的智能体与客户端会立刻失去对应工具，正在运行的任务可能报错。
- 平台暂不支持删除数据集合，需要隔离时新建集合并迁移文件。
- 知识库创建后数据来源只读，更换需重建知识库。
- 删除连接器只能在控制台卡片上操作（悬停才出现**详情** / **删除**按钮）。

### 费用

平台托管存储限时免费，但以下费用独立计算：OSS 下行流量费（频繁读取同一 Bucket 时较明显，可考虑一次性导入平台）、大模型类文档解析器与智能体模型调用费。

### 常见故障速查

| 现象 | 排查方向 |
| --- | --- |
| MCP 返回 401 | 请求头是否为 `Bearer <API-Key>`、Key 是否有效；换 Key 后需重启客户端 |
| MCP 返回 404 | 路径应为 `/api/v2/connector/mcp` |
| 已连接但工具列表为空 | 该业务空间尚无连接器，或客户端配置的空间 ID 与连接器所在空间不一致 |
| 工具调用突然失败 | 连接器状态是否已过期 |
| OSS Bucket 不在下拉列表 | 依次核对服务关联角色、Bucket 标签、账号读权限（报错有时指向跨域，实际多为标签问题） |
| 解析耗时长 / 超时 | 高峰时段可能数小时，避免重复提交同批文件 |
| 授权窗口无反应 | 浏览器拦截弹窗 |

更多条目见 [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md)。

### 旧版数据连接迁移

旧版数据连接需迁移后才能在新版 Connector 控制台管理。迁移不改变数据本身，已导入文件、类目与同步规则继续可用；部分条目（如系统默认创建的连接器）标记为不支持迁移，需手动重建。

> **注意**：一键迁移入口开放至 **2026 年 9 月 30 日**，逾期只能手动重建连接器、重新导入数据与配置同步规则。迁移在业务空间内进行，多空间需逐个处理。建议先迁一个非关键连接器验证影响面，再批量处理。详见 [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md)。

### 安全建议

- 凭证（语雀 Token、钉钉 URL 中的 `key`、邮箱授权码）等同密码，平台加密存储且不回显，但不要贴进聊天工具、工单或代码仓库。
- 只读场景不授予写权限；一个用途一个凭证；团队共享资源用团队账号而非个人账号。
- 数据库建议单独创建只读账号，仅授予必要库表权限。
- 涉密数据使用独立业务空间隔离，严格控制成员与 API Key 分发范围。

## 来源文档

- [开始使用](../../raw/application-user-guide/agent-context/overview/connector-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/connector-start-using)
- [Connector](../../raw/application-user-guide/agent-context/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/overview)
- [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/quickstart)
- [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/concepts)
- [身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-guide)
- [身份验证概览](../../raw/application-user-guide/agent-context/overview/auth-guide/auth-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/auth-overview)
- [创建身份验证配置](../../raw/application-user-guide/agent-context/overview/auth-guide/create-config.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/create-config)
- [API Key 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/api-key)
- [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oauth)
- [连接的账户](../../raw/application-user-guide/agent-context/overview/auth-guide/connected-accounts.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/connected-accounts)
- [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-overview)
- [连接 Apps](../../raw/application-user-guide/agent-context/overview/apps-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/apps-guide)
- [文件连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/file.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/file)
- [语雀](../../raw/application-user-guide/agent-context/overview/apps-guide/yuque.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yuque)
- [表格连接器](../../raw/application-user-guide/agent-context/overview/apps-guide/table.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/table)
- [QQ邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/qq-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/qq-mail)
- [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/dingtalk)
- [网易邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/netease-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/netease-mail)
- [腾讯文档](../../raw/application-user-guide/agent-context/overview/apps-guide/tencent-docs.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/tencent-docs)
- [云效](../../raw/application-user-guide/agent-context/overview/apps-guide/yunxiao.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yunxiao)
- [Salesforce on Alibaba Cloud](../../raw/application-user-guide/agent-context/overview/apps-guide/salesforce.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/salesforce)
- [MaxCompute](../../raw/application-user-guide/agent-context/overview/apps-guide/maxcompute.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/maxcompute)
- [OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oss)
- [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/database)
- [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/migration)
- [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/limits)
- [参考](../../raw/application-user-guide/agent-context/overview/reference-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/reference-overview)
- [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/faq)


