# agent development quanmiao more

全妙（QuanMiao）是百炼应用广场中的解决方案产品集，包含妙笔（写作）、妙搜（搜索）、妙策等子产品。本页汇总全妙开发文档中"更多"模块的核心内容，涵盖数据源对接、iframe 嵌入集成、OSS 存储配置、服务关联角色管理及 AgentKey 获取等开发者常用操作指南。

---

## 功能概览

[更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) 模块提供以下能力：

| 功能 | 说明 |
|------|------|
| 妙笔写作信源对接 | 通过 API 或本地上传为妙笔提供写作素材 |
| 妙搜 API 数据源引入 | 将第三方搜索引擎/RAG 链路接入妙搜 |
| iframe 嵌入方案 | 将全妙 SaaS 嵌入企业内部系统（OA、CRM 等） |
| Logo 定制 | 登录页和菜单栏的企业 Logo 替换 |
| OSS 云存储设置 | 将文件存储指向客户自有 OSS Bucket |
| 服务关联角色（SLR） | 管理全妙访问 OSS、IMS 等云资源的 RAM 角色 |
| AgentKey 获取 | 获取调用全妙 PaaS 接口所需的业务空间标识 |

---

## 数据源对接

### 两种对接方式

根据 [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md)，支持以下方式：

1. **API 对接**：客户已有搜索引擎或 RAG 链路，通过配置接口将三方搜索 API 注册为数据源。
2. **本地上传**：客户仅有原始数据，需开通妙搜服务构建向量索引后使用。

### API 对接流程

1. 调用 `createDataset` 接口创建数据源（`datasetType: "ThirdSearch"`）。
2. 调用 `updateDataset` 接口配置请求和响应解析规则。

### 关键参数：searchSourceRequestConfig

参考 [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md)：

| 参数 | 说明 |
|------|------|
| `url` | 三方搜索 API 地址，要求公网可访问 |
| `method` | 支持 GET / POST |
| `connectTimeout` | 连接超时，单位 ms，建议 ≤6000 |
| `socketTimeout` | 请求超时，单位 ms，建议 ≤6000 |
| `headers` | 自定义请求头，支持鉴权信息 |
| `params` | 请求参数列表，支持内置变量 `${query}`、`${current}`、`${size}`、`${includeContent}`、`${startTime}`、`${endTime}` |
| `pathParamsEnable` | 默认 false；true 时参数通过 URL path 传递 |
| `body` | POST 请求体，支持 `${变量名}` 占位符 |

**内置变量 valueType 支持**：`string`、`number`、`boolean`、`time`（time 格式可选 `yyyy-MM-dd`、`yyyy-MM-dd HH:mm:ss`、`longTime`、`longTimeMillis`）。

### 响应解析：searchSourceResponseConfig

通过 `jqNodes` 将三方响应映射为标准结构，支持三级嵌套。标准响应字段包括：`total`、`data[]`（含 `title`、`content`、`summary`、`score`、`docUuid`、`pubTime`、`source`、`tag`、`url`、`extendInfo`）。

---

## iframe 嵌入集成

根据 [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md)，核心步骤如下：

1. **创建 RAM 子账号**：主账号创建子账号并获取 AK/SK，仅需一个子账号。
2. **授权子账号**：添加 `AliyunSTSAssumeRoleAccess` 和 `AliyunAiMiaoBiFullAccess` 权限。
3. **创建 RAM 角色**：主账号创建角色并赋予相同权限。
4. **百炼控制台确认角色**：在权限管理中添加该 RAM 角色。
5. **生成免登地址**：
   - 调用 `AssumeRole` 获取临时凭证，通过 `RoleSessionName` 区分用户实现数据隔离。
   - 调用 `GetSigninToken`（**必须传入 `TicketType=mini`**）。
   - 拼接免登 URL：`https://signin.aliyun.com/federation?Action=Login&LoginUrl=XXX&Destination=XXX&SigninToken=XXX`。
6. **嵌入 iframe**：在内部系统中嵌入服务端中转链接。

> **注意**：Destination 参数中的域名需将 `aimiaobi.console.aliyun.com` 替换为 `aimiaobi4service.console.aliyun.com`。

### Logo 定制

- 登录页 Logo：无特殊容器限制。
- 菜单栏 Logo：无产品切换按钮时宽 190px × 高 32px；有切换按钮时宽 140px × 高 32px。
- 标签页 Logo（仅私有化部署）：32×32px，背景透明。
- 设计规范：背景透明、图文一体，推荐 2 倍图。
- 部署方式：通过 iframe 嵌入方案的定制配置页面完成。

---

## OSS 云存储配置

### 前置条件

1. 开通 OSS 服务，创建 Bucket（推荐地域 `cn-beijing`）。
2. 在 Bucket 内创建 `/aimiaobi` 根目录（**必须**，全妙仅拥有该前缀下的读写权限）。
3. 配置 CORS 规则：
   - Origin：`https://aimiaobi.console.aliyun.com`
   - Methods：`GET, PUT, POST, DELETE, HEAD`
   - Headers：`*`

### 授权与绑定

在妙搜控制台的云存储设置中：
1. 点击"授权"完成 RAM 角色绑定。
2. 填写 Endpoint 和 Bucket 名称并保存，系统自动验证连通性。

### 行为说明

| 行为 | 说明 |
|------|------|
| 文件上传 | 直传 OSS `/aimiaobi/` 下，全妙仅存元数据 |
| 文件删除 | 同步删除 OSS 对应文件，**不可逆** |
| 目录隔离 | 全妙无法访问 `/aimiaobi/` 以外的路径 |

> **注意**：存在有效订单时，禁止自行删除 `AliyunServiceRoleForAIMiaoBiAccessingOss` 角色，需联系产研支持处理。

---

## 服务关联角色（SLR）

全妙依赖两个 SLR 访问外部云资源：

| 角色名 | 用途 | 权限范围 |
|--------|------|----------|
| `AliyunServiceRoleForAIMiaoBiAccessingOss` | 访问 OSS 素材库 | `oss:PutObject/GetObject/DeleteObject` 等，限定 `*/aimiaobi/*` |
| `AliyunServiceRoleForAiMiaoBiAccessingIMS` | 访问 IMS 多模态索引 | `ice:CreateSearchLib/SearchMedia` 等 |

**RAM 子账号无法自动创建 SLR 时**，需为子账号添加 `ram:CreateServiceLinkedRole` 权限，Condition 中指定对应 ServiceName。

---

## AgentKey 获取

AgentKey 用于指定全妙应用对应的业务空间，是调用全妙 PaaS 接口的必要参数。

**获取方式**：进入全妙 SaaS 页面（妙笔/妙策或妙搜），鼠标悬浮至右上角账号头像即可获取。

- 妙笔/妙策入口：`https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_media&from=bailian#/audit`
- 妙搜入口：`https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_search#/search_copilot_reference`

---

## 限制与注意事项

- API 数据源的 URL 必须公网可达，超时建议控制在 6000ms 以内。
- iframe 免登方案中 `GetSigninToken` 必须设置 `TicketType=mini`，否则无法正常工作。
- OSS 的 `/aimiaobi` 目录必须预先手动创建，CORS 必须配置，否则上传/预览失败。
- 删除 SLR 角色会导致全妙无法访问已存储的 OSS 文件或 IMS 多模态索引数据，操作前需评估影响。
- 妙搜默认使用自有存储，OSS 为可选增强能力，启用后新文件直传客户 OSS。

## 来源文档

- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)


