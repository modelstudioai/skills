# agent development xiyan gbi

析言GBI是百炼平台官方应用之一，基于通义千问大模型在数据分析领域增强，通过自然语言交互实现 NL2SQL、数据问答与分析报告生成。开发者可通过控制台配置业务空间，也可通过 `DataAnalysisGBI/2024-08-23` OpenAPI 将问数能力集成到自有系统。本文汇总版本能力、核心 API、关键参数与接入限制，供集成开发参考。

## 产品版本与能力

根据 [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md)，共三个版本：

| 版本 | 部署方式 | 特点 | 微调 |
| --- | --- | --- | --- |
| 标准版 Turbo | 公共云 | 响应快，开箱即用；支持"模型输出干预"（指定问法→SQL 对） | 不支持 |
| 标准版 Mix | 公共云 | 精度更高，支持"优化案例管理"（案例学习，泛化性更强） | 不支持 |
| 定制版 Turbo | 公共云 / 混合部署（服务在云、数据在地） | 定制化项目交付，融合专属业务逻辑 | 支持 |

核心能力：

- **数据问答**：多智能体协同完成意图理解 → 问题转译 → SQL 生成与校验。
- **数据分析**：任务拆解、多步查询、可视化图表与分析报告生成。
- **企业知识配置**：知识名词解释、同义词解释、业务逻辑解释（全局或系统智能判断生效）。
- **数据库支持**：公网可访问的 MySQL / PostgreSQL 协议数据库；阿里云内网 ADB-PG、Hologres、PolarDB。Hologres 接入示例见 [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md)。

> **注意**：[析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md) 中记录了 2024 年 10 月前的旧价格（Turbo 15000 元/月/RPM、Mix 37500 元/月/RPM），已过时。当前价格以 [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md) 为准：Turbo 299 元/月、Mix 499 元/月，各含 5 RPM 及每月 500 次免费调用；超额调用 Turbo 0.5 元/次、Mix 0.8 元/次（后付费）；增购 RPM 为 1000 元/5RPM/月。

## API 接入基础

- **签名风格**：ROA，产品代码 `DataAnalysisGBI/2024-08-23`。建议使用官方多语言 SDK，自签名复杂度高（约 5 个工作日），详见 [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md)。
- **服务接入点**（见 [服务接入点](../../raw/_short/api-dataanalysisgbi-2024-08-23-endpoint-26e6c059748c1757.md)）：仅华北2（北京）`cn-beijing`：
  - 公网：`dataanalysisgbi.cn-beijing.aliyuncs.com`
  - VPC：`dataanalysisgbi-vpc.cn-beijing.aliyuncs.com`
- **鉴权**：AccessKey + RAM 授权，RamCode 为 `dataanalysisgbi`，授权粒度为操作级（资源均为 `*`）。快速接入可直接授予 `AliyunDataAnalysisGBIFullAccess` 策略；细粒度控制参考 [授权信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-ram-46011850009c1185.md)。
- **通用参数**：所有接口均需 `workspaceId`（百炼业务空间 ID，如 `llm-2v3934xtp49esw64`）。列表类接口使用 `nextToken` + `maxResults` 游标分页。
- **通用返回结构**：`data`、`success`、`code`、`errorMsg`、`requestId`。

## 智能问数：两种执行模式

### 模式一：云端执行 SQL（一步式）

适用于已在析言控制台关联数据源（公网或 VPC 可达）的场景。调用 [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md)，效果与控制台对话一致：

```text
POST /{workspaceId}/gbi/runDataAnalysis
```

传入 `workspaceId` 和 `query` 即可完成问答与数据分析。端到端示例（Java SDK `alibabacloud-dataanalysisgbi20240823`）见 [析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md)。

### 模式二：本地执行 SQL（两段式）

适用于数据库在本地、析言无法直连的场景。流程：创建虚拟数据源并导入 DDL → 调 API 生成 SQL → 本地自行执行 → 回传结果做分析可视化。

1. **[RunSqlGeneration - 运行sql生成](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md)**：`POST /gbi/runSqlGeneration`。关键参数 `specificationType` 可指定版本：`STANDARD_TURBO` / `STANDARD_MIX` / `CUSTOMIZATION`，不填时使用业务空间默认版本。
2. **[RunDataResultAnalysis - 执行结果分析](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md)**：`POST /gbi/runDataResultAnalysis`。传入 `sqlData`（结构化查询结果，格式为 `{"column": [...], "data": [{...}]}`），返回分析与可视化信息。

完整流程参见 [析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md)。

> **注意**：`RunDataResultAnalysis` 文档中 `sqlData` 标记为"非必填"，但描述明确说明"当前情况下此参数必传"，集成时请按必传处理。

## 数据源与元数据管理 API

### 真实数据源

- `CreateDatasourceAuthorization`（`POST /gbi/create/datasource`）：创建数据源关联授权。`type` 枚举：`1`=MySQL、`2`=PostgreSQL、`10`=Hologres、`11`/`12`=MySQL/PostgreSQL VPC 连接、`51`/`52`=MySQL/PostgreSQL 虚拟数据源。
- `CancelDatasourceAuthorization`（`POST /gbi/cancel/datasource`）：取消授权，仅需 `workspaceId`。
- `SyncRemoteTables`（`POST /gbi/update/datasource/tables`）：同步表结构。支持三种策略——`tableNames`（重新关联）、`keepTableNames`（保留已关联列并补充新列）、`noModifiedTableNames`（完全保留跳过）；`pullSamples` 控制是否拉取样例数据。
- 表/列级管理：`ListSelectedTables`、`UpdateTableInfo`（可设 `description`、`primaryKey`、`foreignKeys`，外键格式 `表名.列名=表名.列名`）、`DeleteSelectedTable`、`ResyncTable`、`ListColumn`、`UpdateColumn`、`RecoverColumn`（还原至初始关联状态）、`DeleteColumn`。
- 枚举值映射：`ListEnumMapping` / `UpdateEnumMapping`，用于列值与自然语言表述的映射。

完整清单见 [数据源管理](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-data-source-m-fbd84a16177c932e.md)。

### 虚拟数据源

用于本地执行 SQL 模式，通过 DDL 构建虚拟库表结构（析言只维护 schema，不存数据）：

| API | 路径 | 说明 |
| --- | --- | --- |
| CreateVirtualDatasourceInstance | `/gbi/virtualDatasource/createVirtualDatasourceInstance` | 创建实例，指定 `name`、`type` |
| SaveVirtualDatasourceDdl | `/gbi/virtualDatasource/addDdl2VirtualInstance` | 传入 `vdbId` + `ddl`（CREATE 语句，多条用 `\n` 分隔），云端解析为表结构 |
| ListVirtualDatasourceInstance | `/gbi/virtualDatasource/listVirtualDatasourceInstance` | 分页列出实例 |
| UpdateVirtualDatasourceInstance | `/gbi/virtualDatasource/updateVirtualDatasourceInstance` | 修改实例信息 |
| DeleteVirtualDatasourceInstance | `/gbi/virtualDatasource/deleteVirtualDatasourceInstance` | 按 `vdbId` 删除 |

DDL 中的列 comment 会被用于语义理解，建议为每列填写清晰的中文注释，示例见 [SaveVirtualDatasourceDdl - 向虚拟数据源中添加ddl语句](../../raw/_short/api-dataanalysisgbi-2024-08-23-savevirtualdataso-79fde6c73808a4fc.md)。

## 企业知识配置 API

- **业务逻辑解释**（[业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-business-logi-2363d72d3134249a.md)）：`CreateBusinessLogic` / `UpdateBusinessLogic` / `ListBusinessLogic` / `DeleteBusinessLogic`。关键参数 `type`：`0`=全局生效，`1`=系统智能判断（按问题内容选择性生效）；`description` 为自然语言描述，如"冬季指的是当年10月到第二年三月"。
- **同义词解释**：`CreateSynonyms` / `UpdateSynonyms` / `ListSynonyms` / `BatchDeleteSynonyms`。`word` 为标准词，`wordSynonyms` 为映射词列表，可选 `columns` 绑定到具体列（格式 `表名.列名`）。

> **注意**：`CreateBusinessLogic` 中 `type` 标注为 integer，而 `UpdateBusinessLogic` 中标注为 long；`ListColumn` 的 `nextToken` 为 integer，其余列表接口为 string。以实际 SDK 类型定义为准。

## 限制与注意事项

- **并发限制**：默认 5 RPM，超出请求直接被拒绝，需等待并发释放后重试；可按 5 RPM 一组增购。
- **计费口径**：一次自然语言提问即消耗一次调用，即使中途取消请求也计费；免费额度用尽后转后付费。
- **地域限制**：OpenAPI 目前仅提供 cn-beijing 接入点。
- **SQL 智能校验**：可在问答设置中开启，自动校验并修复生成的 SQL，最多重试 3 次；执行次数越多响应越慢（2024-11-28 上线）。
- **数据权限**：支持表级、列级、值范围级的访问控制（2024-11-28 上线），需在控制台权限管理中配置。
- **安全建议**：不要使用主账号 AccessKey；创建 RAM 用户并按最小权限原则授权。
- **版本能力差异**：模型输出干预仅标准版 Turbo 可用，优化案例管理仅标准版 Mix 可用；标准版均不支持微调，需微调请选择定制版并联系商务。

## 来源文档

- [官方应用-析言GBI](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi)
- [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-update-announcement)
- [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-gbi-products)
- [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyangbi-billing-description)
- [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md) · [官网](https://help.aliyun.com/zh/model-studio/connect-gbi-to-hologres)
- [服务接入点](../../raw/_short/api-dataanalysisgbi-2024-08-23-endpoint-26e6c059748c1757.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-endpoint)
- [授权信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-ram-46011850009c1185.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-ram)
- [API目录](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-283484978572d102.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-dir)
- [智能问数](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-intelligent-a-9ab5bc8aeba6ebc0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-intelligent-asking-number)
- [云端执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-exe-653026f2f68a8b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-execution-mode)
- [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataanalysis)
- [本地执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-local-sql-exe-05dffc4b1a7fb6c0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-local-sql-execution-mode)
- [RunDataResultAnalysis - 执行结果分析](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataresultanalysis)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/api-reference-4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-4)
- [RunSqlGeneration - 运行sql生成](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-runsqlgeneration)
- [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-overview)
- [业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-business-logi-2363d72d3134249a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-business-logic-explanation)
- [CreateBusinessLogic - 创建业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-createbusinesslog-8573862de04834a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createbusinesslogic)
- [UpdateBusinessLogic - 修改业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatebusinesslog-0e1d1d52f750b779.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatebusinesslogic)
- [ListBusinessLogic - 业务逻辑解释列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listbusinesslogic-e12608d3d2acb564.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listbusinesslogic)
- [DeleteBusinessLogic - 删除业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletebusinesslog-53e0c0034f7ce19e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletebusinesslogic)
- [同义词解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-synonym-expla-ced6a404396f195b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-synonym-explanation)
- [CreateSynonyms - 创建同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-createsynonyms-849d3a4fd9afa7a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createsynonyms)
- [ListSynonyms - 同义词列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listsynonyms-609452f0449a10e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listsynonyms)
- [UpdateSynonyms - 修改同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatesynonyms-fd1a957d2830114f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatesynonyms)
- [CreateDatasourceAuthorization - 数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-createdatasourcea-7a39abae1dbd0d09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createdatasourceauthorization)
- [BatchDeleteSynonyms - 批量删除同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-batchdeletesynony-fad7a74f680dd407.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-batchdeletesynonyms)
- [数据源管理](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-data-source-m-fbd84a16177c932e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-data-source-management)
- [CancelDatasourceAuthorization - 取消数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-canceldatasourcea-bd0fcb58a8c31934.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-canceldatasourceauthorization)
- [ListSelectedTables - 选择的数据表集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listselectedtable-d2a3692bdbf96f4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listselectedtables)
- [SyncRemoteTables - 从数据源同步数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-syncremotetables-b1939e547f90249d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-syncremotetables)
- [UpdateTableInfo - 修改数据表信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatetableinfo-184d6b57cb761b20.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatetableinfo)
- [DeleteSelectedTable - 删除所选择的数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-deleteselectedtab-da520c9d43ba35cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deleteselectedtable)
- [ResyncTable - 刷新当前所关联的数](../../raw/_short/api-dataanalysisgbi-2024-08-23-resynctable-24368764e3916314.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-resynctable)
- [UpdateColumn - 修改数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatecolumn-f84aeb3099c818b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatecolumn)
- [ListColumn - 数据表下的数据列集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listcolumn-f2253c9fa50fa493.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listcolumn)
- [RecoverColumn - 还原数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-recovercolumn-1e17cb9dac4398ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-recovercolumn)
- [ListEnumMapping - 枚举值映射列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listenummapping-a8cee36542b543a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listenummapping)
- [DeleteColumn - 删除数据表中的列](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletecolumn-d44802dba726cfa0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletecolumn)
- [UpdateEnumMapping - 修改枚举值映射关系](../../raw/_short/api-dataanalysisgbi-2024-08-23-updateenummapping-5a8a4873250b7b4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updateenummapping)
- [虚拟数据源](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-virtual-data--ecf11b2bb7d0118e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-virtual-data-source)
- [CreateVirtualDatasourceInstance - 创建虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-createvirtualdata-adc28316f8d3d0bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createvirtualdatasourceinstance)
- [UpdateVirtualDatasourceInstance - 修改虚拟数据源实例信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatevirtualdata-08674fdbe5d97102.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatevirtualdatasourceinstance)
- [ListVirtualDatasourceInstance - 虚拟数据源实例列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listvirtualdataso-193adf117dfd5044.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listvirtualdatasourceinstance)
- [DeleteVirtualDatasourceInstance - 删除虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletevirtualdata-e938b375a8fa9597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletevirtualdatasourceinstance)
- [SaveVirtualDatasourceDdl - 向虚拟数据源中添加ddl语句](../../raw/_short/api-dataanalysisgbi-2024-08-23-savevirtualdataso-79fde6c73808a4fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-savevirtualdatasourceddl)
- [析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/gbi-best-practices)
- [析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-local-data-best-practices)
- [析言GBI虚拟数据源最佳实践](../../raw/_short/analysis-of-gbi-virtual-data-source-best-practic-af7d1cfef2030911.md) · [官网](https://help.aliyun.com/zh/model-studio/analysis-of-gbi-virtual-data-source-best-practices)
- [析言GBI配置和测试建议](../../raw/_short/xiyan-gbi-configuration-and-testing-recommendati-ab5db82ec4059da0.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-configuration-and-testing-recommendations)
- [官方提供演示用的数据库样例](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/official-database-sample-for-demonstration.md) · [官网](https://help.aliyun.com/zh/model-studio/official-database-sample-for-demonstration)
- [析言权限管理](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-permission-management)
- [钉钉客户端（卡片）中集成析言GBI问答功能](../../raw/_short/dingtalk-card-integrates-xiyan-gbi-question-and--7db379b2a9af0440.md) · [官网](https://help.aliyun.com/zh/model-studio/dingtalk-card-integrates-xiyan-gbi-question-and-answer-function)
- [析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-user-guide)
- [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md) · [官网](https://help.aliyun.com/zh/model-studio/reverse-network-access-to-vpc)


