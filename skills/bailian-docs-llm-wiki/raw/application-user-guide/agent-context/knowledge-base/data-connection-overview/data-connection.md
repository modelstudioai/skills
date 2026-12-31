---
source_url: https://help.aliyun.com/zh/model-studio/data-connection
---

# 选择数据集并导入文件

选择文件、表格或数据库数据集，导入数据并决定是否需要持续同步。

先按用途选择数据集。只想用一份本地文档试问答时，可直接[上传文件并核对引用](../quickstart.md)。要让外部文件持续更新，请使用文件数据集并[配置定时同步](data-sync-guide.md)。

[

**创建数据集**

选择文件、表格或数据库，配置存储或连接。





](#13d0398ae1rc2)[

**导入数据**

从本地、OSS 或数据库导入数据。





](#b8de517ce557x)[

**定时同步**

将外部来源的内容同步到文件数据集。





](data-sync-guide.md#h2-entry-path-dsg)[

**排查问题**

查看权限、文件解析、OSS 和 MySQL 常见问题。





](#b44fa3ac75xg6)

<a id="如何选择数据集类型"></a>

<a id="h3-connector-types"></a>

## 如何选择数据集类型

处理结构化数据时，参见[导入和更新表格数据](table-data.md)或[连接 MySQL 并排查同步问题](mysql-connection.md)。使用 OSS 时，请区分**存储位置**与**导入来源**。一次性导入产生独立副本，后续变更需要另行同步。

数据集按数据的存储和访问方式，分为**平台托管**和**流处理**两大类、三种类型：

<table><thead><tr><th><p><strong>联通格式</strong></p></th><th><p><strong>数据集类型</strong></p></th><th><p><strong>数据存储方式</strong></p></th><th><p><strong>适用场景</strong></p></th></tr></thead><tbody><tr><td rowspan="2"><p>平台托管</p></td><td><p>文件</p></td><td><p>阿里云百炼平台或自有OSS</p></td><td><p>上传和管理非结构化文档（PDF、Word、Markdown等），支持本地上传与飞书、钉钉、SharePoint、语雀、OSS 等外部来源持续同步</p></td></tr><tr><td><p>表格</p></td><td><p>阿里云百炼平台或自有OSS</p></td><td><p>导入和查询结构化表格数据（CSV、Excel等）</p></td></tr><tr><td><p>流处理</p></td><td><p>数据库</p></td><td><p>数据保留在原数据库,实时访问</p></td><td><p>连接 MySQL、PostgreSQL、PolarDB-X 2.0 数据库并执行 SQL 查询（仅DMS导入数据源方式支持执行）</p></td></tr></tbody></table>

> **说明**
>
> 语雀、OSS、钉钉、飞书、SharePoint 不作为独立数据集类型创建，仅作为文件数据集的导入与同步来源，详见下方[同步数据规则](#daede64826nqe)。

<a id="前置条件"></a>

<a id="h3-prerequisites"></a>

## 前置条件

在创建数据集前，请确保满足以下条件：

-   **账号权限**：主账号或具有数据集管理权限的 RAM 用户。RAM 用户需要主账号授权后才能使用数据集功能。授权方法请参见[权限管理](../../../../model-user-guide/security-and-compliance/permission-management-overview.md)。
    
-   **数据源准备：**
    -   **文件/表格数据集：**已准备好要上传的文档或表格文件，或已创建OSS Bucket。
    -   **MySQL数据库：**已有MySQL数据库实例（阿里云RDS或自建），并确保网络可达（公网或私网）。
    -   **PostgreSQL数据库：**已有PostgreSQL数据库实例，且已将`wal_level`参数设置为`logical`。
    -   **PolarDB-X 2.0数据库：**已有阿里云 PolarDB-X 2.0 实例，且实例所在地域支持私网访问。如需通过 DMS 导入数据源，请先在 DMS 中完成 PolarDB-X 实例的录入。
    -   **语雀同步来源：**已有语雀知识库（仅支持公网版本语雀），并获取了个人或团队访问 Token。
    -   **OSS 同步来源**。准备 OSS Bucket，确认读取权限，并按[OSS 同步配置](data-sync-guide.md#daede64826nqe)完成服务关联角色授权、设置 Bucket 标签。

<a id="创建数据集"></a>

<a id="13d0398ae1rc2"></a>

## 创建数据集

1.  访问[数据集](https://bailian.console.aliyun.com/cn-beijing/rag/connector/list)页面，单击右上角的**创建**。
    
2.  填写**数据集名称**（不超过 20 个字符）和**描述**（不超过 200 个字符，描述会用于指导智能体调用的准确度，建议写明数据内容和用途）。
    
3.  选择**数据集类型**（文件、表格或数据库），并按对应页签填写配置。
    
    > **说明**
    >
    > 对于数据库数据集（MySQL、PostgreSQL、PolarDB-X 2.0），仅通过**从 DMS 导入数据源**方式创建的数据集支持执行 SQL 查询；通过**创建自定义数据源**方式添加的数据集不支持直接执行 SQL。
    
    <a id="sec-tabs"></a>
    
    <a id="文件"></a>
    
    <a id="文件-h4"></a>
    
    #### 文件
    
    文件数据集用于管理非结构化文档（PDF、Word等），支持本地上传与飞书、钉钉、SharePoint、语雀、OSS 等外部来源持续同步。
    
    1.  数据集类型选择**文件**。
        
    2.  选择**存储位置**：
        
        -   **使用平台存储：**数据存储在阿里云百炼平台提供的存储空间中，文件数据集最多存储 200,000 个文件，提供 1 TB 存储额度（**限时免费**）。
            
        -   **使用自有OSS存储：**数据存储在您自己的OSS Bucket中，适用于大规模数据存储。
            
            > **说明**
            >
            > -   首次使用时，单击**立即授权**，按提示创建服务关联角色 [`AliyunServiceRoleForAccessCusOss`](../../../../application-api-reference/more/bailian-service-linked-role.md#21281ba873vnj)。从 OSS 导入文件时授予的读取权限不能用于写入数据集文件。
            > -   目标 Bucket 需要添加`bailian-connector-access`标签（值为`ReadAndWrite`）以供阿里云百炼访问。[添加标签](https://oss.console.aliyun.com/bucket)
            
    
    <a id="表格"></a>
    
    <a id="表格-h4"></a>
    
    #### 表格
    
    要上传或更新结构化表格，请[选择表格存储位置并配置授权](table-data.md#table-create)。
    
    <a id="mysql"></a>
    
    <a id="mysql-h4"></a>
    
    #### MySQL
    
    准备好实例和网络信息后，按[MySQL 数据集创建步骤](mysql-connection.md#mysql-create)选择数据源和授权方式。
    
    <a id="postgresql"></a>
    
    <a id="postgresql-h4"></a>
    
    #### PostgreSQL
    
    PostgreSQL 数据库数据集支持连接阿里云RDS PostgreSQL实例或自建PostgreSQL数据库。
    
    > **说明**
    >
    > 仅通过**从DMS导入数据源**方式创建的PostgreSQL数据集支持执行SQL查询。通过**创建自定义数据源**方式添加的PostgreSQL数据集不支持直接执行SQL。
    
    **前置条件**
    
    -   数据库账号必须具有高权限（Superuser或具有REPLICATION权限）。
        
    -   已将实例系统参数`wal_level`设置为`logical`（默认为replica）。
        
    -   （仅自建实例）已配置`listen_addresses`参数，允许100.64.0.0/16网段访问。配置方法：
        
        1.  编辑配置文件：`sudo vim /etc/postgresql/[版本]/main/pg_hba.conf`
        2.  在文件顶部添加规则：`host [数据库名] [用户名] 100.64.0.0/16 md5`
        3.  重载配置：`sudo systemctl reload postgresql`
    
    1.  数据集类型选择**数据库**，数据库类型选择**PostgreSQL**。
        
    2.  **配置数据库连接：**
        -   **主机地址：**数据库实例的连接地址（公网或私网）。
        -   **端口**：默认5432。
        -   **数据库名称（dbName）**：必填字段，指定要连接的数据库。
        -   **用户名**：具有高权限的数据库账号。
        -   **密码**：数据库密码。
    3.  单击测试连通性，确保配置正确。PostgreSQL 数据集使用DTS（数据传输服务）进行连通性检测。
        
    
    MySQL与PostgreSQL差异对比：
    
    | 差异项 | MySQL | PostgreSQL |
    | --- | --- | --- |
    | 默认端口 | 3306 | 5432 |
    | 额外必填字段 | 无 | 需额外填写dbName（数据库名称） |
    | 连通性检测服务 | EventBridge | DTS（数据传输服务） |
    | 特殊配置要求 | 自建 MySQL 需配置[Binlog 和 GTID](mysql-connection.md#h-mysql-prep)。 | 需将实例系统参数`wal_level`修改为`logical` |
    
    <a id="polardb-x-2-0"></a>
    
    <a id="polardb-x-2-0-h4"></a>
    
    #### PolarDB-X 2.0
    
    PolarDB-X 2.0 数据库数据集属于**流处理**类型，用于连接阿里云 PolarDB-X 2.0 分布式数据库，使应用可以执行 SQL 查询获取实时数据。
    
    > **说明**
    >
    > 仅通过**从DMS导入数据源**方式创建的PolarDB-X 2.0数据集支持执行SQL查询。通过**创建自定义数据源**方式添加的PolarDB-X 2.0数据集不支持直接执行SQL。
    
    1.  数据集类型选择**数据库**，数据库类型选择**PolarDB-X 2.0**。
        
    2.  **配置数据来源信息**:
        
        -   **创建自定义数据源：**通过 SLR 授权，关联阿里云 RDS 服务下的 PolarDB-X 2.0 数据库。**数据库地址**和**端口**会根据所选实例自动获取，无需手动输入。
            
            首次使用需在弹窗中完成两个服务关联角色的授权:DTS 服务管理角色（`AliyunServiceRoleForSFMConnectorAccessDTS`）和 PolarDB-X 服务管理角色（`AliyunServiceRoleForSFMAccessPolarDBX`）。
            
        -   **从DMS导入数据源：**快速导入 DMS（数据管理服务）中已创建的 PolarDB-X 数据源。首次使用需完成 DMS、DTS 和 PolarDB-X 三个服务管理角色的 SLR 授权。
            
    3.  **选择网络类型**：仅支持**私网**。需要选择**所属地域**，通过内网连接 PolarDB-X 实例，适用于生产环境。
        
    4.  **填写数据库连接信息**:
        
        | 配置项 | 说明 |
        | --- | --- |
        | **数据库实例** | 仅**创建自定义数据源**方式显示。从下拉列表中选择当前账号在所选地域下的 PolarDB-X 2.0 实例。 |
        | **选择数据源** | 仅**从DMS导入数据源**方式显示。从 DMS 数据源列表中选择 1 个 PolarDB-X 数据源，数据源连通性由 DMS 保障。 |
        | **数据库地址** | **创建自定义数据源**方式根据所选实例自动获取（禁用输入）；**从DMS导入数据源**方式需手动输入或确认。 |
        | **数据库端口** | **创建自定义数据源**方式根据所选实例自动获取（禁用输入）；**从DMS导入数据源**方式需手动输入或确认。 |
        | **数据库用户名** | 必填。输入数据库用户名，用于鉴权连接。 |
        | **数据库密码** | 必填。输入数据库密码。请确保该用户具备数据库的读取权限。 |
        
    5.  （可选）单击**开始检测**，验证数据库连通性。检测通过后，可以从**选择DB**下拉列表中选择要连接的数据库。
        
    
    与 MySQL 数据集的主要差异:
    
    -   **网络类型**：仅支持私网，不支持公网。
    -   **数据源**：仅支持阿里云 PolarDB-X 2.0 实例，不支持自建数据库。
    -   **SLR 授权**:首次使用时需在弹窗中显式同意 DTS 与 PolarDB-X 服务管理角色（DMS 方式还需 DMS 角色）的授权。
    
4.  单击**确认**，完成创建。
    

按需[导入数据](#b8de517ce557x)。如需持续更新文件数据集，请[创建同步规则](#daede64826nqe)。

<a id="导入数据"></a>

<a id="b8de517ce557x"></a>

## 导入数据

<a id="oss-copy"></a>

从 OSS 一次性导入时，请选择下方的 **OSS** 页签。要自动同步后续变更，请[设置同步规则](data-sync-guide.md)。

<a id="sec-tabs-2"></a>

<a id="文件-2"></a>

<a id="文件-2-h4"></a>

#### 文件

点击文件数据集卡片的**详情**，进入文件管理页面。

1.  在左侧**类目**下，选择一个现有类目，或点击**+**图标新建类目。
    
    > 阿里云百炼通过类目管理导入的文件。
    
    > **说明**
    >
    > 每个业务空间最多可创建 **500** 个类目。如需扩充类目数量上限，请通过[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)申请扩容。
    
2.  点击**导入数据，**进入**导入数据**界面**。**导入方式选择**本地上传**。
    
    > 目前平台不支持直接导入JSON、CSV、YAML格式文件。请自行用相应工具将其转换为XLSX或XLS格式再导入。
    
3.  **解析方式**可选**默认设置**或**自定义设置**（**自定义设置**可针对不同格式配置解析规则，以提升解析效果）。
    
    > 可选策略包括电子文档解析、文档智能解析、大模型文档解析、Qwen VL 解析和音视频解析，详见下方[解析方式说明](#h-parse-modes)。
    
4.  为文件**配置标签**（可选）。
    
    > [通过API调用应用](https://help.aliyun.com/zh/model-studio/application-calling-guide)时，可以在请求参数`tags`中指定标签。应用在检索知识库时，会先根据标签筛选相关文件，从而提高检索效率。对于[智能体应用（Agent 1.0）](../../../agent-legacy/legacy-flow-agent/single-agent-application.md)，可在控制台调试知识库时设置标签。
    
5.  点击**确认**，系统将开始解析和导入，可在页面查看任务进度。
    
    > 文件将被转换成阿里云百炼可处理的格式。在请求高峰时段，该过程可能需要数小时，请耐心等待。
    
    > 在流量高峰或并发较高时，文件解析可能因资源排队而延长耗时，偶现解析超时，请耐心等待或稍后重试。
    
6.  导入完成后，点击相应文件右侧的**详情**即可查看导入的文件。
    
    > 文件导入阿里云百炼后，将作为独立副本（与原始数据没有关联）存储在平台存储空间中，提供最大 200,000 个文件、1 TB 存储额度（限时免费）。
    
    > 仅支持查看最近**90**天内导入的文件。超过此时间范围后，导入的文件将无法查看，但不会被删除。
    
    > 导入的文件仅供当前业务空间的用户使用。阿里云百炼不会将其用于任何商业用途或对外公开。
    

<a id="表格-2"></a>

<a id="表格-2-h4"></a>

#### 表格

使用表格数据集时，[创建新表或更新已有表](table-data.md#table-import)。非 RDS 表更新后，还要在关联的知识库中同步数据。

<a id="oss"></a>

<a id="oss-h4"></a>

#### OSS

-   **文件数据集**或**表格数据集**：点击卡片**详情**，进入文件或表格管理页面。
    
    1.  在左侧**类目**下，选择一个现有类目，或点击**+**图标新建类目。
        
        > 阿里云百炼通过类目管理导入的文件。
        
        > **说明**
        >
        > 每个业务空间最多可创建 **500** 个类目。如需扩充类目数量上限，请通过[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)申请扩容。
        
    2.  点击**导入数据，**进入**导入数据**界面**。**导入方式选择**OSS**。
        
        > 首次从 OSS 向阿里云百炼导入数据时，请按页面提示完成授权，并为目标 Bucket 添加标签。标签键为 `bailian-datahub-access`，标签值为 `read`。
        
        > 不支持归档、冷归档或深度冷归档存储类型的 Bucket。
        
        > 不支持访问 Bucket 根目录下的文件，请选择已有的子目录或新建一个子目录供阿里云百炼访问。
        
        > 支持内容加密的 Bucket。支持私有的 Bucket。
        
        > 如需使用开启[Referer防盗链](https://help.aliyun.com/zh/oss/user-guide/hotlink-protection)的Bucket，须参考[防盗链](https://help.aliyun.com/zh/oss/user-guide/hotlink-protection#8a560a5cc91od)将域名`*.console.aliyun.com`添加到白名单Referer中。
        
    3.  **解析方式**可选**默认设置**或**自定义设置**（**自定义设置**可针对不同格式配置解析规则，以提升解析效果）。
        
        > 可选策略包括电子文档解析、文档智能解析、大模型文档解析、Qwen VL 解析和音视频解析，详见下方[解析方式说明](#h-parse-modes)。
        
    4.  为文件**配置标签**（可选）。
        
        > [通过API调用应用](https://help.aliyun.com/zh/model-studio/application-calling-guide)时，可以在请求参数`tags`中指定标签。应用在检索知识库时，会先根据标签筛选相关文件，从而提高检索效率。对于[智能体应用（Agent 1.0）](../../../agent-legacy/legacy-flow-agent/single-agent-application.md)，可在控制台编辑应用时直接设置标签（启用**知识库** > **高级配置** > **标签过滤**）。
        
    5.  点击**确认**，系统将开始解析和导入，可在页面查看任务进度。
        
        > 文件将被转换成阿里云百炼可处理的格式。在请求高峰时段，该过程可能需要数小时，请耐心等待。
        
    6.  导入完成后，点击相应文件右侧的**详情**即可查看导入的文件。
        
        > 文件导入阿里云百炼后，将作为独立副本（与原始数据没有关联）存储在平台存储空间中。文件数据集与表格数据集的原始数据存储目前均免费（单空间默认提供 200,000 个文件、1 TB 免费存储额度）。
        
        > 导入的文件仅供当前业务空间的用户使用。阿里云百炼不会将其用于任何商业用途或对外公开。
        

<a id="mysql-2"></a>

<a id="mysql-2-h4"></a>

#### MySQL

RDS MySQL 和自建 MySQL 的网络与授权要求不同。选择[实例类型和连接方式](mysql-connection.md#mysql-import)，完成连接检测后导入。

<a id="自建-postgresql"></a>

<a id="自建-postgresql-h4"></a>

#### 自建 PostgreSQL

> **重要**
>
> 新建数据源前需开通[数据传输服务DTS](https://help.aliyun.com/zh/dts/product-overview/what-is-dts)。

> **自建PostgreSQL限制：**

> 必须部署在阿里云ECS实例（地域不限）上。

> **数据库和表限制：**

> 知识库只能关联单个数据库中的一张表，不支持多表关联；关联表中的数据量最大为10,000,000行，且每一行记录的大小必须控制在100 KB以内（超出将被截断）。若最大行数限制无法满足实际业务需求，可提交工单申请调整。

网络类型选择**私网**。

> 仅支持部分地域的ECS实例。私网数据源在安全性和性能方面更具优势。

#### 私网数据源

1.  **填写数据源相关配置：**

| 配置项 | 说明 |
| --- | --- |
| 所属地域 | 请选择您自建PostgreSQL所部署ECS实例所在地域。该信息可以前往ECS控制台获取。 |
| 数据库地址 | 填写您自建PostgreSQL的内网IP地址。您可以在ECS的实例界面获取该信息：前往ECS控制台，单击左侧导航栏中的实例，即可查看对应实例的内网IP地址。 |
| 数据库端口 | 填写您自建PostgreSQL的端口。默认为5432。 |
| 数据库用户名 | 填写您在前面配置步骤中授权的数据库账号。 |
| 数据库密码 | 填写数据库密码。 |
| 数据库名称 | 必填字段，指定要连接的数据库名称（dbName）。 |
| ecsId | 用于自建的pgsql实例的ecs实例的Id。 |

2.  **连通性检测**：单击**开始检测**，对阿里云百炼与数据源之间的网络连通性进行检查。

> 首次提交任务时，请根据界面指引开通DTS服务关联角色，请使用主账号操作。如需使用RAM用户，需主账号为该RAM用户配置必要权限。

| 配置项 | 说明 |
| --- | --- |
| VPC ID | 填写您自建PostgreSQL所部署ECS实例所在VPC的ID（vpc-xxxxxx）。该信息同样可以前往ECS控制台获取。 |
| VSwitch ID | 实例VPC ID下方即是VSwitch ID（vsw-xxxxxx）。 |
| 安全组 | 可直接使用托管安全组；如需使用指定安全组，该安全组应为直接创建，非由第三方产品或服务间接创建。您可以前往ECS控制台的安全组界面创建安全组。该安全组需满足以下要求：<br><br>\- 安全组的地域需与上方所属地域保持一致；<br><br>\- 安全组的网络需选择ECS所在的VPC；<br><br>\- 安全组类型支持普通安全组和企业级安全组。<br><br>\- 入方向未设置任何访问限制。 |

3.  连通性检测通过后，单击**确认**，提交任务。系统将为您自动配置PostgreSQL数据源，期间当前业务空间会被锁定，禁止同时创建其他数据源。

> 在请求高峰时段，创建数据源过程可能需要几分钟，请耐心等待。

| 状态 | 说明 |
| --- | --- |
| 创建成功 | 表示数据源创建成功。请选择该数据源并执行选择数据表。 |
| 创建失败 | 表示数据源创建失败。请检查各项参数是否正确，修改后单击重新创建数据源。您可单击删除，删除创建失败的数据源。 |

<a id="解析方式说明"></a>

<a id="h-parse-modes"></a>

### 解析方式说明

请根据实际需求配置解析策略，如不确定建议保持默认设置。有关**文档智能解析**、**大模型文档解析**和**电子文档解析**的详细说明，请参阅[文档理解](https://help.aliyun.com/zh/document-mind/product-overview/overview-of-document-understanding#9a4f5fb91fpps)。

> 可选的解析方式取决于选择的文件类型（文档、图像、音频、视频）。

-   **电子文档解析**：不支持解析文件中的插图与图表。
    
-   **文档智能解析：**对于文件中的插图，解析器会识别并提取图中的文本，并生成文本摘要。这些摘要将与文件中其它非图片内容一起被切分并转换为向量，参与知识库的检索。
    
-   **大模型文档解析：**使用[选择模型](../../../../model-user-guide/get-started-with-models/models.md)的应用（包括智能体应用）支持用户对文件中插图和图表的内容进行提问。如需识别和理解文件中的插图与图表，请选择**大模型文档解析**。
    
-   **Qwen VL解析：**仅支持解析图片格式。可自主选择千问VL模型，并通过传入Prompt指定模型需要识别的版面、元素及内容，其余功能与大模型文档解析一致。
    
-   **音视频解析：**对文件进行语音识别、视频帧提取（仅限视频）和剧情解析（仅限视频），最终将所有声画信息按时间轴结构化对齐。
    
    -   **语音识别：**字幕内容解析器通过[录音文件识别](https://help.aliyun.com/zh/model-studio/recording-file-recognition)将人类语音转为文本。暂不支持识别音乐或自然环境声（如喇叭声、钟声、雷声等）。
    -   **视频帧提取：**从原始视频中抽取有代表性的视觉画面，并生成相应的文本描述。
    -   **剧情解析（需手动开启）：**分析视频内容，定位具体事件并标注时间戳，同时生成相应的文本描述。

<a id="mysql-连接配置参考"></a>

<a id="dc-mysql-reference"></a>

### MySQL 连接配置参考

配置前请先确认数据源和网络类型。

-   <a id="h-eb-ips"></a>
    
    [EventBridge 公网 IP 白名单](mysql-connection.md#h-eb-ips)
-   <a id="h-mysql-prep"></a>
    
    [自建 MySQL 授权与 Binlog 配置](mysql-connection.md#h-mysql-prep)

<a id="查看数据集详情"></a>

<a id="h2-detail"></a>

## 查看数据集详情

在[数据集列表页](https://bailian.console.aliyun.com/cn-beijing/rag/connector/list)，单击目标数据集的**详情**按钮，进入数据集详情页。详情页包含以下标签页：

-   **概览**:显示数据集的基本信息（名称、描述、类型、创建时间、存储配额等）和自动生成的工具列表。
-   **文件/表格**（仅平台托管类型）：管理数据集中的文件或表格数据。
-   **工具：**查看数据集自动生成的工具详情，包括参数说明和在线测试。

您可以在数据集详情页展开工具，填写参数后单击**运行**按钮，在线测试工具的返回结果。

<a id="同步数据规则"></a>

<a id="daede64826nqe"></a>

### 同步数据规则

在文件数据集详情中打开**定时同步**。[按来源创建规则](data-sync-guide.md#h2-entry-path-dsg)后，确认已启用。若需检索新内容，还要[核对文件、知识索引和回答引用](data-sync-guide.md#check-update)。

<a id="c47ab9d3b5o3u"></a>

[估算钉钉 API 调用次数](data-sync-guide.md#c47ab9d3b5o3u)

<a id="文件数据集工具"></a>

<a id="h3-file-tools"></a>

### 文件数据集工具

若需要按标题或 ID 取得文件下载链接，请[使用文件数据集工具](../integration/channels.md#h3-file-tools)。若需要依据正文回答并展示出处，请[创建知识库](rag-knowledge-base.md)，再[核对回答和引用](../service/playground.md)。

<a id="管理数据集"></a>

<a id="h2-manage"></a>

## 管理数据集

-   **编辑**。打开数据集详情页，单击右上角的**编辑**可修改名称和描述。数据集类型和存储方式创建后无法更改。MySQL 地址和端口在编辑时为只读。修改了数据库密码，请[更新凭据并检查同步](mysql-connection.md#mysql-password-change)。
-   **复制**：在数据集列表页或详情页，单击**复制**按钮，可以基于当前数据集的配置快速创建一个新的数据集。
-   **删除**：在数据集列表页，单击目标数据集卡片上的**更多**图标（`···`），选择**删除**；或在数据集详情页单击**删除**按钮。

> **警告**
>
> 删除前需确认，**删除后无法恢复**。确认前请核对关联的知识库和应用是否仍需使用该数据集。

> **说明**
>
> 知识库创建后，不支持修改关联的数据集，已有知识库编辑页的**数据来源**为只读字段。如需使用新的数据集，需重新创建知识库。

<a id="在应用中使用数据集"></a>

<a id="h2-use-in-agent"></a>

## 在应用中使用数据集

根据应用类型，[为智能体添加工具](../integration/channels.md#h2-use-in-agent)或[在工作流中使用数据集](../integration/channels.md#h2-use-in-workflow)。

<a id="h2-use-in-workflow"></a>

<a id="相关文档"></a>

<a id="82295f213cl43"></a>

## 相关文档

-   [创建和使用知识库](rag-knowledge-base.md)：创建知识库并导入数据集内容，用于后续检索与问答。
-   [应用类型](../../../agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md)：查看智能体、工作流等应用的配置和使用指南。
-   [Connector 概览](../../overview.md)：面向智能体（Agent）场景，支持连接更多外部系统并通过 MCP 调用。

<a id="常见问题"></a>

<a id="b44fa3ac75xg6"></a>

## 常见问题

<a id="权限与安全"></a>

<a id="ea7cccac76eek"></a>

### 权限与安全

<a id="accordion-数据导入时-遇到报错-缺少该模块的权限-应如何处理"></a>

数据导入时，遇到报错“缺少该模块的权限”，应如何处理？

[RAM用户](../../../../model-user-guide/security-and-compliance/permission-management-overview.md)需主账号授予`管理员`权限，参见[页面权限](https://help.aliyun.com/zh/model-studio/member-management)。

<a id="accordion-创建知识库时上传保密文件到公网数据集是否存在安全风险"></a>

创建知识库时上传保密文件到公网数据集是否存在安全风险？

数据集在传输环节通过公网链路进行数据传输，但全程使用 **HTTPS/TLS 加密通道**，数据在传输过程中为密文状态，即使链路被截获也无法解读。数据到达平台后直接写入**阿里云内网的安全存储**，外部无法通过公网直接访问这些存储资源。公网在此仅承担传输介质的角色，数据不会在公网落盘。

文件导入后，将作为**独立副本**（与原始数据没有关联）存储在平台提供的安全存储空间中。导入的文件仅供**当前业务空间的用户**使用，阿里云百炼不会将其用于任何商业用途或对外公开。

如果您对公网传输仍有顾虑，可以选择以下方案进一步提升安全性：

-   **直接上传文件**：通过文件数据集直接上传本地文件，数据全程不经过公网链路，直接写入阿里云内网的安全存储。
-   **使用私网数据源**：对于阿里云 RDS MySQL 或自建 MySQL 数据库，可选择私网（VPC）方式进行连接，数据通过内网传输，在安全性和性能方面更具优势。详见上方[导入数据](#b8de517ce557x)中 RDS MySQL 与自建 MySQL 的私网数据源说明。

百炼知识库标准版与旗舰版在数据安全机制上完全一致：均具备用户级别隔离、仅限业务空间成员访问、传输采用 HTTPS/TLS 加密。两个版本的区别仅在于存储容量和功能上限，与安全性无关。

此外，**企业版**（`enterprise-pro`）支持文档级访问控制（ACL），可在检索与问答时按调用方传入的身份标签（`X-DashScope-Rag-IdentityTags`）进行文档读取权限过滤。详见[企业版知识库 ACL](../best-practices/rag-acl.md)。

<a id="文件解析"></a>

<a id="q8o7c6r5t4m3z"></a>

### 文件解析

<a id="accordion-文件解析耗时较长或偶现超时-如何处理"></a>

文件解析耗时较长或偶现超时，如何处理？

在流量高峰或并发较高时，文件解析可能因资源排队而延长耗时，偶现解析超时。建议避开高峰时段重试，或耐心等待任务完成。

<a id="导入oss文件"></a>

<a id="0f20a5a8109ok"></a>

### 导入OSS文件

<a id="accordion-从oss导入文件配置说明"></a>

从OSS导入文件配置说明

首次从OSS导入文件时，需要授权阿里云百炼访问OSS资源。[主账号](../../../../model-user-guide/security-and-compliance/permission-management-overview.md)与子账号的授权流程不同。

<a id="sec-tabs-3"></a>

<a id="主账号授权"></a>

<a id="主账号授权-h4"></a>

#### 主账号授权

1.  在导入数据页面，点击**前往授权**。
    
2.  在弹出的对话框中，点击**确认授权**，系统将自动创建[OSS服务关联角色](../../../../application-api-reference/more/bailian-service-linked-role.md#2b75fc8a97g4c)，允许阿里云百炼访问OSS资源。
    
    > 通常秒级生效（高峰期可能延迟）。
    
3.  为目标 OSS Bucket 添加`bailian-datahub-access`标签（值为`read`）。
    
    > 该标签用于标记阿里云百炼可访问的 Bucket，未标记的 Bucket 阿里云百炼无法访问。
    
    1.  访问[OSS管理控制台](https://oss.console.aliyun.com/)，点击左侧导航栏中的**Bucket 列表**，找到目标 Bucket。
    2.  悬停鼠标在其**标签**图标上，点击**编辑**（若未设置过标签）或**前往编辑**。
    3.  在Bucket标签页面，点击**创建标签**（若未设置过标签）或**设置**。
    4.  点击**标签**，添加标签名为`bailian-datahub-access`，标签值为`read`的标签，然后点击**保存**。
4.  返回**导入数据**页面，重新选择目标 Bucket 再尝试导入。
    
    > **注意：阿里云百炼不支持访问 Bucket 根目录下的文件**，请选择已有的子目录或新建一个子目录供阿里云百炼访问。
    

<a id="子账号授权"></a>

<a id="子账号授权-h4"></a>

#### 子账号授权

1.  在导入数据页面，点击**前往授权**。
    
2.  在弹出的对话框中，点击**确认授权**。若界面提示**授权失败**、**当前用户没有创建服务关联角色的权限**，需先授予子账号创建服务关联角色的权限。
    
    1.  **需主账号登录**[RAM控制台](https://ram.console.aliyun.com/)，在左侧导航栏，选择**权限管理** > **权限策略**，然后点击页面上的**创建权限策略**。
    2.  点击**脚本编辑**，将下方提供的完整JSON策略复制并粘贴至编辑框，点击**确定**。

<a id="code-block"></a>

```text
{
    "Action": [
        "ram:CreateServiceLinkedRole"
    ],
    "Resource": "*",
    "Effect": "Allow",
    "Condition": {
        "StringEquals": {
            "ram:ServiceName": "datahub.sfm.aliyuncs.com"
        }
    }
}
```

3.  输入权限策略名称（如服务关联角色）后，点击**确定**。
    
4.  在左侧导航栏，选择**身份管理** > **用户**。在页面列表中找到待授权的子账号，然后点击子账号**操作**列的**添加权限**。
    
5.  在权限策略中选择刚才创建的权限策略（自定义策略），点击**确认新增授权**。至此，子账号拥有了创建服务关联角色的权限。
    
6.  授权子账号通过阿里云百炼访问OSS。
    
    1.  返回**导入数据**页面，点击**前往授权**。
        
    2.  在弹出的对话框中，点击**确认授权**，系统将自动创建[OSS服务关联角色](../../../../application-api-reference/more/bailian-service-linked-role.md#2b75fc8a97g4c)（必要条件）。
        
        > 通常秒级生效（高峰期可能延迟）。
        
7.  为目标 OSS Bucket 添加`bailian-datahub-access`标签，值为`read`。
    
    > 该标签用于标记阿里云百炼可访问的 Bucket，未标记的 Bucket 阿里云百炼无法访问。
    
    1.  访问[OSS管理控制台](https://oss.console.aliyun.com/)，点击左侧导航栏中的**Bucket 列表**，找到目标Bucket。
    2.  悬停鼠标在其**标签**图标上，点击**编辑**（若未设置过标签）或**前往编辑**。
    3.  在Bucket标签页面，点击**创建标签**（若未设置过标签）或**设置**。
    4.  点击**标签**，添加标签名为`bailian-datahub-access`，标签值为`read`的标签，然后点击**保存**。
8.  返回**导入数据**页面，重新选择目标 Bucket 再尝试导入。
    
    > **注意：阿里云百炼不支持访问 Bucket 根目录下的文件**，请选择已有的子目录或新建一个子目录供阿里云百炼访问。
    

<a id="accordion-导入oss文件遇到-10041495-报错-应如何处理"></a>

导入OSS文件遇到“10041495”报错，应如何处理？

该报错由以下原因引起，按顺序排查：

1.  主账号未开通OSS服务。需主账号前往[OSS管理控制台](https://oss.console.aliyun.com/)，按界面指引开通OSS。
2.  目标OSS Bucket未添加`bailian-datahub-access`标签（值为`read`）。未添加该标签的Bucket阿里云百炼无法访问。前往[OSS管理控制台](https://oss.console.aliyun.com/bucket)Bucket标签页面，为目标Bucket添加标签。
3.  完成上述操作后，返回阿里云百炼页面重新授权。

<a id="导入mysql数据"></a>

<a id="dfc0dfc793ayh"></a>

### 导入MySQL数据

修改密码后查不到新数据，请先[更新 MySQL 密码](mysql-connection.md#mysql-password-change)。其他问题请按[连接或同步错误](mysql-connection.md#mysql-sync-errors)排查。

-   <a id="h-faq-private-regions"></a>
    
    [私网可用地域](mysql-connection.md#h-faq-private-regions)
-   <a id="h-faq-eb-ram"></a>
    
    [EventBridge 角色与 RAM 权限](mysql-connection.md#h-faq-eb-ram)
-   <a id="h-faq-large-table"></a>
    
    [大表导入检查](mysql-connection.md#h-faq-large-table)
