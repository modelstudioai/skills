# agent development quanmiao more

全妙（QuanMiao）是百炼平台应用广场中的 AI 内容生产解决方案，包含妙笔（写作）、妙搜（搜索）、妙策等产品。本页面汇总全妙在 Agent 开发场景下的扩展集成能力，涵盖第三方数据源对接、iframe 嵌入、OSS 云存储配置、Logo 定制及服务关联角色管理等开发者常用操作。

## 核心功能概览

| 功能模块 | 说明 |
|---------|------|
| API 数据源引入 | 将客户自有搜索 API 接入妙搜/妙笔，作为信源使用 |
| iframe 嵌入 | 将全妙 SaaS 产品嵌入企业内部系统（OA、CRM 等） |
| OSS 云存储 | 将文件存储指向客户自有 OSS Bucket，满足安全合规需求 |
| Logo 定制 | 自定义登录页和菜单栏 Logo，保持企业视觉统一 |
| PaaS AgentKey | 获取调用全妙历史接口所需的业务空间标识 |
| 服务关联角色（SLR） | 管理全妙访问 OSS、IMS 等云服务的 RAM 角色 |

## API 数据源对接

### 妙搜数据集管理

当客户已有搜索引擎或 RAG 链路时，可通过 JSON 格式的 API 定义将其集成为妙搜的数据源，结合大模型实现智能搜索生成。详细配置参见 [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md)。

**请求配置关键参数（`searchSourceRequestConfig`）：**

| 参数 | 说明 |
|------|------|
| `url` | 三方搜索 API 地址，需公网可访问 |
| `method` | 支持 `GET` / `POST` |
| `connectTimeout` / `socketTimeout` | 超时时间（毫秒），建议 ≤ 6000 |
| `params` | 请求参数列表，支持内置变量：`${query}`、`${current}`、`${size}`、`${includeContent}`、`${startTime}`、`${endTime}` |
| `headers` | 支持自定义鉴权字段 |
| `pathParamsEnable` | `true` 时参数拼入 URL path，默认 `false`（body JSON） |

**响应解析（`searchSourceResponseConfig`）：** 通过 `jqNodes` 将三方响应映射为标准格式，标准字段包括 `total`、`data[].title`、`data[].content`、`data[].url`、`data[].score` 等，支持最多三级嵌套。

### 妙笔写作信源对接

妙笔支持两种信源接入方式，详见 [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md)：

1. **API 对接**：先调用 `createDataset`（`datasetType: "ThirdSearch"`）创建数据源，再调用 `updateDataset` 写入与妙搜相同的 `searchSourceConfigs` 配置。
2. **文件上传**：无现成搜索引擎时，将原始数据上传至妙搜构建向量索引，需开通妙搜服务。

## iframe 嵌入方案

适用于将全妙嵌入企业内部系统的场景，完整流程参见 [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md)。

**接入步骤摘要：**

1. 主账号创建 RAM 子账号，获取 AK/SK
2. 子账号授权 `AliyunSTSAssumeRoleAccess` + `AliyunAiMiaoBiFullAccess`
3. 主账号创建 RAM 角色并赋予相同权限
4. 百炼控制台「权限管理」中添加该 RAM 角色
5. 服务端生成免登地址：
   - 调用 `AssumeRole` 获取临时凭证（通过 `RoleSessionName` 隔离用户数据）
   - 调用 `GetSigninToken`（**必须传入 `TicketType=mini`**）
   - 拼接免登 URL：`https://signin.aliyun.com/federation?Action=Login&LoginUrl=...&Destination=...&SigninToken=...`
6. 前端 iframe 嵌入服务端中转链接

> **注意**：免登地址中 Destination 的域名需将 `aimiaobi.console.aliyun.com` 替换为 `aimiaobi4service.console.aliyun.com`。

## OSS 云存储配置

全妙默认使用自有存储，启用客户 OSS 为可选增强能力。配置流程参见 [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md)。

**配置要点：**

1. 创建 Bucket（推荐 `cn-beijing`），手动创建 `/aimiaobi` 根目录
2. 配置 CORS：Origin 设为 `https://aimiaobi.console.aliyun.com`，Methods 全选
3. 妙搜控制台完成 RAM 角色授权 → 填写 Endpoint 和 Bucket 名称 → 保存验证

**关键限制：**

- 全妙仅能读写 `/aimiaobi/` 及其子路径，无法访问 Bucket 其他目录
- 控制台删除文档时会同步删除 OSS 对应文件，**不可逆**
- 存在有效订单时禁止自行删除 SLR 角色，需联系产研支持

## Logo 定制

支持登录页和菜单栏 Logo 替换，规范如下：

| 位置 | 容器尺寸 | 要求 |
|------|----------|------|
| 菜单栏（无产品切换） | 190×32 px | 水平左对齐，垂直居中，高度铺满 |
| 菜单栏（有产品切换） | 140×32 px | 同上 |
| 标签页 favicon | 32×32 px | 仅私有化部署支持 |

设计规范：背景透明、图文一体、建议提供 2 倍图。部署通过 iframe 嵌入方案的定制配置页完成。

## AgentKey 获取

AgentKey 用于指定全妙应用对应的业务空间，是调用全妙历史接口的必要参数。

**获取方式：** 进入全妙 SaaS 页面（妙笔/妙策或妙搜），鼠标悬浮至右上角账号头像即可显示 AgentKey。

## 服务关联角色（SLR）

全妙通过自动创建的 SLR 访问其他云服务，详见 [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md)。

| 角色名 | 用途 | 删除影响 |
|--------|------|----------|
| `AliyunServiceRoleForAIMiaoBiAccessingOss` | 访问 OSS 素材库存储 | 无法新增/访问已存储的素材文件 |
| `AliyunServiceRoleForAiMiaoBiAccessingIMS` | 访问 IMS 多模态索引 | 无法新增/访问数据集多模态索引 |

RAM 子账号无法自动创建 SLR 时，需为其添加 `ram:CreateServiceLinkedRole` 权限策略。

## 来源文档

- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)


