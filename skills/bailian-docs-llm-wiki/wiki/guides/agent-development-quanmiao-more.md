# agent development quanmiao more

本页汇总百炼应用广场「全妙」（妙笔 / 妙搜 / 妙策）在 Agent 开发中的扩展对接能力，包括第三方数据源接入、iframe 免登嵌入、Logo 定制、自有 OSS 存储绑定，以及调用接口所需的 AgentKey 与服务关联角色（SLR）权限。内容对应原始文档目录 [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md)，面向需要把全妙能力集成进自有系统的开发者。

## 能力总览

| 能力 | 用途 | 关键依赖 |
| --- | --- | --- |
| 妙笔写作信源对接 | 为写作提供素材来源（API 或本地上传） | 数据源创建/修改接口、妙搜服务 |
| 妙搜 API 数据源 | 把三方搜索/RAG 接口注册为妙搜数据源 | 公网可访问的 JSON HTTP 接口 |
| iframe 嵌入 | 将全妙 SaaS 嵌入 OA/CRM/门户 | RAM 子账号 + RAM 角色 + STS 免登 |
| Logo 定制 | 登录页/菜单栏品牌替换 | iframe 嵌入方案 |
| OSS 设置 | 文件落到客户自有 Bucket | SLR 授权 + CORS + `/aimiaobi` 目录 |
| AgentKey | 历史接口中标识业务空间 | 全妙 SaaS 控制台 |

## 数据源接入

### 两种信源方式

据 [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md)：

- **API 对接**：客户已有搜索引擎或 RAG 链路，直接注册为数据源。
  1. `POST http://${host}/api/privateDataset/createDataset`，`datasetType` 取 `ThirdSearch`；
  2. `POST http://${host}/api/privateDataset/updateDataset`，在 `datasetConfig.searchSourceConfigs` 中填入请求/响应解析配置。
- **本地上传**：客户仅有原始数据，需开通妙搜服务，由妙搜构建向量索引；对接接口为「数据源-创建」与「妙搜-智能搜索（RunSearchGeneration）」。此路径涉及妙搜计费。

### 请求配置 searchSourceRequestConfig

完整字段与样例见 [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md)。

| 字段 | 说明 |
| --- | --- |
| `url` | 三方接口地址，**要求公网可直接访问** |
| `method` | 仅支持 `GET` / `POST` |
| `headers` | 可加 `Content-Type` 及自定义鉴权/身份字段（Key-Value，服务端自动解析） |
| `connectTimeout` / `socketTimeout` | 毫秒，建议 ≤ 6000 |
| `pathParamsEnable` | 默认 `false`（参数走 body JSON）；`true` 时参数拼在 URL path |
| `params` | 参数定义：`name`、`value`、`valueType`、`valueFormat` |
| `body` | 请求体模板，用 `${变量名}` 取内置变量或 `params` 中定义的变量 |

内置变量：`query`（搜索词）、`current`（当前页）、`size`（每页大小）、`includeContent`（是否含正文，建议返回正文）、`startTime`、`endTime`。

`valueType` 支持 `string`（默认）/ `number` / `boolean` / `time`；`valueType=time` 时 `valueFormat` 可取 `yyyy-MM-dd`、`yyyy-MM-dd HH:mm:ss`、`longTime`、`longTimeMillis`。

> **注意**：原文参数表中字段名写作 `valueForma`，而所有配置样例均使用 `valueFormat`，实现时请以 `valueFormat` 为准。样例中的 3000ms 超时与「建议 6000 内」并不冲突，但请勿超过建议上限。

### 响应解析 searchSourceResponseConfig

通过 `jqNodes` 把三方响应映射为标准结构（最多三级嵌套）：

```json
{
  "total": 100,
  "data": [{
    "url": "http://xxx", "summary": "xxx", "score": 1,
    "docUuid": "xxx", "pubTime": "2024-12-10 15:43:44",
    "source": "xxx", "tag": "xxx", "title": "xxx", "content": "xxx"
  }]
}
```

`jqNodes` 字段：`path`（源 JSON 路径，`.` 表示当前对象）、`type`（`string`/`number`/`list`/`object`）、`key`（映射到标准字段名）、`jqNodes`（子节点）。`extendInfo` 可用 `path: "."` + 子节点方式透传扩展字段。

## iframe 嵌入与免登

参见 [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md)。

1. 主账号创建 **一个** RAM 子账号并生成 AK/SK；不同终端用户的数据隔离通过 `AssumeRole` 的 `RoleSessionName` 区分。
2. 子账号授权：`AliyunSTSAssumeRoleAccess`、`AliyunAiMiaoBiFullAccess`。
3. 主账号创建 **一个** RAM 角色，赋予同样两个权限。
4. 百炼控制台「权限管理 → 添加用户」，类型选 **RAM 角色**，选中该角色（授权对象必须是角色，不是子账号）。
5. 服务端提供中转链接（如 `https://xx.com/aimiaobi`）：校验自有系统登录态 → `AssumeRole` 拿临时 AK/SK/SecurityToken → `GetSigninToken`（**必须传 `TicketType=mini`**）→ 拼接 federation 地址并 301 重定向。
6. 前端 iframe 直接嵌入该中转链接。

免登地址参数（均为 String，需 URLEncode）：

| 参数 | 值/说明 |
| --- | --- |
| `Action` | `Login` |
| `LoginUrl` | 自有系统中转登录地址，Session 失效后回跳 |
| `Destination` | 目标全妙地址，必须为阿里云官网域名；host 需由 `aimiaobi.console.aliyun.com` 改为 `aimiaobi4service.console.aliyun.com` |
| `SigninToken` | `GetSigninToken` 返回的临时令牌 |

视觉定制可在 `https://aimiaobi.console.aliyun.com/#/iframeConfig` 生成调试。

## Logo 定制

规范见 [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md)：

- 可定制位置：登录页、菜单栏；标签页 favicon **仅私有化部署可改**（32×32px，透明背景）。
- 菜单 Logo 容器：无产品切换按钮时 190×32px；对接多产品（妙笔/妙搜/妙策）出现切换按钮时 140×32px。要求水平左对齐、垂直居中、高度铺满。
- 设计规范：背景透明、图文一体，宽高比参照容器，建议 2 倍图。
- 部署：设计完成后通过 iframe 嵌入方案生成专属公有云链接落地。

## 自有 OSS 存储

详见 [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md)。妙搜默认使用自有存储，绑定 OSS 为可选增强。

**准备资源**
1. 开通 OSS，创建或复用 Bucket（推荐 `cn-beijing`）。
2. **必须**手动创建根目录 `/aimiaobi`（全妙仅被授予该前缀读写权限）。
3. **必须**配置 CORS，否则控制台预览/上传失败：Origin = `https://aimiaobi.console.aliyun.com`（含协议），Methods = `GET, PUT, POST, DELETE, HEAD`，Headers = `*`。

**授权与绑定**（妙搜控制台 → 配置 → 云存储设置）
- 点「授权」完成 RAM 角色绑定；此时文件仍写入全妙自有存储。
- 填写 `Endpoint`（如 `oss-cn-shanghai.aliyuncs.com`）与 Bucket 名称并保存，系统会向 `/aimiaobi` 上传测试文件校验，显示「验证通过」即连通性、权限、CORS 均正常。

**行为约定**
- 上传：新文件直传 `/aimiaobi/`，全妙仅存元数据，不占全妙存储配额。
- 删除：控制台删除文档/数据集会**同步强一致删除** OSS 文件，不可逆。
- 下载/预览：后端代理跳转或生成 OSS 临时 STS 签名 URL。
- 隔离：无法列出或改动 `/aimiaobi/` 之外的路径。

> **注意**：文档推荐 Bucket 地域为 `cn-beijing`，但 Endpoint 示例给的是 `oss-cn-shanghai.aliyuncs.com`；Endpoint 必须与实际 Bucket 地域一致，勿直接照抄。另外 CORS 白名单仅列出 `aimiaobi.console.aliyun.com`，而 iframe 嵌入场景的域名为 `aimiaobi4service.console.aliyun.com`，若嵌入后出现上传/预览跨域失败，需相应补充 Origin。

## 权限与服务关联角色（SLR）

见 [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md)。

| 角色名 | 用途 | 权限边界 |
| --- | --- | --- |
| `AliyunServiceRoleForAIMiaoBiAccessingOss` | 素材库等存储功能访问 OSS | `oss:ListBuckets` 全局；读写/删除仅限 `acs:oss:*:*:*/aimiaobi/*` |
| `AliyunServiceRoleForAiMiaoBiAccessingIMS` | 数据集管理等多模态能力访问 IMS | `ice:*SearchLib` / `*SearchIndex` / `SearchMedia*` 等，Resource `*` |

删除影响：删除 OSS 角色后无法新增/访问已存于 OSS 的素材文件；删除 IMS 角色后无法新增/访问数据集的多模态索引数据。

RAM 用户无法自动创建 SLR 时，需授予 `ram:CreateServiceLinkedRole`，Resource 为 `acs:ram:*:主账号ID:role/*`，Condition 限定 `ram:ServiceName`（OSS 为 `oss-access-aimiaobi.sfm.aliyuncs.com`，IMS 为 `ims.quanmiao.aliyuncs.com`）。

> **注意**：SLR 文档仅说明「删除后的影响」，而 OSS 设置指南明确要求**存在有效订单时禁止自行删除 RAM 角色**，需先联系产研打标（钉钉群 166725003249，注明【OSS解绑】+ aliUid + 原因）。以 OSS 指南的约束为准，避免影响历史数据。

## AgentKey

据 [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md)，`AgentKey` 用于指定百炼应用广场中「全妙」应用对应的业务空间，实现该空间下资源的精准访问。

获取步骤：开通对应产品 → 进入全妙 SaaS 页面（妙笔/妙策 `product_code=g_broadscope_media`，妙搜 `product_code=g_broadscope_search`）→ 鼠标悬浮账号处即可读取 AgentKey。

> **注意**：原文将 AgentKey 描述为「全妙**历史接口**中的关键标识字段」，新接口未必需要该参数，集成前请确认目标接口的实际入参定义。

## 限制与注意事项汇总

- 三方搜索接口必须公网可访问，仅支持 GET/POST 与 JSON 格式定义；超时建议 ≤ 6000ms。
- 响应映射最多三级 `jqNodes`；建议接口默认返回正文（`includeContent`），否则生成质量受限。
- 本地上传信源路径需单独开通妙搜并计费。
- iframe 免登：`GetSigninToken` 必须 `TicketType=mini`；`Destination` 必须使用 `aimiaobi4service.console.aliyun.com` 域名；用户隔离依赖 `RoleSessionName`，不要为每个用户新建子账号。
- OSS：`/aimiaobi` 目录与 CORS 两项缺一不可；删除操作会连带删除 OSS 真实文件。
- 标签页 Logo 仅私有化部署可改；公有云 Logo 定制统一走 iframe 方案。

## 来源文档

- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)


