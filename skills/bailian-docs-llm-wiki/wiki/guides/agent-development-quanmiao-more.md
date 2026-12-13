# agent development quanmiao more

本页汇总百炼应用广场「全妙」解决方案（妙笔 / 妙搜 / 妙策）开发文档中「更多」章节的集成能力，包括调用凭证获取、服务关联角色与 OSS 授权、第三方搜索信源对接、iframe 免登嵌入与 Logo 定制。内容面向需要把全妙 SaaS 能力接入自有系统的开发者，聚焦接口参数、配置流程与权限边界。原始索引见 [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md)。

## 功能范围

| 能力 | 用途 | 参考文档 |
| --- | --- | --- |
| AgentKey 获取 | 调用全妙历史接口时指定业务空间 | [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) |
| 服务关联角色（SLR） | 全妙访问 OSS / IMS 的授权与回收 | [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) |
| 第三方搜索 API 数据源 | 把自有搜索/RAG 链路接入妙搜、妙笔 | [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) |
| 写作信源对接 | 妙笔写作素材来源配置 | [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) |
| iframe 嵌入 | 嵌入 OA/CRM/门户，免登 + 视觉定制 | [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) |
| Logo 定制 | 登录页/菜单栏品牌替换 | [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) |
| 自有 OSS 存储 | 数据留存于客户 Bucket | [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) |

> **注意**：本组文档不涉及具体模型清单或模型参数（如 temperature、上下文长度）。妙搜的“智能搜索生成”仅描述为「三方搜索 API + 妙搜大模型能力」，模型选择与计费需查阅妙搜/妙读的产品与计费文档。

## 凭证与权限

### AgentKey

AgentKey 用于指定百炼应用广场中「全妙」应用对应的业务空间，是全妙历史接口的关键标识字段。获取方式：

1. 开通所需全妙产品；
2. 进入对应 SaaS 控制台：
   - 妙笔/妙策：`https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_media&from=bailian#/audit`
   - 妙搜：`https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_search#/search_copilot_reference`
3. 鼠标悬浮至账号处即可读取 AgentKey。

### 服务关联角色

| 角色名 | 依赖云服务 | 典型场景 |
| --- | --- | --- |
| `AliyunServiceRoleForAIMiaoBiAccessingOss` | OSS | 素材库等存储功能 |
| `AliyunServiceRoleForAiMiaoBiAccessingIMS` | IMS（智能媒体服务，`ice:*`） | 数据集多模态索引与检索 |

权限边界要点：

- OSS 角色仅允许 `oss:ListBuckets` 全局列举，读写（`PutObject`/`GetObject`/`DeleteObject`/分片相关）限定在 `acs:oss:*:*:*/aimiaobi/*`。
- IMS 角色授予搜索库/索引创建、媒资入库、`SearchMediaByMultimodal` / `ByFace` / `ByAILabel` / `ByHybrid` 等权限，Resource 为 `*`。
- RAM 子账号无法自动创建 SLR 时，需补充 `ram:CreateServiceLinkedRole` 权限，并在 Condition 中限定 `ram:ServiceName`（OSS 为 `oss-access-aimiaobi.sfm.aliyuncs.com`，IMS 为 `ims.quanmiao.aliyuncs.com`）。

删除影响：删除 OSS 角色后无法新增或访问已存于 OSS 的素材文件；删除 IMS 角色后无法新增或访问数据集的多模态索引数据。

> **注意**：[全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) 描述可直接在 RAM 控制台删除角色，而 [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) 明确要求「存在有效订单时禁止自行删除」，需先联系产研打标。以 OSS 指南的约束为准。

## 数据源与写作信源对接

两种路径，按是否已有检索能力选择：

- **已有搜索引擎 / RAG 链路** → 通过 API 引入数据源（`datasetType: ThirdSearch`）。
- **仅有原始文件** → 上传文件到妙搜构建向量索引，需先开通妙搜服务（涉及妙搜/妙读计费）。

### API 引入流程

1. 创建数据源：`POST http://${host}/api/privateDataset/createDataset`

```json
{
  "datasetName": "f1869e067f104c2897906e1f9cd268",
  "datasetType": "ThirdSearch",
  "datasetDescription": "test_11"
}
```

2. 修改数据源写入检索配置：`POST http://${host}/api/privateDataset/updateDataset`，在 `datasetConfig.searchSourceConfigs[]` 中填入 `searchSourceRequestConfig` 与 `searchSourceResponseConfig`，并携带 `datasetId`、`agentId`、`tenantId`、`searchDatasetEnable` 等字段。
3. 检索生成可调用妙搜「智能搜索」接口（`RunSearchGeneration`）。

### 请求配置 searchSourceRequestConfig

| 字段 | 说明 |
| --- | --- |
| `url` | 三方搜索地址，要求公网可直接访问 |
| `method` | `GET` / `POST` |
| `headers` | 可加 `Content-Type` 与自定义鉴权字段（与标准字段同级，服务端自动解析） |
| `connectTimeout` / `socketTimeout` | 毫秒，建议 ≤ 6000 |
| `pathParamsEnable` | 默认 `false`（body JSON 传参）；`true` 时以 URL path 方式传参 |
| `params` | 参数映射：`name` / `value` / `valueType` / `valueFormat` |
| `body` | 请求体模板，可用 `${变量名}` 取内置变量或 `params` 中定义的变量 |

内置变量：`query`（搜索词）、`current`（当前页）、`size`（每页大小）、`includeContent`（是否返回正文，建议支持）、`startTime`、`endTime`。

`valueType` 支持 `string`（默认）/ `number` / `boolean` / `time`；`time` 时通过格式字段指定 `yyyy-MM-dd`、`yyyy-MM-dd HH:mm:ss`、`longTime`、`longTimeMillis`。

> **注意**：参数说明表中字段写作 `valueForma`，而所有配置样例使用 `valueFormat`。以样例中的 `valueFormat` 为准，疑为文档笔误。

### 响应配置 searchSourceResponseConfig

通过 `jqNodes` 把三方响应映射为标准结构，最多支持三级嵌套：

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

`jqNodes` 字段：`path`（源 JSON 路径，`.` 表示当前对象）、`type`（`string`/`number`/`list`/`object`）、`key`（映射到标准字段名）、`jqNodes`（子节点）。`extendInfo` 可用 `type: object` + `path: "."` 透传原始对象字段（如 `docUuid`）。

> **注意**：标准响应示例中 `score` 为数值 `1`，但配置样例将其 `type` 声明为 `string`。接入时按三方接口实际返回类型声明，避免解析异常。

## iframe 嵌入与免登

适用于把全妙 SaaS 嵌入 OA、CRM、门户等内部系统。核心是「一个 RAM 子账号 + 一个 RAM 角色 + RoleSessionName 做用户隔离」。

1. 主账号创建 RAM 子账号并生成 AK/SK（仅需一个）。
2. 子账号授权：`AliyunSTSAssumeRoleAccess`、`AliyunAiMiaoBiFullAccess`。
3. 主账号创建 RAM 角色并授予同样权限（仅需一个）。
4. 百炼控制台「权限管理 > 添加用户」，类型选 **RAM 角色**，确认授权对象是角色而非用户。
5. 服务端提供中转链接（如 `https://xx.com/aimiaobi`）：未登录则跳自有登录页；已登录则依次调用
   - `AssumeRole` → 临时 AK/SK + SecurityToken，用 `RoleSessionName` 区分终端用户实现数据隔离；
   - `GetSigninToken` → **必须传 `TicketType=mini`**；
   - 拼接 federation 免登地址并 301 重定向。
6. 页面 iframe 直接嵌入该中转链接。

免登地址参数（均为 String，需 URLEncode）：

| 参数 | 值/说明 |
| --- | --- |
| `Action` | `Login` |
| `LoginUrl` | 自有中转登录地址，Session 失效后回跳 |
| `Destination` | 目标全妙地址，必须为阿里云官网域名 |
| `SigninToken` | `GetSigninToken` 返回的临时令牌 |

关键改写：`Destination` 中需将 host 由 `aimiaobi.console.aliyun.com` 改为 `aimiaobi4service.console.aliyun.com`。视觉与内容定制可在控制台 `#/iframeConfig` 页面生成调试。

### Logo 定制规范

| 位置 | 尺寸约束 |
| --- | --- |
| 登录页 Logo | 容器无特殊限制 |
| 菜单栏（无产品切换按钮） | 190 × 32 px |
| 菜单栏（含妙笔/妙搜/妙策切换按钮） | 140 × 32 px |
| 标签页 favicon | 32 × 32 px，仅私有化部署支持修改 |

设计要求：背景透明、图文一体、水平左对齐 + 垂直居中、高度铺满，宽高比对齐容器，建议 2 倍图。部署方式为通过 iframe 嵌入方案生成的专属公有云链接下发。

## 自有 OSS 存储配置

妙搜默认使用自有存储，绑定客户 OSS 为可选增强能力，用于安全合规、资源可控与成本复用。

**准备资源**

1. 开通 OSS，创建或复用 Bucket（推荐 `cn-beijing`）。
2. 手动创建根目录 `/aimiaobi`——必须存在，全妙仅被授权该前缀。
3. 配置 CORS（必须，否则控制台预览/上传失败）：

| 字段 | 值 |
| --- | --- |
| 来源 Origin | `https://aimiaobi.console.aliyun.com`（含协议） |
| 允许 Methods | `GET, PUT, POST, DELETE, HEAD` |
| 允许 Headers | `*` |

**授权与绑定**

- 在妙搜控制台「配置 > 云存储设置」点击「授权」完成 RAM 角色绑定；此时文件仍写入全妙自有存储。
- 填写 Endpoint 与 Bucket 名称并保存，系统自动向 `/aimiaobi` 上传测试文件校验读写，显示「验证通过」后生效。

> **注意**：OSS 指南推荐 Bucket 地域为 `cn-beijing`，但 Endpoint 示例给出 `oss-cn-shanghai.aliyuncs.com`。Endpoint 必须与实际 Bucket 地域一致，示例仅为格式参考。

**行为与限制**

| 功能点 | 行为 |
| --- | --- |
| 上传 | 新文件直传 `/aimiaobi/`，全妙仅存元数据（URL、大小等），不占全妙存储配额 |
| 删除 | 控制台删除文档/数据集会同步删除 OSS 文件，**不可逆** |
| 下载/预览 | 后端代理跳转或生成 OSS 临时 STS 签名 URL，取决于安全策略 |
| 目录隔离 | 仅能访问 `/aimiaobi/` 及子路径，无法列举或改动其他目录 |

**解绑**：无活跃订单时可在 RAM 控制台删除 `AliyunServiceRoleForAIMiaoBiAccessingOss`；存在有效订单时禁止自行删除，需联系产研支持（钉钉群 166725003249，注明【OSS解绑】+ aliUid + 原因）打标后再删除。

## 通用注意事项

- 三方搜索 API 必须公网可达；超时建议控制在 6000 ms 内，样例中的 3000 ms 为保守取值。
- 建议三方接口默认返回正文（`includeContent`），否则智能搜索生成质量受限。
- 信源为文件上传模式时依赖妙搜服务开通与计费，API 模式则复用客户既有检索链路。
- iframe 场景下用户隔离完全依赖 `RoleSessionName`，务必保证其在自有系统内唯一且稳定。
- SLR 与 OSS 解绑均会导致历史数据不可访问，生产环境操作前先确认订单状态与数据备份。

## 来源文档

- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)


