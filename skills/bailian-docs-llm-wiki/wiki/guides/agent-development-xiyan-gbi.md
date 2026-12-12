# agent development xiyan gbi

析言 GBI 是百炼应用广场中面向数据分析场景的官方应用，基于通义千问大模型做 NL2SQL 增强，支持自然语言问数、多步数据分析与报告生成。开发者既可以在控制台完成数据源关联与业务知识配置，也可以通过 `DataAnalysisGBI/2024-08-23` OpenAPI 将问数能力集成到自己的系统中。本文汇总版本能力、数据源接入方式、API 参数与使用限制。

## 版本与能力

根据 [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md)，产品分三个规格：

| 版本 | 部署 | 微调 | 特点 |
| --- | --- | --- | --- |
| 标准版 Turbo（`STANDARD_TURBO`） | 公共云 | 不支持 | 响应快，通用查询；通过「模型输出干预」（问法 + SQL 对）修正结果 |
| 标准版 Mix（`STANDARD_MIX`） | 公共云 | 不支持 | 精度更高，支持「优化案例管理」，通过问答案例让模型自主学习，泛化性优于输出干预 |
| 定制版 Turbo（`CUSTOMIZATION`） | 公共云 / 云地混合（服务在云、数据在地） | 支持 | 仅用于定制化项目交付，需联系商务或提交工单 |

核心能力链路：

- **数据问答**：意图理解（澄清模糊表述）→ 问题转译（术语与库表映射）→ SQL 生成与语法/逻辑校验 → 执行返回结果。
- **数据分析**：任务规划拆解子任务 → 多步查询与数据清洗对齐 → 图表可视化 + 分析报告。
- **企业知识配置**：知识名词解释、同义词解释、业务逻辑解释（全局生效或按问题内容智能生效）。
- **SQL 智能校验**：自动校验并尝试修复生成的 SQL，最多执行 3 次；次数越多响应越慢，校验记录在控制台首页步骤 4 展示（见 [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md)）。
- **数据权限**：可精确控制用户可查询的表、列以及特定值范围。

## 数据源与网络接入

初始化顺序固定为：关联并授权数据库 → 配置授权表的 schema 信息 → 配置业务知识。详见 [析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md)。

- **公网数据库**：MySQL / PostgreSQL 协议，填写公网可访问的 IP/域名、端口、库名、用户名、密码。若数据库有 IP 白名单，需放行析言 GBI 出口 IP `39.107.142.91`。
- **VPC 数据库**：AnalyticDB PostgreSQL 需先「授权 ADB 实例」（自动创建服务关联角色），再选择 Region、实例、账号密码。
- **PrivateLink 反向打通**：数据库不可公网访问时，可通过 PrivateLink 打通用户 VPC。析言生产环境位于 `cn-beijing`；跨地域需先在北京建 VPC，再用 CEN 或对等连接互通。需提交工单提供主账号 ID、可用区、数据库内网地址等信息申请白名单，参见 [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md)。
- **虚拟数据源**：数据库完全不出本地时，仅通过 API 上传 DDL 构建虚拟库表，由业务侧自行执行 SQL。
- **Hologres**：可先通过 MaxCompute 外部表导入数据并补齐列注释，再在析言中关联，流程见 [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md)。

> **注意**：数据库支持范围在不同文档中表述不一致。产品简介列出 ADB-PG、Hologres、PolarDB 等云上内网数据库，而使用指南仅描述公网 MySQL/PostgreSQL、VPC ADB-PG 与虚拟数据源；[CreateDatasourceAuthorization](../../raw/_short/api-dataanalysisgbi-2024-08-23-createdatasourcea-7a39abae1dbd0d09.md) 的 `type` 枚举中也没有 PolarDB 对应值。以控制台实际可选项和 API 枚举为准。

## API 使用方式

### 接入基础

- 产品码 `DataAnalysisGBI`，版本 `2024-08-23`，**ROA 签名风格**，全部接口为 `POST`。
- 接入点（仅华北2·北京）：公网 `dataanalysisgbi.cn-beijing.aliyuncs.com`，VPC `dataanalysisgbi-vpc.cn-beijing.aliyuncs.com`，见 [服务接入点](../../raw/_short/api-dataanalysisgbi-2024-08-23-endpoint-26e6c059748c1757.md)。
- 建议使用官方多语言 SDK 或 OpenAPI Explorer 生成示例；自签名复杂度高，官方建议先咨询技术支持（钉钉群 147535001692）。
- 鉴权使用 AccessKey，RAM Code 为 `dataanalysisgbi`，**授权粒度为操作级**，Resource 一律为 `*`（不支持资源级授权）。Action 形如 `dataanalysisgbi:RunDataAnalysis`。建议使用最小权限的 RAM 用户，参见 [授权信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-ram-46011850009c1185.md)。

### 两种问数模式

| 模式 | 接口 | 路径 | 适用场景 |
| --- | --- | --- | --- |
| 云端执行 SQL | `RunDataAnalysis` | `POST /{workspaceId}/gbi/runDataAnalysis` | 析言可通过公网/VPC 访问数据库并执行 SQL，效果等同控制台对话 |
| 本地执行 SQL | `RunSqlGeneration` | `POST /gbi/runSqlGeneration` | 数据库在本地不可被析言访问，关联虚拟数据源后仅生成 SQL，业务侧自行执行 |
| 本地执行 SQL | `RunDataResultAnalysis` | `POST /gbi/runDataResultAnalysis` | 将本地执行得到的结构化结果回传，做分析与可视化生成 |

典型本地模式流程：`CreateVirtualDatasourceInstance` → `SaveVirtualDatasourceDdl` → `RunSqlGeneration` → 自行执行 SQL → `RunDataResultAnalysis`。

### 关键参数

- `workspaceId`（string，必填）：百炼业务空间 ID，如 `llm-2v3934xtp49esw64`。除 `RunDataAnalysis` 放在路径上外，其余接口作为公共请求参数传入。
- `specificationType`（string，选填）：指定本次请求使用的版本，枚举 `STANDARD_TURBO` / `STANDARD_MIX` / `CUSTOMIZATION`；不填时使用业务空间默认版本。
- `sqlData`（object）：`RunDataResultAnalysis` 中传入 SQL 执行结果，形如 `{"column": ["month","total_received"], "data": [{"month":"2024-01","total_received":"60..."}]}`。文档标注为「否」，但说明中明确**当前必传**。
- 分页：`nextToken`（首次不传，后续回传上次返回值）+ `maxResults`。
- 资源 ID 命名：`table-xxx`、`column-xxx`、`businessLogic-xxx`、`synonyms-xxx`、`vdb-xxx`。
- 统一返回结构：`data`、`success`、`code`、`errorMsg`、`requestId`；成功时 `code`/`errorMsg` 应为空串，排障时提供 `requestId`。

> **注意**：`ListColumn` 的 `nextToken` 声明为 integer（示例 `1`），而 `ListBusinessLogic`、`ListSynonyms`、`ListSelectedTables` 等声明为 string（示例 `e8Z0nRyY51ZQmYljqGNK`）。分页游标请按各接口实际类型透传，不要跨接口复用。

> **注意**：`UpdateVirtualDatasourceInstance` 把 `workspaceId` 标为非必填，与其他接口不一致；实践中应始终传入。另外 `CreateBusinessLogic` 的 `type`/`description` 标为非必填，而 `UpdateBusinessLogic` 中二者均为必填。

### 企业知识配置 API

| 分类 | 接口 | 路径 |
| --- | --- | --- |
| 业务逻辑 | CreateBusinessLogic / UpdateBusinessLogic / ListBusinessLogic / DeleteBusinessLogic | `/gbi/create/logic`、`/gbi/update/logic`、`/gbi/list/logic`、`/gbi/delete/logic` |
| 同义词 | CreateSynonyms / UpdateSynonyms / ListSynonyms / BatchDeleteSynonyms | `/gbi/create/synonyms`、`/gbi/update/synonyms`、`/gbi/list/synonyms`、`/gbi/batchDelete/synonyms` |

- 业务逻辑：`description` 为自然语言规则（如「冬季指的是当年 10 月到第二年三月」），`type` 取 `0`（全局生效）或 `1`（系统智能判断是否生效）。删除用 `businessLogicIdKeys` 数组批量传入。
- 同义词：`word` 为标准词，`wordSynonyms` 为映射词列表，可选 `columns` 绑定到具体列，格式 `表名.列名`。删除用 `synonymIdKeys` 数组。

### 数据源与 schema 管理 API

| 用途 | 接口 | 路径 |
| --- | --- | --- |
| 数据源授权 / 取消 | CreateDatasourceAuthorization / CancelDatasourceAuthorization | `/gbi/create/datasource`、`/gbi/cancel/datasource` |
| 同步远端表 | SyncRemoteTables | `/gbi/update/datasource/tables` |
| 表列表 / 修改 / 删除 / 刷新 | ListSelectedTables / UpdateTableInfo / DeleteSelectedTable / ResyncTable | `/gbi/list/datasource/table`、`/gbi/update/table`、`/gbi/delete/table`、`/gbi/refresh/table` |
| 列列表 / 修改 / 还原 / 删除 | ListColumn / UpdateColumn / RecoverColumn / DeleteColumn | `/gbi/list/column`、`/gbi/update/column`、`/gbi/recover/column`、`/gbi/delete/column` |
| 枚举映射 | ListEnumMapping / UpdateEnumMapping | `/gbi/list/mapping`、`/gbi/update/mapping` |
| 虚拟数据源 | CreateVirtualDatasourceInstance / ListVirtualDatasourceInstance / UpdateVirtualDatasourceInstance / DeleteVirtualDatasourceInstance / SaveVirtualDatasourceDdl | `/gbi/virtualDatasource/createVirtualDatasourceInstance` 等，DDL 为 `/gbi/virtualDatasource/addDdl2VirtualInstance` |

要点：

- `CreateDatasourceAuthorization.type`：`1` MySQL、`2` PostgreSQL、`10` Hologres、`11` MySQL(VPC)、`12` PostgreSQL(VPC)、`51` MySQL 虚拟实例、`52` PostgreSQL 虚拟实例。
- `SyncRemoteTables`：`tableNames` 为要关联的表；`pullSamples` 控制是否拉取样例数据；`keepTableNames` 表示「保留并新增」（保留已关联列信息并补充新列）；`noModifiedTableNames` 表示「保留并跳过」（完全保留现状）。`ResyncTable.keep=true` 等价于单表的「保留并新增」。
- `UpdateTableInfo` 可补充表描述、`primaryKey`、`foreignKeys`（格式 `表名.列名=表名.列名`）；`UpdateColumn` 可补充 `chineseName`、`description` 等，这些语义信息直接影响 NL2SQL 准确率。`RecoverColumn` 可将列恢复到初始关联状态。
- `SaveVirtualDatasourceDdl.ddl` 仅支持 `CREATE` 类型语句，多条用 `\n` 分隔；建议在建表语句中写全列 comment，析言会解析并维护表结构。

## 计费与并发限制

依据 [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md)：

- 订阅费（预付费）：标准版 TURBO 299 元/月、标准版 MIX 499 元/月，各默认含 5 RPM，每月额外赠送 500 次调用。
- 增购 RPM：1000 元 / 5 RPM / 月，起售单位 5 RPM。
- 超额调用（后付费，不再另计 Token 费）：TURBO 0.5 元/次，MIX 0.8 元/次。
- 定制版 TURBO 仅走定制化项目交付，需商务或工单对接。

> **注意**：更新公告中 2024 年 10 月 21 日之前的价格（TURBO 15000 元/月/RPM、MIX 37500 元/月/RPM）已作废，请勿据此估算成本。

## 限制与注意事项

1. **一个业务空间只能关联一种类型的数据库**，切换需先取消授权再重新连接。
2. **RPM 即并发上限**，超出当前 RPM 的请求会被直接拒绝、不做排队处理，需等待并发释放后重试；客户端应实现退避重试。
3. **中断请求同样计费**：在结果返回前取消请求，仍消耗一次调用额度。
4. 开启 SQL 智能校验会增加响应时长（最多 3 次执行），对时延敏感的链路需权衡。
5. 表数量较多时数据表同步耗时明显，建议按需勾选授权表而非全量同步。
6. 服务与 OpenAPI 目前仅在 `cn-beijing` 提供；其他地域数据库需按 PrivateLink/对等连接方案打通。
7. 数据库账号建议使用只读账号并限定权限范围，配合数据权限功能控制可见表/列/值。
8. 标准版不支持模型微调，效果优化只能通过知识名词、同义词、业务逻辑、输出干预（Turbo）或优化案例（Mix）实现。

## 来源文档

- [官方应用-析言GBI](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi)
- [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-update-announcement)
- [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-gbi-products)
- [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyangbi-billing-description)
- [析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-user-guide)
- [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md) · [官网](https://help.aliyun.com/zh/model-studio/reverse-network-access-to-vpc)
- [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md) · [官网](https://help.aliyun.com/zh/model-studio/connect-gbi-to-hologres)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/api-reference-4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-4)
- [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-overview)
- [服务接入点](../../raw/_short/api-dataanalysisgbi-2024-08-23-endpoint-26e6c059748c1757.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-endpoint)
- [API目录](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-283484978572d102.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-dir)
- [智能问数](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-intelligent-a-9ab5bc8aeba6ebc0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-intelligent-asking-number)
- [云端执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-exe-653026f2f68a8b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-execution-mode)
- [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataanalysis)
- [本地执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-local-sql-exe-05dffc4b1a7fb6c0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-local-sql-execution-mode)
- [RunDataResultAnalysis - 执行结果分析](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataresultanalysis)
- [RunSqlGeneration - 运行sql生成](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-runsqlgeneration)
- [业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-business-logi-2363d72d3134249a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-business-logic-explanation)
- [授权信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-ram-46011850009c1185.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-ram)
- [UpdateBusinessLogic - 修改业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatebusinesslog-0e1d1d52f750b779.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatebusinesslogic)
- [CreateBusinessLogic - 创建业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-createbusinesslog-8573862de04834a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createbusinesslogic)
- [ListBusinessLogic - 业务逻辑解释列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listbusinesslogic-e12608d3d2acb564.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listbusinesslogic)
- [DeleteBusinessLogic - 删除业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletebusinesslog-53e0c0034f7ce19e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletebusinesslogic)
- [同义词解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-synonym-expla-ced6a404396f195b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-synonym-explanation)
- [CreateSynonyms - 创建同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-createsynonyms-849d3a4fd9afa7a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createsynonyms)
- [ListSynonyms - 同义词列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listsynonyms-609452f0449a10e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listsynonyms)
- [UpdateSynonyms - 修改同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatesynonyms-fd1a957d2830114f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatesynonyms)
- [BatchDeleteSynonyms - 批量删除同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-batchdeletesynony-fad7a74f680dd407.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-batchdeletesynonyms)
- [数据源管理](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-data-source-m-fbd84a16177c932e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-data-source-management)
- [CreateDatasourceAuthorization - 数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-createdatasourcea-7a39abae1dbd0d09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createdatasourceauthorization)
- [CancelDatasourceAuthorization - 取消数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-canceldatasourcea-bd0fcb58a8c31934.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-canceldatasourceauthorization)
- [SyncRemoteTables - 从数据源同步数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-syncremotetables-b1939e547f90249d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-syncremotetables)
- [UpdateTableInfo - 修改数据表信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatetableinfo-184d6b57cb761b20.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatetableinfo)
- [ListSelectedTables - 选择的数据表集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listselectedtable-d2a3692bdbf96f4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listselectedtables)
- [DeleteSelectedTable - 删除所选择的数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-deleteselectedtab-da520c9d43ba35cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deleteselectedtable)
- [ResyncTable - 刷新当前所关联的数](../../raw/_short/api-dataanalysisgbi-2024-08-23-resynctable-24368764e3916314.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-resynctable)
- [ListColumn - 数据表下的数据列集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listcolumn-f2253c9fa50fa493.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listcolumn)
- [UpdateColumn - 修改数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatecolumn-f84aeb3099c818b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatecolumn)
- [RecoverColumn - 还原数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-recovercolumn-1e17cb9dac4398ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-recovercolumn)
- [ListEnumMapping - 枚举值映射列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listenummapping-a8cee36542b543a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listenummapping)
- [DeleteColumn - 删除数据表中的列](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletecolumn-d44802dba726cfa0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletecolumn)
- [虚拟数据源](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-virtual-data--ecf11b2bb7d0118e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-virtual-data-source)
- [UpdateEnumMapping - 修改枚举值映射关系](../../raw/_short/api-dataanalysisgbi-2024-08-23-updateenummapping-5a8a4873250b7b4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updateenummapping)
- [CreateVirtualDatasourceInstance - 创建虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-createvirtualdata-adc28316f8d3d0bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createvirtualdatasourceinstance)
- [ListVirtualDatasourceInstance - 虚拟数据源实例列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listvirtualdataso-193adf117dfd5044.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listvirtualdatasourceinstance)
- [UpdateVirtualDatasourceInstance - 修改虚拟数据源实例信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatevirtualdata-08674fdbe5d97102.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatevirtualdatasourceinstance)
- [SaveVirtualDatasourceDdl - 向虚拟数据源中添加ddl语句](../../raw/_short/api-dataanalysisgbi-2024-08-23-savevirtualdataso-79fde6c73808a4fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-savevirtualdatasourceddl)
- [DeleteVirtualDatasourceInstance - 删除虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletevirtualdata-e938b375a8fa9597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletevirtualdatasourceinstance)
- [析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/gbi-best-practices)
- [析言GBI虚拟数据源最佳实践](../../raw/_short/analysis-of-gbi-virtual-data-source-best-practic-af7d1cfef2030911.md) · [官网](https://help.aliyun.com/zh/model-studio/analysis-of-gbi-virtual-data-source-best-practices)
- [析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-local-data-best-practices)
- [官方提供演示用的数据库样例](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/official-database-sample-for-demonstration.md) · [官网](https://help.aliyun.com/zh/model-studio/official-database-sample-for-demonstration)
- [析言GBI配置和测试建议](../../raw/_short/xiyan-gbi-configuration-and-testing-recommendati-ab5db82ec4059da0.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-configuration-and-testing-recommendations)
- [析言权限管理](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-permission-management)
- [钉钉客户端（卡片）中集成析言GBI问答功能](../../raw/_short/dingtalk-card-integrates-xiyan-gbi-question-and--7db379b2a9af0440.md) · [官网](https://help.aliyun.com/zh/model-studio/dingtalk-card-integrates-xiyan-gbi-question-and-answer-function)


