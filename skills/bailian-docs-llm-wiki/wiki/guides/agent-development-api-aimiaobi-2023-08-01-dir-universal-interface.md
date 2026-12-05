# agent development api aimiaobi 2023 08 01 dir universal interface

AI妙笔（AiMiaoBi）`2023-08-01` 版本下的通用接口目录，提供在线推理场景所需的基础能力：授权 Token 获取、生成历史查询、购买版本信息查询以及业务空间配置读取。这四个接口不直接产出内容，而是为创作/智搜类推理接口提供鉴权、上下文与元数据支撑，详见 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)。

## 接口清单

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateToken | 创建在线推理 API 的临时 Token | `aimiaobi:CreateToken` | create |
| ListDialogues | 分页查询在线推理的生成历史 | `aimiaobi:ListDialogues` | list |
| ListVersions | 查询用户已购买的版本/实例信息 | `aimiaobi:ListVersions` | list |
| GetProperties | 读取业务空间的风格、搜索源、模型等配置 | `aimiaobi:GetProperties` | get |

四个接口的资源类型均为「全部资源」，不支持资源级授权，也没有条件关键字和关联操作。

## 公共约定

- **必填参数**：所有接口都必须传 `AgentKey`（string），即业务空间唯一标识，形如 `xxxxx_p_efm`。获取方式参见控制台 AccessKey / AppId / AgentKey 说明。
- **统一响应结构**：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success` + 业务字段 `Data`。判断成功请以 `Success == true` 为准。
- **调试**：均可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例，路径为 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`。
- **错误码**：统一查阅 AiMiaoBi `2023-08-01` 错误中心。

> **注意**：[GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) 与 [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) 的「正常返回示例」中 `Code` 为 `DataNotExists`、`Message` 为「数据不存在」，但 `Success` 仍为 `true`。这是文档示例取值不一致，实际编码时不要以 `Code == "successful"` 作为唯一成功判据。

## CreateToken：获取授权 Token

用于换取调用在线推理 API 的临时凭证。

请求参数仅 `AgentKey`。返回 `Data` 包含：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Token | string | 访问授权码，UUID 形式 |
| ExpiredTime | long | 有效期，毫秒级时间戳（如 `1705388704855`） |

```json
{
  "Code": "successful",
  "Data": { "ExpiredTime": 1705388704855, "Token": "1813ceee-7fe5-41b4-87e5-982a4d18cca5" },
  "HttpStatusCode": 200,
  "Success": true
}
```

使用建议：客户端缓存 Token 并在 `ExpiredTime` 前提前刷新，避免每次推理都调用 CreateToken。原始文档未给出具体有效时长，需以返回值为准，参见 [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md)。

## ListDialogues：生成历史列表

按业务空间分页拉取在线推理的历史对话记录。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| TaskId | string | 否 | 任务标识；相同 TaskId 表示同一组对话，默认由系统生成 |
| StartTime / EndTime | string | 否 | 时间范围，格式 `2024-01-04 11:46:07` |
| DialogueType | integer | 否 | 1=创作，2=智搜（默认） |
| Current | integer | 否 | 页码 |
| Size | integer | 否 | 每页条数，默认 10 |

返回顶层含 `Current`、`Size`、`Total` 分页信息，`Data` 为数组，每项包含 `User`（用户输入）、`Bot`（模型输出）、`TaskId`、`DialogueType`、`CreateTime`、`CreateUser`。

典型用法：先按 `DialogueType` + 时间范围拉取列表，再用 `TaskId` 聚合同一组多轮对话，用于前端历史回放。

## ListVersions：版本与配额

返回当前用户已购买的版本实例数组，关键字段：

- `ProductType`：`TRIAL`（试用版）/ `STANDARD`（专业版）/ `CUSTOMIZE`（定制版）
- `VersionStatus`：`0` 有效、`1` 版本过期（跳续费页）、`2` 版本不可用（跳购买页）
- `ConcurrentCount` / `InstanceCount`：并发数与实例数
- `Quota` / `UseQuota`：试用版限额次数与已用次数
- `StartTime` / `EndTime`：服务起止时间
- `InstanceId`、`OrderId`、`VersionName`、`VersionDetail`

集成时可据此做前置校验：`VersionStatus != 0` 时阻断推理调用并引导续费；试用版还需比较 `UseQuota` 与 `Quota`。

> **注意**：文档示例中 `VersionStatus` 取值 `87`、`ProductType` 为 `CUSTOMIZE` 而 `VersionName` 为「试用版」，均超出枚举定义范围，属示例数据填充问题，请以字段说明中的枚举为准。

## GetProperties：配置元数据

只需 `AgentKey`，返回业务空间的完整配置树，主要分组：

- `ConsoleConfig`：控制台标题（如「AI妙笔」）、提示文案。
- `UserInfo`：`AgentId`、`TenantId`、`UserId`、`Username`。
- `SlrAuthorized`：服务关联角色（SLR）是否已授权，未授权时相关能力不可用。
- `IntelligentSearchConfig`：智搜首页描述、推荐样例 `SearchSamples`（含 `Prompt`、`Text`、`Articles`）、`SearchSources` 与 `CopilotPreciseSearchSources`。
- `SearchSources` / `SearchSourceList`：搜索源下拉与实际配置。`Code` 取值 `SystemSearch`（系统内置搜索）、`CustomSemanticSearch`（自建语义索引）、`ThirdSearch`（三方 API 搜索）。
- `WanxiangImageSizeConfig` / `WanxiangImageStyleConfig`：万相图片尺寸（如 `1:1` → `1024*1024`）与风格（`Value` 可为 `<auto>`）。
- `MiaosouConfig`：妙搜数据集用量 `UseDocSize` / `MaxDocSize`，以及 `ModelInfos` 智能搜索支持的模型列表（如 `ModelName: 全妙-Max`，`ModelId: quanmiao-max`）。
- `ChatConfig` / `GeneralConfigMap`：开放式键值配置，结构随业务空间而变。

> **注意**：`UserInfo` 各 ID 在参数表中定义为 string，但 JSON 示例中为数字（`"AgentId": 1`）。反序列化时建议按宽松类型处理，避免类型不匹配报错。

## 限制与注意事项

1. **权限**：四个接口均需在 RAM 策略中显式授予对应 `aimiaobi:*` Action，资源写 `*`。
2. **AgentKey 隔离**：所有数据（历史、版本、配置）都以 `AgentKey` 为边界，跨业务空间不可复用。
3. **Token 时效**：CreateToken 返回的是临时凭证，必须处理过期重取逻辑。
4. **模型信息来源**：可用模型清单不在本目录内单独提供接口，需从 GetProperties 的 `MiaosouConfig.ModelInfos` 读取。
5. **分页默认值**：ListDialogues 未传 `Size` 时默认 10 条，批量导出场景需自行循环翻页并依据 `Total` 终止。

## 来源文档

- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)


