# agent development quanmiao more

全妙（QuanMiao）是百炼平台应用广场中的 AI 解决方案产品集，包含妙笔（写作）、妙搜（搜索）、妙策等产品。本文汇总全妙在 Agent 开发场景下的扩展能力，涵盖第三方数据源对接、iframe 嵌入集成、OSS 云存储配置、Logo 定制以及 PaaS 接口调用所需的 AgentKey 获取等关键操作指南。

## 功能概览

全妙"更多"模块提供以下核心扩展能力：

| 功能 | 说明 |
|------|------|
| 服务关联角色（SLR） | 管理全妙访问 OSS、IMS 等云服务的 RAM 角色权限 |
| 妙笔写作信源对接 | 通过 API 或文件上传为妙笔引入外部写作素材 |
| 妙搜 API 数据源 | 将第三方搜索 API 集成为妙搜的数据源 |
| iframe 嵌入方案 | 将全妙 SaaS 页面嵌入企业内部系统（OA/CRM/门户） |
| Logo 定制 | 自定义登录页和菜单栏 Logo，保持企业视觉统一 |
| OSS 云存储设置 | 将业务数据存储到客户自有 OSS Bucket |
| AgentKey 获取 | 获取调用全妙 PaaS 接口所需的业务空间标识 |

详细目录参见 [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md)。

## 第三方数据源对接

### 妙搜 API 数据源

当客户已有自建搜索引擎或 RAG 链路时，可通过 JSON 格式的 API 定义将其集成为妙搜数据源，结合大模型实现智能搜索生成。完整配置规范参见 [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md)。

**请求配置（searchSourceRequestConfig）关键参数：**

| 参数 | 说明 |
|------|------|
| `url` | 第三方 API 地址，要求公网可直接访问 |
| `method` | 支持 `GET` / `POST` |
| `connectTimeout` / `socketTimeout` | 超时时间（毫秒），建议 ≤ 6000 |
| `headers` | 支持自定义 Header（含鉴权信息） |
| `params` | 请求参数列表，支持内置变量：`${query}`、`${current}`、`${size}`、`${includeContent}`、`${startTime}`、`${endTime}` |
| `pathParamsEnable` | `true` 时参数拼入 URL path，默认 `false`（body JSON 方式） |

**响应解析（searchSourceResponseConfig）** 使用 `jqNodes` 将第三方响应映射为标准格式，标准字段包括：`total`、`data[]`（含 `title`、`content`、`url`、`summary`、`score`、`docUuid`、`pubTime`、`source`、`tag`）。解析支持三级嵌套，类型支持 `string`、`number`、`list`、`object`。

### 妙笔写作信源对接

妙笔支持两种信源接入方式：

1. **API 对接**：先调用 `createDataset`（datasetType 设为 `ThirdSearch`）创建数据源，再调用 `updateDataset` 写入搜索 API 配置（格式与妙搜一致）。
2. **文件上传**：适用于无现成搜索引擎的场景，需开通妙搜服务构建向量索引。

详见 [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md)。

## iframe 嵌入集成

将全妙嵌入企业内部系统的核心流程：

1. **创建 RAM 子账号**：主账号创建子账号并获取 AK/SK，授予 `AliyunSTSAssumeRoleAccess` + `AliyunAiMiaoBiFullAccess`。
2. **创建 RAM 角色**：赋予相同权限策略，并在百炼控制台权限管理中添加该角色。
3. **生成免登地址**：服务端依次调用 AssumeRole → GetSigninToken（**必须传 `TicketType=mini`**）→ 拼接 federation Login URL。
4. **嵌入 iframe**：在内部系统中嵌入服务端中转链接。

> **注意**：免登地址中 Destination 的域名必须使用 `aimiaobi4service.console.aliyun.com`（非默认的 `aimiaobi.console.aliyun.com`）。通过 `RoleSessionName` 区分不同用户实现数据隔离。

完整步骤参见 [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md)。

## OSS 云存储配置

启用客户自有 OSS 存储可满足安全合规、资源可控和成本优化需求。配置流程：

1. **准备 OSS 资源**：开通 OSS → 创建 Bucket（推荐 `cn-beijing`）→ 手动创建 `/aimiaobi` 根目录 → 配置 CORS（Origin 设为 `https://aimiaobi.console.aliyun.com`，Methods 全选）。
2. **授权与绑定**：在妙搜控制台完成 RAM 角色授权 → 填写 Endpoint 和 Bucket 名称 → 系统自动验证连通性。

**关键限制：**
- 全妙仅能访问 `/aimiaobi/` 及其子路径（最小权限原则）
- 新增文件直传 OSS，全妙仅存元数据
- 控制台删除文档时同步删除 OSS 文件，**不可逆**
- 存在有效订单时禁止自行删除 SLR 角色，需联系产研支持

> **注意**：妙搜默认使用自有存储，OSS 为可选增强能力。CORS 未配置会导致控制台预览/上传失败。

## 服务关联角色（SLR）

全妙依赖两个 SLR 访问其他云服务：

| 角色名 | 用途 | 删除影响 |
|--------|------|----------|
| `AliyunServiceRoleForAIMiaoBiAccessingOss` | 访问 OSS 素材库存储 | 无法新增/访问已存储的素材文件 |
| `AliyunServiceRoleForAiMiaoBiAccessingIMS` | 访问 IMS 多模态索引 | 无法新增/访问数据集多模态索引数据 |

RAM 子账号无法自动创建 SLR 时，需为其添加 `ram:CreateServiceLinkedRole` 权限策略。

## AgentKey 获取

AgentKey 用于指定全妙应用对应的业务空间，是调用全妙 PaaS 接口的必要标识。获取方式：进入对应产品的 SaaS 页面（妙笔/妙策或妙搜），鼠标悬浮至右上角账号头像即可显示 AgentKey。

## Logo 定制

支持定制登录页和菜单栏 Logo：
- **菜单栏**：无产品切换按钮时容器宽 190px × 高 32px；有切换按钮时宽 140px × 高 32px
- **标签页 favicon**：32×32px，仅私有化部署支持修改
- **设计规范**：背景透明、图文一体，建议提供 2 倍图

定制后通过 iframe 嵌入方案部署生效。

## 来源文档

- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)


