# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

本页面汇总 AiMiaoBi（全妙）API `2023-08-01` 版本下「通用接口 - 通用配置」模块的五个 OpenAPI，用于在百炼业务空间内对妙搜相关配置项进行增删改查管理。这些接口主要服务于妙搜数据源搜索阈值和问答式搜索 Prompt 模版的运行时调整，适用于需要在应用层动态控制搜索与生成行为的开发者。

## 接口总览

根据 [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) 目录，该模块包含以下五个接口：

| 接口 | 操作 | RAM Action | 访问级别 |
|------|------|------------|----------|
| CreateGeneralConfig | 创建配置项 | `aimiaobi:CreateGeneralConfig` | create |
| ListGeneralConfigs | 分页列出配置项 | `aimiaobi:ListGeneralConfigs` | list |
| GetGeneralConfig | 查询单个配置详情 | `aimiaobi:GetGeneralConfig` | get |
| UpdateGeneralConfig | 修改已有配置项 | `aimiaobi:UpdateGeneralConfig` | update |
| DeleteGeneralConfig | 删除配置项 | `aimiaobi:DeleteGeneralConfig` | delete |

所有接口的资源类型均为 **全部资源**（不支持资源级授权），无条件关键字和关联操作依赖。

## 支持的配置项（ConfigKey）

[CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 和 [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) 中明确列出了当前支持的 ConfigKey：

### 搜索阈值类（值类型：double）

| ConfigKey | 说明 |
|-----------|------|
| `searchGenerate.searchTextMinScore` | 妙搜数据源 - 文本搜索最低分数阈值 |
| `searchGenerate.searchImageMinScore` | 妙搜数据源 - 图片搜索最低分数阈值 |
| `searchGenerate.searchVideoMinScore` | 妙搜数据源 - 视频搜索最低分数阈值 |
| `searchGenerate.searchAudioMinScore` | 妙搜数据源 - 音频搜索最低分数阈值 |

### Prompt 模版类（值类型：string）

| ConfigKey | 说明 |
|-----------|------|
| `searchGenerate.sumQaAgentPrompt` | 问答式搜索 - 通用模式 - 纯文本总结 Prompt |
| `searchGenerate.sumQaAgentVlPrompt` | 问答式搜索 - 通用模式 - 文本&图片总结 Prompt |
| `searchGenerate.sumQaEnhanceAgentPrompt` | 问答式搜索 - 深度模式 - 纯文本总结 Prompt |
| `searchGenerate.sumQaEnhanceAgentVlPrompt` | 问答式搜索 - 深度模式 - 文本&图片总结 Prompt |

> **注意**：虽然 ConfigValue 的请求参数类型为 `string`，但搜索阈值类配置的实际语义为 `double`。调用时需将数值以字符串形式传入（如 `"0.5"`），服务端会按对应类型解析。返回参数中的 `ConfigValueType` 字段可用于确认实际存储类型。

## 关键参数说明

### 公共必填参数

所有接口均需传入 `WorkspaceId`（string），即百炼业务空间唯一标识，格式示例为 `llm-xxxxx`。获取方式参见百炼文档中的应用 ID 与工作空间 ID 获取指引。

### 各接口特有参数

| 接口 | 额外必填参数 | 可选参数 |
|------|-------------|---------|
| CreateGeneralConfig | `ConfigKey`, `ConfigValue` | — |
| UpdateGeneralConfig | `ConfigKey`, `ConfigValue` | — |
| GetGeneralConfig | `ConfigKey` | — |
| DeleteGeneralConfig | `ConfigKey` | — |
| ListGeneralConfigs | — | `PageSize`（每页条数）, `PageNumber`（页码，默认 1） |

### 统一返回结构

所有接口返回均包含以下公共字段：

```json
{
  "RequestId": "string",
  "Success": true,
  "Code": "string",
  "Message": "string",
  "HttpStatusCode": 200
}
```

- **Create / Update / Get**：额外返回 `Data` 对象，包含 `ConfigKey`、`ConfigValue`、`ConfigValueType`、`ConfigDesc`。
- **List**：`Data` 为数组，每项结构同上；额外返回 `TotalCount`、`PageNumber`、`PageSize` 用于分页。
- **Delete**：仅返回公共字段，无 `Data`。

## 使用方式

### 典型工作流

1. **初始化配置**：调用 `CreateGeneralConfig` 为工作空间设置搜索阈值或自定义 Prompt。
2. **查看现有配置**：调用 `ListGeneralConfigs` 分页浏览，或用 `GetGeneralConfig` 精确查询某一项。
3. **调优迭代**：通过 `UpdateGeneralConfig` 修改阈值或 Prompt 内容，无需重建。
4. **清理**：不再需要的配置项可通过 `DeleteGeneralConfig` 移除。

### 调试与 SDK

所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/) 中在线调试，运行成功后自动生成多语言 SDK 代码示例。产品代码为 `AiMiaoBi`，API 版本 `2023-08-01`。

### 请求示例（CreateGeneralConfig）

```json
{
  "WorkspaceId": "llm-xxxxxxxxxx",
  "ConfigKey": "searchGenerate.searchTextMinScore",
  "ConfigValue": "0.6"
}
```

### 响应示例（ListGeneralConfigs）

参考 [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md)：

```json
{
  "Data": [
    {
      "ConfigKey": "searchGenerate.searchTextMinScore",
      "ConfigValue": "0.6",
      "ConfigValueType": "CustomSemanticSearch",
      "ConfigDesc": "文本搜索阈值"
    }
  ],
  "PageNumber": 1,
  "PageSize": 10,
  "TotalCount": 1,
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true,
  "Code": "NoData",
  "Message": "success",
  "HttpStatusCode": 200
}
```

## 限制与注意事项

- **上线时间**：该组接口于 **2025-11-12** 新增，属于较新的 API，生产环境使用前建议充分测试。
- **权限粒度**：所有操作均为「全部资源」级别授权，无法对单个 ConfigKey 做细粒度 RAM 策略控制。需通过应用层逻辑自行约束。
- **ConfigKey 范围有限**：当前仅支持上述 8 个预定义 Key，不支持自定义任意 Key。传入未定义的 Key 预期会返回错误。
- **幂等性**：文档未明确说明 Create 对已存在 Key 的行为（覆盖还是报错）。建议先 Get 检查是否存在，再决定 Create 或 Update。
- **错误处理**：统一通过 `Success` 字段判断成功与否，`Code` 和 `Message` 提供错误详情。完整错误码列表见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：返回示例中 `Code` 字段出现 `"DataNotExists"` 和 `"NoData"` 等值，但对应的 `Success` 分别为 `false` 和 `true`，说明 `Code` 并非简单的错误码——即使请求成功也可能携带非空 Code。开发时应以 `Success` 布尔值为主要判断依据，而非仅依赖 `Code` 或 `HttpStatusCode`。

## 来源文档

- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)


