# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

本页汇总 AiMiaoBi（2023-08-01 版本）「通用接口 - 通用配置」目录下的 5 个 OpenAPI，用于在百炼业务空间（Workspace）维度读写妙搜（搜索生成）相关的阈值与 Prompt 模版配置。这组接口是标准的 CRUD + 列表分页模型，配置项以 `ConfigKey` 唯一标识、`ConfigValue` 以字符串承载，适合在应用侧做搜索召回阈值调优和答案总结 Prompt 定制。

## 接口清单

目录索引见 [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md)。

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateGeneralConfig | 创建配置项 | `aimiaobi:CreateGeneralConfig` | create |
| ListGeneralConfigs | 分页列出配置项 | `aimiaobi:ListGeneralConfigs` | list |
| GetGeneralConfig | 查询单个配置项详情 | `aimiaobi:GetGeneralConfig` | get |
| UpdateGeneralConfig | 修改配置项值 | `aimiaobi:UpdateGeneralConfig` | update |
| DeleteGeneralConfig | 删除配置项 | `aimiaobi:DeleteGeneralConfig` | delete |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字、无关联操作。授权时需在 RAM 策略的 `Action` 中写入上表对应的权限点。

## 关键参数

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是（全部接口） | 百炼业务空间唯一标识，形如 `llm-xxxx` |
| ConfigKey | string | Create / Get / Update / Delete 必填 | 配置项唯一标识 |
| ConfigValue | string | Create / Update 必填 | 配置项值，统一以字符串传递 |
| PageNumber | integer | List 可选 | 当前页，默认 1 |
| PageSize | integer | List 可选 | 每页条数 |

### 支持的 ConfigKey

[CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 与 [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) 给出的枚举一致：

| ConfigKey | 值类型 | 含义 |
| --- | --- | --- |
| `searchGenerate.searchTextMinScore` | double | 妙搜-数据源-文本搜索阈值 |
| `searchGenerate.searchImageMinScore` | double | 妙搜-数据源-图片搜索阈值 |
| `searchGenerate.searchVideoMinScore` | double | 妙搜-数据源-视频搜索阈值 |
| `searchGenerate.searchAudioMinScore` | double | 妙搜-数据源-音频搜索阈值 |
| `searchGenerate.sumQaAgentPrompt` | string | 问答式搜索-通用-总结生成答案-纯文本 Prompt 模版 |
| `searchGenerate.sumQaAgentVlPrompt` | string | 问答式搜索-通用-总结生成答案-文本&图片 Prompt 模版 |
| `searchGenerate.sumQaEnhanceAgentPrompt` | string | 问答式搜索-深度-总结生成答案-纯文本 Prompt 模版 |
| `searchGenerate.sumQaEnhanceAgentVlPrompt` | string | 问答式搜索-深度-总结生成答案-文本&图片 Prompt 模版 |

> **注意**：`ConfigValue` 的请求类型固定为 `string`，即使配置本身是 double（如各类 `MinScore`），也需以字符串形式传入（例如 `"0.35"`），由服务端按 `ConfigValueType` 解析。文档未给出阈值的取值区间与默认值，建议先用 GetGeneralConfig 读取现值再改动。

### 返回结构

- 公共字段：`RequestId`、`Success`（boolean）、`Code`、`Message`、`HttpStatusCode`。
- `Data`（Create / Get / Update）：对象，含 `ConfigKey`、`ConfigValue`、`ConfigValueType`、`ConfigDesc`。
- `Data`（List）：`array<object>`，元素结构同上；外层额外返回 `PageNumber`、`PageSize`、`TotalCount`。
- Delete 不返回 `Data`，仅返回公共字段。

List 的返回样例：

```json
{
  "Data": [
    {
      "ConfigKey": "xxx",
      "ConfigValue": "xxx",
      "ConfigValueType": "CustomSemanticSearch",
      "ConfigDesc": "xxx"
    }
  ],
  "PageNumber": 1,
  "TotalCount": 100,
  "PageSize": 10,
  "Success": true,
  "Code": "NoData",
  "Message": "success",
  "HttpStatusCode": 200,
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5"
}
```

## 使用方式

1. 获取 `WorkspaceId`（百炼业务空间标识），所有接口均以此为作用域，配置不跨空间共享。
2. 在 OpenAPI Explorer 中直接调试并生成 SDK 代码，免去自行计算签名：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateGeneralConfig`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListGeneralConfigs`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetGeneralConfig`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/UpdateGeneralConfig`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DeleteGeneralConfig`
3. 为调用方（RAM 用户/角色）授予对应 Action；只读场景仅需 `GetGeneralConfig` + `ListGeneralConfigs`。
4. 典型调优流程：`ListGeneralConfigs` 盘点现有配置 → `GetGeneralConfig` 读取目标项 → 不存在则 `CreateGeneralConfig`，已存在则 `UpdateGeneralConfig` → 再次 Get 校验生效值。
5. 判断调用结果以 `Success` 为准，不要仅依赖 `HttpStatusCode == 200`；失败时结合 `Code` / `Message` 定位，完整错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制与注意事项

- **作用域限制**：配置绑定 `WorkspaceId`，无跨空间批量操作接口；List 仅支持分页，不支持按 `ConfigKey` 前缀过滤，需要客户端自行筛选。
- **枚举收敛**：写入类接口仅支持上表 8 个 `ConfigKey`，传入未列出的 key 行为未定义，不要将其当作通用 KV 存储使用。
- **删除不可逆**：`DeleteGeneralConfig` 只需 `WorkspaceId` + `ConfigKey`，无软删除/恢复接口，删除后需重新 Create。
- **版本时间**：5 个接口的变更历史均为 2025-11-12「新增 OpenAPI」，属于较新的能力，旧版 SDK 可能不包含对应方法，需升级 SDK 或直接用 OpenAPI Explorer 生成的代码。

> **注意**：[CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 的「正常返回示例」中 `Success` 为 `false`、`Code` 为 `DataNotExists`、`Message` 为「数据不存在」，同时 `HttpStatusCode` 为 200，这是文档占位示例而非真实成功响应，不能作为成功判定依据。

> **注意**：[ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) 中 `ConfigValueType` 的示例值为 `CustomSemanticSearch`，与 Create/Update 中声明的 double / string 类型体系不一致，疑为其他配置场景遗留的示例值；实际类型请以 Get 返回的 `ConfigValueType` 为准。

> **注意**：各接口文档在「授权信息」说明中把访问级别描述为「写入（Write）、读取（Read）、列出（List）」，但表格实际取值为 `create` / `get` / `list` / `update` / `delete`。编写 RAM 策略时以 Action 名称为准，不要按说明文字推断级别。

> **注意**：[GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) 未说明配置项不存在时的返回形态（是 `Data` 为空还是返回错误码），调用方需对 `Data == null` 做兜底处理。

## 来源文档

- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)


