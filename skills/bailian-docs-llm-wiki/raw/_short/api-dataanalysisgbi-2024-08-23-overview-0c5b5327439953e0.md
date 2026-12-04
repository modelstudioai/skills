---
source_url: https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-overview
---

# API概览

<a id="api标准及多语言预置sdk"></a>

<a id="api-overview-tips-wrapper"></a>

## API标准及多语言预置SDK

本产品（`DataAnalysisGBI/2024-08-23`）的OpenAPI采用[ROA](https://help.aliyun.com/zh/sdk/product-overview/roa-mechanism)签名风格。我们已经为开发者封装了常见编程语言的SDK，开发者可通过[下载SDK](https://api.aliyun.com/api-tools/sdk/DataAnalysisGBI?version=2024-08-23)直接调用本产品OpenAPI而无需关心技术细节。如果现有SDK不能满足使用需求，可通过签名机制进行自签名对接。由于自签名细节非常复杂，需花费 5个工作日左右。因此建议加入我们的服务钉钉群（147535001692），在专家指导下进行签名对接。

在使用API前，您需要准备好身份账号及访问密钥（AccessKey），才能有效通过客户端工具（SDK、CLI等）访问API。细节请参见[获取AccessKey](https://help.aliyun.com/zh/ram/user-guide/create-an-accesskey-pair)。

<a id="自定义签名场景"></a>

<a id="827da20f55ut1"></a>

## 自定义签名场景

若您的业务场景有特殊需求，需通过自签名方式对接 API，建议优先咨询我们的技术支持团队（服务钉钉群：147535001692），获取专业指导以确保高效接入。

<a id="账号与安全准备"></a>

<a id="f43f05eefcm13"></a>

## 账号与安全准备

阿里云账号具备对所有资源的完全管理权限。一旦 AccessKey 泄露，所有相关资源都将面临未经授权访问的风险。为确保安全，建议创建一个仅具备 API 访问权限的[RAM用户](https://help.aliyun.com/zh/ram/user-guide/create-a-ram-user)并配置其 AccessKey，同时基于最小权限原则 (PoLP) 配置 RAM 策略。仅在明确需要阿里云账号权限的特定场景下，才使用阿里云账号。

<a id="智能问数"></a>

<a id="api-overview-table-section-header-zhinengwenshu"></a>

## 智能问数

| API | 标题 | API概述 |
| --- | --- | --- |
| 云端执行SQL方式 | 云端执行SQL方式 |  |
| [RunDataAnalysis](api-dataanalysisgbi-2024-08-23-rundataanalysis-97f97004241a36ec.md) | Chat对话接口 | 析言为您提供了与官方页面对话效果相同的OpenAPI接口，只需传入workspaceId以及query等相关信息，即可对您已经创建好的业务空间进行问答和数据分析。 该接口适合以下场景： 您在析言控制台关联了数据源，即析言可以通过公网或者VPC的方式访问您的数据库并执行SQL。 具体的使用，可以参考以下最佳实践文档： [https://help.aliyun.com/zh/model-studio/gbi-best-practices](../application-user-guide/agent-development/application-gallery/xiyan-gbi/gbi-best-practices.md) |
| 本地执行SQL方式 | 本地执行SQL方式 |  |
| [RunDataResultAnalysis](api-dataanalysisgbi-2024-08-23-rundataresultanal-85170f7a9048b689.md) | 执行结果分析 | 对结构化数据类型的执行结果进行分析、可视化信息生成。 |
| [RunSqlGeneration](api-dataanalysisgbi-2024-08-23-runsqlgeneration-433e34601f24f3f9.md) | 运行sql生成 | 运行sql生成，根据当前的query信息，结合已关联的数据表，进行sql语句的生成。 该接口适合以下场景： 您的数据库在本地，不能被析言访问。 您可以通过析言关联虚拟数据源，调用该接口生成SQL，然后自行解析和执行SQL。 具体的使用，可以参考以下最佳实践文档： [https://help.aliyun.com/zh/model-studio/xiyan-gbi-local-data-best-practices](../application-user-guide/agent-development/application-gallery/xiyan-gbi/xiyan-gbi-local-data-best-practices.md) |

<a id="业务逻辑解释"></a>

<a id="api-overview-table-section-header-yewuluojijieshi"></a>

## 业务逻辑解释

| API | 标题 | API概述 |
| --- | --- | --- |
| [UpdateBusinessLogic](api-dataanalysisgbi-2024-08-23-updatebusinesslog-0e1d1d52f750b779.md) | 修改业务逻辑解释 | 修改当前指定业务空间下所指定的业务逻辑解释。 |
| [CreateBusinessLogic](api-dataanalysisgbi-2024-08-23-createbusinesslog-8573862de04834a7.md) | 创建业务逻辑解释 | 在指定的业务空间下创建新的业务逻辑解释。 |
| [ListBusinessLogic](api-dataanalysisgbi-2024-08-23-listbusinesslogic-e12608d3d2acb564.md) | 业务逻辑解释列表 | 获取当前指定业务空间下的企业知识名词解释列表。 |
| [DeleteBusinessLogic](api-dataanalysisgbi-2024-08-23-deletebusinesslog-53e0c0034f7ce19e.md) | 删除业务逻辑解释 | 删除指定业务空间下所指定的业务逻辑解释。 |

<a id="同义词解释"></a>

<a id="api-overview-table-section-header-tongyicijieshi"></a>

## 同义词解释

| API | 标题 | API概述 |
| --- | --- | --- |
| [CreateSynonyms](api-dataanalysisgbi-2024-08-23-createsynonyms-849d3a4fd9afa7a8.md) | 创建同义词 | 在当前指定的业务空间下面，新建同义词。 |
| [ListSynonyms](api-dataanalysisgbi-2024-08-23-listsynonyms-609452f0449a10e5.md) | 同义词列表 | 获取当前指定业务空间下的同义词列表。 |
| [UpdateSynonyms](api-dataanalysisgbi-2024-08-23-updatesynonyms-fd1a957d2830114f.md) | 修改同义词 | 修改当前业务空间指定的同义词信息。 |
| [BatchDeleteSynonyms](api-dataanalysisgbi-2024-08-23-batchdeletesynony-fad7a74f680dd407.md) | 批量删除同义词 | 批量删除当前指定业务空间下的同义词。 |

<a id="数据源管理"></a>

<a id="api-overview-table-section-header-shujuyuanguanli"></a>

## 数据源管理

| API | 标题 | API概述 |
| --- | --- | --- |
| [CreateDatasourceAuthorization](api-dataanalysisgbi-2024-08-23-createdatasourcea-7a39abae1dbd0d09.md) | 数据源关联关系授权 | 创建数据库关联授权，在您指定的业务空间，对指定的数据源进行关联关系的创建，创建后可以对数据源下的表结构进行采集。 |
| [CancelDatasourceAuthorization](api-dataanalysisgbi-2024-08-23-canceldatasourcea-bd0fcb58a8c31934.md) | 取消数据源关联关系授权 | 取消关联的数据源授权。 |
| [SyncRemoteTables](api-dataanalysisgbi-2024-08-23-syncremotetables-b1939e547f90249d.md) | 从数据源同步数据表 | 更新当前业务空间所关联的数据表，从远程数据源（虚拟数据源）同步最近的表并关联到您所指定的业务空间。 |
| [ListSelectedTables](api-dataanalysisgbi-2024-08-23-listselectedtable-d2a3692bdbf96f4b.md) | 选择的数据表集合 | 获取当前业务空间处于以关联状态的数据表。 |
| [UpdateTableInfo](api-dataanalysisgbi-2024-08-23-updatetableinfo-184d6b57cb761b20.md) | 修改数据表信息 | 修改当前所指定的数据表的信息。 |
| [DeleteSelectedTable](api-dataanalysisgbi-2024-08-23-deleteselectedtab-da520c9d43ba35cf.md) | 删除所选择的数据表 | 将当前指定数据表从指定业务空间管控中删除。 |
| [ResyncTable](api-dataanalysisgbi-2024-08-23-resynctable-24368764e3916314.md) | 刷新当前所关联的数 | 从远程数据库刷新当前所关联的数据表信息。 |
| [ListColumn](api-dataanalysisgbi-2024-08-23-listcolumn-f2253c9fa50fa493.md) | 数据表下的数据列集合 | 获取当前指定业务空间，指定表下面的列信息。 |
| [UpdateColumn](api-dataanalysisgbi-2024-08-23-updatecolumn-f84aeb3099c818b2.md) | 修改数据列信息 | 修改当前指定业务空间中，指定列的信息。 |
| [RecoverColumn](api-dataanalysisgbi-2024-08-23-recovercolumn-1e17cb9dac4398ed.md) | 还原数据列信息 | 将指定数据表的数据列恢复到初始化关联时的状态。 |
| [DeleteColumn](api-dataanalysisgbi-2024-08-23-deletecolumn-d44802dba726cfa0.md) | 删除数据表中的列 | 从当前所指定的业务空间中，删除所指定的列。 |
| [ListEnumMapping](api-dataanalysisgbi-2024-08-23-listenummapping-a8cee36542b543a5.md) | 枚举值映射列表 | 获取当前业务空间，指定表、列下的枚举值。 |
| [UpdateEnumMapping](api-dataanalysisgbi-2024-08-23-updateenummapping-5a8a4873250b7b4f.md) | 修改枚举值映射关系 | 修改当前指定业务空间指定列下的枚举值信息。 |

<a id="虚拟数据源"></a>

<a id="api-overview-table-section-header-xunishujuyuan"></a>

## 虚拟数据源

| API | 标题 | API概述 |
| --- | --- | --- |
| [CreateVirtualDatasourceInstance](api-dataanalysisgbi-2024-08-23-createvirtualdata-adc28316f8d3d0bc.md) | 创建虚拟数据源实例 | 在您指定的业务空间创建虚拟数据源实例，虚拟数据源实例代表着一个虚拟的数据库，可以向虚拟数据源中添加ddl语句，来完成您构建虚拟数据库，数据表的能力。 |
| [ListVirtualDatasourceInstance](api-dataanalysisgbi-2024-08-23-listvirtualdataso-193adf117dfd5044.md) | 虚拟数据源实例列表 | 获取当前业务空间下的数据源实例列表。 |
| [UpdateVirtualDatasourceInstance](api-dataanalysisgbi-2024-08-23-updatevirtualdata-08674fdbe5d97102.md) | 修改虚拟数据源实例信息 | 修改指定业务空间下所指定的虚拟数据源的信息。 |
| [DeleteVirtualDatasourceInstance](api-dataanalysisgbi-2024-08-23-deletevirtualdata-e938b375a8fa9597.md) | 删除虚拟数据源实例 | 删除指定业务空间下面的虚拟数据源实例。 |
| [SaveVirtualDatasourceDdl](api-dataanalysisgbi-2024-08-23-savevirtualdataso-79fde6c73808a4fc.md) | 向虚拟数据源中添加ddl语句 | 向您当前指定的业务空间下指定的虚拟数据源实例中添加ddl语句，析言GBI云服务会将您的ddl语句解析成相关的表结构信息并进行维护。 |
