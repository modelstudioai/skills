# agent development api aimiaobi 2023 08 01 dir universal interface

本页汇总 AiMiaoBi（AI 妙笔 / 全妙解决方案）`2023-08-01` 版本 OpenAPI 中「通用接口」目录下的 4 个 API：`CreateToken`、`ListDialogues`、`ListVersions`、`GetProperties`。这些接口不直接执行创作或推理，而是为在线推理场景提供授权凭证、历史记录查询、版本/配额查询和前端配置元数据，是集成妙笔能力时的基础设施层。目录索引见 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)。

## 接口清单

| API | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateToken | 创建在线推理 API 的临时 Token | `aimiaobi:CreateToken` | create |
| ListDialogues | 分页查询在线推理场景的生成历史 | `aimiaobi:ListDialogues` | list |
| ListVersions | 查询用户已购买的版本、并发与配额 | `aimiaobi:ListVersions` | list |
| GetProperties | 获取风格、搜索源、模型等配置元数据 | `aimiaobi:GetProperties` | get |

四个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 公共约定

- **AgentKey**：所有 4 个接口唯一的必填请求参数，`string` 类型，表示业务空间唯一标识（形如 `xxxxx_p_efm`、`..._p_beebot_public`）。获取方式参见阿里云文档「获取 AccessKey、AppId 与 AgentKey」。
- **响应包装**：统一返回 `Code`（业务状态码，成功为 `successful`）、`Message`、`RequestId`、`HttpStatusCode`、`Success`（boolean）与 `Data`。判断成功应以 `Success` / `Code` 为准，而非仅看 HTTP 200。
- **调试**：均可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateToken`（替换末段为对应 API 名）。
- **错误码**：统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 关键参数与返回字段

### CreateToken — 获取授权 token

请求仅 `AgentKey`。返回 `Data` 中：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Token | string | 访问授权码，用于在线推理 API 调用 |
| ExpiredTime | long | 有效期，毫秒级 Unix 时间戳（如 `1705388704855`） |

详见 [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md)。

### ListDialogues — 生成历史列表

请求参数（除 `AgentKey` 外均可选）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| TaskId | string | 任务唯一标识；默认无需填写，由系统生成。后续任务传入相同 TaskId 表示属于同一组对话 |
| StartTime / EndTime | string | 时间范围，格式 `2024-01-04 11:46:07` |
| DialogueType | integer | 生成类型：`1` 创作，`2` 智搜（默认） |
| Current | integer | 当前页码 |
| Size | integer | 每页条数，默认 10 |

返回顶层含 `Current`、`Size`、`Total` 分页信息，`Data` 为数组，每项包含 `User`（用户输入）、`Bot`（模型生成内容）、`TaskId`、`DialogueType`、`CreateTime`、`CreateUser`。多轮上下文回溯可通过同一 `TaskId` 过滤实现，详见 [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md)。

### ListVersions — 获取版本信息

请求仅 `AgentKey`，`Data` 为版本对象数组，关键字段：

- `ProductType`：`TRIAL` 试用版 / `STANDARD` 专业版 / `CUSTOMIZE` 定制版。
- `VersionStatus`：`0` 有效、`1` 版本过期（跳续费页）、`2` 版本不可用（跳购买页）。
- `ConcurrentCount` / `InstanceCount` / `InstanceId` / `OrderId`：并发数、实例数与实例、订单标识。
- `Quota` / `UseQuota`：试用版限额次数与已使用次数，可用于调用前的配额校验。
- `StartTime` / `EndTime`：服务起止时间（字符串日期时间）。
- `VersionName` / `VersionDetail`：展示用版本名与明细（如「标准版-公共并发：1并发」）。

字段定义见 [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md)。

### GetProperties — 获取配置信息

请求仅 `AgentKey`，返回结构较大，按用途分组：

| 分组 | 字段 | 用途 |
| --- | --- | --- |
| 模型 | `MiaosouConfig.ModelInfos[]`（`ModelName`、`ModelId`） | 智能搜索支持的模型列表，如 `全妙-Max` / `quanmiao-max` |
| 数据集配额 | `MiaosouConfig.UseDocSize` / `MaxDocSize` | 妙搜数据集已用/可用文档数 |
| 搜索源 | 顶层 `SearchSources[]`（`Label`/`Value`）、`SearchSourceList[]`（`Code`/`Name`/`DatasetName`） | 下拉选项与指定搜索源；`Code` 取值 `SystemSearch`（系统内置）、`CustomSemanticSearch`（自建语义索引）、`ThirdSearch`（三方 API） |
| 智搜配置 | `IntelligentSearchConfig`：`ProductDescription`、`SearchSamples[]`（`Prompt`、`Text`、`Articles[]`）、`SearchSources[]`、`CopilotPreciseSearchSources[]` | 首页文案、推荐样例与搜索源/妙搜精搜数据集 |
| 文生图 | `WanxiangImageSizeConfig[]`（`Name` 比例 / `Value` 像素）、`WanxiangImageStyleConfig[]`（`Name`、`Pic`、`Value` 风格 code，如 `<auto>`） | 万相图片尺寸与风格枚举 |
| 用户与租户 | `UserInfo`：`AgentId`、`TenantId`、`UserId`、`Username`；`SlrAuthorized` | 身份信息与 SLR 授权状态 |
| 其他 | `ChatConfig`、`GeneralConfigMap`、`ConsoleConfig`（`Title`、`TipContent`） | 自由 KV 配置与控制台展示项 |

完整结构见 [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md)。

## 使用方式

推荐的集成顺序：

1. 用主账号/RAM 用户的 AK 调用 `ListVersions`，确认 `VersionStatus == 0` 且配额（`Quota - UseQuota`、`ConcurrentCount`）满足需求。
2. 调用 `GetProperties` 拉取可用 `ModelId`、搜索源 `Code`/`DatasetName`、图片尺寸与风格枚举，用于构造后续创作/智搜请求参数并渲染前端选项。
3. 调用 `CreateToken` 获取临时 Token，携带该 Token 访问在线推理接口；根据 `ExpiredTime` 提前刷新，不要长期缓存。
4. 需要展示或续接会话时，调用 `ListDialogues`（按 `TaskId`、`DialogueType`、时间范围过滤，`Current`/`Size` 分页）。

RAM 授权示例（Action 粒度）：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "aimiaobi:CreateToken",
        "aimiaobi:ListDialogues",
        "aimiaobi:ListVersions",
        "aimiaobi:GetProperties"
      ],
      "Resource": "*"
    }
  ]
}
```

## 限制和注意事项

- 四个接口均不支持资源级授权，`Resource` 只能写 `*`；权限隔离需依赖 `AgentKey` 所对应的业务空间。
- `CreateToken` 生成的是**临时** Token，文档未给出固定有效时长，必须以实现返回的 `ExpiredTime` 为准做过期判断与续签。
- `ListDialogues` 的 `DialogueType` 默认为 `2`（智搜）。若需查询创作历史，必须显式传 `1`，否则结果会缺失。
- `TaskId` 是分组语义而非唯一主键：复用同一 `TaskId` 会把多次任务归入同一组对话，跨会话请勿复用。
- 时间字段格式不统一：`CreateToken.ExpiredTime` 为毫秒时间戳（long），而 `ListDialogues`、`ListVersions` 的时间为 `yyyy-MM-dd HH:mm:ss` 字符串，解析时需区分。

> **注意**：`ListVersions` 与 `GetProperties` 的官方「正常返回示例」中 `Code` 为 `DataNotExists`、`Message` 为「数据不存在」，但 `Success` 为 `true`、`HttpStatusCode` 为 `200`。这是文档示例值填充问题，不代表真实成功语义。生产代码请以 `Success` 与 `Code == "successful"` 联合判断，并对 `Data` 为空做兜底。

> **注意**：`ListVersions` 示例中 `VersionStatus` 为 `87`，超出文档定义的枚举 `0/1/2`；`EndTime`（2023-04-23）早于 `StartTime`（2023-05-27）；`UseQuota`（65）大于 `Quota`（13）。这些均为占位示例值，不可作为真实取值范围或业务约束的依据。

> **注意**：`GetProperties` 中 `UserInfo.AgentId`/`TenantId`/`UserId` 在参数表中标注为 `string`，但 JSON 示例中为数字 `1`。反序列化时建议按宽松类型（字符串或数字）处理，避免强类型 SDK 报错。

> **注意**：`SearchSources` 字段名在 `GetProperties` 中出现于两个层级且结构不同——顶层为 `{Label, Value}` 的下拉选项，`IntelligentSearchConfig.SearchSources` 为 `{Code, DatasetName, Name}` 的数据集描述。同时 `SearchSourceList` 与 `CopilotPreciseSearchSources` 语义相近，文档未说明优先级，接入时建议以实际返回为准并向服务方确认。

> **注意**：`ChatConfig` 与 `GeneralConfigMap` 为开放式 KV（示例中为 `test`/`test2` 占位），字段不保证稳定，不要在其上构建强依赖逻辑。

## 来源文档

- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)


