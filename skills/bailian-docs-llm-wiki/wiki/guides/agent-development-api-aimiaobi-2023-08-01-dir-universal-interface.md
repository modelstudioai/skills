# agent development api aimiaobi 2023 08 01 dir universal interface

AI 妙笔（AiMiaoBi）`2023-08-01` 版本 OpenAPI 中的「通用接口」分组，提供跨业务场景的基础能力：临时授权 Token、生成历史查询、配置元数据读取和已购版本信息查询。这些接口不直接产出内容，而是在线推理链路的前置与辅助环节，通常配合创作类、智搜类接口一起使用。完整清单见 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)。

## 接口一览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateToken | 创建在线推理 API 的临时 Token | `aimiaobi:CreateToken` | create |
| ListDialogues | 分页查询在线推理场景的历史记录 | `aimiaobi:ListDialogues` | list |
| GetProperties | 获取风格、搜索源、模型等配置元数据 | `aimiaobi:GetProperties` | get |
| ListVersions | 获取用户已购买的版本 / 配额信息 | `aimiaobi:ListVersions` | list |

四个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，也没有条件关键字和关联操作依赖。

## 公共约定

- **AgentKey**：所有接口的唯一必填参数，业务空间标识，形如 `xxxxx_p_efm`。获取方式参见官方文档 [GetAccessKey、AppId 与 AgentKey](https://help.aliyun.com/zh/model-studio/get-accesskey-appid-and-agentkey)。
- **统一响应结构**：`Code`（业务状态码）、`HttpStatusCode`、`Message`、`RequestId`、`Success`、`Data`。判断成功应以 `Success == true` 为准，而非仅看 HTTP 200。
- **调试**：均可在 OpenAPI Explorer 中免签名直接运行并生成 SDK 示例，入口为 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ActionName>`。
- **错误码**：统一查阅 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：[GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) 与 [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) 的「正常返回示例」中 `Code` 为 `DataNotExists`、`Message` 为「数据不存在」，但 `Success` 仍为 `true`。这是文档示例取值不一致，实际集成时请以 `Success` 字段判定结果，并对 `Data` 为空的情况做兜底。

## CreateToken：获取授权 Token

用于换取调用在线推理 API 的临时凭证。

- 请求参数：仅 `AgentKey`（string，必填）。
- 关键返回字段：
  - `Data.Token`：访问授权码，UUID 形式。
  - `Data.ExpiredTime`：有效期，long 型毫秒时间戳（示例 `1705388704855`）。

```json
{
  "Code": "successful",
  "Data": {
    "ExpiredTime": 1705388704855,
    "Token": "1813ceee-7fe5-41b4-87e5-982a4d18cca5"
  },
  "HttpStatusCode": 200,
  "Success": true
}
```

实践建议：按 `ExpiredTime` 提前刷新并缓存 Token，避免每次推理都调用一次 CreateToken；Token 属于敏感凭证，不要下发到不可信客户端或写入日志。详见 [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md)。

## ListDialogues：生成历史列表

分页拉取在线推理产生的对话记录，可用于历史回显、审计和二次分析。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| TaskId | string | 否 | 任务标识；默认无需填写由系统生成，多次任务传入相同 TaskId 表示同一组对话 |
| StartTime / EndTime | string | 否 | 时间范围，格式 `2024-01-04 11:46:07` |
| DialogueType | integer | 否 | 1=创作，2=智搜（默认） |
| Current | integer | 否 | 当前页码 |
| Size | integer | 否 | 每页条数，默认 10 |

返回体在公共字段外附带分页信息 `Current` / `Size` / `Total`，`Data` 为数组，单条记录包含 `User`（用户输入）、`Bot`（模型生成）、`DialogueType`、`TaskId`、`CreateTime`、`CreateUser`。

要点：`TaskId` 是会话分组的唯一手段——需要多轮上下文归属同一会话时，务必在推理侧固定传入同一个 TaskId，再据此过滤历史。参数与返回定义见 [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md)。

## GetProperties：获取配置信息

一次性返回业务空间的界面与推理元数据配置，适合前端初始化时调用。主要配置块：

- `ConsoleConfig`：控制台标题（如「AI妙笔」）与提示文案。
- `ChatConfig` / `GeneralConfigMap`：通话配置与通用配置表，键值结构不固定。
- `IntelligentSearchConfig`：智搜首页描述、推荐样例（`SearchSamples`，含 `Prompt`、`Text`、`Articles`）、搜索源与妙搜精准搜索源。
- `SearchSources` / `SearchSourceList`：搜索源下拉与实际生效列表。`Code` 取值语义为 `SystemSearch`（系统内置搜索）、`CustomSemanticSearch`（自建语义索引）、`ThirdSearch`（三方 API 搜索）。
- `WanxiangImageSizeConfig` / `WanxiangImageStyleConfig`：万相图片尺寸（如 `1:1` → `1024*1024`）与风格（`Value` 可为 `<auto>`）。
- `MiaosouConfig`：妙搜数据集用量 `UseDocSize` / `MaxDocSize`，以及 `ModelInfos` 智能搜索支持的模型列表。
- `UserInfo`：`AgentId`、`TenantId`、`UserId`、`Username`。
- `SlrAuthorized`：服务关联角色（SLR）是否已授权，未授权时相关搜索能力可能不可用。

### 可用模型

模型清单不是硬编码常量，而是通过 `GetProperties` 的 `Data.MiaosouConfig.ModelInfos` 动态下发，每项含 `ModelName`（展示名）与 `ModelId`（调用标识）。文档给出的示例为 `全妙-Max` / `quanmiao-max`。集成时应以接口实际返回为准，不要在代码中写死模型 ID。

> **注意**：`UserInfo` 各字段在参数表中声明为 string，但 JSON 示例里 `AgentId`、`TenantId`、`UserId` 输出为数字 `1`。反序列化时建议按宽松类型（字符串或数字皆可）处理，避免类型不匹配报错。

## ListVersions：获取版本信息

返回当前账号在该业务空间下已购买的版本数组，用于配额校验与到期提醒。关键字段：

- `ProductType`：`TRIAL`（试用版）、`STANDARD`（专业版）、`CUSTOMIZE`（定制版）。
- `VersionStatus`：`0` 有效、`1` 版本过期（跳续费页）、`2` 版本不可用（跳购买页）。
- `Quota` / `UseQuota`：试用版限额次数与已用次数。
- `ConcurrentCount` / `InstanceCount` / `InstanceId`：并发数、实例数与实例 ID。
- `StartTime` / `EndTime`：服务起止时间；`OrderId`、`VersionName`、`VersionDetail` 为订单与版本描述。

> **注意**：文档示例存在自相矛盾的取值——`ProductType` 为 `CUSTOMIZE` 而 `VersionName` 为「试用版」、`VersionDetail` 为「标准版-公共并发：1并发」；`VersionStatus` 示例值 `87` 超出枚举范围；`EndTime`（2023-04-23）早于 `StartTime`（2023-05-27）。这些均为占位示例，不代表真实语义。判断版本可用性请以 `ProductType` + `VersionStatus` 枚举为准，并对未知枚举值做降级处理。

## 典型调用顺序

1. 调用 `GetProperties` 拉取配置：确认可用模型、搜索源、`SlrAuthorized` 状态。
2. 调用 `ListVersions` 校验版本有效性与剩余配额（试用版关注 `Quota - UseQuota`）。
3. 调用 `CreateToken` 获取临时 Token，缓存至 `ExpiredTime` 前。
4. 携带 Token 调用创作 / 智搜等推理接口，固定 `TaskId` 以归组会话。
5. 通过 `ListDialogues` 按 `TaskId`、时间范围与 `DialogueType` 回捞历史。

## 限制与注意事项

- 四个接口均不支持资源级 RAM 授权，权限粒度只能到 Action 级别，多业务空间隔离需依赖 `AgentKey` 本身的分发管控。
- `AgentKey` 后缀因产品形态而异（示例中出现 `_p_efm`、`_efm`、`_p_beebot_public`），不要自行拼接或截断，直接使用控制台下发值。
- 时间字段格式不统一：`ListDialogues` / `ListVersions` 使用 `yyyy-MM-dd HH:mm:ss` 字符串，`CreateToken.ExpiredTime` 使用毫秒时间戳，解析时需分别处理。
- 分页仅 `ListDialogues` 支持（`Current` / `Size` / `Total`），`ListVersions` 与 `GetProperties` 返回全量结构，配置项较多时注意响应体积。
- 文档未给出各接口的 QPS 限制与 Token 具体有效时长，生产环境请自行做限流、重试与退避，并以实际返回的 `ExpiredTime` 计算刷新时机。

## 来源文档

- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)


