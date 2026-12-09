# agent development api aimiaobi 2023 08 01 dir universal interface

AI妙笔（AiMiaoBi）API 版本 `2023-08-01` 下的通用接口分组，提供在线推理场景所需的基础能力：授权 Token 获取、生成历史查询、已购版本信息查询以及业务空间配置读取。这组接口不直接执行内容生成，而是为创作/智搜等推理接口提供鉴权与元数据支撑。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填参数。

## 接口清单

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateToken | 创建在线推理 API 的临时 Token | `aimiaobi:CreateToken` | create |
| ListDialogues | 分页查询在线推理生成历史 | `aimiaobi:ListDialogues` | list |
| ListVersions | 查询用户已购买的版本/实例信息 | `aimiaobi:ListVersions` | list |
| GetProperties | 读取业务空间的风格、搜索源、模型等配置 | `aimiaobi:GetProperties` | get |

完整目录见 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)。四个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。

## 关键参数

### 公共参数

- **AgentKey**（string，必填）：业务空间唯一标识，形如 `xxxxx_p_efm`。四个接口共用，需先在控制台获取 AccessKey / AppId / AgentKey。

### CreateToken

仅需 `AgentKey`。返回 `Data.Token`（访问授权码）与 `Data.ExpiredTime`（有效期，毫秒时间戳）。详见 [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md)。

```json
{
  "Code": "successful",
  "Data": { "ExpiredTime": 1705388704855, "Token": "1813ceee-7fe5-41b4-87e5-982a4d18cca5" },
  "HttpStatusCode": 200,
  "Success": true
}
```

### ListDialogues

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| TaskId | string | 否 | 任务标识；默认由系统生成，传入相同 TaskId 的任务视为同一组对话 |
| StartTime / EndTime | string | 否 | 时间范围，格式 `2024-01-04 11:46:07` |
| DialogueType | integer | 否 | 1=创作，2=智搜（默认） |
| Current | integer | 否 | 页码 |
| Size | integer | 否 | 每页条数，默认 10 |

返回 `Data[]`，每条包含 `User`（用户输入）、`Bot`（模型输出）、`TaskId`、`DialogueType`、`CreateTime`、`CreateUser`，外层带 `Current` / `Size` / `Total` 分页字段。参数定义见 [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md)。

### ListVersions

仅需 `AgentKey`，返回版本数组，关键字段：

- `ProductType`：`TRIAL`（试用版）/ `STANDARD`（专业版）/ `CUSTOMIZE`（定制版）
- `VersionStatus`：`0` 有效、`1` 版本过期（跳续费页）、`2` 版本不可用（跳购买页）
- `ConcurrentCount` / `InstanceCount` / `InstanceId` / `OrderId`：并发与实例配额
- `Quota` / `UseQuota`：试用版限额次数与已用次数
- `StartTime` / `EndTime`：服务起止时间

> **注意**：[ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) 的示例值存在自相矛盾之处：`VersionStatus` 示例为 `87`（枚举仅定义 0/1/2）、`ProductType` 为 `CUSTOMIZE` 而 `VersionName` 为「试用版」、`EndTime` 早于 `StartTime`，且 `Code` 为 `DataNotExists` 却 `Success: true`。这些均为文档占位示例，实际取值请以枚举定义和线上返回为准，不要据此编写断言逻辑。

### GetProperties

仅需 `AgentKey`，返回结构较大的配置对象，主要分块：

- `UserInfo`：`AgentId` / `TenantId` / `UserId` / `Username`
- `ConsoleConfig`、`ChatConfig`、`GeneralConfigMap`：控制台标题、提示语及通用配置（后两者为自由 map）
- `IntelligentSearchConfig`：智搜首页描述、推荐样例（`SearchSamples`，含文章列表与 [prompt](prompt.md)）、搜索源与妙搜精准搜索源
- `SearchSources` / `SearchSourceList`：搜索源下拉与指定列表，`Code` 取值 `SystemSearch`（系统内置）、`CustomSemanticSearch`（自建语义索引）、`ThirdSearch`（三方 API）
- `WanxiangImageSizeConfig` / `WanxiangImageStyleConfig`：万相图片尺寸比例（如 `1:1` → `1024*1024`）与风格（`Value` 可为 `<auto>`）
- `MiaosouConfig`：`UseDocSize` / `MaxDocSize` 文档配额，以及 `ModelInfos` 智能搜索支持的模型列表（如 `ModelName: 全妙-Max`，`ModelId: quanmiao-max`）
- `SlrAuthorized`：服务关联角色（SLR）是否已授权

字段全集见 [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md)。

> **注意**：GetProperties 返回参数表中 `UserInfo.AgentId/TenantId/UserId` 声明为 string，但 JSON 示例中为数字 `1`。反序列化时建议按宽松类型处理或统一转字符串。

## 使用方式

1. 在控制台获取 `AgentKey`，并为调用方 RAM 用户/角色授予对应 `aimiaobi:*` Action。
2. 调用 `CreateToken` 拿到临时 Token，缓存至 `ExpiredTime` 前复用，避免每次推理都重新申请。
3. 通过 `GetProperties` 拉取可用模型（`MiaosouConfig.ModelInfos`）、搜索源和图片风格，用于渲染前端选项或校验请求参数合法性。
4. 通过 `ListVersions` 检查 `VersionStatus` 与并发/配额，决定是否需要引导续费或降并发。
5. 推理完成后用 `ListDialogues` 按 `TaskId` 或时间范围回查会话记录；同一轮多任务对话请显式传入相同 `TaskId`。

调试可直接在 OpenAPI Explorer 运行（免签名并自动生成 SDK 示例）：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateToken`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListDialogues`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListVersions`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetProperties`

## 限制与注意事项

- **响应判定**：统一以 `Success`（boolean）+ `Code`（`successful` 为成功）判断，`HttpStatusCode` 为 200 不代表业务成功；失败原因看 `Message`，排障时携带 `RequestId`。
- **Token 时效**：`ExpiredTime` 为毫秒级时间戳，需在到期前刷新；文档未给出固定 TTL，请以返回值为准。
- **分页默认值**：ListDialogues 的 `Size` 默认 10，`DialogueType` 默认 2（智搜）。查询创作历史必须显式传 `DialogueType=1`。
- **时间格式**：ListDialogues 的 `StartTime`/`EndTime` 与 ListVersions 的时间字段均为 `yyyy-MM-dd HH:mm:ss` 字符串，非时间戳，注意与 Token 的 `ExpiredTime` 区分。
- **配额约束**：试用版受 `Quota`/`UseQuota` 限制，妙搜数据集受 `MaxDocSize` 限制，并发受 `ConcurrentCount` 限制；超限前应做前置校验。
- **错误码**：统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 来源文档

- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)


