# agent development xiyan gbi

析言GBI是百炼平台应用广场中基于通义千问大模型的数据分析助理，通过多智能体协同将自然语言转换为SQL并执行，支持数据问答、多步分析和报告生成。开发者可通过控制台交互使用，也可通过 `DataAnalysisGBI/2024-08-23` 版本的 OpenAPI（ROA 签名风格）集成到自己的应用中，支持云端执行SQL和本地执行SQL两种模式。

## 产品版本与能力

根据[析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md)，析言GBI提供三个版本：

| 版本 | 部署方式 | 特点 | 计费 |
| --- | --- | --- | --- |
| 标准版 Turbo | 公共云，不支持微调 | 响应快，开箱即用，支持规则干预输出（模型输出干预） | 299元/月，含5 RPM |
| 标准版 Mix | 公共云，不支持微调 | 精度更高，支持业务定制和案例学习（优化案例管理） | 499元/月，含5 RPM |
| 定制版 Turbo | 公共云或混合部署（服务在云、数据在地），支持微调 | 深度定制业务逻辑，仅用于定制化项目交付 | 需联系商务 |

核心能力包括：

- **数据问答**：意图理解 → 问题转译 → SQL生成与校验，返回精确数据结果。
- **数据分析**：任务拆解 → 多步查询 → 可视化图表与分析报告。
- **企业知识配置**：知识名词解释、同义词解释、业务逻辑解释（全局/系统智能判断两种生效方式）。
- **SQL智能校验**：自动检查并修复生成的SQL语法错误，最多重试3次（次数越多响应越慢）。
- **数据权限管理**：可精确控制用户可查询的表、列及值范围。

> **注意**：[析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md)记录了2024年10月的价格调整（Turbo原价15000元/月/RPM降至299元/月，Mix原价37500元/月/RPM降至499元/月）。若参考更早的资料，请以最新计费说明为准。

## 支持的数据库

根据[析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md)，支持以下连接方式：

- **公网数据库**：MySQL、PostgreSQL协议数据库（含阿里云云上地址或本地机房地址）。若有IP白名单限制，需添加析言GBI出口IP：`39.107.142.91`。
- **VPC内网数据库**：AnalyticDB PostgreSQL（ADB-PG）、Hologres、PolarDB。ADB-PG需先完成实例授权（自动创建服务关联角色）。
- **虚拟数据源**：数据库不能被析言访问时，通过API上传DDL构建虚拟库表结构，配合本地执行SQL方式使用。

关键约束：

- 每个业务空间下**仅能关联一种类型**的数据库，更换需取消授权后重连。
- VPC打通采用 PrivateLink 方案，析言VPC位于 `cn-beijing`；跨地域需先在 cn-beijing 建VPC并通过CEN或对等连接打通，详见[析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md)。需提交工单提供主账号ID、可用区、数据库内网地址等信息申请白名单。
- Hologres接入示例可参考[通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md)。

## API 使用方式

### 接入准备

根据[API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md)：

- 产品代码：`DataAnalysisGBI/2024-08-23`，ROA签名风格，官方提供多语言SDK，可在OpenAPI Explorer中调试并自动生成代码示例。
- 建议使用RAM用户的AccessKey并按最小权限原则配置策略，RAM代码为 `dataanalysisgbi`，授权粒度为操作级（所有API资源类型均为 `*` 全部资源）。
- 自签名对接复杂（约5个工作日），建议优先使用SDK或咨询技术支持钉钉群（147535001692）。

服务接入点（仅华北2北京）：

| 接入方式 | 地址 |
| --- | --- |
| 公网 | `dataanalysisgbi.cn-beijing.aliyuncs.com` |
| VPC | `dataanalysisgbi-vpc.cn-beijing.aliyuncs.com` |

### 智能问数接口

分为两种模式：

**云端执行SQL**（析言可访问你的数据库）：

- [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md)：`POST /{workspaceId}/gbi/runDataAnalysis`，传入 `workspaceId` 和 `query`，效果与控制台页面一致，由析言执行SQL并返回结果。

**本地执行SQL**（数据库在本地，析言不可访问）：

- [RunSqlGeneration - 运行sql生成](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md)：`POST /gbi/runSqlGeneration`，基于虚拟数据源生成SQL，由开发者自行执行。可通过 `specificationType` 指定版本：`STANDARD_TURBO` / `STANDARD_MIX` / `CUSTOMIZATION`，不填时使用业务空间默认版本。
- [RunDataResultAnalysis - 执行结果分析](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md)：`POST /gbi/runDataResultAnalysis`，传入 `sqlData`（含 `column` 和 `data` 的结构化查询结果），生成分析与可视化信息。

> **注意**：RunDataResultAnalysis 文档中 `sqlData` 参数标注为"否"（非必填），但描述明确说明"当前情况下此参数必传"，实际调用时请务必传入。

### 关键参数说明

- `workspaceId`（string，必填）：百炼业务空间ID，如 `llm-2v3934xtp49esw64`，几乎所有接口都需要。
- 分页参数：列表类接口（ListBusinessLogic、ListSynonyms、ListSelectedTables等）使用 `nextToken` + `maxResults` 游标分页，首次调用不传 `nextToken`。
- 业务逻辑解释的 `type`：`0` 表示全局生效，`1` 表示系统智能判断（根据问题内容选择性生效）。
- 同义词的 `columns`：可选，格式为 `表名.列名`，将同义词绑定到具体列。
- 数据源授权的 `type` 枚举：`1`=MySQL、`2`=PostgreSQL、`10`=Hologres、`11`/`12`=MySQL/PostgreSQL走VPC、`51`/`52`=MySQL/PostgreSQL虚拟数据源。

### 管理类接口一览

| 分类 | 主要接口 |
| --- | --- |
| 数据源管理 | CreateDatasourceAuthorization、CancelDatasourceAuthorization、SyncRemoteTables、ListSelectedTables、UpdateTableInfo、DeleteSelectedTable、ResyncTable |
| 列管理 | ListColumn、UpdateColumn、RecoverColumn、DeleteColumn、ListEnumMapping、UpdateEnumMapping |
| 业务逻辑解释 | CreateBusinessLogic、UpdateBusinessLogic、ListBusinessLogic、DeleteBusinessLogic |
| 同义词解释 | CreateSynonyms、UpdateSynonyms、ListSynonyms、BatchDeleteSynonyms |
| 虚拟数据源 | CreateVirtualDatasourceInstance、ListVirtualDatasourceInstance、UpdateVirtualDatasourceInstance、DeleteVirtualDatasourceInstance、SaveVirtualDatasourceDdl |

虚拟数据源典型流程：创建实例 → 通过 [SaveVirtualDatasourceDdl](../../raw/_short/api-dataanalysisgbi-2024-08-23-savevirtualdataso-79fde6c73808a4fc.md) 上传 CREATE TABLE 语句（多条用 `\n` 分隔，建议带 comment 描述字段含义）→ 调用 RunSqlGeneration 生成SQL。

数据表同步（SyncRemoteTables）支持三种策略：普通关联、`keepTableNames`（保留已关联列信息并补充新列）、`noModifiedTableNames`（完全保留现状不补充）。

## 计费与并发限制

根据[析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md)：

- **订阅费（预付费）**：Turbo 299元/月、Mix 499元/月，各含5 RPM，每月赠送500次免费调用。
- **增购RPM（预付费）**：1000元/5RPM/月，起售单位5个一组。
- **超额调用（后付费）**：Turbo 0.5元/次、Mix 0.8元/次，不再收取Tokens费用。
- 一次自然语言提问即消耗一次调用，**结果返回前中断请求仍会计费**。
- 超出RPM上限的请求会被直接拒绝，需等待并发释放后重新提问，客户端应实现重试/排队逻辑。

## 注意事项汇总

1. 使用前必须先购买产品规格并完成初始化：关联数据库 → 配置表schema → 配置业务知识。
2. 每个业务空间只能关联一种数据库类型；切换数据库会丢失原有关联配置。
3. 建议使用只读数据库账号进行授权，配合数据权限管理控制可查询范围。
4. API仅在 cn-beijing 提供服务接入点；VPC内数据库需按PrivateLink流程提前打通网络。
5. 所有接口的通用返回结构包含 `success`、`code`、`errorMsg`、`requestId`，排查问题时请保留 `requestId`。
6. SQL智能校验会增加响应时长（最多3次重试），对时延敏感的场景需权衡配置。

## 来源文档

- [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-update-announcement)
- [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-gbi-products)
- [官方应用-析言GBI](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi)
- [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyangbi-billing-description)
- [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md) · [官网](https://help.aliyun.com/zh/model-studio/reverse-network-access-to-vpc)
- [析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-user-guide)
- [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md) · [官网](https://help.aliyun.com/zh/model-studio/connect-gbi-to-hologres)
- [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/api-reference-4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-4)
- [服务接入点](../../raw/_short/api-dataanalysisgbi-2024-08-23-endpoint-26e6c059748c1757.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-endpoint)
- [API目录](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-283484978572d102.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-dir)
- [授权信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-ram-46011850009c1185.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-ram)
- [云端执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-exe-653026f2f68a8b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-execution-mode)
- [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataanalysis)
- [智能问数](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-intelligent-a-9ab5bc8aeba6ebc0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-intelligent-asking-number)
- [本地执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-local-sql-exe-05dffc4b1a7fb6c0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-local-sql-execution-mode)
- [RunDataResultAnalysis - 执行结果分析](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataresultanalysis)
- [RunSqlGeneration - 运行sql生成](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-runsqlgeneration)
- [业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-business-logi-2363d72d3134249a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-business-logic-explanation)
- [CreateBusinessLogic - 创建业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-createbusinesslog-8573862de04834a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createbusinesslogic)
- [UpdateBusinessLogic - 修改业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatebusinesslog-0e1d1d52f750b779.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatebusinesslogic)
- [ListBusinessLogic - 业务逻辑解释列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listbusinesslogic-e12608d3d2acb564.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listbusinesslogic)
- [同义词解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-synonym-expla-ced6a404396f195b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-synonym-explanation)
- [DeleteBusinessLogic - 删除业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletebusinesslog-53e0c0034f7ce19e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletebusinesslogic)
- [UpdateSynonyms - 修改同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatesynonyms-fd1a957d2830114f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatesynonyms)
- [ListSynonyms - 同义词列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listsynonyms-609452f0449a10e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listsynonyms)
- [CreateSynonyms - 创建同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-createsynonyms-849d3a4fd9afa7a8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createsynonyms)
- [CreateDatasourceAuthorization - 数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-createdatasourcea-7a39abae1dbd0d09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createdatasourceauthorization)
- [数据源管理](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-data-source-m-fbd84a16177c932e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-data-source-management)
- [BatchDeleteSynonyms - 批量删除同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-batchdeletesynony-fad7a74f680dd407.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-batchdeletesynonyms)
- [CancelDatasourceAuthorization - 取消数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-canceldatasourcea-bd0fcb58a8c31934.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-canceldatasourceauthorization)
- [ListSelectedTables - 选择的数据表集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listselectedtable-d2a3692bdbf96f4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listselectedtables)
- [SyncRemoteTables - 从数据源同步数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-syncremotetables-b1939e547f90249d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-syncremotetables)
- [UpdateTableInfo - 修改数据表信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatetableinfo-184d6b57cb761b20.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatetableinfo)
- [DeleteSelectedTable - 删除所选择的数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-deleteselectedtab-da520c9d43ba35cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deleteselectedtable)
- [ResyncTable - 刷新当前所关联的数](../../raw/_short/api-dataanalysisgbi-2024-08-23-resynctable-24368764e3916314.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-resynctable)
- [ListColumn - 数据表下的数据列集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listcolumn-f2253c9fa50fa493.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listcolumn)
- [UpdateColumn - 修改数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatecolumn-f84aeb3099c818b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatecolumn)
- [DeleteColumn - 删除数据表中的列](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletecolumn-d44802dba726cfa0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletecolumn)
- [RecoverColumn - 还原数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-recovercolumn-1e17cb9dac4398ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-recovercolumn)
- [ListEnumMapping - 枚举值映射列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listenummapping-a8cee36542b543a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listenummapping)
- [UpdateEnumMapping - 修改枚举值映射关系](../../raw/_short/api-dataanalysisgbi-2024-08-23-updateenummapping-5a8a4873250b7b4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updateenummapping)
- [虚拟数据源](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-virtual-data--ecf11b2bb7d0118e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-virtual-data-source)
- [CreateVirtualDatasourceInstance - 创建虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-createvirtualdata-adc28316f8d3d0bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createvirtualdatasourceinstance)
- [ListVirtualDatasourceInstance - 虚拟数据源实例列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listvirtualdataso-193adf117dfd5044.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listvirtualdatasourceinstance)
- [DeleteVirtualDatasourceInstance - 删除虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletevirtualdata-e938b375a8fa9597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletevirtualdatasourceinstance)
- [UpdateVirtualDatasourceInstance - 修改虚拟数据源实例信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatevirtualdata-08674fdbe5d97102.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatevirtualdatasourceinstance)
- [SaveVirtualDatasourceDdl - 向虚拟数据源中添加ddl语句](../../raw/_short/api-dataanalysisgbi-2024-08-23-savevirtualdataso-79fde6c73808a4fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-savevirtualdatasourceddl)
- [析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/gbi-best-practices)
- [析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-local-data-best-practices)
- [析言GBI虚拟数据源最佳实践](../../raw/_short/analysis-of-gbi-virtual-data-source-best-practic-af7d1cfef2030911.md) · [官网](https://help.aliyun.com/zh/model-studio/analysis-of-gbi-virtual-data-source-best-practices)
- [官方提供演示用的数据库样例](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/official-database-sample-for-demonstration.md) · [官网](https://help.aliyun.com/zh/model-studio/official-database-sample-for-demonstration)
- [析言GBI配置和测试建议](../../raw/_short/xiyan-gbi-configuration-and-testing-recommendati-ab5db82ec4059da0.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-configuration-and-testing-recommendations)
- [析言权限管理](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-permission-management)
- [钉钉客户端（卡片）中集成析言GBI问答功能](../../raw/_short/dingtalk-card-integrates-xiyan-gbi-question-and--7db379b2a9af0440.md) · [官网](https://help.aliyun.com/zh/model-studio/dingtalk-card-integrates-xiyan-gbi-question-and-answer-function)


