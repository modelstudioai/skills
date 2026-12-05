# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

AiMiaoBi（全妙）通用接口中的「通用配置」模块提供了一组 CRUD API，用于管理百炼业务空间级别的运行时配置项。当前主要服务于妙搜（SearchGenerate）场景，支持对搜索阈值和问答式搜索 Prompt 模板进行动态调整。所有接口均于 2025-11-12 首次发布，属于 `AiMiaoBi/2023-08-01` 版本。

## 接口总览

根据 [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md)，该模块包含以下 5 个接口：

| 接口 | 操作 | RAM Action | 访问级别 |
|------|------|------------|----------|
| CreateGeneralConfig | 创建配置 | `aimiaobi:CreateGeneralConfig` | create |
| ListGeneralConfigs | 列出配置 | `aimiaobi:ListGeneralConfigs` | list |
| GetGeneralConfig | 查询配置详情 | `aimiaobi:GetGeneralConfig` | get |
| UpdateGeneralConfig | 修改配置 | `aimiaobi:UpdateGeneralConfig` | update |
| DeleteGeneralConfig | 删除配置 | `aimiaobi:DeleteGeneralConfig` | delete |

所有接口的资源类型均为 **全部资源**（不支持资源级授权），无条件关键字和关联操作依赖。

## 支持的配置项（ConfigKey）

根据 [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 和 [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md)，当前支持以下 ConfigKey：

### 搜索阈值类（double）

| ConfigKey | 说明 |
|-----------|------|
| `searchGenerate.searchTextMinScore` | 文本搜索最低分数阈值 |
| `searchGenerate.searchImageMinScore` | 图片搜索最低分数阈值 |
| `searchGenerate.searchVideoMinScore` | 视频搜索最低分数阈值 |
| `searchGenerate.searchAudioMinScore` | 音频搜索最低分数阈值 |

### Prompt 模板类（string）

| ConfigKey | 说明 |
|-----------|------|
| `searchGenerate.sumQaAgentPrompt` | 问答式搜索-通用模式-纯文本总结 Prompt |
| `searchGenerate.sumQaAgentVlPrompt` | 问答式搜索-通用模式-文本&图片总结 Prompt |
| `searchGenerate.sumQaEnhanceAgentPrompt` | 问答式搜索-深度模式-纯文本总结 Prompt |
| `searchGenerate.sumQaEnhanceAgentVlPrompt` | 问答式搜索-深度模式-文本&图片总结 Prompt |

> **注意**：`ConfigValue` 字段统一为 string 类型。对于 double 类型的阈值配置，传入时需将数值转为字符串形式（如 `"0.75"`）。

## 关键参数说明

### 公共必填参数

- **WorkspaceId**（string）：百炼业务空间唯一标识，格式示例 `llm-xxxxx`。所有接口均需此参数。

### 各接口特有参数

| 接口 | 额外必填参数 | 可选参数 |
|------|-------------|---------|
| CreateGeneralConfig | `ConfigKey`, `ConfigValue` | — |
| GetGeneralConfig | `ConfigKey` | — |
| UpdateGeneralConfig | `ConfigKey`, `ConfigValue` | — |
| DeleteGeneralConfig | `ConfigKey` | — |
| ListGeneralConfigs | — | `PageSize`(integer), `PageNumber`(integer, 默认1) |

### 返回结构

所有接口共享以下顶层字段：

```json
{
  "RequestId": "string",
  "Success": true,
  "Code": "string",
  "Message": "string",
  "HttpStatusCode": 200
}
```

- **Create / Get / Update**：额外返回 `Data` 对象，包含 `ConfigKey`、`ConfigValue`、`ConfigValueType`、`ConfigDesc`。
- **List**：返回 `Data` 数组及分页信息（`PageNumber`、`PageSize`、`TotalCount`）。
- **Delete**：仅返回公共字段，无 `Data`。

## 使用方式

1. **调试**：所有接口均可通过 OpenAPI Explorer 在线调试，自动生成 SDK 代码示例。入口格式：`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/{ActionName}`
2. **鉴权**：通过 RAM 策略授予对应 Action 权限即可调用，无需额外条件关键字。
3. **典型流程**：
   - 使用 `CreateGeneralConfig` 初始化配置项
   - 使用 `GetGeneralConfig` 或 `ListGeneralConfigs` 查询当前值
   - 使用 `UpdateGeneralConfig` 动态调整阈值或 Prompt
   - 不再需要时使用 `DeleteGeneralConfig` 清理

## 限制与注意事项

- 配置作用域为 WorkspaceId 级别，不同业务空间的配置互相隔离。
- ConfigKey 为预定义枚举，不支持自定义 Key；如需扩展需等待平台侧更新。
- ListGeneralConfigs 的 `ConfigValueType` 示例值为 `CustomSemanticSearch`，表明可能存在未在文档中列出的内部分类标识。

> **注意**：[CreateGeneralConfig](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 的正常返回示例中 `Success` 为 `false`、`Code` 为 `DataNotExists`，这实际上是错误场景的示例而非成功响应。开发时应以 `Success: true` 且 `HttpStatusCode: 200` 作为成功判断依据。

## 来源文档

- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)


