# agent context overview

Connector 是阿里云百炼把企业系统与数据接入智能体的统一连接层：在控制台完成一次授权，外部系统的能力就被封装成标准工具，通过 MCP 协议暴露给智能体调用。它不拉取数据、不切片、不建索引（平台托管的文件/表格除外），调用时直接访问原系统，适合"查一条记录、写一份文档、发一条消息"这类需要深入业务系统的场景。本文汇总核心概念、支持的 App、关键参数、MCP 接入方式与配额限制，供开发者快速定位所需信息。

> **注意**：Connector 目前处于 Beta 阶段，App 列表与各 App 的连接能力仍在陆续开放，控制台实际显示可能超出本文覆盖范围，以页面为准。详见 [Connector](../../raw/application-user-guide/agent-context/overview.md)。

## 核心概念与层级关系

理解以下五层对象后，所有操作都会变得直观（完整说明见 [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md)）：

| 对象 | 含义 | 关键约束 |
| --- | --- | --- |
| App | 可连接的系统类型，对应 Apps 页面的每张卡片 | 决定生成哪些工具、是否需要身份验证配置 |
| 身份验证配置 | 一套认证方式与凭证的定义（蓝图） | 与 App 绑定；一个配置可被多个连接器共享，一个连接器只能选一个配置 |
| 连接器 | App 下的一个连接实例，保存凭证或存储配置 | 名称最多 64 字符；创建后类型不可更改 |
| 工具 | 连接器暴露给智能体的能力单元 | 由 App 类型自动生成，不能手动增删或改参数 |
| MCP | 对外提供服务的协议入口 | 业务空间级地址，一个地址覆盖该空间全部已连接工具 |

业务空间是资源隔离边界：连接器、类目、文件、API Key 都归属某个业务空间，跨空间不可见。**类目不承载权限控制**，需要隔离数据访问时使用不同业务空间。

### 与知识库的取舍

- 需要从大量文档中语义归纳答案 → 知识库（拉取、切片、向量索引）。
- 需要在业务系统里查询/写入具体记录 → Connector（实时访问原系统，支持 App 内各种操作）。
- 两者可以并用。文件连接器的"搜索文件"只按**标题关键词**匹配，不做正文语义检索。

## 支持的 App 与接入方式

按连接前的准备动作分为四类（清单与准备条件见 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md)）：

### 需要先创建身份验证配置

| App | 身份验证方法 | 需要准备 |
| --- | --- | --- |
| Salesforce on Alibaba Cloud | OAuth 2.0 | 组织域名、External Client App 的 Client ID / Client Secret |
| MaxCompute | OAuth 2.0 | 无需凭证，仅可选 Scope |
| 语雀 | API Key | 语雀个人访问令牌（需会员权益） |

判断方法：单击卡片上的**连接**，若对话框只有一个"选择身份验证配置"下拉框，即属于此类。

### 平台托管（无外部凭证）

| App | 用途 | 自动生成的工具 |
| --- | --- | --- |
| 文件连接器 | PDF / Word / Markdown / TXT 等非结构化文档 | 搜索文件、获取文件 |
| 表格连接器 | XLSX / XLS 结构化表格 | 获取表结构 |

### 直连自有云资源

| App | 准备条件 |
| --- | --- |
| OSS | Bucket 已打标签 `bailian-datahub-access=read`，并完成服务关联角色授权 |
| MySQL / PostgreSQL / PolarDB-X 2.0 | 实例已在 DMS 录入；PostgreSQL 需 `wal_level=logical`；PolarDB-X 2.0 需地域支持私网访问 |

数据库连接首次会要求开通两个服务关联角色：`AliyunServiceRoleForSFMAccessRDS`、`AliyunServiceRoleForAccessDMS`。每次导入仅支持选择 1 个数据源，SQL 查询能力仅在"从 DMS 导入数据源"方式下支持。

### 其他直连方式

| App | 连接对话框字段 | 按钮 |
| --- | --- | --- |
| 钉钉文档 / 表格 / AI 表格 / 待办 / 日历 / 机器人消息（6 个） | 仅"MCP 接入地址（含密钥）" | 提交 |
| QQ邮箱 / 网易邮箱 | 邮箱地址 + 授权码（IMAP/SMTP） | 提交 |
| 云效 / 腾讯文档 | 无字段，新开独立授权窗口 | 同意授权 |

钉钉接入地址在钉钉 AI 应用服务市场获取，必须复制完整的 **StreamableHttp URL**（形如 `https://mcp-gw.dingtalk.com/server/xxx?key=yyy`），漏掉 `?key=` 会连接失败；每个 App 各需一个地址，不能共用。

## 关键参数

### 通用字段

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| 连接器名称 | 是 | ≤ 64 字符，创建后可改 |
| 连接器描述 | 否 | 影响智能体选择工具的准确度，建议写明数据内容与适用场景 |
| 存储位置 | 是（托管类） | 目前仅"使用平台存储" |

### 文件连接器工具入参

| 工具 | 入参 |
| --- | --- |
| 搜索文件 | `keyWord`（string，必填）标题关键词；`maxCount`（integer，可选）默认 5，最大 10 |
| 获取文件 | `fileId`（string，必填） |

### 表格连接器工具入参

| 工具 | 入参 |
| --- | --- |
| 获取表结构 | `tableId`（string）、`fuzzyTableName`（string，支持模糊匹配），两者均非必填 |

返回的是字段定义（schema），不是数据行。

### OAuth 回调与 Scope

Salesforce External Client App 的 Callback URL 必须完全一致：

```text
https://connector.aliyuncs.com/api/v1/bailian/connector/runtime/oauth/callback
```

OAuth Scopes 至少包含 `api`、`web`、`refresh_token, offline_access`。组织域名填自己组织的地址（`xxx.my.salesforce.com`），不是 `login.salesforce.com`；沙箱与生产域名不同。字段细节见 [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md)。

## 使用方式

### 前置条件

- 已开通百炼的阿里云账号；RAM 用户需主账号先补齐授权。
- 业务空间 ID，形如 `llm-xxxxxxxxxxxx`。
- 属于该业务空间的 DashScope API Key。
- 一个支持 MCP 的客户端（如 Qoder、千问办公）。

### MCP 接入

在客户端配置一个业务空间级地址即可访问该空间下全部已连接 App 的工具：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

鉴权请求头格式为 `Bearer <API-Key>`。新增或删除连接器不需要改地址，客户端刷新后即可看到最新工具列表；更换 API Key 后需重启客户端。

### 最短路径（约 10 分钟）

以文件连接器为例（完整步骤见 [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md)）：

1. Apps 页面 → 文件连接器 → **连接**，填名称与描述。
2. 进入详情页确认自动生成的 2 个工具及其入参出参。
3. 新建类目 → **导入数据** → 本地上传或 OSS 导入 → 等待解析完成。
4. 在客户端配置 MCP 地址与 API Key。
5. 发起首次调用，核对返回的下载链接。

### 凭证轮转的标准动作

对方系统换密钥/Token 后，连接状态变为**已过期**，工具调用失败。处理方式统一为：新建身份验证配置填入新凭证 → 用新配置重建连接 → 确认可用后删除旧连接。

> **注意**：不要在对方系统直接删除仍在使用的 OAuth 应用，所有基于它的连接会立刻中断且无法通过重新授权恢复。删除连接器同样不可撤销，依赖它的智能体与客户端会立即失去对应工具，生产环境操作前先确认无运行中的任务。

## 限制与注意事项

### 平台托管存储配额

文件连接器与表格连接器**共用同一份额度**，OSS、数据库、语雀等保留在原系统的数据不占用（详见 [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md)）：

| 项 | 额度 / 约束 |
| --- | --- |
| 文件数量 | 200,000 个 |
| 存储容量 | 1 TB（限时免费） |
| 类目数量 | 500 个 / 业务空间 |
| 单文件标签数 | 100 个 |
| 单标签长度 / 标签总长度 | 32 字符 / 700 字符 |
| 批量按 ID 查询文件 | 20 个 / 次 |
| 文件查看窗口 | 仅展示最近 90 天导入的文件（超期不展示但不删除） |
| `categoryType=SESSION_FILE` | 最长保留 7 天 |

超出额度或需扩容需提交工单，建议在写入失败前申请。

### 格式与能力边界

- 不支持直接导入 **JSON、CSV、YAML**，需先转换为 XLSX / XLS 后走表格连接器。
- 连接器类型创建后不可修改；删除只能在控制台卡片上操作；平台暂不支持删除数据集合。
- 知识库创建后数据来源只读，更换需重建知识库。
- 类目删除不可恢复，其下文件变为未归类状态。

### 费用

平台托管存储限时免费，但以下费用独立计算：

- **OSS 下行流量费**：实时读取 Bucket 时由 OSS 按其规则收取，高频读取时较明显。想控费可改为一次性导入平台托管存储。
- **文档解析与模型调用**：使用大模型类解析器或智能体调用模型时按相应模型计费。

### 常见故障速查

| 现象 | 排查方向 |
| --- | --- |
| MCP 返回 401 | 请求头缺失或 Key 无效/过期，格式须为 `Bearer <API-Key>` |
| MCP 返回 404 | 路径写错，确认 `/api/v2/connector/mcp`（版本号 `v2`） |
| 已连接但工具列表为空 | 该业务空间尚无连接器，或客户端 workspaceId 与连接器所在空间不一致 |
| 工具调用突然失败 | 连接器状态变为已过期，需重新授权 |
| OSS Bucket 不在下拉列表 | 依次检查服务关联角色、`bailian-datahub-access=read` 标签、账号读权限（报错有时误指向跨域配置） |
| OSS 导入报错 10041495 | 授权或路径问题，对象路径必须含 Bucket 名，如 `my-bucket/docs/` |
| 解析耗时长/超时 | 高峰时段可能数小时，避免重复提交同批文件 |

更多条目见 [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md)。

### 旧版数据连接迁移

旧版数据连接需迁移后才能在新版 Connector 控制台管理，迁移不改变数据本身，已导入文件、类目与同步规则继续可用。部分条目（如系统默认创建的连接器）标记为不支持迁移，需在新版手动重建。

> **注意**：一键迁移入口开放至 **2026 年 9 月 30 日**，逾期只能手动重建连接器、重新导入数据与配置同步规则。迁移按业务空间逐个进行，建议先迁一个非关键连接器验证影响面，流程见 [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md)。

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


