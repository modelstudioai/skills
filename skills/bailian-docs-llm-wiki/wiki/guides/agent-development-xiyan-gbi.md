# agent development xiyan gbi

析言 GBI（XiYan GBI）是百炼应用广场中的官方数据分析 Agent，基于通义千问大模型将自然语言转换为 SQL，完成数据查询、执行结果分析与报告生成。开发者既可以直接使用控制台完成初始化与问答，也可以通过 `DataAnalysisGBI/2024-08-23` OpenAPI 将 NL2SQL 能力集成到自有应用中。本文汇总版本能力、数据源接入、API 与关键参数、计费与限制，供集成开发参考。

## 版本与能力矩阵

| 版本 | 部署 | 微调 | 特点 | `specificationType` |
| --- | --- | --- | --- | --- |
| 标准版 Turbo | 公共云 | 不支持 | 响应快，开箱即用；支持「模型输出干预」（问法-SQL 对） | `STANDARD_TURBO` |
| 标准版 Mix | 公共云 | 不支持 | 精度更高，支持「优化案例管理」，通过案例学习泛化 | `STANDARD_MIX` |
| 定制版 Turbo | 公共云 / 云地混合（服务在云、数据在地） | 支持 | 定制化项目交付，融合专属业务逻辑 | `CUSTOMIZATION` |

核心能力链路（详见 [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md)）：

- **数据问答**：意图理解（澄清模糊表述）→ 问题转译（术语与库表映射）→ SQL 生成与语法/逻辑校验。
- **数据分析**：任务规划拆解子任务 → 多步查询与数据清洗对齐 → 图表与分析报告撰写。
- **企业知识**：知识名词解释、同义词解释、业务逻辑解释（全局 / 系统智能判断）。

## 数据源与网络接入

支持的数据源类型与连接方式（[析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md)）：

- **公网数据库**：MySQL、PostgreSQL 协议数据库（可为云上实例或本地机房）。若数据库有 IP 白名单，需放通析言 GBI 出口 IP `39.107.142.91`。
- **VPC 数据库**：AnalyticDB PostgreSQL 需先「授权 ADB 实例」，会自动创建服务关联角色；再填写 Region（默认北京）、实例（仅可选一个）、用户名/密码。
- **PrivateLink 反向打通**：析言生产环境位于 `cn-beijing`。用户 VPC 同地域可直接通过 PrivateLink + NLB 打通；跨地域需先在 `cn-beijing` 建 VPC，用 CEN 或对等连接互联后再打通。需提交工单提供主账号 ID、可用区、数据库内网地址等以加入服务白名单，参见 [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md)。
- **虚拟数据源**：数据库不可被析言访问时，仅通过 API 上传 DDL 构建「虚拟库表」，由本地执行 SQL。
- **Hologres**：可先用 MaxCompute 外部表导入数据并补齐 `COMMENT ON COLUMN` 中文注释，再联接析言，参见 [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md)。

`CreateDatasourceAuthorization` 的 `type` 枚举：

| 值 | 含义 |
| --- | --- |
| 1 / 2 | MySQL / PostgreSQL（公网） |
| 10 | Hologres |
| 11 / 12 | MySQL / PostgreSQL（VPC 连接） |
| 51 / 52 | MySQL / PostgreSQL 虚拟数据源实例 |

> **注意**：[析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md) 声称内网支持 ADB-PG、Hologres、PolarDB，而使用指南与 `CreateDatasourceAuthorization` 的枚举中仅明确列出 ADB-PG（VPC）与 Hologres（type=10），未见 PolarDB 的接入参数。以使用指南和 API 枚举为准，PolarDB 场景请先与产品团队确认。

> **注意**：**每个业务空间下仅能关联一种类型的数据库**。切换类型需先 `CancelDatasourceAuthorization` 取消授权再重新连接。

## API 使用方式

### 接入信息

- 产品/版本：`DataAnalysisGBI/2024-08-23`，**ROA 签名风格**，建议直接使用官方多语言 SDK（自签名成本高），见 [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md)。
- 接入点（仅华北2·北京）：公网 `dataanalysisgbi.cn-beijing.aliyuncs.com`，VPC `dataanalysisgbi-vpc.cn-beijing.aliyuncs.com`。
- RAM：RamCode 为 `dataanalysisgbi`，**授权粒度为操作级**，资源为 `*`（不支持资源级授权）。快速上手可授予 `AliyunDataAnalysisGBIFullAccess`，生产环境按最小权限原则裁剪到具体 Action（如 `dataanalysisgbi:RunDataAnalysis`）。

### 两种执行模式

| 模式 | 接口 | 路径 | 适用场景 |
| --- | --- | --- | --- |
| 云端执行 SQL | `RunDataAnalysis` | `POST /{workspaceId}/gbi/runDataAnalysis` | 已在控制台关联数据源，析言可直连数据库执行 SQL，效果与控制台对话一致 |
| 本地执行 SQL | `RunSqlGeneration` | `POST /gbi/runSqlGeneration` | 数据库在本地不可被访问，关联虚拟数据源后仅生成 SQL，自行执行 |
| 本地执行 SQL | `RunDataResultAnalysis` | `POST /gbi/runDataResultAnalysis` | 将本地执行得到的结构化结果回传，做分析与可视化 |

注意 `RunDataAnalysis` 的 `workspaceId` 在 **URL 路径**中，其余接口在请求参数中传递。

### 典型集成流程

1. 开通百炼，获取 `workspaceId`、AccessKey，为 RAM 用户授权。
2. 数据源准备：`CreateDatasourceAuthorization` → `SyncRemoteTables` 关联表 → `UpdateTableInfo` / `UpdateColumn` / `UpdateEnumMapping` 补齐语义信息；本地场景改用 `CreateVirtualDatasourceInstance` + `SaveVirtualDatasourceDdl`。
3. 知识配置：`CreateBusinessLogic`、`CreateSynonyms`。
4. 问答：`RunDataAnalysis`（云端）或 `RunSqlGeneration` → 本地执行 → `RunDataResultAnalysis`。

Java SDK 依赖（版本号请取最新）：

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-dataanalysisgbi20240823</artifactId>
  <version>1.0.0</version>
</dependency>
```

完整可运行示例见 [析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md)。

## 关键参数速查

**通用**

- `workspaceId`（string，必填）：百炼业务空间 ID，如 `llm-2v3934xtp49esw64`。
- `specificationType`（string，可选）：`STANDARD_TURBO` / `STANDARD_MIX` / `CUSTOMIZATION`，不填时使用业务空间默认版本。
- 分页：`nextToken`（首次不传，后续回传上次返回值）+ `maxResults`。
- 返回体统一为 `data` / `success` / `code` / `errorMsg` / `requestId`；`success=true` 时 `code`、`errorMsg` 应为空串，排查问题请保留 `requestId`。

**表/列语义（影响 SQL 准确率）**

- `UpdateTableInfo`：`tableIdKey`、`description`、`primaryKey`、`foreignKeys`（格式 `表名.列名=表名.列名`，如 `user.name=order.username`）。
- `UpdateColumn`：`tableIdKey` + `columnIdKey`、`chineseName`、`description`。
- `SyncRemoteTables`：`tableNames`、`pullSamples`（是否拉取样例数据）、`keepTableNames`（保留并新增：保留已关联列信息并补充未关联列）、`noModifiedTableNames`（保留并跳过：不补充任何未关联列）。
- `ResyncTable`：`keep=true` 等价于「保留并新增」。
- `UpdateEnumMapping`：`enumMapping` 为「枚举值 → 同义表述列表」的映射。

**知识配置**

- `CreateBusinessLogic` / `UpdateBusinessLogic`：`description`（如「冬季指当年 10 月到次年 3 月」）、`type`：`0` 全局生效、`1` 系统智能判断是否生效。
- `CreateSynonyms` / `UpdateSynonyms`：`word`（标准词）、`wordSynonyms`（映射词列表）、`columns`（可选，`表名.列名`，将同义词绑定到具体列）。
- 批量删除使用 ID 列表：`businessLogicIdKeys`、`synonymIdKeys`。

**虚拟数据源**

- `CreateVirtualDatasourceInstance`：`name`、`description`、`type`（MySQL/PostgreSQL）。
- `SaveVirtualDatasourceDdl`：`vdbId` + `ddl`，仅支持 `CREATE` 类型语句，多条用 `\n` 分隔；建议在 DDL 中写全 `comment`，服务端会解析为表结构语义信息。

> **注意**：文档间存在若干参数不一致，集成时以 OpenAPI Explorer 的实际 schema 为准：`UpdateVirtualDatasourceInstance` 将 `workspaceId` 标为「否」而其他接口均为必填；`ListColumn` 的 `nextToken` 为 integer，其他列表接口为 string；`CreateBusinessLogic.type` 为 integer 而 `UpdateBusinessLogic.type` 为 long；同义词 ID 示例在不同文档中分别使用 `synonym-` 与 `synonyms-` 前缀。此外 `DeleteColumn` 仅需 `columnIdKey`，而 `UpdateColumn`/`RecoverColumn` 需同时传 `tableIdKey`。

> **注意**：[ListBusinessLogic - 业务逻辑解释列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listbusinesslogic-e12608d3d2acb564.md) 的接口描述写作「企业知识名词解释列表」，与接口名及所属目录（业务逻辑解释）不符，应为文案沿用错误，实际返回业务逻辑解释列表。

## 计费与并发

| 计费项 | 标准版 Turbo | 标准版 Mix | 方式 |
| --- | --- | --- | --- |
| 订阅费 | 299 元/月，含 5 RPM | 499 元/月，含 5 RPM | 预付费 |
| 增购 RPM | 1000 元 / 5 RPM / 月（5 个起售） | 同左 | 预付费 |
| 超额调用 | 0.5 元/次 | 0.8 元/次 | 后付费 |

- 订阅后每月额外赠送 **500 次免费调用**，用尽后按次后付费，不再单独收取 Tokens 费用。
- **一次自然语言提问 = 一次调用**；在结果返回前中断请求，调用次数仍被消耗。
- 超出 RPM 的请求会被**直接拒绝**（不排队），需等待并发释放后重试；客户端应实现退避重试。
- 定制版 Turbo 仅用于定制化项目交付（含付费 POC），需联系商务或提交工单。

> **注意**：[析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md) 中「按每月每 RPM 计费」为旧口径。根据 [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md)，2024 年 10 月 21 日起标准版已从 15000/37500 元/月/RPM 调整为 299/499 元/月的订阅制（默认含 5 RPM），请以 [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md) 为准。

## 限制与注意事项

- **地域限制**：OpenAPI 与析言生产环境目前仅在 `cn-beijing` 提供接入点；跨地域数据库需额外打通网络。
- **单库类型限制**：一个业务空间只能关联一种数据库类型。
- **权限最小化**：数据库账号建议使用只读账号；析言侧可通过权限管理精确控制可查询的表、列及值范围（2024-11-28 上线的数据权限自设置）。
- **SQL 智能校验**：开启后会自动校验并尝试修复生成的 SQL，最多执行 3 次；次数越多响应越慢，校验记录仅在控制台首页步骤 4 展示。
- **效果调优优先顺序**：先补齐表/列中文名与描述、主外键、枚举映射，再配置同义词与业务逻辑；Turbo 用「模型输出干预」做确定性兜底，Mix 用「优化案例管理」获得更好的泛化。
- **数据同步耗时**：库中表数量大时，`SyncRemoteTables` 同步耗时较长，建议按需勾选表而非全量关联。
- **AccessKey 安全**：不要使用主账号 AK，改用仅具备 API 访问权限的 RAM 用户并按操作级授权。

## 来源文档

- [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-update-announcement)
- [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-gbi-products)
- [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyangbi-billing-description)
- [析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-user-guide)
- [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md) · [官网](https://help.aliyun.com/zh/model-studio/reverse-network-access-to-vpc)
- [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md) · [官网](https://help.aliyun.com/zh/model-studio/connect-gbi-to-hologres)
- [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-overview)
- [服务接入点](../../raw/_short/api-dataanalysisgbi-2024-08-23-endpoint-26e6c059748c1757.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-endpoint)
- [授权信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-ram-46011850009c1185.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-ram)
- [官方应用-析言GBI](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi)
- [API目录](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-283484978572d102.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-dir)
- [智能问数](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-intelligent-a-9ab5bc8aeba6ebc0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-intelligent-asking-number)
- [云端执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-exe-653026f2f68a8b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-execution-mode)
- [本地执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-local-sql-exe-05dffc4b1a7fb6c0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-local-sql-execution-mode)
- [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataanalysis)
- [RunDataResultAnalysis - 执行结果分析](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataresultanalysis)
- [RunSqlGeneration - 运行sql生成](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-runsqlgeneration)
- [UpdateBusinessLogic - 修改业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatebusinesslog-0e1d1d52f750b779.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatebusinesslogic)
- [业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-business-logi-2363d72d3134249a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-business-logic-explanation)
- [ListBusinessLogic - 业务逻辑解释列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listbusinesslogic-e12608d3d2acb564.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listbusinesslogic)
- [CreateBusinessLogic - 创建业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-createbusinesslog-8573862de04834a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createbusinesslogic)
- [DeleteBusinessLogic - 删除业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletebusinesslog-53e0c0034f7ce19e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletebusinesslogic)
- [同义词解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-synonym-expla-ced6a404396f195b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-synonym-explanation)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/api-reference-4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-4)
- [CreateSynonyms - 创建同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-createsynonyms-849d3a4fd9afa7a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createsynonyms)
- [ListSynonyms - 同义词列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listsynonyms-609452f0449a10e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listsynonyms)
- [BatchDeleteSynonyms - 批量删除同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-batchdeletesynony-fad7a74f680dd407.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-batchdeletesynonyms)
- [数据源管理](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-data-source-m-fbd84a16177c932e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-data-source-management)
- [CreateDatasourceAuthorization - 数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-createdatasourcea-7a39abae1dbd0d09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createdatasourceauthorization)
- [SyncRemoteTables - 从数据源同步数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-syncremotetables-b1939e547f90249d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-syncremotetables)
- [ListSelectedTables - 选择的数据表集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listselectedtable-d2a3692bdbf96f4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listselectedtables)
- [UpdateTableInfo - 修改数据表信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatetableinfo-184d6b57cb761b20.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatetableinfo)
- [DeleteSelectedTable - 删除所选择的数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-deleteselectedtab-da520c9d43ba35cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deleteselectedtable)
- [ResyncTable - 刷新当前所关联的数](../../raw/_short/api-dataanalysisgbi-2024-08-23-resynctable-24368764e3916314.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-resynctable)
- [ListColumn - 数据表下的数据列集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listcolumn-f2253c9fa50fa493.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listcolumn)
- [UpdateColumn - 修改数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatecolumn-f84aeb3099c818b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatecolumn)
- [RecoverColumn - 还原数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-recovercolumn-1e17cb9dac4398ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-recovercolumn)
- [DeleteColumn - 删除数据表中的列](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletecolumn-d44802dba726cfa0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletecolumn)
- [ListEnumMapping - 枚举值映射列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listenummapping-a8cee36542b543a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listenummapping)
- [UpdateEnumMapping - 修改枚举值映射关系](../../raw/_short/api-dataanalysisgbi-2024-08-23-updateenummapping-5a8a4873250b7b4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updateenummapping)
- [虚拟数据源](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-virtual-data--ecf11b2bb7d0118e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-virtual-data-source)
- [UpdateSynonyms - 修改同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatesynonyms-fd1a957d2830114f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatesynonyms)
- [ListVirtualDatasourceInstance - 虚拟数据源实例列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listvirtualdataso-193adf117dfd5044.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listvirtualdatasourceinstance)
- [CancelDatasourceAuthorization - 取消数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-canceldatasourcea-bd0fcb58a8c31934.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-canceldatasourceauthorization)
- [UpdateVirtualDatasourceInstance - 修改虚拟数据源实例信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatevirtualdata-08674fdbe5d97102.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatevirtualdatasourceinstance)
- [CreateVirtualDatasourceInstance - 创建虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-createvirtualdata-adc28316f8d3d0bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createvirtualdatasourceinstance)
- [SaveVirtualDatasourceDdl - 向虚拟数据源中添加ddl语句](../../raw/_short/api-dataanalysisgbi-2024-08-23-savevirtualdataso-79fde6c73808a4fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-savevirtualdatasourceddl)
- [析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/gbi-best-practices)
- [DeleteVirtualDatasourceInstance - 删除虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletevirtualdata-e938b375a8fa9597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletevirtualdatasourceinstance)
- [析言GBI虚拟数据源最佳实践](../../raw/_short/analysis-of-gbi-virtual-data-source-best-practic-af7d1cfef2030911.md) · [官网](https://help.aliyun.com/zh/model-studio/analysis-of-gbi-virtual-data-source-best-practices)
- [析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-local-data-best-practices)
- [官方提供演示用的数据库样例](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/official-database-sample-for-demonstration.md) · [官网](https://help.aliyun.com/zh/model-studio/official-database-sample-for-demonstration)
- [析言GBI配置和测试建议](../../raw/_short/xiyan-gbi-configuration-and-testing-recommendati-ab5db82ec4059da0.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-configuration-and-testing-recommendations)
- [析言权限管理](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-permission-management)
- [钉钉客户端（卡片）中集成析言GBI问答功能](../../raw/_short/dingtalk-card-integrates-xiyan-gbi-question-and--7db379b2a9af0440.md) · [官网](https://help.aliyun.com/zh/model-studio/dingtalk-card-integrates-xiyan-gbi-question-and-answer-function)


