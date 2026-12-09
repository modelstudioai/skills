# agent context overview

阿里云百炼 Connector 是把企业系统与数据接入智能体的统一连接层：在控制台完成一次授权，外部系统的能力就被封装成标准工具，通过 MCP 协议暴露给智能体调用。它不拉取数据、不切片、不建索引（平台托管的文件/表格除外），调用时直接访问原系统，适合"查一条记录、写一份文档、发一条消息"这类需要深入业务系统的场景。本文汇总核心概念、支持的 App、关键参数与配额限制，供开发者快速定位所需信息。

> **注意**：Connector 目前处于 Beta 阶段，App 列表与各 App 的连接能力仍在陆续开放，控制台可能出现文档尚未覆盖的 App，以页面实际显示为准。参见 [Connector](../../raw/application-user-guide/agent-context/overview.md)。

## 核心概念与层级关系

理解五层模型后，所有操作都会变得直观（详见 [核心概念](../../raw/application-user-guide/agent-context/overview/connector-start-using/concepts.md)）：

| 概念 | 含义 |
| --- | --- |
| App | 可连接的**系统类型**，对应 Apps 页面的每张卡片（如钉钉文档、语雀、MySQL），不是某次具体连接 |
| 身份验证配置 | 一套认证方式与凭证的定义，一个配置可被多个连接器共享，一个连接器只能选一个配置 |
| 连接器 | App 下的一个**连接实例**，保存凭证或存储配置；同一 App 下可建多个 |
| 工具 | 连接器暴露给智能体的能力单元，创建成功后按 App 类型**自动生成**，不可手动增删 |
| MCP | 对外提供服务的协议，一个地址即可访问当前业务空间下全部已连接 App 的工具 |

**业务空间是资源隔离边界**：连接器、类目、文件、API Key 都归属某个业务空间，跨空间不可见。MCP 地址中的 `{workspaceId}` 决定客户端能访问哪个空间的数据。类目不承载权限控制，需要隔离数据访问时用不同的业务空间。

### 与知识库的区别

| | Connector | 知识库 |
| --- | --- | --- |
| 是否建索引 | 不拉取、不切片、不建索引，调用时直连原系统 | 拉入平台，切片并建向量索引 |
| 数据源 | 各类企业系统，含 Salesforce 等 SaaS | 以导入的文档为主 |
| 提供的能力 | App 内的各种操作，不做语义检索 | 语义检索召回 |

两者可以并用：从大量文档归纳答案用知识库，在业务系统里读写用 Connector。

## 支持的 App 与接入方式

完整清单见 [Apps 目录](../../raw/application-user-guide/agent-context/overview/apps-guide/apps-overview.md)。按连接前的准备动作分为四类：

### 1. 需要先建身份验证配置（3 个）

| App | 身份验证方法 | 需要准备 |
| --- | --- | --- |
| Salesforce on Alibaba Cloud | OAuth 2.0 | 组织域名、External Client App 的 Client ID / Client Secret |
| MaxCompute | OAuth 2.0 | 无需凭证，仅可选 Scope |
| 语雀 | API Key | 语雀 Token（需会员权益） |

判断方法：单击卡片上的**连接**，若对话框只有一个"选择身份验证配置"下拉框，即属此类。

### 2. 平台托管（无需外部凭证）

| App | 用途 | 自动生成的工具 |
| --- | --- | --- |
| 文件连接器 | PDF、Word、Markdown、TXT 等非结构化文档 | 搜索文件、获取文件 |
| 表格连接器 | XLSX、XLS 结构化表格 | 获取表结构 |

### 3. 直连原系统

| App | 连接方式 | 关键点 |
| --- | --- | --- |
| OSS | 服务关联角色 + Bucket 标签 | 数据保留在 OSS，实时读取不产生副本 |
| MySQL / PostgreSQL / PolarDB-X 2.0 | 从 DMS 导入数据源 | 每次仅支持选 1 个数据源；SQL 查询能力仅在 DMS 导入方式下支持 |
| 钉钉文档 / 表格 / AI表格 / 待办 / 日历 / 机器人消息 | 粘贴钉钉 MCP 网关签发的接入地址 | 6 个 App 各需独立地址，不能共用；按钮是**提交** |
| QQ邮箱 / 网易邮箱 | 邮箱地址 + 授权码（IMAP/SMTP） | 无名称/描述字段，名称由平台生成后可改；按钮是**提交** |

### 4. 授权窗口连接（无需准备凭证）

云效（Codeup 代码库、分支、文件、提交、合并请求）、腾讯文档（读取/创建编辑/管理）。单击**连接**后浏览器新开独立窗口完成授权，注意允许弹窗。

## 关键参数

### MCP 接入地址

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

- 地址是**业务空间级别**的，新增或删除连接器都不需要改配置，客户端刷新即可看到最新工具列表。
- 鉴权请求头格式：`Bearer <API-Key>`，Key 须属于连接器所在业务空间。
- 路径版本号是 `v2`，写成其他版本会返回 404。

### 文件连接器工具入参

| 工具 | 入参 |
| --- | --- |
| 搜索文件 | `keyWord`（string，必填）文件标题关键词；`maxCount`（integer，可选）默认 5，最大 10 |
| 获取文件 | `fileId`（string，必填） |

> **注意**：搜索文件按**标题关键词**匹配，不做正文语义检索。需要从文档内容归纳答案时，把文件导入知识库并使用知识检索。

### 表格连接器工具入参

获取表结构：`tableId`（string）、`fuzzyTableName`（string，支持模糊查询），**两个入参均非必填**。返回的是字段定义而非数据行。

### Salesforce OAuth 配置

Callback URL 必须完全一致：

```text
https://connector.aliyuncs.com/api/v1/bailian/connector/runtime/oauth/callback
```

OAuth Scopes 至少勾选 `api`、`web`、`refresh_token, offline_access` 三项。组织域名填自己组织的地址（形如 `xxx.my.salesforce.com`），**不是** `login.salesforce.com`；沙箱与生产域名不同。详见 [OAuth 2.0 配置](../../raw/application-user-guide/agent-context/overview/auth-guide/oauth.md)。

### OSS Bucket 标签

| 标签键 | 标签值 |
| --- | --- |
| `bailian-datahub-access` | `read` |

OSS 连接器与文件连接器的 OSS 批量导入都依赖此标签。标签缺失或值写错时 Bucket 不出现在下拉列表中，报错信息有时指向跨域配置，**先核对标签再排查其他方向**。

### 数据库额外要求

- PostgreSQL：`wal_level` 设为 `logical`
- PolarDB-X 2.0：实例所在地域支持私网访问
- 首次从 DMS 导入需开通两个服务关联角色：`AliyunServiceRoleForSFMAccessRDS`、`AliyunServiceRoleForAccessDMS`
- 建议单独创建只读账号，只授予需要访问的库表权限

## 使用方式

推荐先用**文件连接器**跑通全流程（约 10 分钟），它不需要任何外部凭证。完整步骤见 [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md)。

前置条件：已开通百炼的阿里云账号、业务空间及其 ID（形如 `llm-xxxxxxxxxxxx`）、属于该空间的 DashScope API Key、一个支持 MCP 的客户端（如 Qoder）。RAM 用户需主账号先完成授权。

1. **创建连接**：Apps 页面 → 目标卡片 → **连接**，填写名称（≤64 字符）与描述。
2. **确认工具**：进入 App 详情页，"可用的工具"区域展开查看入参出参。
3. **导入数据**（仅托管类）：新建类目 → **导入数据** → 本地上传或 OSS 导入 → 等待解析。
4. **接入客户端**：配置上述 MCP 地址与 API Key。
5. **首次调用**：验证工具返回结果。

> **重要**：连接器**描述不是摆设**，它直接影响智能体选择工具的准确度。写"产品手册与发布说明，供回答产品功能问题时引用"远好于只写"文档"两个字。

### 凭证轮转的标准动作

对方系统更换密钥后，原配置失效、基于它的连接一并失败。处理方式：**新建配置填入新凭证 → 用新配置重建连接 → 确认可用后删除旧连接**。

> **警告**：不要在对方系统删除仍在使用的 OAuth 应用。应用一删，所有基于它的连接立刻中断，且无法通过重新授权恢复。

### 旧版数据连接迁移

旧版数据连接需迁移后才能在新版控制台管理，一键迁移入口开放至 **2026 年 9 月 30 日**。迁移不改变数据本身，已导入文件、类目和同步规则继续可用；标记为"不支持迁移"的条目（如系统默认创建的连接器）需手动重建。流程与检查清单见 [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md)。

## 配额与限制

以下额度**仅对文件连接器与表格连接器生效**，两者共用同一份额度；OSS、数据库、语雀等数据保留在原系统，不占用。详见 [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md)。

| 项 | 额度 / 约束 |
| --- | --- |
| 文件数量 | 最多 200,000 个 |
| 存储容量 | 1 TB（限时免费） |
| 类目数量 | 500 个 / 业务空间 |
| 单文件标签数 | 100 个 |
| 单个标签长度 | ≤ 32 字符 |
| 全部标签总长度 | ≤ 700 字符 |
| 批量查询文件 | 20 个 / 次 |
| 连接器名称 | ≤ 64 字符 |
| 文件查看窗口 | 仅展示最近 90 天内导入的文件（超期不展示但**不删除**） |
| 会话文件有效期 | `categoryType` 为 `SESSION_FILE` 的文件最长保留 7 天 |

标签字符集：中文、大小写英文字母、数字、下划线、中划线。超出额度或需扩容请提交工单，建议提前申请而非等到写入失败。

### 格式限制

不支持直接导入 **JSON、CSV、YAML**，需先转换为 XLSX 或 XLS 再通过表格连接器导入。

### 能力边界

| 项 | 说明 |
| --- | --- |
| 修改连接器类型 | 创建后不可更改，只能新建 |
| 恢复已删除连接 | 删除不可撤销 |
| 删除数据集合 | 暂不支持，需隔离数据时新建集合并迁移文件 |
| 修改知识库关联的数据连接 | 知识库创建后数据来源只读，需更换时重建知识库 |
| 删除连接器 | 只能在控制台连接器卡片上操作 |

> **警告**：删除连接后，依赖它的智能体和客户端会立刻失去对应工具，正在运行的任务可能报错。生产环境操作前先确认无在用任务。删除连接**不会**删除其身份验证配置。

### 费用

平台托管存储限时免费，此外可能产生：

- **OSS 下行流量费**：由 OSS 按其计费规则收取，与 Connector 用量分开计算。同一 Bucket 频繁读取时较明显，可考虑一次性导入平台托管存储替代实时读取。
- **文档解析与模型调用**：使用大模型类解析器或智能体调用模型时，按相应模型计费规则收取。

## 常见故障速查

| 现象 | 排查方向 |
| --- | --- |
| MCP 返回 401 | 请求头缺失或 Key 无效/过期；确认 `Bearer <API-Key>` 格式，换 Key 后需重启客户端 |
| MCP 返回 404 | 路径应为 `/api/v2/connector/mcp` |
| 已连接但工具列表为空 | 该业务空间下无任何已连接 App，或配置的空间 ID 与连接器所在空间不一致 |
| 工具调用突然失败 | 连接器状态变为"已过期"，需重新授权 |
| 下拉框看不到已建配置 | 身份验证配置与 App 绑定，需为当前 App 单独创建 |
| 钉钉提交提示地址无效 | 漏掉了 `?key=` 部分，必须复制完整 StreamableHttp URL |
| 单击连接无反应 | 浏览器拦截弹窗（云效、腾讯文档、OAuth 类 App） |
| 解析耗时长或超时 | 高峰时段可能需数小时，勿重复提交同批文件，大批量安排在非高峰 |
| 导入 OSS 报错 10041495 | 服务关联角色未初始化、Bucket 标签缺失、对象路径未含 Bucket 名称 |

OSS 对象路径必须包含 Bucket 名称：`my-bucket/docs/`（目录）、`my-bucket/docs/foo.md`（单文件）；`/docs/` 是错误写法。

更多排查项见 [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md)。

## 来源文档

- [Connector](../../raw/application-user-guide/agent-context/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/overview)
- [开始使用](../../raw/application-user-guide/agent-context/overview/connector-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/connector-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/overview/connector-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/quickstart)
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
- [钉钉系列](../../raw/application-user-guide/agent-context/overview/apps-guide/dingtalk.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/dingtalk)
- [语雀](../../raw/application-user-guide/agent-context/overview/apps-guide/yuque.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yuque)
- [QQ邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/qq-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/qq-mail)
- [网易邮箱](../../raw/application-user-guide/agent-context/overview/apps-guide/netease-mail.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/netease-mail)
- [腾讯文档](../../raw/application-user-guide/agent-context/overview/apps-guide/tencent-docs.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/tencent-docs)
- [云效](../../raw/application-user-guide/agent-context/overview/apps-guide/yunxiao.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/yunxiao)
- [Salesforce on Alibaba Cloud](../../raw/application-user-guide/agent-context/overview/apps-guide/salesforce.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/salesforce)
- [OSS](../../raw/application-user-guide/agent-context/overview/apps-guide/oss.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/oss)
- [MaxCompute](../../raw/application-user-guide/agent-context/overview/apps-guide/maxcompute.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/maxcompute)
- [数据库](../../raw/application-user-guide/agent-context/overview/apps-guide/database.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/database)
- [数据连接迁移](../../raw/application-user-guide/agent-context/overview/reference-overview/migration.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/migration)
- [参考](../../raw/application-user-guide/agent-context/overview/reference-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/reference-overview)
- [配额与限制](../../raw/application-user-guide/agent-context/overview/reference-overview/limits.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/limits)
- [常见问题](../../raw/application-user-guide/agent-context/overview/reference-overview/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/connector/faq)


