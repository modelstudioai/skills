# agent development api aimiaobi 2023 08 01 dir universal interface

AI 妙笔（AiMiaoBi）`2023-08-01` 版本 OpenAPI 中的「通用接口」目录，收录了与具体创作/智搜业务无关的基础能力：获取在线推理临时 Token、查询生成历史、查询已购版本与配额、读取业务空间配置元数据。这 4 个接口均以 `AgentKey`（业务空间唯一标识）为必填入参，返回统一的 `Code / Data / HttpStatusCode / Message / RequestId / Success` 包装结构，是调用其他业务接口前的准备与状态查询入口。

## 接口清单

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateToken | 创建在线推理 API 的临时 Token | `aimiaobi:CreateToken` | create |
| ListDialogues | 查询在线推理场景的生成历史（分页） | `aimiaobi:ListDialogues` | list |
| ListVersions | 查询用户已购买的版本、并发与配额 | `aimiaobi:ListVersions` | list |
| GetProperties | 获取风格、推理元数据等配置信息 | `aimiaobi:GetProperties` | get |

目录索引见 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)。四个接口均**不支持资源级授权**（资源类型为「全部资源」），无条件关键字与关联操作。

## 通用约定

- **AgentKey**：所有接口必填，标识业务空间，取值方式参见官方「获取 AccessKey、AppId 与 AgentKey」文档。示例形如 `2daaa2e0c209xb26acb97009ea77bd4b_p_efm`。
- **返回包装**：`Success`（boolean）表示调用是否成功，`Code` 为业务状态码（成功通常为 `successful`），`HttpStatusCode` 为 HTTP 状态码，`RequestId` 用于问题排查。
- **调试**：可在 OpenAPI Explorer 中直接运行，免去签名计算，并自动生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateToken`。
- **错误码**：统一查阅 AiMiaoBi 2023-08-01 错误中心。

## 关键参数

### CreateToken

请求仅 `AgentKey`。返回 `Data.Token`（访问授权码）与 `Data.ExpiredTime`（有效期，毫秒级时间戳，如 `1705388704855`）。详见 [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md)。

### ListDialogues

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| TaskId | string | 否 | 任务唯一标识；默认无需填写，由系统生成。后续任务传入相同 TaskId 表示属于同一组对话 |
| StartTime / EndTime | string | 否 | 时间范围，格式 `2024-01-04 11:46:07` |
| DialogueType | integer | 否 | 1=创作，2=智搜（默认） |
| Current | integer | 否 | 当前页码 |
| Size | integer | 否 | 每页条数，默认 10 |

返回 `Data` 为数组，每项含 `User`（用户输入）、`Bot`（模型生成）、`TaskId`、`DialogueType`、`CreateTime`、`CreateUser`；分页字段 `Current / Size / Total` 位于响应顶层。详见 [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md)。

### ListVersions

请求仅 `AgentKey`，返回 `Data` 数组，关键字段：

- `ProductType`：`TRIAL`（试用版）、`STANDARD`（专业版）、`CUSTOMIZE`（定制版）
- `VersionStatus`：`0` 有效、`1` 版本过期（跳续费页）、`2` 版本不可用（跳购买页）
- `ConcurrentCount` / `InstanceCount` / `InstanceId` / `OrderId`：并发数、实例数与订单信息
- `Quota` / `UseQuota`：试用版限额次数与已使用次数
- `StartTime` / `EndTime`：服务起止时间；`VersionName` / `VersionDetail`：版本名称与明细

详见 [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md)。

### GetProperties

请求仅 `AgentKey`，返回 `Data` 对象，主要分组：

- `UserInfo`：`AgentId`、`TenantId`、`UserId`、`Username`
- `ConsoleConfig` / `ChatConfig` / `GeneralConfigMap`：控制台标题与提示、通话配置、通用配置表（后两者为自由键值 map）
- `IntelligentSearchConfig`：`ProductDescription`、`SearchSamples`（含 `Prompt`、`Text`、`Articles[Title/Url/Select/Stared]`）、`SearchSources`、`CopilotPreciseSearchSources`
- `SearchSources`：下拉列表（`Label` / `Value`，如「夸克通用搜索」→ `SystemSearch`）
- `SearchSourceList`：`Code` 取值 `SystemSearch`（系统内置搜索）、`CustomSemanticSearch`（自建语义索引）、`ThirdSearch`（三方 API 搜索），配合 `DatasetName`
- `MiaosouConfig`：`UseDocSize` / `MaxDocSize`（数据集文档用量与上限）、`ModelInfos`（智能搜索支持的模型，如 `ModelName=全妙-Max`、`ModelId=quanmiao-max`）
- `WanxiangImageSizeConfig` / `WanxiangImageStyleConfig`：万相图片尺寸（`1:1` → `1024*1024`）与风格（`Name` / `Pic` / `Value`，默认风格 code 为 `<auto>`）
- `SlrAuthorized`：SLR 是否已授权

详见 [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md)。

## 使用方式

典型集成顺序：

1. 调用 `ListVersions` 确认版本有效（`VersionStatus=0`）、并发与试用配额是否充足。
2. 调用 `GetProperties` 拉取可用模型列表（`MiaosouConfig.ModelInfos`）、搜索源（`SearchSourceList`）、图片尺寸/风格等，用于初始化前端选项或后端默认参数；同时检查 `SlrAuthorized`。
3. 调用 `CreateToken` 获取临时 Token，用于在线推理调用；根据 `ExpiredTime` 在到期前重新获取，不要长期缓存。
4. 推理任务完成后，用 `ListDialogues` 按 `TaskId` / 时间范围 / `DialogueType` 分页回捞历史，`TaskId` 相同的记录构成一组多轮对话。

所有接口可在 OpenAPI Explorer 中先行调试，再复制生成的 SDK 代码；生产调用需按阿里云 OpenAPI 签名规则使用 AccessKey，并为 RAM 用户/角色授予上表对应的 `aimiaobi:*` Action。

## 限制和注意事项

- Token 为**临时**凭证，必须以 `ExpiredTime` 为准做过期判断与刷新；文档未给出固定有效时长，不要硬编码。
- `ListDialogues` 默认 `DialogueType=2`（智搜）。若需查询创作历史，必须显式传 `1`，否则会漏数据。
- `ListDialogues` 的 `TaskId` 是「对话分组」语义而非单次请求 ID：复用同一 `TaskId` 会把多次任务归入同一组对话。
- `ListVersions` 的 `Quota` / `UseQuota` 仅对试用版有意义；`VersionStatus` 只有 0/1/2 三个合法值，需据此引导续费或购买。
- `GetProperties` 中 `ChatConfig`、`GeneralConfigMap` 为开放 map，字段可能随版本变化，解析时应做兼容与缺省处理。
- 四个接口均不支持资源级授权，RAM 策略中资源需写 `*`，无法按业务空间做细粒度隔离；跨空间隔离依赖 `AgentKey` 本身。

> **注意**：`ListVersions` 与 `GetProperties` 的「正常返回示例」中 `Code` 为 `DataNotExists`、`Message` 为「数据不存在」，却同时 `Success: true`、`HttpStatusCode: 200`。示例值仅为占位，实际成功响应的 `Code` 应为 `successful`；判断成败请以 `Success` 与 `Code` 组合为准，不要照抄示例。

> **注意**：`ListVersions` 示例中 `VersionStatus: 87` 超出文档定义的 0/1/2 枚举，`EndTime`（2023-04-23）早于 `StartTime`（2023-05-27），且 `ProductType: CUSTOMIZE` 与 `VersionName: 试用版`、`VersionDetail: 标准版-公共并发：1并发` 互相矛盾。这些均为文档示例数据错误，请以字段定义与线上实际返回为准。

> **注意**：`ProductType` 中 `STANDARD` 在文档里被描述为「专业版」，而 `VersionDetail` 示例文案使用「标准版」，命名不一致；对接时请以 `ProductType` 枚举值做逻辑判断，避免依赖中文版本名。

> **注意**：`GetProperties` 的 `UserInfo.AgentId / TenantId / UserId` 在参数表中标注为 string，但 JSON 示例中为数字（`1`）。反序列化时建议按宽松类型（字符串或数字）处理，避免类型异常。

## 来源文档

- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)


