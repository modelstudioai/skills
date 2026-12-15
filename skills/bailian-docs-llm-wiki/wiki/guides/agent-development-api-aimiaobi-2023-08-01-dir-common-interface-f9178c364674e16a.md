# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

本文档介绍百炼平台“妙笔”（AiMiaoBi）服务中的通用配置接口，提供对业务空间内特定配置项的全生命周期管理。开发者可通过该组 API 实现配置的创建、查询、修改和删除，主要应用于调整搜索阈值及自定义问答式搜索的 Prompt 模板等场景。

## 核心功能与支持的配置项

通用配置接口允许开发者针对 `WorkspaceId`（百炼业务空间唯一标识）下的特定键值对进行管理。目前主要支持以下两类配置场景：

1.  **搜索阈值配置**：用于控制妙搜数据源中不同媒体类型（文本、图片、视频、音频）的召回相似度阈值。
2.  **Prompt 模板配置**：用于自定义问答式搜索中，总结生成答案阶段的提示词模板，支持纯文本及多模态（文本+图片）场景，涵盖通用模式与深度增强模式。

具体的 `ConfigKey` 取值及其含义如下表所示：

| ConfigKey | 描述 | 数据类型 |
| :--- | :--- | :--- |
| `searchGenerate.searchTextMinScore` | 妙搜-数据源-文本搜索阈值 | double |
| `searchGenerate.searchImageMinScore` | 妙搜-数据源-图片搜索阈值 | double |
| `searchGenerate.searchVideoMinScore` | 妙搜-数据源-视频搜索阈值 | double |
| `searchGenerate.searchAudioMinScore` | 妙搜-数据源-音频搜索阈值 | double |
| `searchGenerate.sumQaAgentPrompt` | 妙搜-问答式搜索-通用-总结生成答案-纯文本 prompt 模版 | string |
| `searchGenerate.sumQaAgentVlPrompt` | 妙搜-问答式搜索-通用-总结生成答案-文本&图片 prompt 模版 | string |
| `searchGenerate.sumQaEnhanceAgentPrompt` | 妙搜-问答式搜索-深度-总结生成答案-纯文本 prompt 模版 | string |
| `searchGenerate.sumQaEnhanceAgentVlPrompt` | 妙搜-问答式搜索-深度-总结生成答案-文本&图片 prompt 模版 | string |

> **注意**：上述 `ConfigKey` 列表在 [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 和 [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) 文档中保持一致，但实际调用时请确保传入的值符合对应的数据类型要求。

## API 接口详情

该模块包含五个标准 RESTful 接口，所有接口均需通过 RAM 权限策略进行授权，且资源类型均为“全部资源”。

### 1. CreateGeneralConfig (创建配置)

用于在指定业务空间中新增一个配置项。

*   **请求参数**：
    *   `WorkspaceId` (String, 必填): 百炼业务空间 ID。
    *   `ConfigKey` (String, 必填): 配置项唯一标识，见上表。
    *   `ConfigValue` (String, 必填): 配置的具体值。
*   **返回结果**：成功时返回创建的 `Data` 对象，包含 `ConfigKey`, `ConfigValue`, `ConfigValueType`, `ConfigDesc`。
*   **参考文档**：[CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md)

### 2. ListGeneralConfigs (列出配置)

分页查询当前业务空间下的所有通用配置。

*   **请求参数**：
    *   `WorkspaceId` (String, 必填): 百炼业务空间 ID。
    *   `PageSize` (Integer, 选填): 每页条数。
    *   `PageNumber` (Integer, 选填): 当前页码，默认 1。
*   **返回结果**：返回 `Data` 数组，每个元素包含配置详情，以及分页信息 `TotalCount`, `PageNumber`, `PageSize`。
*   **参考文档**：[ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md)

### 3. GetGeneralConfig (获取配置详情)

根据 Key 精确查询单个配置项的值。

*   **请求参数**：
    *   `WorkspaceId` (String, 必填): 百炼业务空间 ID。
    *   `ConfigKey` (String, 必填): 要查询的配置项标识。
*   **返回结果**：返回 `Data` 对象，包含该配置项的完整信息。
*   **参考文档**：[GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md)

### 4. UpdateGeneralConfig (修改配置)

更新已存在的配置项的值。

*   **请求参数**：
    *   `WorkspaceId` (String, 必填): 百炼业务空间 ID。
    *   `ConfigKey` (String, 必填): 要修改的配置项标识。
    *   `ConfigValue` (String, 必填): 新的配置值。
*   **返回结果**：返回更新后的 `Data` 对象。
*   **参考文档**：[UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md)

### 5. DeleteGeneralConfig (删除配置)

移除指定的配置项。

*   **请求参数**：
    *   `WorkspaceId` (String, 必填): 百炼业务空间 ID。
    *   `ConfigKey` (String, 必填): 要删除的配置项标识。
*   **返回结果**：仅返回操作状态（Success, Code, Message），无具体数据对象。
*   **参考文档**：[DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md)

## 使用方式与调试

所有接口均支持通过阿里云 OpenAPI Explorer 进行在线调试。在调试界面中，系统会自动处理签名计算，并可根据输入参数自动生成 Java、Python、Go 等语言的 SDK 代码示例。

建议开发流程：
1.  首先调用 `ListGeneralConfigs` 确认当前空间下已有的配置键值，避免重复创建或误删。
2.  使用 `CreateGeneralConfig` 初始化新配置，或使用 `UpdateGeneralConfig` 调整现有参数（如优化搜索阈值）。
3.  在应用逻辑中，通过 `GetGeneralConfig` 动态读取配置值以适配不同的业务场景。

## 限制与注意事项

*   **权限要求**：调用这些接口需要具备相应的 RAM 权限，例如 `aimiaobi:CreateGeneralConfig`、`aimiaobi:ListGeneralConfigs` 等。若权限不足，接口将返回鉴权错误。
*   **WorkspaceId 有效性**：所有操作必须基于有效的 `WorkspaceId`。若 ID 不存在或无权访问，通常会返回 `DataNotExists` 或类似的错误码。
*   **配置值格式**：虽然 API 层面 `ConfigValue` 统一为 String 类型，但在业务逻辑中需严格遵循对应 `ConfigKey` 的数据类型约束（如阈值必须是合法的浮点数，Prompt 必须是字符串）。非法格式可能导致后续搜索或生成任务失败。
*   **变更历史**：该组 API 于 2025-11-12 新增上线，属于较新的功能模块，集成时请注意检查 SDK 版本是否支持最新的 AiMiaoBi 2023-08-01 版本接口。

## 来源文档

- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)


