# agent development xiyan gbi

析言GBI（DataAnalysisGBI）是百炼应用广场中基于通义千问大模型的数据分析助理，通过多智能体协同将自然语言转换为 SQL 并执行，覆盖 NL2SQL、数据问答、可视化分析与报告生成。开发者既可以在控制台完成数据库关联与业务知识配置后直接问答，也可以通过 `DataAnalysisGBI/2024-08-23` OpenAPI 集成到自己的应用中。本文汇总版本能力、关键参数、两种 API 调用模式及常见限制。

## 产品版本与能力

根据 [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md)，共三个版本：

| 版本 | 部署方式 | 微调 | 特点 |
| --- | --- | --- | --- |
| 标准版 Turbo | 公共云 | 不支持 | 响应快，开箱即用；支持"模型输出干预"（指定问法 → SQL 对） |
| 标准版 Mix | 公共云 | 不支持 | 精度更高，支持业务定制；通过"优化案例管理"做案例学习，泛化性优于输出干预 |
| 定制版 Turbo | 公共云 / 云地混合（服务在云、数据在地） | 支持 | 仅用于定制化项目交付，需联系商务或提交工单 |

核心能力：

- **数据问答**：意图澄清 → 问题转译（术语/库表映射）→ SQL 生成与语法逻辑校验。
- **数据分析**：任务拆解为子任务及依赖关系 → 多步查询与数据清洗对齐 → 图表 + 分析报告。
- **企业知识管理**：知识名词解释、同义词解释、业务逻辑解释（全局生效或系统智能判断）。
- **权限管理**：可精确控制用户可查询的表、列以及特定值范围（2024-11-28 上线）。
- **SQL 智能校验**：自动检查并尝试修复生成的 SQL，最多执行 3 次；次数越多响应越慢，校验记录在首页步骤 4 展示。详见 [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md)。

## 支持的数据库与网络接入

[析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md) 给出的连接方式：

- **公网数据库**：MySQL、PostgreSQL 协议。填写 IP/域名、端口、库名、用户名、密码；若数据库有白名单，需放行析言 GBI 出口 IP `39.107.142.91`。
- **VPC 数据库**：AnalyticDB PostgreSQL，需先"授权 ADB 实例"（自动创建服务关联角色），再选择 Region、实例、账号密码。
- **Hologres**：可通过 PostgreSQL 协议接入，参考 [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md)。
- **虚拟数据源**：数据库完全不可被析言访问时，仅通过 API 上传 DDL 维护表结构（MySQL / PostgreSQL 方言）。
- **PrivateLink 私网打通**：析言生产环境位于 `cn-beijing`；跨地域需先在 cn-beijing 建 VPC，再用 CEN 或对等连接打通，最后申请白名单。流程见 [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md)。

> **注意**：产品简介提到支持 ADB-PG、Hologres、PolarDB，而使用指南正文只详述了 MySQL/PostgreSQL 公网与 ADB-PG VPC 两条路径；API 的 `type` 枚举中也未出现 PolarDB 独立类型。PolarDB 实际按 MySQL/PostgreSQL 协议兼容接入，落地前建议以控制台可选项为准。

**硬性约束**：每个业务空间（workspace）**只能关联一种类型的数据库**，切换需先取消授权再重新连接。

## API 使用方式

### 接入点与鉴权

- 产品码 `DataAnalysisGBI`，版本 `2024-08-23`，ROA 签名风格，提供多语言 SDK（自签名对接成本高，官方建议走 SDK）。
- 服务接入点（仅华北2·北京）：
  - 公网：`dataanalysisgbi.cn-beijing.aliyuncs.com`
  - VPC：`dataanalysisgbi-vpc.cn-beijing.aliyuncs.com`
- RAM RamCode 为 `dataanalysisgbi`，授权粒度为**操作级**，所有 Action 的资源均为 `*`（不支持资源级授权）。集成侧常用托管策略：`AliyunDataAnalysisGBIFullAccess`。建议使用 RAM 用户 AccessKey 而非主账号。

完整接口清单见 [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md)。

### 两种问答模式

**1）云端执行 SQL —— 一次调用完成问答**

适用于析言可通过公网/VPC 直连数据库的场景。

```
POST /{workspaceId}/gbi/runDataAnalysis
```

参见 [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md)。传入 `workspaceId` 与 `query` 即可获得与控制台一致的问答/分析结果。

**2）本地执行 SQL —— 两段式**

适用于数据不出域的场景，流程见 [析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md)：

1. 创建虚拟数据源实例并通过 `SaveVirtualDatasourceDdl` 上传建表 DDL；
2. 调 `POST /gbi/runSqlGeneration` 生成 SQL（[RunSqlGeneration](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md)）；
3. 自行在本地执行 SQL；
4. 将结果回传 `POST /gbi/runDataResultAnalysis` 做分析与可视化（[RunDataResultAnalysis](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md)）。

### 关键参数

| 参数 | 说明 |
| --- | --- |
| `workspaceId` | 百炼业务空间 ID，如 `llm-2v3934xtp49esw64`，几乎所有接口必填 |
| `specificationType` | 指定版本：`STANDARD_TURBO` / `STANDARD_MIX` / `CUSTOMIZATION`；不填则用业务空间默认版本 |
| `type`（数据源） | `1` MySQL、`2` PostgreSQL、`10` Hologres、`11` MySQL over VPC、`12` PostgreSQL over VPC、`51`/`52` MySQL/PostgreSQL 虚拟数据源 |
| `type`（业务逻辑） | `0` 全局生效、`1` 系统智能判断是否生效 |
| `sqlData` | 本地模式下回传的结构化结果，形如 `{"column":[...],"data":[{...}]}`，该场景下必传 |
| `nextToken` / `maxResults` | 列表类接口分页游标与每页条数，首次调用不传 `nextToken` |
| `pullSamples` / `keepTableNames` / `noModifiedTableNames` | 同步数据表时是否拉取样例、"保留并新增"、"保留并跳过" |

> **注意**：`sqlData` 在文档中标注为"否（非必填）"，但描述明确写"当前情况下此参数必传"；`UpdateVirtualDatasourceInstance` 的 `workspaceId` 也标为"否"，与其他接口不一致。实现时按必填处理更稳妥。

### 管理类接口速查

| 分类 | 接口（HTTP 路径均为 POST） |
| --- | --- |
| 数据源授权 | `/gbi/create/datasource`、`/gbi/cancel/datasource` |
| 表管理 | `/gbi/update/datasource/tables`（SyncRemoteTables）、`/gbi/list/datasource/table`、`/gbi/update/table`、`/gbi/delete/table`、`/gbi/refresh/table` |
| 列管理 | `/gbi/list/column`、`/gbi/update/column`、`/gbi/recover/column`、`/gbi/delete/column` |
| 枚举映射 | `/gbi/list/mapping`、`/gbi/update/mapping` |
| 业务逻辑 | `/gbi/create/logic`、`/gbi/update/logic`、`/gbi/list/logic`、`/gbi/delete/logic` |
| 同义词 | `/gbi/create/synonyms`、`/gbi/update/synonyms`、`/gbi/list/synonyms`、`/gbi/batchDelete/synonyms` |
| 虚拟数据源 | `/gbi/virtualDatasource/listVirtualDatasourceInstance`、`updateVirtualDatasourceInstance`、`deleteVirtualDatasourceInstance`、`addDdl2VirtualInstance` |

统一返回结构：`data`、`success`、`code`、`errorMsg`、`requestId`。排查问题时保留 `requestId`。

补充要点：

- `UpdateTableInfo` 的外键用 `表名.列名=表名.列名` 表达（如 `user.name=order.username`）；同义词的 `columns` 用 `表名.列名`。
- `SaveVirtualDatasourceDdl` 只接受 CREATE 类 DDL，多条语句用 `\n` 分隔，字段 comment 会被解析为语义信息，建议写全中文注释。
- `RecoverColumn` 可将列信息还原到初次关联时的状态，适合误改后回滚。

## 计费与并发限制

依据 [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md)：

- 订阅费（预付费）：标准版 TURBO 299 元/月、标准版 MIX 499 元/月，各默认含 **5 RPM**，每月赠送 500 次免费调用。
- 增购 RPM：5 个一组，1000 元 / 5 RPM / 月。
- 超额调用（后付费）：MIX 0.8 元/次、TURBO 0.5 元/次，不再另计 Token 费用。
- **超出 RPM 的请求会被直接拒绝**，需等待并发释放后重试，客户端应实现退避重试。
- 一次自然语言提问 = 一次调用；**结果返回前中断请求仍会消耗调用次数**。

> **注意**：更新公告中记录的历史价格（TURBO 15000 元/月/RPM、MIX 37500 元/月/RPM）已于 2024-10-21 废弃，请勿据此估算成本；以计费说明页的现价为准。

## 其他注意事项

- 使用前必须完成初始化三步：关联并授权数据库 → 配置表 schema 信息（中文名、描述、主外键、枚举映射）→ 配置业务知识。schema 描述质量直接决定 NL2SQL 准确率。
- 数据表数量较多时同步耗时明显，建议按需勾选而非全量关联。
- 标准版不支持模型微调；需要私有化模型或深度业务逻辑融合时只能走定制版 Turbo 项目交付。
- 自签名对接复杂度高，官方提供钉钉服务群（147535001692）协助；优先使用 SDK 或 OpenAPI Explorer 调试生成代码。

## 来源文档

- [官方应用-析言GBI](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi)
- [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-update-announcement)
- [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-gbi-products)
- [析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-user-guide)
- [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyangbi-billing-description)
- [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md) · [官网](https://help.aliyun.com/zh/model-studio/reverse-network-access-to-vpc)
- [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md) · [官网](https://help.aliyun.com/zh/model-studio/connect-gbi-to-hologres)
- [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/api-reference-4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-4)
- [API目录](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-283484978572d102.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-dir)
- [授权信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-ram-46011850009c1185.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-ram)
- [智能问数](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-intelligent-a-9ab5bc8aeba6ebc0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-intelligent-asking-number)
- [云端执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-exe-653026f2f68a8b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-execution-mode)
- [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataanalysis)
- [服务接入点](../../raw/_short/api-dataanalysisgbi-2024-08-23-endpoint-26e6c059748c1757.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-endpoint)
- [RunSqlGeneration - 运行sql生成](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-runsqlgeneration)
- [业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-business-logi-2363d72d3134249a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-business-logic-explanation)
- [本地执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-local-sql-exe-05dffc4b1a7fb6c0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-local-sql-execution-mode)
- [UpdateBusinessLogic - 修改业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatebusinesslog-0e1d1d52f750b779.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatebusinesslogic)
- [CreateBusinessLogic - 创建业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-createbusinesslog-8573862de04834a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createbusinesslogic)
- [RunDataResultAnalysis - 执行结果分析](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataresultanalysis)
- [ListBusinessLogic - 业务逻辑解释列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listbusinesslogic-e12608d3d2acb564.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listbusinesslogic)
- [DeleteBusinessLogic - 删除业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletebusinesslog-53e0c0034f7ce19e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletebusinesslogic)
- [同义词解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-synonym-expla-ced6a404396f195b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-synonym-explanation)
- [CreateSynonyms - 创建同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-createsynonyms-849d3a4fd9afa7a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createsynonyms)
- [BatchDeleteSynonyms - 批量删除同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-batchdeletesynony-fad7a74f680dd407.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-batchdeletesynonyms)
- [ListSynonyms - 同义词列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listsynonyms-609452f0449a10e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listsynonyms)
- [数据源管理](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-data-source-m-fbd84a16177c932e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-data-source-management)
- [CreateDatasourceAuthorization - 数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-createdatasourcea-7a39abae1dbd0d09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createdatasourceauthorization)
- [CancelDatasourceAuthorization - 取消数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-canceldatasourcea-bd0fcb58a8c31934.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-canceldatasourceauthorization)
- [SyncRemoteTables - 从数据源同步数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-syncremotetables-b1939e547f90249d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-syncremotetables)
- [ListSelectedTables - 选择的数据表集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listselectedtable-d2a3692bdbf96f4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listselectedtables)
- [UpdateTableInfo - 修改数据表信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatetableinfo-184d6b57cb761b20.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatetableinfo)
- [DeleteSelectedTable - 删除所选择的数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-deleteselectedtab-da520c9d43ba35cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deleteselectedtable)
- [ResyncTable - 刷新当前所关联的数](../../raw/_short/api-dataanalysisgbi-2024-08-23-resynctable-24368764e3916314.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-resynctable)
- [ListColumn - 数据表下的数据列集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listcolumn-f2253c9fa50fa493.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listcolumn)
- [UpdateColumn - 修改数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatecolumn-f84aeb3099c818b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatecolumn)
- [RecoverColumn - 还原数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-recovercolumn-1e17cb9dac4398ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-recovercolumn)
- [DeleteColumn - 删除数据表中的列](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletecolumn-d44802dba726cfa0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletecolumn)
- [UpdateSynonyms - 修改同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatesynonyms-fd1a957d2830114f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatesynonyms)
- [虚拟数据源](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-virtual-data--ecf11b2bb7d0118e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-virtual-data-source)
- [ListEnumMapping - 枚举值映射列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listenummapping-a8cee36542b543a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listenummapping)
- [UpdateEnumMapping - 修改枚举值映射关系](../../raw/_short/api-dataanalysisgbi-2024-08-23-updateenummapping-5a8a4873250b7b4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updateenummapping)
- [ListVirtualDatasourceInstance - 虚拟数据源实例列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listvirtualdataso-193adf117dfd5044.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listvirtualdatasourceinstance)
- [DeleteVirtualDatasourceInstance - 删除虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletevirtualdata-e938b375a8fa9597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletevirtualdatasourceinstance)
- [UpdateVirtualDatasourceInstance - 修改虚拟数据源实例信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatevirtualdata-08674fdbe5d97102.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatevirtualdatasourceinstance)
- [SaveVirtualDatasourceDdl - 向虚拟数据源中添加ddl语句](../../raw/_short/api-dataanalysisgbi-2024-08-23-savevirtualdataso-79fde6c73808a4fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-savevirtualdatasourceddl)
- [析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-local-data-best-practices)
- [析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/gbi-best-practices)
- [官方提供演示用的数据库样例](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/official-database-sample-for-demonstration.md) · [官网](https://help.aliyun.com/zh/model-studio/official-database-sample-for-demonstration)
- [析言GBI虚拟数据源最佳实践](../../raw/_short/analysis-of-gbi-virtual-data-source-best-practic-af7d1cfef2030911.md) · [官网](https://help.aliyun.com/zh/model-studio/analysis-of-gbi-virtual-data-source-best-practices)
- [析言GBI配置和测试建议](../../raw/_short/xiyan-gbi-configuration-and-testing-recommendati-ab5db82ec4059da0.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-configuration-and-testing-recommendations)
- [钉钉客户端（卡片）中集成析言GBI问答功能](../../raw/_short/dingtalk-card-integrates-xiyan-gbi-question-and--7db379b2a9af0440.md) · [官网](https://help.aliyun.com/zh/model-studio/dingtalk-card-integrates-xiyan-gbi-question-and-answer-function)
- [CreateVirtualDatasourceInstance - 创建虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-createvirtualdata-adc28316f8d3d0bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createvirtualdatasourceinstance)
- [析言权限管理](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-permission-management)


