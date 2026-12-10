# agent development api aimiaobi 2023 08 01 dir universal interface

AI 妙笔（AiMiaoBi）`2023-08-01` 版本 API 中的「通用接口」目录，提供跨业务场景的基础能力：临时授权 Token、生成历史查询、购买版本查询和业务空间配置读取。这四个接口不直接产出内容，而是在线推理调用前后的配套接口，通常用于初始化客户端、渲染控制台和做配额/有效期校验。完整清单见 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)。

## 接口一览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateToken | 创建在线推理 API 的临时 Token | `aimiaobi:CreateToken` | create |
| ListDialogues | 分页查询在线推理的历史对话记录 | `aimiaobi:ListDialogues` | list |
| ListVersions | 查询用户已购买的版本、并发与配额 | `aimiaobi:ListVersions` | list |
| GetProperties | 读取业务空间的风格、搜索源、模型等配置 | `aimiaobi:GetProperties` | get |

四个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，也没有条件关键字和关联操作依赖。在 RAM 策略中按 `Action` 粒度授权即可。

## 公共约定

### 请求参数

所有接口都只有一个必填参数：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，形如 `xxxx_p_efm`，从百炼控制台获取 |

`AgentKey` 决定数据归属的业务空间，历史记录、版本信息、配置都以它为隔离边界。

### 返回结构

统一为 `PlainResult` 包装：

```json
{
  "Code": "successful",
  "Data": {},
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

判断成功请以 `Success` / `HttpStatusCode` 为准，不要只看 `Code`。

> **注意**：[GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) 与 [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) 的「正常返回示例」中 `Code` 为 `DataNotExists`、`Message` 为「数据不存在」，却同时给出 `Success: true` 和完整 `Data`。这是文档示例的占位值问题，实际成功响应的 `Code` 应为 `successful`；`DataNotExists` 表示业务空间下无对应数据。

### 调试方式

每个接口都可在 OpenAPI Explorer 中直接运行，免去手工签名，并可自动生成 SDK 示例代码：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateToken`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListDialogues`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListVersions`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetProperties`

错误码统一查阅错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## CreateToken：获取授权 Token

用于在线推理 API 的临时鉴权，详见 [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md)。

请求仅需 `AgentKey`。返回 `Data`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Token | string | 访问授权码，UUID 形式 |
| ExpiredTime | long | 有效期，毫秒级 Unix 时间戳（如 `1705388704855`） |

使用建议：

- Token 是**临时**凭证，服务端应按 `ExpiredTime` 提前刷新并缓存，避免每次推理都调用 CreateToken。
- `ExpiredTime` 为绝对时间戳而非剩余秒数，比较时注意单位是毫秒。
- Token 与 `AgentKey` 绑定，切换业务空间需重新获取。

## ListDialogues：生成历史列表

查询在线推理场景的历史记录，支持按任务分组和时间区间过滤。

请求参数（除 `AgentKey` 外均可选）：

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| TaskId | string | 任务唯一标识。默认无需填写，由系统自动生成；后续任务传入相同 TaskId 表示属于同一组对话 |
| StartTime | string | 开始时间，格式 `2024-01-04 11:46:07` |
| EndTime | string | 结束时间，同上格式 |
| DialogueType | integer | 生成类型：`1` 创作，`2` 智搜（默认） |
| Current | integer | 当前页码 |
| Size | integer | 每页条数，默认 10 |

返回顶层带分页字段 `Current`、`Size`、`Total`，`Data` 为数组，每条记录包含：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| User | string | 用户输入 |
| Bot | string | 模型生成内容 |
| TaskId | string | 所属任务 ID |
| DialogueType | integer | 1 创作 / 2 智搜 |
| CreateTime | string | 创建时间 |
| CreateUser | string | 创建者 |

实践要点：

- 多轮会话回放：先不带 `TaskId` 拉取列表，再按某个 `TaskId` 二次查询获取整组对话。
- 时间参数是字符串而非时间戳，与 CreateToken 的 `ExpiredTime` 不同，不要混用格式。
- 只查创作历史时必须显式传 `DialogueType=1`，否则默认只返回智搜记录。

## ListVersions：获取版本信息

用于判断当前业务空间的可用版本、并发上限和试用配额，适合在调用推理前做前置校验或用量展示。

`Data` 为数组，单个元素主要字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| ProductType | string | `TRIAL` 试用版 / `STANDARD` 专业版 / `CUSTOMIZE` 定制版 |
| VersionName / VersionDetail | string | 版本名称与明细，如「标准版-公共并发：1并发」 |
| VersionStatus | integer | `0` 有效；`1` 版本过期（跳续费页）；`2` 版本不可用（跳购买页） |
| ConcurrentCount | integer | 并发数 |
| InstanceCount / InstanceId | integer / string | 实例数与实例 ID |
| Quota / UseQuota | integer | 试用版限额次数 / 已使用次数 |
| StartTime / EndTime | string | 服务开始与到期时间 |
| OrderId | long | 订单 ID |

> **注意**：文档示例中 `VersionStatus` 取值 `87`、`ProductType` 为 `CUSTOMIZE` 而 `VersionName` 为「试用版」、`EndTime`（2023-04-23）早于 `StartTime`（2023-05-27），均为示例占位数据，不代表真实语义。实现时请按字段说明中的枚举取值处理，对未知 `VersionStatus` 做兜底分支。

## GetProperties：获取配置信息

返回业务空间的完整配置快照，包括智能写作风格、推理元数据、搜索源和可用模型等，常用于前端初始化。核心结构：

| 配置块 | 内容 |
| --- | --- |
| `ConsoleConfig` | 控制台标题（如「AI妙笔」）、提示文案 `TipContent` |
| `ChatConfig` / `GeneralConfigMap` | 通话配置与通用配置表，键值对形式，字段不固定 |
| `UserInfo` | `AgentId`、`TenantId`、`UserId`、`Username` |
| `SlrAuthorized` | 服务关联角色（SLR）是否已授权 |
| `IntelligentSearchConfig` | 首页产品描述、智搜推荐样例 `SearchSamples`（含 `Prompt`、`Text`、`Articles`）、`SearchSources`、`CopilotPreciseSearchSources` |
| `SearchSources` | 搜索源下拉列表，`Label` + `Value`（如「夸克通用搜索」/`SystemSearch`） |
| `SearchSourceList` | 指定搜索源，`Code` 取值 `SystemSearch`（系统内置）、`CustomSemanticSearch`（自建语义索引）、`ThirdSearch`（三方 API），配合 `DatasetName` 定位数据集 |
| `WanxiangImageSizeConfig` | 万相图片尺寸，`Name` 为比例（`1:1`），`Value` 为像素（`1024*1024`） |
| `WanxiangImageStyleConfig` | 万相图片风格，`Name`、预览图 `Pic`、风格 code `Value`（如 `<auto>`） |
| `MiaosouConfig` | 妙搜配置：`UseDocSize` 已用文档数、`MaxDocSize` 可用文档数、`ModelInfos` 支持的模型列表 |

### 支持的模型

智能搜索可用模型由 `MiaosouConfig.ModelInfos` 动态下发，每项含 `ModelName` 与 `ModelId`，文档示例为「全妙-Max」/ `quanmiao-max`。

> **注意**：模型列表随业务空间 purchased 版本和后端配置变化，不要在客户端硬编码 `ModelId`。应在运行时调用 GetProperties 读取 `ModelInfos`，并结合 ListVersions 的 `VersionStatus`、`ConcurrentCount` 判断是否可调用。

## 典型接入流程

1. 从控制台取得 `AgentKey`。
2. 调用 GetProperties 初始化配置：确认 `SlrAuthorized` 为 `true`，读取搜索源、图片风格与 `ModelInfos`。
3. 调用 ListVersions 校验 `VersionStatus == 0`，试用版还需检查 `UseQuota < Quota`，并按 `ConcurrentCount` 控制客户端并发。
4. 调用 CreateToken 获取临时 Token，缓存至 `ExpiredTime` 前，用于后续在线推理接口。
5. 推理结束后按需调用 ListDialogues 拉取历史，用 `TaskId` 聚合多轮对话。

## 限制与注意事项

- 四个接口均不支持资源级授权，RAM 策略只能按 Action 授予全部资源权限；多租户隔离依赖 `AgentKey`，需在应用层自行校验调用方与 `AgentKey` 的对应关系。
- `ChatConfig`、`GeneralConfigMap` 为开放式 map，字段可能随后端迭代增删，解析时应容忍未知键。
- 时间字段格式不统一：ListDialogues / ListVersions 使用 `yyyy-MM-dd HH:mm:ss` 字符串，CreateToken 使用毫秒时间戳。
- 分页仅 ListDialogues 提供，`Size` 默认 10；ListVersions 与 GetProperties 一次性返回全量配置，建议在客户端做缓存而非高频轮询。
- 各接口文档中的示例值多为占位数据（`xx`、异常枚举值等），以字段说明和错误中心为准。

## 来源文档

- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)


