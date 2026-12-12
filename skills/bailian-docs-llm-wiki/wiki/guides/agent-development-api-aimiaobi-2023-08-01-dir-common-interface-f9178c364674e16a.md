# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

本页汇总 AiMiaoBi（2023-08-01 版本）OpenAPI 中「通用接口 - 通用配置」目录下的 5 个接口，用于在指定百炼业务空间（Workspace）内对妙搜相关的通用配置项进行增删改查。配置项以 `ConfigKey` / `ConfigValue` 键值对形式存储，主要覆盖搜索相似度阈值与问答式搜索的总结生成 Prompt 模板。目录结构见 [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md)。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateGeneralConfig | 创建配置项 | `aimiaobi:CreateGeneralConfig` | create |
| ListGeneralConfigs | 分页列出配置项 | `aimiaobi:ListGeneralConfigs` | list |
| GetGeneralConfig | 按 Key 查询单个配置 | `aimiaobi:GetGeneralConfig` | get |
| UpdateGeneralConfig | 修改配置值 | `aimiaobi:UpdateGeneralConfig` | update |
| DeleteGeneralConfig | 删除配置项 | `aimiaobi:DeleteGeneralConfig` | delete |

五个接口均不支持资源级授权，资源类型为「全部资源」（`*`），无条件关键字、无关联操作。

## 关键参数

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是（全部接口） | 百炼业务空间唯一标识，形如 `llm-xxxx` |
| ConfigKey | string | Create / Get / Update / Delete 必填 | 配置项唯一标识 |
| ConfigValue | string | Create / Update 必填 | 配置值，统一以字符串传递 |
| PageNumber | integer | 否（仅 List） | 当前页，默认 1 |
| PageSize | integer | 否（仅 List） | 每页条数 |

### 支持的 ConfigKey

[CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 与 [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) 列出的可写配置项一致：

| ConfigKey | 值类型 | 含义 |
| --- | --- | --- |
| `searchGenerate.searchTextMinScore` | double | 妙搜-数据源-文本搜索阈值 |
| `searchGenerate.searchImageMinScore` | double | 妙搜-数据源-图片搜索阈值 |
| `searchGenerate.searchVideoMinScore` | double | 妙搜-数据源-视频搜索阈值 |
| `searchGenerate.searchAudioMinScore` | double | 妙搜-数据源-音频搜索阈值 |
| `searchGenerate.sumQaAgentPrompt` | string | 问答式搜索-通用-总结生成答案-纯文本 Prompt 模板 |
| `searchGenerate.sumQaAgentVlPrompt` | string | 问答式搜索-通用-总结生成答案-文本&图片 Prompt 模板 |
| `searchGenerate.sumQaEnhanceAgentPrompt` | string | 问答式搜索-深度-总结生成答案-纯文本 Prompt 模板 |
| `searchGenerate.sumQaEnhanceAgentVlPrompt` | string | 问答式搜索-深度-总结生成答案-文本&图片 Prompt 模板 |

> **注意**：阈值类配置的语义类型为 double，但 `ConfigValue` 的请求类型是 string，需自行序列化为数字字符串（如 `"0.35"`）；服务端返回的 `ConfigValueType` 才反映真实类型。

## 使用方式

1. **获取 WorkspaceId**：所有接口都以业务空间为作用域，先取得目标 Workspace 的 ID。
2. **授权**：为 RAM 用户/角色授予对应的 `aimiaobi:*GeneralConfig*` Action，资源写 `*`。
3. **调试与生成代码**：可在 OpenAPI Explorer 中直接运行接口（免签名），成功后自动生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateGeneralConfig`，其余接口替换末尾接口名即可。
4. **典型流程**：`ListGeneralConfigs` 查看现有配置 → `CreateGeneralConfig` 写入新 Key 或 `UpdateGeneralConfig` 覆盖已有 Key → `GetGeneralConfig` 校验 → 不再需要时 `DeleteGeneralConfig` 删除（删除后回落为系统默认行为）。

### 返回结构

所有接口共享公共响应字段：`RequestId`、`Success`（true/false）、`Code`、`Message`、`HttpStatusCode`。

- Create / Get / Update：`Data` 为对象，含 `ConfigKey`、`ConfigValue`、`ConfigValueType`、`ConfigDesc`。
- List：`Data` 为对象数组，元素字段同上，另附 `PageNumber`、`PageSize`、`TotalCount` 分页信息，详见 [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md)。
- Delete：仅返回公共字段，无 `Data`，参见 [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md)。

List 返回示例：

```json
{
  "Data": [
    {
      "ConfigKey": "searchGenerate.searchTextMinScore",
      "ConfigValue": "0.35",
      "ConfigValueType": "CustomSemanticSearch",
      "ConfigDesc": "文本搜索阈值"
    }
  ],
  "PageNumber": 1,
  "PageSize": 10,
  "TotalCount": 100,
  "Success": true,
  "HttpStatusCode": 200,
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5"
}
```

## 限制和注意事项

- **判断成功以 `Success` 为准**，不要仅依赖 `HttpStatusCode == 200`。
- **配置项范围有限**：写入接口只支持上表列出的 8 个 Key，传入未列出的 Key 行为未定义；Get / Delete 的文档未限定 Key 范围，实际以业务空间内已存在的配置为准。
- **作用域隔离**：配置按 `WorkspaceId` 隔离，跨业务空间不共享；切换 Workspace 需重新配置。
- **Prompt 模板变更影响生成结果**：`sumQaAgent*Prompt` / `sumQaEnhanceAgent*Prompt` 直接作用于问答式搜索的总结环节，建议先用 Get 备份原值再 Update。
- **错误码**：统一查阅错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **版本时间**：五个接口的变更历史均记录为 2025-11-12「新增 OpenAPI」，属于较新能力，旧版 SDK 可能不包含对应方法，需升级。

> **注意**：[CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 的「正常返回示例」中 `Success` 为 `false`、`Code` 为 `DataNotExists`、`Message` 为「数据不存在」，与其他接口示例（`Success: true`、`Message: success`）不一致，应为文档示例占位值，不代表创建成功的真实响应。

> **注意**：`ConfigValueType` 在 List 文档中的示例值为 `CustomSemanticSearch`，而 [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) 等文档仅给出占位值 `xx`，且未提供枚举定义；不要按示例值硬编码类型判断逻辑。

> **注意**：各接口「授权信息」章节的通用说明将访问级别描述为 Write / Read / List，但表格实际取值为 create / list / get / update / delete。编写 RAM 策略时以表格中的 Action 名称为准，访问级别字段仅供分类参考。

## 来源文档

- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)


