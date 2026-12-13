# agent development api aimiaobi 2023 08 01 dir universal interface

本页汇总 AI 妙笔（AiMiaoBi）OpenAPI `2023-08-01` 版本下「通用接口」目录的 4 个接口：`CreateToken`、`ListDialogues`、`ListVersions`、`GetProperties`。这些接口不直接产生生成内容，而是为在线推理场景提供授权凭证、历史对话查询、售卖版本查询与前端/推理元数据配置，属于接入 AI 妙笔能力时的基础设施类 API。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填参数。

## 接口清单

目录定义见 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)。

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateToken | 创建在线推理 API 的临时 Token | `aimiaobi:CreateToken` | create |
| ListDialogues | 分页查询在线推理场景的历史记录 | `aimiaobi:ListDialogues` | list |
| ListVersions | 查询用户已购买的版本/实例信息 | `aimiaobi:ListVersions` | list |
| GetProperties | 获取风格、搜索源、模型等配置元数据 | `aimiaobi:GetProperties` | get |

四个接口的资源类型均为「全部资源（`*`）」，即**不支持资源级授权**，无条件关键字、无关联操作。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，四个接口都需要。示例形态如 `2daaa2e0c209xb26acb97009ea77bd4b_p_efm`、`33a2658aaabf4c24b45d50e575125311_p_beebot_public`，不同业务空间后缀不同。
- 公共返回字段：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`。判断成功建议以 `Success` 为准，`RequestId` 用于排障。

### CreateToken

入参仅 `AgentKey`。返回 `Data.Token`（访问授权码）与 `Data.ExpiredTime`（有效期，毫秒时间戳，如 `1705388704855`）。详见 [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md)。

### ListDialogues

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| TaskId | string | 否 | 任务唯一标识；默认不填由系统生成，**填写相同 TaskId 表示同一组对话** |
| StartTime / EndTime | string | 否 | 时间范围，格式 `2024-01-04 11:46:07` |
| DialogueType | integer | 否 | 1=创作，2=智搜（默认） |
| Current | integer | 否 | 当前页码 |
| Size | integer | 否 | 每页条数，默认 10 |

返回分页结构 `Current` / `Size` / `Total` 与 `Data` 数组，单条记录含 `User`（用户输入）、`Bot`（模型生成）、`TaskId`、`DialogueType`、`CreateTime`、`CreateUser`。字段定义见 [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md)。

### ListVersions

入参仅 `AgentKey`，返回版本数组，关键字段：

- `ProductType`：`TRIAL`（试用版）、`STANDARD`（专业版）、`CUSTOMIZE`（定制版）
- `VersionStatus`：`0` 有效、`1` 版本过期（跳续费页）、`2` 版本不可用（跳购买页）
- `Quota` / `UseQuota`：试用版限额次数与已用次数
- `ConcurrentCount` / `InstanceCount` / `InstanceId`：并发数、实例数、实例 ID
- `StartTime` / `EndTime`：服务起止时间；`OrderId`、`VersionName`、`VersionDetail`

### GetProperties

入参仅 `AgentKey`，返回体较大，按用途分组：

- **模型列表**：`Data.MiaosouConfig.ModelInfos[]`，含 `ModelId`（如 `quanmiao-max`）与 `ModelName`（如「全妙-Max」），即智能搜索支持的模型；调用推理接口时从这里取 `ModelId`。
- **搜索源**：
  - `SearchSources[]`：下拉列表，`Label`（如「夸克通用搜索」）+ `Value`（如 `SystemSearch`）
  - `SearchSourceList[]`：`Code` 取值 `SystemSearch`（系统内置搜索）、`CustomSemanticSearch`（自建语义索引）、`ThirdSearch`（三方 API 搜索），配合 `DatasetName`（如 `QuarkCommonNews`）
  - `IntelligentSearchConfig.SearchSources[]` / `CopilotPreciseSearchSources[]`：智搜与妙搜的精确搜索源，标识为 `Code` + `DatasetName`
- **配额**：`MiaosouConfig.UseDocSize` / `MaxDocSize`，数据集已用/可用文档数。
- **万相图片配置**：`WanxiangImageSizeConfig[]`（`Name` 比例如 `1:1`，`Value` 像素如 `1024*1024`）、`WanxiangImageStyleConfig[]`（`Name` 风格名、`Value` 风格 code 如 `<auto>`、`Pic` 预览图）。
- **控制台与用户**：`ConsoleConfig`（`Title`、`TipContent`）、`UserInfo`（`AgentId`、`TenantId`、`UserId`、`Username`）、`SlrAuthorized`（SLR 是否已授权）、`ChatConfig` / `GeneralConfigMap`（自由 KV）。

完整字段与示例见 [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md)。

## 使用方式

推荐接入顺序：

1. **校验授权与版本**：调用 `ListVersions` 确认 `VersionStatus == 0` 且未超 `EndTime`；试用版还需检查 `UseQuota < Quota`。
2. **拉取配置**：调用 `GetProperties` 获取可用 `ModelId`、搜索源 `Code`/`DatasetName`、图片尺寸与风格枚举，用于渲染前端选项并作为推理入参。若 `SlrAuthorized` 为 `false`，需先完成服务关联角色授权。
3. **获取临时凭证**：调用 `CreateToken` 拿到 `Token`，按 `ExpiredTime` 提前刷新并缓存，避免每次推理都重新申请。
4. **发起在线推理**：使用 Token 调用对应的创作/智搜推理接口（不在本目录内）。
5. **回溯历史**：调用 `ListDialogues`，按 `DialogueType`、时间范围分页拉取；需要串联多轮上下文时复用同一 `TaskId`。

调试建议直接在 OpenAPI Explorer 中运行，可免去签名计算并自动生成 SDK 示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateToken`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListDialogues`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListVersions`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetProperties`

错误码统一参见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制和注意事项

- **不支持资源级授权**：四个接口的 RAM 资源均为 `*`，无法按业务空间做细粒度隔离，权限控制需在应用层结合 `AgentKey` 自行实现。
- **Token 为临时凭证**：必须依据 `ExpiredTime`（毫秒时间戳）做过期判断与刷新，不要硬编码或长期缓存。
- **分页默认值**：`ListDialogues` 的 `Size` 默认 10，`DialogueType` 默认 2（智搜）；查询创作历史必须显式传 `DialogueType=1`。
- **时间格式**：`ListDialogues` 与 `ListVersions` 的时间字段为 `yyyy-MM-dd HH:mm:ss` 字符串，而 `CreateToken.ExpiredTime` 为 long 毫秒时间戳，两者不要混用。
- **配额约束**：试用版受 `Quota` 限制，妙搜文档量受 `MaxDocSize` 限制，超限前应做前置校验与提示。

> **注意**：`GetProperties` 与 `ListVersions` 的官方「正常返回示例」中 `Code` 为 `DataNotExists`、`Message` 为「数据不存在」，但 `Success` 为 `true`、`HttpStatusCode` 为 `200`，示例本身自相矛盾。实际实现请以 `Success` 字段判定成败，并对 `Code` 做兜底处理，不要直接照抄示例中的 `Code` 值。

> **注意**：`ListVersions` 示例中 `VersionStatus` 取值 `87`，超出文档定义的 `0/1/2` 枚举范围；`ProductType` 为 `CUSTOMIZE`（定制版）却与 `VersionName`「试用版」、`VersionDetail`「标准版-公共并发：1并发」不一致。这些均为文档示例的占位数据，枚举语义以字段说明为准，代码中应对未知取值做默认分支。

> **注意**：`GetProperties` 的返回参数表将 `UserInfo.AgentId`、`TenantId`、`UserId` 声明为 string，但 JSON 示例中为数字 `1`。反序列化时建议按宽松类型（字符串/数字兼容）处理，避免类型转换异常。

> **注意**：`GetProperties` 中的模型列表位于 `MiaosouConfig.ModelInfos`，仅覆盖「智能搜索支持的模型」，不代表创作、图片生成等能力的全部可用模型；其他能力的模型枚举需参考对应推理接口文档。

## 来源文档

- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)


