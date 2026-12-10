# agent development quanmiao more

本页汇总百炼应用广场「全妙」解决方案（妙笔、妙搜、妙策）在开发对接阶段的补充能力，包括 AgentKey 获取、服务关联角色（SLR）授权、第三方数据源接入、iframe 免登嵌入与 Logo 定制、以及自有 OSS 存储绑定。这些内容属于 [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) 目录下的独立子文档，面向需要把全妙能力集成进自有系统的开发者。

## 能力总览

| 主题 | 用途 |
| --- | --- |
| 全妙 PaaS AgentKey | 调用全妙历史接口时标识业务空间 |
| 服务关联角色（SLR） | 授权全妙访问 OSS / IMS |
| 妙搜 API 数据源 | 把三方搜索 API 接成一个妙搜数据源 |
| 妙笔写作信源对接 | 为妙笔写作提供素材（API 或上传文件） |
| iframe 嵌入 | 免登嵌入 OA / CRM / 门户 |
| Logo 定制 | 登录页、菜单栏品牌替换 |
| OSS 设置 | 文件落到客户自有 Bucket |

## 身份与权限

### AgentKey

AgentKey 用于指定百炼应用广场中「全妙」应用对应的业务空间，是**历史接口**中的关键字段。获取方式：开通对应产品 → 进入全妙 SaaS 页面 → 鼠标悬浮至账号处即可读取。

- 妙笔 / 妙策：`https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_media&from=bailian#/audit`
- 妙搜：`https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_search#/search_copilot_reference`

详见 [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md)。

### 服务关联角色

全妙通过 SLR 获取其他云服务访问权限，均为自动创建：

| 角色名 | 依赖服务 | 场景 | 权限边界 |
| --- | --- | --- | --- |
| `AliyunServiceRoleForAIMiaoBiAccessingOss` | OSS | 素材库等存储功能 | `oss:ListBuckets` 全局；读写删仅限 `acs:oss:*:*:*/aimiaobi/*` |
| `AliyunServiceRoleForAiMiaoBiAccessingIMS` | IMS（智能媒体服务） | 数据集管理等多模态索引 | `ice:*SearchLib` / `*SearchIndex` / `SearchMedia*` 等，Resource 为 `*` |

RAM 子账号若无法自动创建 SLR，需授予 `ram:CreateServiceLinkedRole`，并在 Condition 中限定 `ram:ServiceName`（OSS 为 `oss-access-aimiaobi.sfm.aliyuncs.com`，IMS 为 `ims.quanmiao.aliyuncs.com`）。完整策略 JSON 见 [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md)。

> **注意**：删除 SLR 会导致全妙无法新增和访问已存储的素材库文件（OSS 角色）或多模态索引数据（IMS 角色），操作前需评估影响。

## 数据源接入

### 妙搜：通过 API 引入三方数据源

适用于客户已有搜索服务或 RAG 链路的情况：把三方 API 注册为妙搜数据源，叠加妙搜大模型实现智能搜索生成。当前仅支持 JSON 格式的 API 定义。配置由 `searchSourceRequestConfig` 与 `searchSourceResponseConfig` 两部分组成。

**请求侧关键参数**

| 参数 | 说明 |
| --- | --- |
| `url` | 必须公网可直接访问 |
| `method` | `GET` / `POST` |
| `headers` | 可放 `Content-Type` 及自定义鉴权字段（与标准字段同级，支持自定义身份标识） |
| `connectTimeout` / `socketTimeout` | 毫秒，建议 ≤ 6000（示例值 3000） |
| `pathParamsEnable` | 默认 `false`（参数走 body JSON）；`true` 时以 URL path 方式传参 |
| `params` | 参数映射，`value` 支持 `${变量}` |
| `body` | 请求体模板，可引用内置变量或 `params` 中定义的变量 |

内置变量：`query`（搜索词）、`current`（当前页）、`size`（每页大小）、`includeContent`（是否含正文，建议返回正文）、`startTime`、`endTime`。
`valueType` 支持 `string`（默认）/ `number` / `boolean` / `time`；`time` 时通过 `valueFormat` 指定 `yyyy-MM-dd`、`yyyy-MM-dd HH:mm:ss`、`longTime`、`longTimeMillis`。

**响应侧**：通过 `jqNodes`（最多三级）把三方响应映射为标准结构 `{ total, data[] }`，`data` 元素字段包括 `url`、`summary`、`score`、`docUuid`、`pubTime`、`source`、`tag`、`title`、`content`、`extendInfo`。节点字段为 `path`（源 JSON 路径）、`type`（`string`/`number`/`list`/`object`）、`key`（标准字段名）、`jqNodes`（子节点）。

完整样例与字段表见 [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md)。

> **注意**：该文档参数表中的 `valueForma` 为笔误，实际 JSON 样例使用的字段名是 `valueFormat`，以样例为准。

### 妙笔：写作信源对接

两种方式，二选一：

1. **API 引入**（已有搜索引擎/RAG）：
   - 调用 `POST http://${host}/api/privateDataset/createDataset`，`datasetType` 设为 `ThirdSearch`；
   - 调用 `POST http://${host}/api/privateDataset/updateDataset`，在 `datasetConfig.searchSourceConfigs[]` 中填入与妙搜完全一致的 `searchSourceRequestConfig` / `searchSourceResponseConfig`。
2. **上传文件**（仅有原始数据）：由妙搜构建向量索引，需先开通妙搜服务（涉及计费），再使用「数据源-创建」与「妙搜-智能搜索（RunSearchGeneration）」接口。

步骤与入参样例见 [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md)。

> **注意**：`updateDataset` 样例中的 `searchDatasetEnable: 3`、`documentHandleConfig` 等字段在原文中未给出取值含义，接入前建议向全妙支持确认。

## 前端集成

### iframe 免登嵌入

将全妙 SaaS 嵌入自有系统（OA、CRM、门户）的推荐路径，核心是「一个子账号 + 一个角色 + RoleSessionName 区分用户」：

1. 主账号创建 RAM 子账号并申请 AK/SK（只需一个）。
2. 子账号授权 `AliyunSTSAssumeRoleAccess`、`AliyunAiMiaoBiFullAccess`。
3. 主账号创建一个 RAM 角色并赋予同样权限。
4. 在百炼控制台「权限管理 → 添加用户」中，类型选择 **RAM 角色**，添加该角色。
5. 服务端提供中转链接（如 `https://xx.com/aimiaobi`）：校验自有系统登录态 → `AssumeRole`（用 `RoleSessionName` 做数据隔离）→ `GetSigninToken` → 拼接免登地址并 302/301 重定向。
6. 页面中以 iframe 指向该中转链接。

免登地址格式：
`https://signin.aliyun.com/federation?Action=Login&LoginUrl=XXX&Destination=XXX&SigninToken=XXX`

关键约束：
- `GetSigninToken` **必须**传 `TicketType=mini`；
- `Destination` 中的 host 需由 `aimiaobi.console.aliyun.com` 改为 `aimiaobi4service.console.aliyun.com`；
- `LoginUrl` 为自有中转链接，Session 失效时回跳重新认证；
- 四个参数均为 String 且需 URLEncode。

详见 [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md)。

### Logo 定制

| 位置 | 尺寸 | 备注 |
| --- | --- | --- |
| 登录页 | 无特殊容器限制 | 背景透明、图文一体 |
| 菜单栏（无产品切换） | 190 × 32 px | 水平左对齐、垂直居中、高度铺满 |
| 菜单栏（含妙笔/妙搜/妙策切换） | 140 × 32 px | 同上 |
| 标签页 favicon | 32 × 32 px | **仅私有化部署支持修改** |

建议使用 2 倍图，宽高比参照容器。定制后通过 iframe 嵌入方案生成专属公有云链接完成部署，规范见 [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md)。

## 自有 OSS 存储配置

妙搜默认使用自有存储，绑定客户 OSS 为**可选增强**，用于安全合规、资源可控与成本复用。

**步骤 1：准备资源**
- 开通 OSS，创建或复用 Bucket（推荐 `cn-beijing`）；
- **必须**手动创建根目录 `/aimiaobi`（全妙仅被授予该前缀权限）；
- **必须**配置 CORS，否则控制台预览/上传失败：

| 字段 | 值 |
| --- | --- |
| Origin | `https://aimiaobi.console.aliyun.com`（含协议） |
| Methods | `GET, PUT, POST, DELETE, HEAD` |
| Headers | `*` |

**步骤 2：控制台授权与绑定**
- 在妙搜控制台「配置 → 云存储设置」点击「授权」，绑定 SLR；此时文件仍写入全妙自有存储；
- 填写 Endpoint 与 Bucket 名称并保存，系统自动向 `/aimiaobi` 上传测试文件校验，显示「验证通过」后生效。

**行为与限制**

| 功能点 | 行为 |
| --- | --- |
| 上传 | 直传 OSS `/aimiaobi/`，全妙仅存元数据，不占全妙配额 |
| 删除 | 控制台删除文档/数据集会同步删除 OSS 文件，**不可逆** |
| 下载/预览 | 后端代理跳转或临时 STS 签名 URL |
| 目录隔离 | 仅能访问 `/aimiaobi/` 及子路径，无法列出或改动其他目录 |

配置流程见 [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md)。

> **注意**：该文档推荐 Bucket 地域为 `cn-beijing`，但 Endpoint 示例给的是 `oss-cn-shanghai.aliyuncs.com`。Endpoint 必须与实际 Bucket 所在地域一致，请勿直接照抄示例。

> **注意**：解绑口径以订单状态为准——无活跃订单时可自行在 RAM 控制台删除 `AliyunServiceRoleForAIMiaoBiAccessingOss`；**存在有效订单时禁止自行删除**，需联系全妙产研（钉钉群 166725003249，注明【OSS解绑】+ aliUid + 原因）打标后再删除，否则会影响历史数据访问。

## 通用注意事项

- **域名区分**：常规控制台访问用 `aimiaobi.console.aliyun.com`，iframe 免登 `Destination` 用 `aimiaobi4service.console.aliyun.com`，两者不可混用。
- **最小权限**：OSS 侧所有读写均限定在 `/aimiaobi/*`，Bucket 内其他目录不受影响；IMS 侧权限 Resource 为 `*`，安全评估时需留意差异。
- **数据隔离**：iframe 场景下不同终端用户的数据隔离依赖 `AssumeRole` 的 `RoleSessionName`，需由接入方保证唯一且稳定。
- **三方 API 可用性**：妙搜/妙笔引入的 API 必须公网可达，超时建议控制在 6000 ms 内，并尽量返回正文（`includeContent`）以保证生成质量。
- **AgentKey 定位**：仅用于全妙历史接口，新接口请以对应 API 参考文档的鉴权方式为准。

## 来源文档

- [更多](../../raw/_short/quanmiao-more-8286ed9ff8cd8a78.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-more)
- [全妙服务关联角色](../../raw/_short/quanmiao-slr-b81624252a0a59e4.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-slr)
- [妙搜数据集管理通过API引入数据源](../../raw/_short/miaosou-introduce-data-source-through-api-a3669730fc28838e.md) · [官网](https://help.aliyun.com/zh/model-studio/miaosou-introduce-data-source-through-api)
- [全妙iframe嵌入方案](../../raw/_short/iframe-embedding-scheme-6f73b86f9f7bdf41.md) · [官网](https://help.aliyun.com/zh/model-studio/iframe-embedding-scheme)
- [妙笔写作信源对接](../../raw/_short/miaobi-writing-source-docking-b3fc0fe7089e99f1.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-writing-source-docking)
- [全妙Logo定制规范及部署方式](../../raw/_short/logo-customization-specification-and-deployment--3729c84bab0dd0e2.md) · [官网](https://help.aliyun.com/zh/model-studio/logo-customization-specification-and-deployment-method)
- [全妙云存储（OSS）设置指南](../../raw/_short/oss-setup-guide-1c968cc8e7c8a66a.md) · [官网](https://help.aliyun.com/zh/model-studio/oss-setup-guide)
- [全妙PaaS AgentKey 获取指南](../../raw/_short/quanmiao-paas-agentkey-get-guide-69257d542bb38f0f.md) · [官网](https://help.aliyun.com/zh/model-studio/quanmiao-paas-agentkey-get-guide)


