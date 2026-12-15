# agent development quanmiao more

全妙（Quanmiao）解决方案提供了一系列扩展能力，涵盖服务关联角色管理、第三方信源对接、iframe 嵌入集成、品牌定制及云存储配置等高级功能。开发者可通过这些机制实现全妙产品与企业内部系统的深度集成，满足安全合规、数据隔离及个性化视觉需求。

## 核心功能与使用方式

### 1. 服务关联角色 (SLR) 管理
全妙在访问 OSS 和 IMS（智能媒体服务）等资源时，依赖阿里云提供的服务关联角色（Service Linked Role, SLR）进行权限授权。主要涉及以下两个角色：
*   **AliyunServiceRoleForAIMiaoBiAccessingOss**：用于素材库等场景访问 OSS 资源。
*   **AliyunServiceRoleForAiMiaoBiAccessingIMS**：用于数据集管理等多模态场景访问 IMS 资源。

若 RAM 用户无法自动创建上述角色，需手动添加 `ram:CreateServiceLinkedRole` 权限策略。删除角色前需注意，这将导致全妙无法新增或访问已存储在对应云服务中的数据。详细权限策略及删除影响请参见 [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md)。

### 2. 写作信源与数据源对接
针对妙笔写作和妙搜场景，支持两种数据源引入方式：
*   **API 对接**：适用于客户已有自建搜索引擎或 RAG 链路的情况。通过配置 `searchSourceRequestConfig` 和 `searchSourceResponseConfig`，将三方 API 集成到妙搜中。请求参数支持内置变量（如 `${query}`, `${current}`），响应解析支持 JSON Path 映射。具体配置规范见 [妙搜-通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md)。
*   **本地上传**：适用于仅有原始数据且无现成搜索能力的场景。需开通妙搜服务，将数据上传至妙搜构建向量索引。

> **注意**：在 [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) 文档中提到的 API 接口路径（如 `/api/privateDataset/createDataset`）为私有化部署或特定环境下的示例地址，公有云调用请以百炼平台官方 API 参考为准。

### 3. iframe 嵌入方案
全妙 SaaS 产品支持以 iframe 形式嵌入企业内部系统（如 OA、CRM）。接入流程包括：
1.  创建 RAM 子账号并授予 `AliyunSTSAssumeRoleAccess` 和 `AliyunAiMiaoBiFullAccess` 权限。
2.  创建 RAM 角色并绑定相同权限。
3.  服务端调用 `AssumeRole` 获取临时凭证，再调用 `GetSigninToken`（必须传入 `TicketType=mini`）生成免登链接。
4.  前端通过中转链接重定向至全妙控制台。

此方案支持通过 `RoleSessionName` 区分不同用户以实现数据隔离。详细步骤见 [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md)。

### 4. Logo 定制与部署
支持在登录页和菜单栏定制企业 Logo。
*   **尺寸规范**：菜单 Logo 容器高度固定为 32px。无产品切换按钮时宽度建议 190px；有切换按钮时宽度建议 140px。标签页 Logo 仅私有化部署支持修改，尺寸为 32x32px。
*   **部署方式**：Logo 定制通常结合 iframe 嵌入方案完成，通过配置生成专属的公有云 iframe 访问链接。详见 [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md)。

### 5. 云存储 (OSS) 设置
为满足安全合规及成本优化需求，全妙支持将文件存储指向客户自有的 OSS Bucket。
*   **前置条件**：需在 OSS Bucket 内手动创建根目录 `/aimiaobi`，并配置 CORS 规则允许 `https://aimiaobi.console.aliyun.com` 来源。
*   **授权流程**：在全妙控制台完成 RAM 角色授权后，填写 Endpoint 和 Bucket 名称进行连通性校验。
*   **行为逻辑**：启用后，新增文件直传 OSS `/aimiaobi/` 下，全妙仅存元数据；删除操作会同步删除 OSS 中的文件。

> **注意**：若存在有效订单，禁止自行删除 `AliyunServiceRoleForAIMiaoBiAccessingOss` 角色，以免影响历史数据访问，需联系产研支持处理。详细指南见 [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md)。

### 6. AgentKey 获取
AgentKey 是全妙历史接口中用于指定业务空间的关键标识。获取方式为：进入全妙 SaaS 页面（妙笔/妙策或妙搜），鼠标悬浮至右上角账号头像即可显示 AgentKey。详见 [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md)。

## 关键限制与注意事项

1.  **最小权限原则**：OSS 授权严格限制在 `/aimiaobi` 前缀目录下，全妙无法访问 Bucket 内的其他路径。
2.  **CORS 配置强制性**：若使用自有 OSS，必须正确配置 CORS，否则控制台预览和上传功能将失败。
3.  **数据不可逆性**：在控制台删除文档或数据集时，OSS 中对应的物理文件会被同步删除，操作不可恢复。
4.  **免登链接参数**：在 iframe 嵌入场景中，调用 `GetSigninToken` 时务必设置 `TicketType=mini`，否则可能导致登录状态异常。

## 来源文档

- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)


