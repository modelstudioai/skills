---
source_url: https://help.aliyun.com/zh/model-studio/connector/apps-overview
---

# Apps 目录

Connector 支持的全部 App、各自的接入方式与准备条件。

控制台左侧的 **Apps** 页面列出全部可连接的系统。每张卡片代表一类 App，卡片上的数字表示你已经在该 App 下创建了多少个连接。

页面顶部提供三个筛选页签和一个搜索框：

| 页签 | 含义 |
| --- | --- |
| 全部 | 显示所有 App，无论是否已连接 |
| 已连接 | 仅显示至少有一个可用连接的 App |
| 已过期 | 仅显示凭证已失效、需要重新授权的 App |

<a id="先判断要不要身份验证配置"></a>

## 先判断要不要身份验证配置

这是连接前最关键的一个判断。单击 App 卡片的 **连接** 后，按出现的内容区分：

需要先建配置的 App，字段和获取路径见[身份验证概览](../auth-guide/auth-overview.md)。

<a id="需要身份验证配置的-app"></a>

## 需要身份验证配置的 App

| App | 身份验证方法 | 需要准备 |
| --- | --- | --- |
| [Salesforce on Alibaba Cloud](salesforce.md) | OAuth 2.0 | 组织域名、External Client App 的 Client ID 与 Client Secret |
| [MaxCompute](maxcompute.md) | OAuth 2.0 | 无需凭证，仅可选的授权范围 |
| [语雀](yuque.md) | API Key | 语雀 Token |

<a id="直接连接的-app"></a>

## 直接连接的 App

<a id="平台托管"></a>

### 平台托管

数据上传到阿里云百炼平台后由平台解析和托管，不需要外部系统的凭证。

| App | 用途 | 生成的工具 |
| --- | --- | --- |
| [文件连接器](file.md) | 托管非结构化文档，如 PDF、Word、Markdown | 搜索文件、获取文件 |
| [表格连接器](table.md) | 托管结构化表格数据，如 XLSX、XLS | 获取表结构 |

连接对话框包含连接器名称、连接器描述和 **存储位置**。存储位置目前只有 **使用平台存储** 一个选项，数据存放在平台提供的有限免费存储资源内。

<a id="阿里云对象存储"></a>

### 阿里云对象存储

| App | 用途 | 需要准备 |
| --- | --- | --- |
| [OSS](oss.md) | 访问对象存储中的文件 | OSS Bucket，并完成授权与打标签 |

连接对话框包含连接器名称、连接器描述和 **存储 Bucket 选择**，旁边有 **立即授权** 入口。

<a id="数据库"></a>

### 数据库

数据保留在原数据库中实时访问，通过 DMS 导入数据源完成配置。

| App | 用途 | 需要准备 |
| --- | --- | --- |
| [MySQL](database.md) | 连接 MySQL 数据库并执行 SQL 查询 | MySQL 实例与 DMS 录入 |
| [PostgreSQL](database.md) | 连接 PostgreSQL 数据库并执行 SQL 查询 | PostgreSQL 实例与 DMS 录入 |
| [PolarDB-X 2.0](database.md) | 连接 PolarDB-X 2.0 分布式数据库 | PolarDB-X 2.0 实例与 DMS 录入 |
| [PolarDB MySQL版](database.md) | 连接 PolarDB MySQL 版数据库并执行 SQL 查询 | PolarDB MySQL 版实例与 DMS 录入 |
| [PolarDB PostgreSQL版](database.md) | 连接 PolarDB PostgreSQL 版数据库并执行 SQL 查询 | PolarDB PostgreSQL 版实例与 DMS 录入 |
| [SQL Server](database.md) | 连接 SQL Server 数据库并执行 SQL 查询 | SQL Server 实例与 DMS 录入 |
| [AnalyticDB MySQL版](database.md) | 连接 AnalyticDB MySQL 版数据库并执行 SQL 查询 | AnalyticDB MySQL 版实例与 DMS 录入 |
| [AnalyticDB PostgreSQL版](database.md) | 连接 AnalyticDB PostgreSQL 版数据库并执行 SQL 查询 | AnalyticDB PostgreSQL 版实例与 DMS 录入 |
| [MariaDB](database.md) | 连接 MariaDB 数据库并执行 SQL 查询 | MariaDB 实例与 DMS 录入 |

连接对话框的 **选择数据来源** 提供从 DMS 导入数据源，说明是快速导入 DMS 中已经创建的数据源，通过 DMS 统一管理各类数据源。

<a id="钉钉系列"></a>

### 钉钉系列

连接对话框里只有一个字段，填钉钉 MCP 网关签发的接入地址，不需要连接器名称。

| App | 用途 | 需要准备 |
| --- | --- | --- |
| [钉钉文档、钉钉表格、钉钉AI表格、钉钉待办、钉钉日历、钉钉机器人消息](dingtalk.md) | 钉钉办公协作 | 每个 App 各一个含密钥的 MCP 接入地址 |

这 6 个 App 的按钮是 **提交**，不是其他 App 的 **确认**。

<a id="邮箱"></a>

### 邮箱

连接对话框里只有两个字段：**邮箱地址** 和 **授权码**（在邮箱设置中开启 IMAP/SMTP 服务后生成），授权码被加密存储。

| App | 用途 | 需要准备 |
| --- | --- | --- |
| [QQ邮箱](qq-mail.md) | 通过 IMAP/SMTP 访问 QQ 邮箱邮件 | QQ 邮箱地址与授权码 |
| [网易邮箱](netease-mail.md) | 通过 IMAP/SMTP 访问 163 邮箱邮件 | 163 邮箱地址与授权码 |

这两个 App 的按钮是 **提交**，不是需要身份验证配置的 App 的 **确认**。

<a id="通过授权窗口连接的-app"></a>

## 通过授权窗口连接的 App

以下第三方 App 新开一个独立窗口，在对方系统里完成授权，无需填写连接对话框。

| App | 用途 | 需要准备 |
| --- | --- | --- |
| [云效](yunxiao.md) | 访问 Codeup 代码库、分支、提交与合并请求 | 浏览器已登录云效，账号在目标组织内 |
| [腾讯文档](tencent-docs.md) | 读取、创建和编辑腾讯文档 | 浏览器能访问腾讯文档，授权时登录腾讯文档账号 |
| [Flomo](flomo.md) | 访问 flomo 笔记 | 浏览器能访问 flomo，授权时登录 flomo 账号 |
| [GitHub](github.md) | 访问 GitHub 代码仓库与协作内容 | 浏览器能访问 GitHub，授权时登录 GitHub 账号 |
| [Notion](notion.md) | 访问 Notion 工作区内容 | 浏览器能访问 Notion，授权时登录 Notion 账号 |

<a id="阿里云产品-app-阿里云官方-oauth"></a>

### 阿里云产品 App（阿里云官方 OAuth）

这类管理和运维 App 无需创建身份验证配置。首次连接时，通过阿里云官方 OAuth 应用 `official-api-mcp-server`（应用名称为 `alibabacloud-api-mcp-server`）完成一次账号授权，选择目标地域和实例 ID 即可创建实例。后续连接其他同类 App 时会自动复用已授权账号，无需再次弹窗授权。

| App | 用途 | 需要准备 |
| --- | --- | --- |
| 阿里云SLS | 查询日志项目、日志库、索引配置及日志检索分析等 | 目标地域及 SLS 实例 ID |
| 阿里云MSE Nacos | 查询集群状态、Nacos 配置列表、变更历史、灰度配置及监听者等 | 目标地域及 MSE Nacos 实例 ID |
| 阿里云RocketMQ 5.0管理 | 管理和查询 RocketMQ 5.0 实例及资源信息等 | 目标地域及 RocketMQ 5.0 实例 ID |
| 阿里云PolarDB-X 2.0管理 | 管理和查询 PolarDB-X 2.0 实例运维信息等 | 目标地域及 PolarDB-X 2.0 实例 ID |
| 阿里云SchedulerX任务调度 | 管理和查询 SchedulerX 调度任务及执行状态等 | 目标地域及 SchedulerX 实例 ID |

> **说明**
>
> **阿里云账号（主账号）** 可直接授权。**RAM 用户** 首次连接任意此类 App 前，除已授予相关 RAM 权限策略外，还需由主账号或 RAM 管理员在 RAM 控制台为该用户分配一次官方 OAuth 应用 `alibabacloud-api-mcp-server`。此分配对所有通过阿里云官方 OAuth 接入的阿里云产品 App 均生效，详见[阿里云产品 App（RAM 官方 OAuth 应用分配）](../auth-guide/oauth.md#aliyun-official-oauth)。

> **说明**
>
> Connector 处于 Beta 阶段，App 列表和各 App 的连接能力在陆续开放。控制台 **Apps** 页面可能出现本文档尚未覆盖的 App，请以页面实际显示为准。

<a id="通用字段"></a>

## 通用字段

需要身份验证配置的 App、钉钉系列、邮箱系列和通过授权窗口连接的 App 之外，连接对话框都包含以下公共字段：

| 字段 | 是否必填 | 说明 |
| --- | --- | --- |
| 连接器名称 | 是 | 区分同一 App 下的多个连接，最多 64 个字符 |
| 连接器描述 | 否 | 说明数据内容与用途，会影响智能体选择工具的准确度 |

其余字段由 App 类型决定，见各 App 的详细说明。

<a id="管理已有连接"></a>

## 管理已有连接

在 App 详情页的 **已连接的用户** 区域可以新增、改名、查看详情和删除连接。完整说明见[连接的账户](../auth-guide/connected-accounts.md)。

> **警告**
>
> 连接类型在创建后不可更改。如需更换，只能新建连接。

> **重要**
>
> 不确定从哪个 App 开始，先用[文件连接器](file.md)跑通流程，它不需要任何外部凭证，也不需要身份验证配置。
