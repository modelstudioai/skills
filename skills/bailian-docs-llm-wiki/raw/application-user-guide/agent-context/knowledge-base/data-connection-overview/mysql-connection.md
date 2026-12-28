---
source_url: https://help.aliyun.com/zh/model-studio/rag/mysql-connection
---

# 连接 MySQL 数据库

从 DMS 导入数据源，或连接 RDS 和自建 MySQL。根据连接方式配置网络并排查同步问题。

MySQL 数据集通过 EventBridge 同步数据库中的表。已有连接在修改密码后停止更新时，先[更新数据库密码](#mysql-password-change)。如果要定时同步 OSS、钉钉等来源的文件，请使用[文件数据集](data-sync-guide.md)。

<a id="创建-mysql-数据集"></a>

<a id="mysql-create"></a>

## 创建 MySQL 数据集

开始前，请核对[权限和数据源条件](data-connection.md#h3-prerequisites)。在[**数据集**](https://bailian.console.aliyun.com/cn-beijing/rag/connector/list)页面单击**创建**，填写名称和描述。两项均为必填。单击**开始检测**后如果仍显示**未检测**，先检查页面顶部的名称和描述是否已填。

MySQL 数据集使用流处理。创建知识库并同步数据时，百炼会自动创建 EventBridge 事件流。请先开通 [EventBridge](https://eventbridge.console.aliyun.com/)。连通性检测免费，运行事件流可能产生单独的 [EventBridge 费用](../../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-cost)。

1.  选择**数据库**，再选择 **MySQL**。
2.  根据应用是否要执行 SQL 选择数据来源。
    -   **从 DMS 导入数据源**。要执行 SQL 查询，请选此项并选择 DMS 中已有的数据源。首次使用时，按提示授权 EventBridge、RDS 和 DMS 所需的服务关联角色。可跳过自定义连接配置。
    -   **创建自定义数据源**。适用于同步 RDS 或自建 MySQL 中的表，不支持直接执行 SQL。根据提示完成 EventBridge 和 RDS 角色授权。首次授权请使用[主账号](../../../../model-user-guide/security-and-compliance/permission-management-overview.md)，或为 [RAM 用户配置权限](#h-faq-eb-ram)。
3.  使用自定义数据源时，根据[实例和网络类型](#mysql-import)配置连接。
    -   **公网**为默认选项，需将 [EventBridge 出口 IP](#h-eb-ips) 加入白名单。生产环境可选择**私网**，并选择[支持的地域](#h-faq-private-regions)。
    -   连接 RDS 时，公网方式填写实例 ID（例如 `rm-******adq7`），私网方式先选择所属地域，再选择数据库实例，保留自动填入的地址和端口（默认 `3306`）。自建 MySQL 需手动填写地址和端口。
4.  输入数据库用户名和密码，账号需要读取权限，具体授权取决于[数据来源和同步方式](#mysql-account)。如果需要从列表中选库，单击**开始检测**。私网连接还需核对专有网络、交换机和安全组，再次单击**开始检测**。显示**连通成功**后，在**选择 DB**中选择数据库。如果页面已指定数据库，请核对库名。
5.  单击**创建**。如需等待数据源配置完成，请[查看创建结果](#mysql-create-result)。

创建[数据查询类知识库](rag-knowledge-base.md#bf7674169eho8)时，从**选择数据集**下拉列表选择刚创建的数据库数据集，再选择源表。单击**数据预览**核对源数据。建库后，在**索引数据预览**中核对已同步的数据。自动同步仅支持数据变更（DML），不支持表结构变更（DDL）。

<a id="更换-mysql-密码后恢复同步"></a>

<a id="mysql-password-change"></a>

## 更换 MySQL 密码后恢复同步

在 MySQL 中修改密码后，数据集仍可能使用旧密码连接。即使知识库能查到原有记录，新数据也可能尚未同步。先保留原数据集和知识库。

1.  在[数据集](https://bailian.console.aliyun.com/cn-beijing/rag/connector/list)中打开原数据集，单击右上角的**编辑**。核对实例、数据库和用户名。地址和端口在编辑时为只读。
2.  如果**数据库密码**可编辑，输入新密码。单击**开始检测**。如果显示**连通失败**，在**错误详情**中查看原因。确认**连通成功**后，单击**保存**。
3.  在源表中选一条修改密码后有更新的记录，记下主键和新值。在关联知识库的**索引数据预览**中按主键核对新值。例如，某件商品的价格由 2399 改为 2199，预览中同一商品的价格也应变为 2199。如仍是旧值，请[排查连接错误](#mysql-sync-errors)。恢复后还要[核对中断期间的变更](#mysql-sync-gap)。

**从 DMS 导入的连接**也先在百炼数据集详情页检查数据库密码。如果无法编辑，请让 DMS 管理员核对原数据源的连接账号和凭据。即使 DMS 能连通，也要在百炼检查同步结果。

<a id="mysql-rebuild"></a>

**无法更新密码时**，先请管理员核对权限和数据来源。如果必须更换数据集，由于知识库无法改绑数据集，需重新建库。

-   记录旧库 ID、源表、关联服务和应用配置。确认配额和[并行运行费用](../../../agent-billing/billing-for-knowledge-base.md)后，用新凭据[创建数据集](#mysql-create)和[新知识库](rag-knowledge-base.md#bf7674169eho8)，重新导入数据。
-   用同一条记录验证新库，再切换服务或应用。验证失败时暂停切换。已切换的应用只有在旧库数据仍满足时效要求时才适合回退。确认没有调用依赖旧资源后，再决定是否删除。

<a id="密码已更新-数据仍未同步"></a>

<a id="mysql-sync-errors"></a>

### 密码已更新，数据仍未同步

| 现象 | 下一步 |
| --- | --- |
| 登录失败或出现 `Access denied` | 核对连接账号、密码和允许登录的来源主机。请管理员检查该账号对目标库表的权限。 |
| 连接超时或出现 `Communications link failure` | 查看[公网白名单](#h-eb-ips)或[私网地域](#h-faq-private-regions)，确认主机和端口对应原实例。 |
| 连接成功，源表新值仍不可见 | 核对库名、表名和主键。查看相关 [EventBridge 事件流](https://eventbridge.console.aliyun.com/)的运行状态和失败记录。自建 MySQL 还需检查 [Binlog 和 GTID](#h-mysql-prep)。 |

<a id="核对同步延迟和中断期间的变更"></a>

<a id="mysql-sync-gap"></a>

### 核对同步延迟和中断期间的变更

1.  **定位中断时段。** 在 [EventBridge 控制台](https://eventbridge.console.aliyun.com/)选择**事件流**，切换到知识库所在地域。根据数据源的实例、库名和表名核对事件流。多个事件流使用同一张表或无权查看配置时，请管理员确认对应关系。打开该事件流的**指标监控**。选择覆盖中断前后的时间段，对照[流入量、流出成功量和失败量](https://help.aliyun.com/zh/eventbridge/user-guide/view-monitoring-metrics)。下游响应时间只反映下游处理请求的耗时。要估算一条变更的同步延迟，记录源表提交时间和同一主键的新值首次出现在索引数据预览中的时间，统一时区后计算时间差。结果受预览刷新间隔影响。
2.  **检查遗漏。** 以最后一次确认数据一致到恢复同步为时间范围，请数据库管理员根据变更记录列出受影响的主键。对新增和更新的行，按主键核对当前值。对已删除的行，确认索引中已没有该主键。恢复后新增的一条记录只能验证当前同步。
3.  **处理缺失数据。** 如果仍有差异，保留原库和源表变更记录，提交工单确认能否补同步。请附上中断时段、时区、脱敏的主键示例和错误信息，勿附密码。如果无法补同步，按[迁移步骤](#mysql-rebuild)用源表当前数据重建知识库，核对缺失记录和总行数后再切换应用。

<a id="rds-和自建-mysql-连接参数"></a>

<a id="mysql-import"></a>

## RDS 和自建 MySQL 连接参数

以下参数适用于自定义数据源。已从 DMS 导入数据源时，无需重复创建连接。RDS 自动填入的字段保持原值。

每个知识库只能关联一个数据库中的一张表，不支持多表关联。表最多包含 10,000,000 行，单行超过 100 KB 的部分会被截断。导入 1,000,000 行以上的大表时，导入时间可能超过本地日志保留时长，导致重复导入。请先[检查日志保留时长](#h-faq-large-table)。

<a id="数据库账号权限"></a>

<a id="mysql-account"></a>

### 数据库账号权限

-   **RDS MySQL**。使用高权限账号，或使用已获目标数据库 DML 和 DDL 权限的普通账号。账号类型见[创建账号](https://help.aliyun.com/zh/rds/apsaradb-rds-for-mysql/create-an-account-on-an-apsaradb-rds-for-mysql-instance#section-b3f-whz-q2b)。
-   **自建 MySQL**。与数据库管理员确认同步账号的来源主机、目标库表范围和复制权限，并按最小权限原则配置账号。详见下方[账号授权与 Binlog/GTID 配置](#h-mysql-prep)。
-   **从 DMS 导入**。核对 DMS 数据源的连接账号和目标库。完成服务关联角色授权后，数据库账号本身仍需具备访问权限。

<a id="sec-tabs"></a>

<a id="rds-mysql"></a>

<a id="rds-mysql-h4"></a>

#### RDS MySQL

-   阿里云百炼与RDS 实例**必须归属同一阿里云账号**。否则请按照**自建 MySQL** 页签中的步骤操作。

> **RDS 实例限制**：目前只支持**MySQL**引擎（版本无限制），暂不支持**PostgreSQL**等其它引擎；实例地域不限；只支持**基础系列**和**高可用系列**；创建RDS 实例时，网络类型必须是**专有网络**，加入白名单需选**是**（将VPC网段加入到RDS 实例白名单中）。

> 私网数据源[仅支持部分地域](#h-faq-private-regions)的RDS 实例；其他地域请选择公网数据源。私网数据源在安全性和性能方面更具优势。

#### 公网数据源

1.  为确保知识库能正常接收 RDS 数据，请为 RDS 实例设置 EventBridge 白名单。
    
    > 若未正确设置白名单，创建数据源时会提示 `Communications link failure`。
    
    <a id="accordion-如何设置-rds-eventbridge-白名单"></a>
    
    如何设置 RDS EventBridge 白名单
    
    1.  访问[RDS控制台](https://rdsnext.console.aliyun.com/)，单击左侧导航栏中的**实例列表**，然后单击包含数据表的 RDS 实例。接着，单击左侧导航栏中的**数据库连接**，单击外网地址旁的**设置白名单**。
    2.  单击**添加白名单分组**，并将[MySQL 连接配置参考 — EventBridge 公网 IP](#h-eb-ips) 中的全部公网 IP 地址添加至白名单分组中。
    3.  单击**确定**，白名单生效。
    
2.  填写数据源相关配置：
    
    <table><thead><tr><th><p><strong>配置项</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p><strong>数据源名称</strong></p></td><td><p>数据源名称在同一个<a href="../../../../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2">业务空间</a>中应是唯一的。即使数据源创建失败，该名称也无法再次使用。</p></td></tr><tr><td><p><strong>数据库实例</strong></p></td><td><p>填写RDS 实例ID。请前往<a href="https://rdsnext.console.aliyun.com/">RDS控制台</a>，单击左侧导航栏中的<strong>实例列表</strong>获取。</p></td></tr><tr><td><p><strong>数据库地址</strong></p></td><td><p>如果地址栏可编辑，填写 RDS 实例的外网地址。您可以在RDS 实例的<strong>数据库连接</strong>界面获取该信息：前往<a href="https://rdsnext.console.aliyun.com/">RDS控制台</a>，单击左侧导航栏中的<strong>实例列表</strong>，然后单击包含数据表的RDS 实例。接着，单击左侧导航栏中的<strong>数据库连接</strong>，即可查看该实例对应的外网地址。</p><blockquote><p>若该 RDS 实例未开通外网地址，请先按照界面指引完成 RDS 外网地址开通。</p></blockquote><blockquote><p>高可用系列RDS请勿使用<strong>数据库代理连接</strong>区域的<strong>代理连接地址</strong>或<strong>内网地址</strong>。</p></blockquote></td></tr><tr><td><p><strong>数据库端口</strong></p></td><td><p>填写RDS 实例的外网端口。该信息同样可以在RDS 实例的<strong>数据库连接</strong>界面获取。</p></td></tr><tr><td><p><strong>数据库用户名</strong></p></td><td><p>填写已配置<a href="#mysql-account">数据库权限</a>的 RDS 账号。</p></td></tr></tbody></table>
    

#### 私网数据源

1.  填写数据源相关配置：
    
    <table><thead><tr><th><p><strong>配置项</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p><strong>数据源名称</strong></p></td><td><p>数据源名称在同一个<a href="../../../../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2">业务空间</a>中应是唯一的。即使数据源创建失败，该名称也无法再次使用。</p></td></tr><tr><td><p><strong>所属地域</strong></p></td><td><p>选择RDS 实例<a href="#h-faq-private-regions">所在地域</a>。请前往<a href="https://rdsnext.console.aliyun.com/">RDS控制台</a>，单击左侧导航栏中的<strong>实例列表</strong>获取。</p></td></tr><tr><td><p><strong>数据库实例</strong></p></td><td><p>填写RDS 实例ID。请前往<a href="https://rdsnext.console.aliyun.com/">RDS控制台</a>，单击左侧导航栏中的<strong>实例列表</strong>获取。</p></td></tr><tr><td><p><strong>数据库地址</strong></p></td><td><p>填写RDS 实例的<strong>内网地址</strong>。您可以在RDS 实例的<strong>数据库连接</strong>界面获取该信息：前往<a href="https://rdsnext.console.aliyun.com/">RDS控制台</a>，单击左侧导航栏中的<strong>实例列表</strong>，然后单击包含数据表的RDS 实例。接着，单击左侧导航中的<strong>数据库连接</strong>，即可查看该实例对应的<strong>内网地址</strong>。</p><blockquote><p>高可用系列RDS请勿使用<strong>数据库代理连接</strong>区域的<strong>代理连接地址</strong>或<strong>内网地址</strong>。</p></blockquote></td></tr><tr><td><p><strong>数据库端口</strong></p></td><td><p>填写RDS 实例的<strong>内网端口</strong>。该信息同样可以在RDS 实例的<strong>数据库连接</strong>界面获取。</p></td></tr><tr><td><p><strong>数据库用户名</strong></p></td><td><p>填写已配置<a href="#mysql-account">数据库权限</a>的 RDS 账号。</p></td></tr></tbody></table>
    
2.  连通性检测：单击**开始检测**，对阿里云百炼与数据源之间的网络连通性进行检查。
    
    > 首次检测时，请根据界面指引开通EventBridge服务关联角色，请使用[主账号](../../../../model-user-guide/security-and-compliance/permission-management-overview.md)操作。如需使用RAM用户，需主账号为该RAM用户[配置必要权限](#h-faq-eb-ram)。
    
    <table><tbody><tr><td><p><strong>VPC ID</strong></p></td><td><p>应填写RDS 实例的<strong>VPC ID</strong>。该信息同样可以在RDS 实例的<strong>数据库连接</strong>界面获取。</p><p>VPC ID 显示在该页面的<strong>网络类型</strong>区域中。</p></td></tr><tr><td><p><strong>VSwitch ID</strong></p></td><td><p>将鼠标悬浮于RDS 实例的VPC ID上即可显示VSwitch ID。</p><blockquote><p>RDS MySQL高可用系列实例可能拥有多个 VSwitch ID，请完整填写该实例关联的所有 VSwitch ID。</p></blockquote><p>在 RDS 控制台左侧菜单选择<strong>数据库连接</strong>，在<strong>网络类型</strong>信息区域将鼠标悬浮于 VPC ID 上，即可在下方查看 VSwitch ID。</p></td></tr><tr><td><p><strong>安全组ID</strong></p></td><td><p>可直接<strong>使用托管安全组</strong>；如需使用指定安全组，该安全组应为直接创建，非由第三方产品或服务间接创建。您可以前往<a href="https://ecs.console.aliyun.com/home">ECS控制台</a>的<strong>安全组</strong>界面创建安全组。该安全组需满足以下要求：</p><ul><li><p>安全组的地域需与上方<strong>所属地域</strong>保持一致；</p></li><li><p>安全组的网络需选择RDS所在的VPC，即在创建安全组页面的<strong>网络</strong>下拉框中选择RDS 实例所在的VPC；</p></li><li><p>安全组类型支持普通安全组和企业级安全组。</p></li><li><p>安全组的网络<strong>入方向</strong>未设置任何访问限制；</p><ul><li><p><strong>正确示例</strong>：</p><p>安全组详情页中，<strong>安全组ID</strong> 以 sg 开头（此处部分信息已脱敏），<strong>组内连通策略</strong> 为 <strong>组内互通</strong>，<strong>安全组类型</strong> 为 <strong>普通安全组</strong>。<strong>访问规则</strong> 区域选中 <strong>入方向</strong> Tab，当前入方向未设置任何访问规则限制（0 条）。</p></li><li><p><strong>错误示例</strong>：安全组<strong>入方向</strong>配置了 5 条允许规则（优先级均为 1）：<strong>所有 ICMP-IPv4</strong>（端口 -1/-1）、自定义 TCP 端口 <strong>RDP(3389)</strong>、自定义 TCP 端口 <strong>SSH(22)</strong>、自定义 TCP 端口 <strong>HTTPS(443)</strong>、自定义 TCP 端口 <strong>HTTP(80)</strong>，访问来源均为 <code>0.0.0.0/0</code>。入方向虽然允许任意 IP 访问，但仅开放了特定端口。</p></li></ul></li></ul></td></tr></tbody></table>
    

<a id="自建-mysql"></a>

<a id="自建-mysql-h4"></a>

#### 自建 MySQL

> **自建 MySQL限制**：必须部署在阿里云 ECS实例（地域不限）上；目前只支持MySQL 5.6、5.7和8.0；不支持MySQL 代理（Proxy）。

如果需要为自建 MySQL 提高行数上限，请提交工单。

> 私网数据源[仅支持部分地域](#h-faq-private-regions)的ECS实例；其他地域请选择公网数据源。私网数据源在安全性和性能方面更具优势。

#### 公网数据源

1.  为确保知识库能正常接收数据，请为自建 MySQL 配置 ECS 安全组白名单，并完成账号授权与 Binlog/GTID 开启。
    
    > 若未正确配置白名单，创建数据源时会提示 `Communications link failure`。
    
    <a id="accordion-如何设置自建-mysql-公网白名单与前置配置"></a>
    
    如何设置自建 MySQL 公网白名单与前置配置
    
    1.  访问[ECS控制台](https://ecs.console.aliyun.com/home)，单击左侧导航栏中的**安全组**，找到与您自建 MySQL 关联的安全组，然后单击**操作**栏中的**管理规则**。
        
    2.  在安全组详情页单击**增加规则**。逐一添加 [EventBridge 公网 IP](#h-eb-ips)，来源仅限列表中的 IP。若配置要求选择**所有流量**和**全部端口**，请先让安全管理员审核。不要向整个公网开放实例。
        
        > 不可使用由第三方产品或服务间接创建的安全组。
        
    3.  单击**确定**，安全组生效。
        
    4.  按[MySQL 连接配置参考 — 自建 MySQL 账号授权与 Binlog/GTID 配置](#h-mysql-prep)完成数据库账号授权、开启 Binlog 与 GTID 并重启 MySQL。
        
    
2.  填写数据源相关配置：
    
    | 配置项 | 说明 |
    | --- | --- |
    | **数据源名称** | 数据源名称在同一个[业务空间](../../../../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2)中应是唯一的。即使数据源创建失败，该名称也无法再次使用。 |
    | **数据库地址** | 填写您自建 MySQL的公网地址。 |
    | **数据库端口** | 填写您自建 MySQL的端口。 |
    | **数据库用户名** | 填写您在前置配置步骤中执行过 GRANT 授权的数据库账号。 |
    

#### 私网数据源

1.  前置配置：MySQL 账号授权与 Binlog/GTID。
    
    > 私网数据源无需配置 EventBridge 公网 IP 白名单。创建前请按[MySQL 连接配置参考 — 自建 MySQL 账号授权与 Binlog/GTID 配置](#h-mysql-prep)完成数据库账号授权、开启 Binlog 与 GTID 并重启 MySQL。
    
2.  填写数据源相关配置：
    
    | 配置项 | 说明 |
    | --- | --- |
    | **数据源名称** | 数据源名称在同一个[业务空间](../../../../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2)中应是唯一的。即使数据源创建失败，该名称也无法再次使用。 |
    | **所属地域** | 请选择您自建 MySQL所部署ECS实例所在地域。该信息可以前往[ECS控制台](https://ecs.console.aliyun.com/home)获取。 |
    | **数据库地址** | 填写您自建 MySQL的**私网地址**。您可以在ECS的**实例**界面获取该信息：前往[ECS控制台](https://ecs.console.aliyun.com/home)，单击左侧导航栏中的**实例**，即可查看对应实例的**私网地址**。 |
    | **数据库端口** | 填写您自建 MySQL的端口。 |
    | **数据库用户名** | 填写您在前置配置步骤中执行过 GRANT 授权的数据库账号。 |
    
3.  连通性检测：单击**开始检测**，对阿里云百炼与数据源之间的网络连通性进行检查。
    
    > 首次提交任务时，请根据界面指引开通EventBridge服务关联角色，请使用[主账号](../../../../model-user-guide/security-and-compliance/permission-management-overview.md)操作。如需使用RAM用户，需主账号为该RAM用户[配置必要权限](#h-faq-eb-ram)。
    
    <table><tbody><tr><td><p><strong>VPC ID</strong></p></td><td><p>填写您自建 MySQL所部署ECS实例所在VPC的<strong>实例ID</strong>（vpc-xxxxxx）。该信息同样可以前往<a href="https://ecs.console.aliyun.com/home">ECS控制台</a>获取。</p><p>在左侧导航栏选择<strong>实例与镜像</strong> &gt; <strong>实例</strong>，在实例列表中找到目标实例，在<strong>专有网络</strong>列中即可查看对应的 VPC ID 和交换机 ID。</p></td></tr><tr><td><p><strong>VSwitch ID</strong></p></td><td><p>实例VPC ID下方即是VSwitch ID（vsw-xxxxxx）。</p></td></tr><tr><td><p><strong>安全组ID</strong></p></td><td><p>可直接<strong>使用托管安全组</strong>；如需使用指定安全组，该安全组应为直接创建，非由第三方产品或服务间接创建。您可以前往<a href="https://ecs.console.aliyun.com/home">ECS控制台</a>的<strong>安全组</strong>界面创建安全组。该安全组需满足以下要求：</p><ul><li><p>安全组的地域需与上方<strong>所属地域</strong>保持一致；</p></li><li><p>安全组的网络需选择ECS所在的VPC；</p></li><li><p>安全组类型支持普通安全组和企业级安全组。</p></li><li><p><strong>入方向</strong>未设置任何访问限制；</p></li></ul></td></tr></tbody></table>
    

<a id="查看数据源创建结果"></a>

<a id="mysql-create-result"></a>

### 查看数据源创建结果

如果配置页单独显示**创建数据源**或**确认**，请在完成配置和所需检测后提交。配置过程可能需要几分钟，期间同一业务空间无法同时创建其他数据源。

-   **创建成功**。选择该数据源，继续创建数据集。
-   **创建失败**。检查连接参数，修正后单击**重试**。若要放弃这次创建，可单击**删除**移除创建失败的数据源。

<a id="mysql-连接配置参考"></a>

<a id="dc-mysql-reference"></a>

## MySQL 连接配置参考

RDS MySQL 与自建 MySQL 的公网白名单操作入口不同（RDS 在控制台白名单分组中配置，自建 MySQL 在 ECS 安全组中配置）。本节集中维护公网 IP 清单与自建 MySQL 的通用前置配置。

<a id="eventbridge-公网-ip-仅公网连接"></a>

<a id="h-eb-ips"></a>

### EventBridge 公网 IP（仅公网连接）

以下 EventBridge 公网 IP 地址仅用于**公网**连接，请全部添加（私网数据源无需配置）：

<a id="code-block"></a>

```text
39.105.55.188,39.105.110.43,47.95.35.213,47.95.33.100,39.106.255.198,47.93.177.159,47.95.32.154,39.107.99.72
```

<a id="自建-mysql-账号授权与-binlog-gtid-配置-公网和私网"></a>

<a id="h-mysql-prep"></a>

### 自建 MySQL 账号授权与 Binlog/GTID 配置（公网和私网）

1.  为数据源准备独立的 MySQL 同步账号。请由数据库管理员按最小权限原则完成创建与授权：
    
    -   限制账号的允许连接来源主机（避免无限制开放 `%`）。
    -   核对目标库表所需的读取权限和增量同步所需的 Binlog 复制权限。常见权限包括目标库表的 `SELECT` 以及复制相关的 `REPLICATION SLAVE`、`REPLICATION CLIENT`。请让数据库管理员根据同步方式和 MySQL 版本确认实际授权范围，避免直接授予全局权限或转授权。
    -   账号创建与权限语法请参见 [MySQL 官方 GRANT 授权说明](https://dev.mysql.com/doc/refman/8.0/en/grant.html)。
2.  通过修改 MySQL 配置文件开启 Binlog 和 GTID。以 Linux 系统为例，MySQL 配置文件一般位于 `/etc/my.cnf` 或 `/etc/mysql/my.cnf`。
    
    <a id="code-block-2"></a>
    
    ```text
    [mysqld]
    log-bin=mysql-bin
    server-id=1
    binlog_format=ROW
    gtid_mode=ON
    enforce_gtid_consistency=ON
    ```
    
3.  重启 MySQL，使配置文件生效。
    

<a id="排查导入和同步问题"></a>

<a id="dfc0dfc793ayh"></a>

## 排查导入和同步问题

<a id="h-faq-private-regions"></a>

<a id="accordion-私网数据源支持哪些地域的rds与ecs实例"></a>

私网数据源支持哪些地域的RDS与ECS实例？

-   华东1（杭州）
-   华东2（上海）
-   华南1（深圳）
-   华南2（河源）
-   华南3（广州）
-   华北1（青岛）
-   华北2（北京）
-   华北3（张家口）
-   华北5（呼和浩特）
-   华北6（乌兰察布）
-   西南1（成都）

<a id="h-faq-eb-ram"></a>

<a id="accordion-我想使用ram用户开通eventbridge服务关联角色-应如何为该ram用户配置权限"></a>

我想使用RAM用户开通EventBridge服务关联角色，应如何为该RAM用户配置权限？

1.  主账号为RAM用户配置如下三个系统策略：`AliyunBailianFullAccess`、`AliyunEventBridgeFullAccess`和`AliyunRDSReadOnlyAccess`。具体操作请参考[管理RAM用户的权限](https://help.aliyun.com/zh/ram/user-guide/grant-permissions-to-the-ram-user)。
    
2.  使用主账号创建自定义权限策略，授予 RAM 用户创建服务关联角色的权限。
    
    1.  使用主账号登录[RAM控制台](https://ram.console.aliyun.com/)，在左侧导航栏，选择**权限管理** > **权限策略**，然后单击页面上的**创建权限策略**。
    2.  在**脚本编辑**的`Effect`、`Action`、`Resource`、`Condition`中分别输入以下脚本中的对应内容后，单击**确定**。

<a id="code-block-3"></a>

```text
{
    "Version": "1",
    "Statement": [
        {
            "Action": "ram:CreateServiceLinkedRole",
            "Resource": "*",
            "Effect": "Allow"
        }
    ]
}
```

3.  输入权限策略名称`CreateServiceLinkedRole`后，单击**确定**。
4.  在左侧导航栏，选择**身份管理** > **用户**。从页面列表中找到待授权的RAM 用户，然后单击RAM 用户**操作**列的**添加权限**。
5.  从**权限策略**列表中，选择刚创建的权限策略（CreateServiceLinkedRole），然后单击**确认新增授权**。至此，RAM 用户拥有了创建服务关联角色的权限。
6.  完成以上步骤1和2后，返回**创建数据源**界面，使用RAM用户再尝试开通**EventBridge服务关联角色**。

<a id="h-faq-binlog-retention"></a>

<a id="accordion-为什么首次同步时只看到部分数据-之后数据就不再更新了"></a>

为什么首次同步时只看到部分数据，之后数据就不再更新了？

可能是 MySQL 的二进制日志（Binlog）保留时间过短。全量同步结束后，增量同步依赖 Binlog 读取源表的变更。跨地域连接、使用公网或同步大表都可能延长首次全量同步的时间。如果所需的 Binlog 在此期间过期并被清理，后续变更就无法继续同步。

对于 **100 万行及以上**的表，建议在首次同步前将 Binlog 保留时长设为**至少 2 天**。等全量同步完成且增量同步追平源表的变更后，再按需缩短保留时长。

<a id="h-faq-large-table"></a>

<a id="accordion-系统提示-数据库配置校验不通过-您选择的表数据量较大-应如何处理"></a>

系统提示“数据库配置校验不通过，您选择的表数据量较大”，应如何处理？

<a id="sec-tabs-2"></a>

<a id="阿里云rds-mysql"></a>

<a id="阿里云rds-mysql-h4"></a>

#### 阿里云RDS MySQL

> 提示中的建议项和建议值会根据您表中数据量不同而不同。若无对应建议项，则无需调整。

以下步骤请使用阿里云账号（主账号）操作。

-   **如何配置本地日志保留时长**：
    
    1.  前往[RDS控制台](https://rdsnext.console.aliyun.com/)，单击左侧导航栏中的**实例列表**，然后单击包含该数据表的RDS 实例。接着单击左侧导航栏中的**备份恢复**，再单击**备份策略**选项卡，即可看到**保留时长**设置项。
    2.  修改**保留时长**为提示中提供的建议值。
-   **如何配置wait\_timeout**：
    
    1.  前往[RDS控制台](https://rdsnext.console.aliyun.com/)，单击左侧导航栏中的**实例列表**，然后单击包含数据表的RDS 实例。接着单击左侧导航栏中的**参数设置**，再单击**可修改参数**选项卡，即可看到`wait_timeout`设置项。
    2.  改为提示中提供的建议值。

<a id="自建-mysql-2"></a>

<a id="自建-mysql-2-h4"></a>

#### 自建 MySQL

> 提示中的建议项和建议值会根据您表中数据量不同而不同。若无对应建议项，则无需调整。

-   **如何设置本地日志保留时长**：
    
    -   方式一（临时生效）：通过执行SET GLOBAL命令修改`expire_logs_days`（MySQL 5.7及以下版本）或`binlog_expire_logs_seconds`（MySQL 8.0及以上版本），该修改将在下次MySQL重启后失效。
        
        **MySQL 5.7 及以下版本**
        
        1.  执行命令（请将参数值 `15` 替换为提示中提供的建议值）：
            
            <a id="code-block-4"></a>
            
            ```sql
            SET GLOBAL expire_logs_days = 15;
            ```
            
        2.  验证修改是否已生效：
            
            <a id="code-block-5"></a>
            
            ```sql
            SHOW VARIABLES LIKE 'expire_logs_days';
            ```
            
        
        **MySQL 8.0 及以上版本**
        
        1.  执行命令（请将参数值 `1296000` 替换为提示中提供的建议值）：
            
            <a id="code-block-6"></a>
            
            ```sql
            SET GLOBAL binlog_expire_logs_seconds = 1296000;
            ```
            
        2.  验证修改是否已生效：
            
            <a id="code-block-7"></a>
            
            ```sql
            SHOW VARIABLES LIKE 'binlog_expire_logs_seconds';
            ```
            
    -   方式二（永久生效）：通过MySQL配置文件设置`expire_logs_days`（MySQL 5.7及以下版本）或`binlog_expire_logs_seconds`（MySQL 8.0及以上版本），但该方式需重启MySQL服务。
        
        **MySQL 5.7 及以下版本**
        
        1.  以 Linux 系统为例，MySQL 配置文件一般位于 `/etc/my.cnf` 或 `/etc/mysql/my.cnf`。若文件中已包含 `expire_logs_days`，可直接修改；若不存在，请手动添加（请将参数值 `15` 替换为提示中提供的建议值）：
            
            <a id="code-block-8"></a>
            
            ```bash
            [mysqld]
            expire_logs_days = 15
            ```
            
        2.  保存配置文件后，手动重启 MySQL 服务。
            
        3.  验证修改是否已生效：
            
            <a id="code-block-9"></a>
            
            ```sql
            SHOW VARIABLES LIKE 'expire_logs_days';
            ```
            
        
        **MySQL 8.0 及以上版本**
        
        1.  以 Linux 系统为例，MySQL 配置文件一般位于 `/etc/my.cnf` 或 `/etc/mysql/my.cnf`。若文件中已包含 `binlog_expire_logs_seconds`，可直接修改；若不存在，请手动添加（请将参数值 `1296000` 替换为提示中提供的建议值）：
            
            <a id="code-block-10"></a>
            
            ```bash
            [mysqld]
            binlog_expire_logs_seconds = 1296000
            ```
            
        2.  保存配置文件后，手动重启 MySQL 服务。
            
        3.  验证修改是否已生效：
            
            <a id="code-block-11"></a>
            
            ```sql
            SHOW VARIABLES LIKE 'binlog_expire_logs_seconds';
            ```
            
-   **如何设置wait\_timeout**：
    
    -   方式一（临时生效）：通过执行SET GLOBAL命令修改`wait_timeout`（单位是秒），该修改将在下次MySQL重启后失效。
        
        1.  执行命令：
            
            > 请将下方参数值 1159200 替换为提示中提供的建议值。
            
            > 该命令将影响所有新建立的连接。已存在的连接不受此设置影响。
            

<a id="code-block-12"></a>

```sql
SET GLOBAL wait_timeout = 1159200;
```

2.  验证修改是否已生效，执行命令：

<a id="code-block-13"></a>

```sql
SHOW VARIABLES LIKE 'wait_timeout';
```

-   方式二（永久生效）：通过MySQL配置文件设置`wait_timeout`（单位是秒），但该方式需重启MySQL服务。
    
    1.  以Linux系统为例，MySQL配置文件一般位于：/etc/my.cnf 或 /etc/mysql/my.cnf。若文件中已包含`wait_timeout`，可直接修改；若不存在，请手动添加。
        
        > 请将下方参数值 1159200 替换为提示中提供的`wait_timeout`建议值。
        

<a id="code-block-14"></a>

```bash
[mysqld]
wait_timeout = 1159200
```

2.  保存配置文件后，请您手动重启MySQL服务。
3.  验证修改是否已生效，执行命令：

<a id="code-block-15"></a>

```sql
SHOW VARIABLES LIKE 'wait_timeout';
```

<a id="accordion-创建数据源时遇到check-binlog-format-check-enforce-gtid-mode或check-gtid-consistency报错-应如何处理"></a>

创建数据源时遇到CHECK\_BINLOG\_FORMAT、CHECK\_ENFORCE\_GTID\_MODE或CHECK\_GTID\_CONSISTENCY报错，应如何处理？

这些报错表示您的MySQL数据库配置不满足数据集的前置要求。系统在创建数据源时会自动校验以下配置项：

| 报错代码 | 含义 | 期望值 |
| --- | --- | --- |
| `CHECK_BINLOG_FORMAT` | Binlog格式需要为ROW模式 | `binlog_format=ROW` |
| `CHECK_ENFORCE_GTID_MODE` | 需要开启GTID模式 | `gtid_mode=ON` |
| `CHECK_GTID_CONSISTENCY` | 需要开启GTID一致性约束 | `enforce_gtid_consistency=ON` |

**解决方法**：

<a id="sec-tabs-3"></a>

<a id="阿里云rds-mysql-2"></a>

<a id="阿里云rds-mysql-2-h4"></a>

#### 阿里云RDS MySQL

1.  前往[RDS控制台](https://rdsnext.console.aliyun.com/)，单击左侧导航栏中的**实例列表**，然后单击目标RDS 实例。
    
2.  单击左侧导航栏中的**参数设置**，在**可修改参数**选项卡中，将以下参数修改为对应的期望值：
    
    -   `binlog_format`设为`ROW`
    -   `gtid_mode`设为`ON`
    -   `enforce_gtid_consistency`设为`ON`
3.  提交参数修改后，根据提示重启RDS 实例使配置生效。
    

> 修改`gtid_mode`和`enforce_gtid_consistency`需要重启实例。请在业务低峰期操作，避免影响在线业务。

<a id="自建-mysql-3"></a>

<a id="自建-mysql-3-h4"></a>

#### 自建 MySQL

修改MySQL配置文件（以Linux系统为例，一般位于：/etc/my.cnf 或 /etc/mysql/my.cnf），在`[mysqld]`段中添加或修改以下配置项：

<a id="code-block-16"></a>

```text
[mysqld]
binlog_format=ROW
gtid_mode=ON
enforce_gtid_consistency=ON
```

保存配置文件后，重启MySQL服务使配置生效：

<a id="code-block-17"></a>

```bash
sudo systemctl restart mysqld
```

重启后，可通过以下命令验证配置是否已生效：

<a id="code-block-18"></a>

```sql
SHOW VARIABLES WHERE Variable_name IN ('binlog_format', 'gtid_mode', 'enforce_gtid_consistency');
```
