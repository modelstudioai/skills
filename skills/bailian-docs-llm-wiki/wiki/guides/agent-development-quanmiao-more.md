# agent development quanmiao more

全妙（Quanmiao）解决方案提供了一系列高级集成与配置能力，涵盖服务关联角色管理、外部数据源对接、前端嵌入定制及 PaaS 接口鉴权等核心场景。开发者可通过本文档了解如何安全地授权云服务访问、集成第三方搜索 API、实现 SaaS 产品的 iframe 嵌入以及获取调用接口所需的 AgentKey。

## 1. 服务关联角色 (SLR) 与权限管理

全妙在运行过程中需要访问其他阿里云服务（如 OSS、IMS），这依赖于自动创建的服务关联角色（Service Linked Role, SLR）。

### 支持的 SLR 类型
根据 [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md)，当前主要涉及以下两个角色：

| 角色名称 | 用途说明 | 关键权限范围 |
| :--- | :--- | :--- |
| `AliyunServiceRoleForAIMiaoBiAccessingOss` | 用于素材库等存储功能访问 OSS | 允许对 `acs:oss:*:*:*/aimiaobi/*` 路径下的对象进行读写操作 |
| `AliyunServiceRoleForAiMiaoBiAccessingIMS` | 用于数据集管理等多模态功能访问 IMS | 允许执行智能媒体服务（ICE）的索引创建、查询及媒体搜索等操作 |

> **注意**：删除上述 SLR 将导致全妙无法新增或访问对应服务中已存储的数据（如 OSS 中的素材或 IMS 中的多模态索引）。若 RAM 用户无法自动创建 SLR，需手动添加包含 `ram:CreateServiceLinkedRole` 动作的权限策略。

## 2. 数据源集成与信源对接

全妙支持通过 API 引入外部数据源，以增强妙搜和妙笔的智能生成能力。

### 妙搜 API 数据源配置
开发者可将自有搜索引擎或 RAG 链路通过 JSON 配置接入妙搜。具体配置结构参考 [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md)。

**关键参数说明：**
*   **请求配置 (`searchSourceRequestConfig`)**：
    *   `url`: 必须为公网可直接访问的地址。
    *   `method`: 支持 GET 和 POST。
    *   `params`: 支持内置变量映射，如 `${query}` (搜索词), `${current}` (页码), `${size}` (每页大小), `${startTime}`/`${endTime}` (时间范围)。
    *   `headers`: 支持自定义身份验证信息。
*   **响应解析 (`searchSourceResponseConfig`)**：
    *   使用 `jqNodes` 定义 JSON 路径映射，将第三方返回的非标准字段转换为妙搜标准格式（如 `total`, `data`, `title`, `content`, `url` 等）。
    *   支持三级嵌套解析，可处理列表 (`list`) 和对象 (`object`) 类型。

### 妙笔写作信源对接
妙笔支持两种信源对接方式，详见 [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md)：
1.  **API 对接**：适用于已有搜索引擎或 RAG 链路的场景。需先调用 `createDataset` 创建数据集，再通过 `updateDataset` 配置具体的 `searchSourceConfigs`（结构与妙搜类似）。
2.  **本地上传**：适用于仅有原始数据的场景。需开通妙搜服务，利用其向量索引能力构建数据源。

## 3. SaaS 产品嵌入与定制

对于希望将全妙 SaaS 产品集成到内部系统（OA、CRM 等）的企业，平台提供了 iframe 嵌入方案及视觉定制能力。

### iframe 嵌入流程
基于 [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md)，接入步骤如下：
1.  **RAM 准备**：创建子账号并授予 `AliyunSTSAssumeRoleAccess` 和 `AliyunAiMiaoBiFullAccess`；创建主账号角色并赋予相同权限。
2.  **百炼控制台授权**：在权限管理中添加该 RAM 角色。
3.  **生成免登链接**：
    *   服务端调用 `AssumeRole` 获取临时凭证（AK/SK/Token），通过 `RoleSessionName` 区分用户以实现数据隔离。
    *   调用 `GetSigninToken` 时**必须**传入 `TicketType=mini`。
    *   拼接联邦登录 URL，其中 `Destination` 域名需替换为 `aimiaobi4service.console.aliyun.com`。
4.  **前端嵌入**：在业务系统中直接引用生成的中转链接。

### Logo 定制规范
全妙支持在登录页和菜单栏定制企业 Logo，具体规范见 [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md)：
*   **容器尺寸**：无切换按钮时宽 190px×高 32px；有切换按钮时宽 140px×高 32px。
*   **设计要求**：背景透明，图文一体，建议使用 2 倍图以保证清晰度。
*   **部署方式**：通过 iframe 嵌入方案的配置页面生成专属链接。

## 4. OSS 云存储设置

全妙支持将文件存储指向客户自有的 OSS Bucket，以满足合规与成本需求。详细指南参见 [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md)。

**核心配置要求：**
1.  **目录限制**：必须在 Bucket 内创建根目录 `/aimiaobi`，全妙仅拥有该前缀下的读写权限。
2.  **CORS 配置**：必须在全妙控制台域名 `https://aimiaobi.console.aliyun.com` 下开启跨域，允许 Methods 包括 `GET, PUT, POST, DELETE, HEAD`。
3.  **行为逻辑**：
    *   新增文件直传 OSS，全妙仅存元数据。
    *   控制台删除文档时，会同步强一致性删除 OSS 中的对应文件（不可逆）。
    *   下载/预览通过后端代理或 STS 签名 URL 实现。

> **注意**：若存在有效订单，禁止自行在 RAM 控制台删除 `AliyunServiceRoleForAIMiaoBiAccessingOss` 角色，否则会影响历史数据访问。需联系产研支持打标后方可删除。

## 5. PaaS 接口鉴权 (AgentKey)

调用全妙 PaaS 接口时，需使用 AgentKey 指定业务空间。获取方法如下：

1.  开通全妙相关产品。
2.  进入对应的 SaaS 页面（妙笔/妙策或妙搜）。
3.  鼠标悬浮至右上角账号头像，即可复制 **AgentKey**。

此 Key 用于标识百炼应用广场中“全妙”应用所对应的业务空间，确保资源访问的精准性。

## 来源文档

- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)


