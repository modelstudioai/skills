# agent development quanmiao more

本页汇总全妙（QuanMiao）解决方案在百炼应用广场中的扩展配置能力，涵盖服务关联角色、数据源对接、iframe 嵌入、Logo 定制、OSS 存储及 AgentKey 获取等开发者常用操作。这些功能为全妙 SaaS/PaaS 产品的集成与定制化部署提供支撑，适用于需要将全妙能力嵌入企业内部系统或对接自有数据源的场景。

---

## 功能总览

全妙"更多"模块包含以下子功能，详见 [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md)：

| 功能 | 说明 |
|------|------|
| 服务关联角色（SLR） | 管理全妙访问 OSS、IMS 等云服务的 RAM 角色 |
| 妙笔写作信源对接 | 通过 API 或本地上传方式为妙笔提供写作素材 |
| 妙搜 API 数据源引入 | 将第三方搜索 API 集成为妙搜数据源 |
| iframe 嵌入方案 | 将全妙 SaaS 页面嵌入企业 OA/CRM/门户等内部系统 |
| Logo 定制 | 登录页和菜单栏的企业 Logo 替换 |
| OSS 云存储设置 | 将文件存储指向客户自有 OSS Bucket |
| AgentKey 获取 | 获取调用全妙 PaaS 接口所需的业务空间标识 |

---

## 服务关联角色（SLR）

全妙通过阿里云服务关联角色获取对其他云服务的访问权限。当前涉及两个 SLR，详见 [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md)：

| 角色名 | 用途 | 删除影响 |
|--------|------|----------|
| `AliyunServiceRoleForAIMiaoBiAccessingOss` | 访问 OSS 中的素材库文件 | 无法新增和访问已存储到 OSS 的素材 |
| `AliyunServiceRoleForAiMiaoBiAccessingIMS` | 访问 IMS 的多模态索引数据 | 无法新增和访问数据集下的多模态索引 |

**关键权限范围：**
- OSS 角色仅对 `*/aimiaobi/*` 路径有读写权限（最小权限原则）。
- IMS 角色拥有搜索库创建/查询/删除、媒体索引管理等权限。

**RAM 子账号无法自动创建 SLR 时**，需为主账号添加 `ram:CreateServiceLinkedRole` 权限策略，并指定 `ram:ServiceName` 条件为 `oss-access-aimiaobi.sfm.aliyuncs.com`。

---

## 数据源对接

### 妙笔写作信源

支持两种对接方式，详见 [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md)：

1. **API 对接**：客户已有搜索引擎或 RAG 链路，通过创建数据源（`datasetType: "ThirdSearch"`）+ 修改数据源配置完成接入。
2. **本地上传**：客户仅有原始数据，需开通妙搜服务，上传文件后由妙搜构建向量索引。

### 妙搜 API 数据源配置

通过 JSON 格式定义第三方搜索 API 的请求和响应映射，详见 [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md)。

#### 请求配置（searchSourceRequestConfig）

| 参数 | 说明 |
|------|------|
| `url` | 第三方 API 地址，**必须公网可访问** |
| `method` | 支持 `GET` / `POST` |
| `connectTimeout` / `socketTimeout` | 超时时间（毫秒），建议 ≤ 6000 |
| `headers` | 支持自定义 Header（含鉴权信息） |
| `params` | 请求参数，支持内置变量：`${query}`、`${current}`、`${size}`、`${includeContent}`、`${startTime}`、`${endTime}` |
| `body` | POST 请求体，支持 `${变量名}` 插值 |
| `pathParamsEnable` | `true` 时参数拼入 URL path，默认 `false`（JSON body） |

**参数类型（valueType）**：`string`（默认）、`number`、`boolean`、`time`。时间格式支持 `yyyy-MM-dd`、`yyyy-MM-dd HH:mm:ss`、`longTime`、`longTimeMillis`。

#### 响应解析配置（searchSourceResponseConfig）

通过 `jqNodes` 将第三方响应映射为标准格式，支持三级嵌套：

```json
{
  "total": 100,
  "data": [{
    "url": "...", "summary": "...", "score": 1,
    "docUuid": "...", "pubTime": "...", "source": "...",
    "tag": "...", "title": "...", "content": "..."
  }]
}
```

每个 jqNode 包含 `path`（JSON 路径）、`type`（string/number/list/object）、`key`（映射字段名）、`jqNodes`（子节点）。

---

## iframe 嵌入方案

将全妙 SaaS 嵌入企业内部系统的完整流程，详见 [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md)：

### 接入步骤

1. **创建 RAM 子账号**：主账号创建子账号并获取 AK/SK，仅需一个子账号。
2. **子账号授权**：添加 `AliyunSTSAssumeRoleAccess` + `AliyunAiMiaoBiFullAccess`。
3. **创建 RAM 角色**：主账号创建角色并赋予相同权限，仅需一个角色。
4. **百炼控制台确认**：在权限管理中添加该 RAM 角色。
5. **生成免登地址**：
   - 调用 `AssumeRole` 获取临时凭证，通过 `RoleSessionName` 区分用户（数据隔离）。
   - 调用 `GetSigninToken` 生成 SigninToken。**必须传入 `TicketType=mini`**。
   - 拼接免登 URL：`https://signin.aliyun.com/federation?Action=Login&LoginUrl=XXX&Destination=XXX&SigninToken=XXX`
6. **嵌入 iframe**：在企业页面中嵌入服务端中转链接。

> **注意**：Destination 参数中的域名必须将 `aimiaobi.console.aliyun.com` 替换为 `aimiaobi4service.console.aliyun.com`，否则嵌入将无法正常工作。

### 免登 URL 参数

| 参数 | 说明 |
|------|------|
| `Action` | 固定值 `Login` |
| `LoginUrl` | 登录失效时的重定向地址（需 URLEncode） |
| `Destination` | 登录成功后跳转的全妙目标地址（需 URLEncode） |
| `SigninToken` | 通过 GetSigninToken 获取的临时令牌 |

---

## Logo 定制

支持在登录页和菜单栏替换企业 Logo，详见 [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md)。

### 尺寸规范

| 位置 | 容器尺寸 | 备注 |
|------|----------|------|
| 菜单栏（无产品切换） | 190 × 32 px | — |
| 菜单栏（有产品切换） | 140 × 32 px | 对接妙笔/妙搜/妙策多产品时 |
| 标签页 favicon | 32 × 32 px | 仅私有化部署支持 |

**设计要求**：背景透明、图文一体、水平左对齐垂直居中、高度铺满容器，推荐 2 倍图。

**部署方式**：通过 iframe 嵌入方案完成 Logo 定制部署，系统生成专属公有云 iframe 访问链接。

---

## OSS 云存储设置

将全妙文件存储指向客户自有 OSS Bucket，详见 [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md)。

### 配置流程

1. **准备 OSS 资源**：
   - 开通 OSS 服务，创建 Bucket（推荐 `cn-beijing`）。
   - **必须**手动创建 `/aimiaobi` 根目录。
   - **必须**配置 CORS：Origin 设为 `https://aimiaobi.console.aliyun.com`，Methods 全选，Headers 设为 `*`。

2. **妙搜控制台授权与绑定**：
   - 点击"授权"完成 RAM 角色绑定。
   - 填写 Endpoint 和 Bucket 名称并保存，系统自动验证连通性。

### 关键行为

| 行为 | 说明 |
|------|------|
| 文件上传 | 直传 OSS `/aimiaobi/` 下，全妙仅存元数据 |
| 文件删除 | 强一致性同步删除 OSS 文件，**不可逆** |
| 目录隔离 | 仅能访问 `/aimiaobi/` 及其子路径 |

> **注意**：存在有效订单时，**禁止自行删除** `AliyunServiceRoleForAIMiaoBiAccessingOss` 角色，需联系全妙产研支持（钉钉群号 166725003249）处理，否则会影响历史数据访问。

---

## AgentKey 获取

AgentKey 是全妙历史接口中标识业务空间的关键字段，用于精准访问百炼应用广场中"全妙"应用对应空间的资源。详见 [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md)。

**获取步骤**：
1. 开通所需全妙产品。
2. 进入对应 SaaS 页面：
   - 妙笔/妙策：`https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_media&from=bailian#/audit`
   - 妙搜：`https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_search#/search_copilot_reference`
3. 鼠标悬浮至右上角账号头像，即可看到 AgentKey。

---

## 限制与注意事项

- **API 数据源 URL 必须公网可达**，内网地址无法使用。
- **超时建议 ≤ 6000ms**（connectTimeout 和 socketTimeout），过长会影响用户体验。
- **OSS 的 `/aimiaobi` 目录必须预先创建**，否则授权验证将失败。
- **CORS 未配置会导致控制台预览/上传失败**，这是最常见的配置遗漏。
- **iframe 嵌入的 GetSigninToken 必须传 `TicketType=mini`**，否则免登流程异常。
- **妙搜默认使用自有存储**，OSS 为可选增强能力，启用后才切换到客户 Bucket。
- **删除 SLR 角色前务必评估影响**，尤其是存在有效订单时须走产研流程。

## 来源文档

- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)


