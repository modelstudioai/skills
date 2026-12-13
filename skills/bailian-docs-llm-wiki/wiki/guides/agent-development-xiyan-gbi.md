# agent development xiyan gbi

析言 GBI（XiYan GBI）是百炼应用广场中面向数据分析场景的官方应用，基于通义千问大模型做 NL2SQL 增强，支持自然语言问数、多步数据分析与报告生成。开发者既可以在控制台完成数据源授权与业务知识配置后直接使用，也可以通过 `DataAnalysisGBI/2024-08-23` OpenAPI 将问数能力集成到自己的系统中。本文汇总版本能力、数据源接入方式、API 参数与集成限制。

## 版本与能力

参见 [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md)。

| 版本 | 部署 | 微调 | 特点 |
| --- | --- | --- | --- |
| 标准版 Turbo（`STANDARD_TURBO`） | 公共云 | 不支持 | 低时延、开箱即用；通过「模型输出干预」（问法 + SQL 对）修正结果 |
| 标准版 Mix（`STANDARD_MIX`） | 公共云 | 不支持 | 精度更高；通过「优化案例管理」做案例学习，泛化性优于输出干预 |
| 定制版 Turbo（`CUSTOMIZATION`） | 公共云 / 云地混合（服务在云、数据在地） | 支持 | 仅用于定制化项目交付，需联系商务或提交工单 |

核心链路：意图理解（澄清模糊表述）→ 问题转译（术语与库表映射）→ SQL 生成与校验 → 执行 → 可视化与报告撰写。

企业知识配置项：知识名词解释、同义词解释、业务逻辑解释（全局 / 系统智能判断）、枚举值映射。

> **注意**：[官方应用-析言GBI](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi.md) 描述为"基于通义大语言模型"，产品简介与使用指南表述为"千问大语言模型"，指同一模型系列；文档中版本名大小写（Turbo/TURBO）不统一，API 枚举值请一律使用大写形式。

## 数据源接入

### 支持的类型

控制台侧（[析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md)）：

- 公网可访问的 MySQL / PostgreSQL 协议数据库（云上或本地机房均可）。
- VPC 内的 AnalyticDB PostgreSQL（需先"授权 ADB 实例"，会自动创建服务关联角色）。
- 虚拟数据源（MySQL / PostgreSQL），仅通过 API 维护 schema。

API 侧 `CreateDatasourceAuthorization` 的 `type` 枚举：

| 值 | 含义 |
| --- | --- |
| 1 | MySQL（公网） |
| 2 | PostgreSQL（公网） |
| 10 | Hologres |
| 11 | MySQL（VPC 连接） |
| 12 | PostgreSQL（VPC 连接） |
| 51 / 52 | MySQL / PostgreSQL 虚拟数据源实例 |

> **注意**：产品简介声称支持 ADB-PG、Hologres、PolarDB，但使用指南的数据库连接章节只覆盖 MySQL/PostgreSQL 公网、ADB-PG VPC 与虚拟数据源，API 枚举中也未出现 ADB-PG、PolarDB 独立取值。接入非 MySQL/PG 协议的数仓前，请以控制台实际可选项和 `type` 枚举为准，或先咨询技术支持。

### 网络与连接约束

- 公网连接失败时优先检查数据库 IP 白名单，需放通析言 GBI 出口 IP：**39.107.142.91**。
- **每个业务空间只能关联一种类型的数据库**；更换类型需先取消授权再重新连接。
- VPC 私网接入采用 **PrivateLink** 方案，析言生产环境 VPC 位于 **cn-beijing**。跨地域时需在北京新建 VPC，并通过 CEN 或对等连接与业务地域 VPC 打通。申请流程见 [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md)：需提交工单提供主账号 ID、可用区、数据库内网地址等，由析言侧加白名单并配置 NAT。
- 建议为析言创建**只读账号**并做权限收敛。
- Hologres 接入示例（含外部表导入 TPC-H ORDERS、字段 COMMENT 补全）见 [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md)。字段注释直接影响 NL2SQL 效果，建议建表时补齐。

## API 使用方式

### 接入信息

- 产品/版本：`DataAnalysisGBI/2024-08-23`，**ROA 签名风格**，全部接口为 `POST`。
- 接入点（仅华北2·北京）：
  - 公网：`dataanalysisgbi.cn-beijing.aliyuncs.com`
  - VPC：`dataanalysisgbi-vpc.cn-beijing.aliyuncs.com`
- RAM Code：`dataanalysisgbi`，授权粒度为**操作级**（Resource 一律为 `*`）。快速集成可直接授予 `AliyunDataAnalysisGBIFullAccess`；生产环境建议按 Action 最小化授权。
- 官方提供多语言 SDK；自签名对接复杂度高，官方建议优先用 SDK 或咨询技术支持。详见 [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md)。

Java 依赖：

```xml
<dependency>
    <groupId>com.aliyun</groupId>
    <artifactId>alibabacloud-dataanalysisgbi20240823</artifactId>
    <version>1.0.0</version> <!-- 请替换为最新版本 -->
</dependency>
```

### 两种问数模式

**模式 A：云端执行 SQL（一段式）**

适用于析言可通过公网或 VPC 直连数据库的场景，调用 [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md)，效果与控制台对话一致。

```
POST /{workspaceId}/gbi/runDataAnalysis
```

**模式 B：本地执行 SQL（两段式）**

适用于数据库在本地、析言无法访问的场景：先关联虚拟数据源 → 调 `RunSqlGeneration` 生成 SQL → 自行执行 → 将结果回传 `RunDataResultAnalysis` 做分析与可视化。

```
POST /gbi/runSqlGeneration          # 生成 SQL
POST /gbi/runDataResultAnalysis     # 结果分析与可视化
```

完整流程见 [析言GBI对于数据在本地最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md)；云端模式的端到端示例见 [析言GBI最佳实践](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md)。

> **注意**：本地最佳实践的"前提条件"沿用了云端模板，写着"已在数据表管理中授权联接了数据库"，与其适用场景（数据库不可被析言访问）冲突。本地场景实际应完成的是**创建虚拟数据源实例 + 导入 DDL**，而非真实数据库授权。

### 关键参数

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `workspaceId` | path 或 query（依接口而定） | 百炼业务空间 ID，如 `llm-2v3934xtp49esw64`，几乎所有接口必填 |
| `query` | body | 自然语言问题 |
| `specificationType` | body（`RunSqlGeneration`） | `STANDARD_TURBO` / `STANDARD_MIX` / `CUSTOMIZATION`；不填则用业务空间默认版本 |
| `sqlData` | body（`RunDataResultAnalysis`） | 结构化执行结果，形如 `{"column":["month","total_received"],"data":[{"month":"2024-01","total_received":"60..."}]}` |
| `type` | body（业务逻辑） | `0` 全局生效；`1` 系统智能判断（按问题内容选择性生效） |
| `nextToken` / `maxResults` | body（List 类接口） | 游标分页：首次不传 `nextToken`，后续回传上次返回值 |
| `keep` | body（`ResyncTable`） | `true` 表示"保留并新增"，保留已关联列信息并补充未关联列 |

> **注意**：`RunDataResultAnalysis` 的 `sqlData` 在参数表中标为"否"，但描述明确写"当前情况下此参数必传"，请按必传处理。另外 `ListColumn` 的 `nextToken` 类型为 `integer`（示例 `1`），而其他 List 接口为 `string`；`UpdateVirtualDatasourceInstance` 的 `workspaceId` 标为非必填，与同类接口不一致。以实际 SDK 模型和线上返回为准。

### 接口分组速查

| 分组 | 主要接口 | 路径前缀 |
| --- | --- | --- |
| 智能问数 | `RunDataAnalysis`、`RunSqlGeneration`、`RunDataResultAnalysis` | `/gbi/run*` |
| 业务逻辑解释 | `CreateBusinessLogic` / `UpdateBusinessLogic` / `ListBusinessLogic` / `DeleteBusinessLogic` | `/gbi/{create,update,list,delete}/logic` |
| 同义词 | `CreateSynonyms` / `UpdateSynonyms` / `ListSynonyms` / `BatchDeleteSynonyms` | `/gbi/.../synonyms` |
| 数据源与表列 | `CreateDatasourceAuthorization`、`CancelDatasourceAuthorization`、`SyncRemoteTables`、`ListSelectedTables`、`UpdateTableInfo`、`ResyncTable`、`DeleteSelectedTable`、`ListColumn`、`UpdateColumn`、`RecoverColumn`、`DeleteColumn` | `/gbi/.../{datasource,table,column}` |
| 枚举映射 | `ListEnumMapping` / `UpdateEnumMapping` | `/gbi/{list,update}/mapping` |
| 虚拟数据源 | `CreateVirtualDatasourceInstance`、`ListVirtualDatasourceInstance`、`UpdateVirtualDatasourceInstance`、`DeleteVirtualDatasourceInstance`、`SaveVirtualDatasourceDdl` | `/gbi/virtualDatasource/*` |

统一返回结构：`data`、`success`、`code`、`errorMsg`、`requestId`。排查问题时请保留 `requestId`。注意多数文档的"正常返回示例"里 `errorMsg`/`code` 仍写着 `NoAuth`，属于示例文本错误——`success=true` 时二者应为空字符串。

### 提升准确率的配置要点

- `UpdateTableInfo`：补充表描述、`primaryKey`、`foreignKeys`（格式 `表名.列名=表名.列名`），显式外键关系对多表 JOIN 生成至关重要。
- `CreateSynonyms`：`word` + `wordSynonyms` 列表，可用 `columns`（`表名.列名`）把同义词绑定到具体列。
- `CreateBusinessLogic`：写入如"冬季指当年 10 月到次年 3 月"这类口径；`type=1` 让模型按问题相关性选择性生效，避免全局规则污染无关查询。
- `UpdateEnumMapping`：为枚举列补充中文值到实际存储值的映射。
- `SaveVirtualDatasourceDdl`：仅支持 `CREATE` 类型 DDL，多条用 `\n` 分隔；建议在 DDL 中带上列 `comment`。

## 计费与配额

详见 [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md)。

| 项 | 标准版 TURBO | 标准版 MIX |
| --- | --- | --- |
| 订阅费（预付费） | 299 元/月，含 5 RPM | 499 元/月，含 5 RPM |
| 免费调用 | 每月赠送 500 次 | 每月赠送 500 次 |
| 超额调用（后付费） | 0.5 元/次 | 0.8 元/次 |
| 增购 RPM | 1000 元 / 5 RPM / 月，5 RPM 起售 | 同左 |

- **RPM = 每分钟处理的问题请求数**。超出 RPM 的请求会被**直接拒绝**（不排队），需等并发释放后重新提问，客户端应实现退避重试。
- 一次自然语言提问 = 一次调用；**结果返回前中断请求，调用次数照样消耗**。
- 超额部分只按调用次数计费，不再另收 Tokens 费用。
- 定制版 TURBO 不走自助购买，需商务对接或提交工单。

> **注意**：产品简介中"按每月每 RPM 计费"是旧口径。根据 [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md)，2024-10-21 起标准版已从 15000/37500 元/月/RPM 大幅下调为 299/499 元/月（含 5 RPM）+ 超额按次计费。请以计费说明页为准。

## 限制与注意事项

1. **地域限制**：OpenAPI 接入点与析言生产环境目前仅 `cn-beijing`；跨地域数据库需额外打通网络。
2. **单数据源类型**：一个业务空间只能关联一种数据库类型。
3. **SQL 智能校验**（2024-11-28 上线）：可自动检查并尝试修复生成的 SQL，最多执行 **3 次**；次数越多响应越慢。校验记录仅在控制台首页步骤 4 展示。
4. **数据权限**（2024-11-28 上线）：支持表级、列级、值范围级的访问控制，集成前应确认调用身份对应的数据权限。
5. **安全**：不要用主账号 AccessKey；创建专用 RAM 用户并按 Action 最小授权。数据库侧使用只读账号。
6. **同步耗时**：库中表数量大时，数据表同步会明显变慢；`ResyncTable` 配合 `keep=true` 可避免丢失已维护的列描述。
7. **文档一致性**：多处参数必填标记、类型、示例值存在前后矛盾（见上文各处注意），集成时建议先用 OpenAPI Explorer 调试确认实际契约，再生成 SDK 代码。

## 来源文档

- [官方应用-析言GBI](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi)
- [析言GBI更新公告](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-update-announcement.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-update-announcement)
- [析言GBI计费说明](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyangbi-billing-description.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyangbi-billing-description)
- [析言GBI产品简介](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/brief-introduction-of-gbi-products.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-gbi-products)
- [析言GBI反向网络访问VPC打通](../../raw/_short/reverse-network-access-to-vpc-3a09976b57d808c7.md) · [官网](https://help.aliyun.com/zh/model-studio/reverse-network-access-to-vpc)
- [通过析言GBI连接实时数仓Hologres](../../raw/_short/connect-gbi-to-hologres-825115661d444ef6.md) · [官网](https://help.aliyun.com/zh/model-studio/connect-gbi-to-hologres)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/api-reference-4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-4)
- [API概览](../../raw/_short/api-dataanalysisgbi-2024-08-23-overview-0c5b5327439953e0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-overview)
- [服务接入点](../../raw/_short/api-dataanalysisgbi-2024-08-23-endpoint-26e6c059748c1757.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-endpoint)
- [授权信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-ram-46011850009c1185.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-ram)
- [智能问数](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-intelligent-a-9ab5bc8aeba6ebc0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-intelligent-asking-number)
- [API目录](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-283484978572d102.md) · [官网](https://help.aliyun.com/zh/model-studio/user-guide/api-dataanalysisgbi-2024-08-23-dir)
- [云端执行SQL方式](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-exe-653026f2f68a8b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-cloud-sql-execution-mode)
- [RunDataAnalysis - Chat对话接口](../../raw/_short/api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-rundataanalysis)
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
- [数据源管理](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-data-source-m-fbd84a16177c932e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-data-source-management)
- [BatchDeleteSynonyms - 批量删除同义词](../../raw/_short/api-dataanalysisgbi-2024-08-23-batchdeletesynony-fad7a74f680dd407.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-batchdeletesynonyms)
- [CreateDatasourceAuthorization - 数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-createdatasourcea-7a39abae1dbd0d09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createdatasourceauthorization)
- [CancelDatasourceAuthorization - 取消数据源关联关系授权](../../raw/_short/api-dataanalysisgbi-2024-08-23-canceldatasourcea-bd0fcb58a8c31934.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-canceldatasourceauthorization)
- [ListSelectedTables - 选择的数据表集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listselectedtable-d2a3692bdbf96f4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listselectedtables)
- [UpdateTableInfo - 修改数据表信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatetableinfo-184d6b57cb761b20.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatetableinfo)
- [DeleteSelectedTable - 删除所选择的数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-deleteselectedtab-da520c9d43ba35cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deleteselectedtable)
- [ResyncTable - 刷新当前所关联的数](../../raw/_short/api-dataanalysisgbi-2024-08-23-resynctable-24368764e3916314.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-resynctable)
- [ListColumn - 数据表下的数据列集合](../../raw/_short/api-dataanalysisgbi-2024-08-23-listcolumn-f2253c9fa50fa493.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listcolumn)
- [析言GBI使用指南](../../raw/application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/xiyan-gbi-user-guide)
- [RecoverColumn - 还原数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-recovercolumn-1e17cb9dac4398ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-recovercolumn)
- [DeleteColumn - 删除数据表中的列](../../raw/_short/api-dataanalysisgbi-2024-08-23-deletecolumn-d44802dba726cfa0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-deletecolumn)
- [ListEnumMapping - 枚举值映射列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listenummapping-a8cee36542b543a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listenummapping)
- [UpdateEnumMapping - 修改枚举值映射关系](../../raw/_short/api-dataanalysisgbi-2024-08-23-updateenummapping-5a8a4873250b7b4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updateenummapping)
- [虚拟数据源](../../raw/_short/api-dataanalysisgbi-2024-08-23-dir-virtual-data--ecf11b2bb7d0118e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-dir-virtual-data-source)
- [CreateVirtualDatasourceInstance - 创建虚拟数据源实例](../../raw/_short/api-dataanalysisgbi-2024-08-23-createvirtualdata-adc28316f8d3d0bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-createvirtualdatasourceinstance)
- [ListVirtualDatasourceInstance - 虚拟数据源实例列表](../../raw/_short/api-dataanalysisgbi-2024-08-23-listvirtualdataso-193adf117dfd5044.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listvirtualdatasourceinstance)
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
- [SyncRemoteTables - 从数据源同步数据表](../../raw/_short/api-dataanalysisgbi-2024-08-23-syncremotetables-b1939e547f90249d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-syncremotetables)
- [UpdateColumn - 修改数据列信息](../../raw/_short/api-dataanalysisgbi-2024-08-23-updatecolumn-f84aeb3099c818b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-updatecolumn)


