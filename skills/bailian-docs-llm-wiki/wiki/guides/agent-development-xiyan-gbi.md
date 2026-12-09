# agent development xiyan gbi

析言GBI（XiYan GBI）是百炼应用广场中基于通义千问大模型增强的数据分析助理，通过自然语言实现 NL2SQL、数据问答与分析报告生成。开发者可通过控制台配置数据源和业务知识，也可通过 `DataAnalysisGBI/2024-08-23` OpenAPI 将智能问数能力集成到自有应用中。本文汇总版本规格、数据库接入方式、核心 API 及开发注意事项。

## 产品版本与计费

根据[析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md)，产品提供三个版本：

| 版本 | 部署方式 | 特点 | 订阅价格 |
| --- | --- | --- | --- |
| 标准版 Turbo | 公共云，不支持微调 | 响应快，开箱即用，支持规则干预输出（模型输出干预） | 299 元/月，含 5 RPM |
| 标准版 Mix | 公共云，不支持微调 | 精度更高，支持业务定制与优化案例管理（案例学习） | 499 元/月，含 5 RPM |
| 定制版 Turbo | 公共云或混合部署（服务在云、数据在地），支持微调 | 定制化项目交付专用，需联系商务或提交工单 | 项目制 |

计费要点（详见[析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md)）：

- **RPM**（Request Per Minute）为每分钟并发请求数，默认 5 RPM；超出 RPM 的请求会被直接拒绝，需等待并发释放后重试。增购以 5 RPM 为一组，1000 元/5RPM/月。
- 订阅后每月赠送 500 次免费调用；超额部分后付费：Turbo 0.5 元/次，Mix 0.8 元/次，不再另收 Token 费用。
- 一次自然语言提问即消耗一次调用，**结果返回前中断请求仍会计费**。

> **注意**：[析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md)显示 2024 年 10 月 21 日前标准版价格为 15000/37500 元/月/RPM，旧资料中的价格已过时，请以当前计费文档为准。

## 支持的数据库与网络接入

依据[析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md)，支持以下接入方式：

- **公网数据库**：MySQL / PostgreSQL 协议数据库。若数据库有 IP 白名单限制，需添加析言 GBI 出口 IP：`39.107.142.91`。
- **VPC 内网数据库**：AnalyticDB PostgreSQL（需先授权 ADB 实例，自动创建服务关联角色）、Hologres、PolarDB。Hologres 接入示例见[通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md)。
- **反向网络访问（PrivateLink）**：数据库无法暴露公网时，可通过 PrivateLink 打通用户 VPC。析言生产环境位于 `cn-beijing`，跨地域需先用 CEN 或对等连接打通至北京 VPC，并提交工单申请白名单。参见[析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md)。
- **虚拟数据源**：数据库完全在本地、不可被析言访问时，通过 API 上传 DDL 构建虚拟库表结构，仅由析言生成 SQL，本地自行执行。

关键限制：**每个业务空间（workspace）仅能关联一种类型的数据库**，更换类型需先取消授权再重新连接。

## API 集成

### 接入准备

- 产品代码 `DataAnalysisGBI/2024-08-23`，ROA 签名风格，官方提供多语言 SDK（Java artifact：`alibabacloud-dataanalysisgbi20240823`）。自签名对接复杂度高，建议直接使用 SDK，参见[API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md)。
- 服务接入点（仅华北2北京）：公网 `dataanalysisgbi.cn-beijing.aliyuncs.com`，VPC `dataanalysisgbi-vpc.cn-beijing.aliyuncs.com`。
- 鉴权：使用 RAM 用户 AccessKey，授予 `AliyunDataAnalysisGBIFullAccess` 策略；RAM Code 为 `dataanalysisgbi`，授权粒度为操作级（资源均为 `*`）。
- 所有接口均需传入 `workspaceId`（百炼业务空间 ID，如 `llm-2v3934xtp49esw64`）。

### 两种问数模式

**1. 云端执行 SQL（一站式对话）**

[RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md)：`POST /{workspaceId}/gbi/runDataAnalysis`。适用于已在控制台关联数据源、析言可直接访问数据库的场景，效果与控制台页面一致。完整示例见[析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md)。

**2. 本地执行 SQL（两段式）**

适用于数据不出本地的场景，流程见[析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md)：

1. 创建虚拟数据源并通过 `SaveVirtualDatasourceDdl` 上传建表 DDL（多条 DDL 用 `\n` 分隔）；
2. 调用 [RunSqlGeneration](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md)（`POST /gbi/runSqlGeneration`）生成 SQL，可通过 `specificationType` 指定版本（`STANDARD_TURBO` / `STANDARD_MIX` / `CUSTOMIZATION`，不填则用业务空间默认版本）；
3. 本地执行 SQL 后，将结构化结果（`sqlData`，含 `column` 与 `data`）传给 [RunDataResultAnalysis](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md)（`POST /gbi/runDataResultAnalysis`）完成分析与可视化。

### 管理类 API

| 模块 | 主要接口 | 说明 |
| --- | --- | --- |
| 数据源管理 | `CreateDatasourceAuthorization` / `CancelDatasourceAuthorization` | 数据源 `type` 枚举：1=MySQL、2=PostgreSQL、10=Hologres、11/12=VPC 连接、51/52=虚拟数据源 |
| 表/列管理 | `SyncRemoteTables`、`UpdateTableInfo`、`ResyncTable`、`ListColumn`、`UpdateColumn`、`RecoverColumn`、`DeleteColumn` 等 | 同步表时可指定"保留并新增"（`keepTableNames`）或"保留并跳过"（`noModifiedTableNames`）策略；表信息可补充描述、主键、外键（`表名.列名=表名.列名`） |
| 枚举映射 | `ListEnumMapping` / `UpdateEnumMapping` | 维护列的枚举值映射，提升取值匹配准确率 |
| 业务逻辑解释 | `CreateBusinessLogic` / `UpdateBusinessLogic` / `ListBusinessLogic` / `DeleteBusinessLogic` | `type`：0=全局生效，1=系统智能判断是否生效 |
| 同义词 | `CreateSynonyms` / `UpdateSynonyms` / `ListSynonyms` / `BatchDeleteSynonyms` | 可关联到具体列（`表名.列名`） |
| 虚拟数据源 | `CreateVirtualDatasourceInstance`、`SaveVirtualDatasourceDdl` 等 | 以 DDL 维护虚拟库表结构 |

列表类接口统一使用 `nextToken` + `maxResults` 游标分页；返回体统一包含 `success`、`code`、`errorMsg`、`requestId`。

## 企业知识配置与效果优化

初始化流程为：关联授权数据库 → 同步并配置表 schema（中文名、描述、主外键）→ 配置业务知识。可用的调优手段：

- **知识名词解释**：定义业务专有名词及其计算口径；
- **同义词解释**：映射不同问法到标准词/列；
- **业务逻辑解释**：全局或智能触发的业务规则（如"冬季指当年10月到次年3月"）；
- **模型输出干预**（仅标准版 Turbo）：固定问法-SQL 对；
- **优化案例管理**（仅标准版 Mix）：添加问答案例供模型自主学习，泛化性更强；
- **SQL 智能校验**：自动检查并修复生成的 SQL，最多重试 3 次，次数越多响应越慢；
- **数据权限管理**：可精确控制用户可查询的表、列及取值范围。

## 限制与注意事项

- 每个业务空间只能关联一种数据库类型；API 服务仅在 `cn-beijing` 提供接入点。
- 标准版不支持模型微调；需要微调或数据在地部署时只能选择定制版 Turbo（项目制交付）。
- 超出 RPM 的请求直接被拒绝，客户端需实现重试/排队逻辑。
- 中断请求仍消耗调用次数，集成时避免频繁超时取消。
- 建议使用只读数据库账号进行授权，降低数据风险。

> **注意**：`RunDataResultAnalysis` 文档中 `sqlData` 参数标记为"否"（非必填），但描述明确说明"当前情况下此参数必传"，实际调用时请务必传入该参数。

> **注意**：`UpdateVirtualDatasourceInstance` 的 `workspaceId` 标记为非必填，与其他接口（均为必填）不一致，建议始终显式传入以避免歧义。

## 来源文档

- [官方应用-析言GBI](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi)
- [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-update-announcement)
- [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-gbi-products)
- [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyangbi-billing-description)
- [析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-user-guide)
- [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md) · [官网](https://help.aliyun.com/zh/model-studio/reverse-network-access-to-vpc)
- [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md) · [官网](https://help.aliyun.com/zh/model-studio/connect-gbi-to-hologres)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/api-reference-4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-4)
- [服务接入点](../../raw/_short/api-dataanalysisgbi-2024-08-23-endpoint-26e6c059748c1757.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-endpoint)
- [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-overview)
- [授权信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-ram-46011850009c1185.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-ram)
- [API目录](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-283484978572d102.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-dir)
- [云端执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-exe-653026f2f68a8b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-execution-mode)
- [本地执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-local-sql-exe-05dffc4b1a7fb6c0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-local-sql-execution-mode)
- [RunDataResultAnalysis - 执行结果分析](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataresultanalysis)
- [RunSqlGeneration - 运行sql生成](../../raw/_short/api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-runsqlgeneration)
- [业务逻辑解释](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-business-logi-2363d72d3134249a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-business-logic-explanation)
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
- [智能问数](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-intelligent-a-9ab5bc8aeba6ebc0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-intelligent-asking-number)
- [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataanalysis)
- [SyncRemoteTables - 从数据源同步数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-syncremotetables-b1939e547f90249d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-syncremotetables)
- [UpdateTableInfo - 修改数据表信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatetableinfo-184d6b57cb761b20.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatetableinfo)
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
- [UpdateVirtualDatasourceInstance - 修改虚拟数据源实例信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatevirtualdata-08674fdbe5d97102.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatevirtualdatasourceinstance)
- [DeleteVirtualDatasourceInstance - 删除虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletevirtualdata-e938b375a8fa9597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletevirtualdatasourceinstance)
- [SaveVirtualDatasourceDdl - 向虚拟数据源中添加ddl语句](../../raw/_short/api-dataanalysisgbi-2024-08-23-savevirtualdataso-79fde6c73808a4fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-savevirtualdatasourceddl)
- [析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/gbi-best-practices)
- [析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-local-data-best-practices)
- [析言GBI虚拟数据源最佳实践](../../raw/_short/analysis-of-gbi-virtual-data-source-best-practic-af7d1cfef2030911.md) · [官网](https://help.aliyun.com/zh/model-studio/analysis-of-gbi-virtual-data-source-best-practices)
- [官方提供演示用的数据库样例](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/official-database-sample-for-demonstration.md) · [官网](https://help.aliyun.com/zh/model-studio/official-database-sample-for-demonstration)
- [析言GBI配置和测试建议](../../raw/_short/xiyan-gbi-configuration-and-testing-recommendati-ab5db82ec4059da0.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-configuration-and-testing-recommendations)
- [析言权限管理](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-permission-management)
- [钉钉客户端（卡片）中集成析言GBI问答功能](../../raw/_short/dingtalk-card-integrates-xiyan-gbi-question-and--7db379b2a9af0440.md) · [官网](https://help.aliyun.com/zh/model-studio/dingtalk-card-integrates-xiyan-gbi-question-and-answer-function)
- [ListSelectedTables - 选择的数据表集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listselectedtable-d2a3692bdbf96f4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listselectedtables)
- [ListVirtualDatasourceInstance - 虚拟数据源实例列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listvirtualdataso-193adf117dfd5044.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listvirtualdatasourceinstance)


