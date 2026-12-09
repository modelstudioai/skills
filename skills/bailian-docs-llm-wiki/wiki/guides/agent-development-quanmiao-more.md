# agent development quanmiao more

全妙（QuanMiao）是阿里云百炼平台提供的 AI 应用解决方案套件，包含妙笔（写作）、妙搜（搜索）、妙策等产品。本文汇总全妙开发中的辅助配置能力，涵盖数据源对接、云存储设置、iframe 嵌入、Logo 定制及 AgentKey 获取等关键操作指南，帮助开发者快速完成系统集成与定制化部署。

## 功能概览

全妙"更多"模块提供以下开发与运维支撑能力：

| 功能 | 说明 |
|------|------|
| 服务关联角色（SLR） | 管理全妙访问 OSS、IMS 等云服务的 RAM 角色权限 |
| 妙笔写作信源对接 | 通过 API 或文件上传为妙笔引入写作素材数据源 |
| 妙搜 API 数据源引入 | 将第三方搜索 API 集成为妙搜的数据源 |
| iframe 嵌入方案 | 将全妙 SaaS 产品嵌入企业内部系统（OA/CRM/门户） |
| Logo 定制 | 自定义登录页和菜单栏 Logo，保持企业视觉统一 |
| 云存储（OSS）设置 | 将全妙文件存储指向客户自有 OSS Bucket |
| PaaS AgentKey 获取 | 获取调用全妙接口所需的业务空间标识 |

详细目录参见 [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md)。

## 数据源对接

### 妙搜：通过 API 引入数据源

当客户已有搜索引擎或 RAG 链路时，可通过 JSON 格式的 API 定义将第三方搜索接口集成为妙搜数据源，结合大模型能力实现智能搜索生成。

**请求配置（searchSourceRequestConfig）关键参数：**

| 参数 | 说明 |
|------|------|
| `url` | 第三方 API 地址，需公网可访问 |
| `method` | 支持 `GET` / `POST` |
| `connectTimeout` / `socketTimeout` | 超时时间（毫秒），建议 ≤ 6000 |
| `headers` | HTTP 请求头，支持自定义鉴权字段 |
| `params` | 请求参数列表，支持内置变量：`${query}`、`${current}`、`${size}`、`${includeContent}`、`${startTime}`、`${endTime}` |
| `pathParamsEnable` | 默认 `false`；为 `true` 时参数通过 URL path 传递 |
| `body` | POST 请求体，支持 `${变量名}` 引用 params 中定义的变量 |

**响应解析配置（searchSourceResponseConfig）：**

通过 `jqNodes` 将第三方响应映射为标准格式，标准字段包括 `total`、`data`（含 `title`、`url`、`content`、`summary`、`score`、`docUuid`、`pubTime`、`source`、`tag`）。解析支持三级嵌套，节点类型有 `string`、`number`、`list`、`object`。

完整配置样例与参数说明参见 [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md)。

### 妙笔：写作信源对接

妙笔支持两种信源接入方式：

1. **API 对接**：适用于已有搜索引擎/RAG 链路的场景。操作步骤：
   - 调用 `createDataset` 接口创建数据源（`datasetType: "ThirdSearch"`）
   - 调用 `updateDataset` 接口配置 `searchSourceConfigs`（结构与妙搜 API 数据源一致）

2. **文件上传**：适用于仅有原始数据的场景，需开通妙搜服务以构建向量索引。

> **注意**：API 对接的请求/响应配置结构与妙搜完全相同，具体参数含义复用妙搜文档定义。

详见 [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md)。

## 云存储（OSS）设置

全妙默认使用自有存储，启用客户 OSS 为可选增强能力，适用于安全合规、资源可控、成本优化等场景。

### 配置流程

1. **准备 OSS 资源**：
   - 开通 OSS 服务，创建或复用 Bucket（推荐地域 `cn-beijing`）
   - 在 Bucket 内创建 `/aimiaobi` 根目录（**必须**，全妙仅拥有该前缀下的读写权限）
   - 配置 CORS：Origin 设为 `https://aimiaobi.console.aliyun.com`，Methods 全选，Headers 设为 `*`

2. **控制台授权与绑定**：
   - 进入妙搜控制台 → 配置 → 云存储设置
   - 点击"授权"完成 RAM 角色绑定
   - 填写 Endpoint 和 Bucket 名称并保存，系统自动验证连通性

### 关键限制

- 新增文件直传 OSS `/aimiaobi/` 下，全妙仅存元数据
- 删除操作强一致性同步删除 OSS 文件，**不可逆**
- 全妙无法访问 `/aimiaobi/` 以外的路径（最小权限设计）
- 存在有效订单时**禁止自行删除 RAM 角色**，需联系产研支持处理

详见 [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md)。

## iframe 嵌入方案

将全妙 SaaS 产品以 iframe 形式嵌入企业内部系统的核心步骤：

1. **创建 RAM 子账号**：申请 AK/SK，授予 `AliyunSTSAssumeRoleAccess` + `AliyunAiMiaoBiFullAccess` 权限
2. **创建 RAM 角色**：赋予相同权限策略
3. **百炼控制台确认角色**：权限管理 → 添加用户 → 类型选"RAM 角色"
4. **服务端生成免登地址**：
   - 调用 `AssumeRole` 获取临时凭证（通过 `RoleSessionName` 区分用户实现数据隔离）
   - 调用 `GetSigninToken`（**必须传入 `TicketType=mini`**）
   - 拼接免登 URL：`https://signin.aliyun.com/federation?Action=Login&LoginUrl=XXX&Destination=XXX&SigninToken=XXX`
5. **前端嵌入**：iframe src 指向服务端中转链接

> **注意**：Destination 参数中需将域名 `aimiaobi.console.aliyun.com` 替换为 `aimiaobi4service.console.aliyun.com`。

## Logo 定制规范

| 位置 | 容器尺寸 | 备注 |
|------|----------|------|
| 菜单栏（无产品切换） | 190 × 32 px | — |
| 菜单栏（有产品切换） | 140 × 32 px | 多产品对接时出现切换按钮 |
| 标签页 favicon | 32 × 32 px | 仅私有化部署支持 |

设计要求：背景透明、图文一体、水平左对齐垂直居中、2 倍图最优。部署通过 iframe 嵌入方案的定制配置页面完成。

## AgentKey 获取

AgentKey 是全妙历史接口中标识业务空间的关键字段。获取方式：

1. 开通所需全妙产品
2. 进入对应 SaaS 控制台页面
3. 鼠标悬浮至右上角账号头像即可获取

## 服务关联角色

全妙依赖两个 SLR 访问外部云服务：

| 角色 | 用途 | 删除影响 |
|------|------|----------|
| `AliyunServiceRoleForAIMiaoBiAccessingOss` | 访问客户 OSS 中 `/aimiaobi/*` 路径的文件 | 无法新增和访问素材库等 OSS 存储数据 |
| `AliyunServiceRoleForAiMiaoBiAccessingIMS` | 访问 IMS 智能媒体服务（多模态索引） | 无法新增和访问数据集多模态索引数据 |

RAM 子账号若无法自动创建 SLR，需主账号为其添加 `ram:CreateServiceLinkedRole` 权限并指定对应 ServiceName 条件。

## 来源文档

- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)


