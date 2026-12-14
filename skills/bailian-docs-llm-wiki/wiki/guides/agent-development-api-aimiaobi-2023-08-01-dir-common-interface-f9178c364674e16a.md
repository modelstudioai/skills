# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

本文档介绍百炼平台“妙笔”（AiMiaoBi）解决方案中通用配置接口的开发指南。该组 API 提供对业务空间内特定配置项（如搜索阈值、Prompt 模板等）的全生命周期管理，包括创建、查询、更新和删除操作。开发者可通过这些接口动态调整智能体应用的底层行为参数，而无需重新部署应用。

## 核心功能与支持的配置项

通用配置接口主要服务于“妙搜”场景下的数据源检索优化及问答生成策略定制。根据 [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 的定义，目前支持以下关键配置键（`ConfigKey`）：

### 1. 搜索阈值配置 (Double 类型)
用于控制多模态数据源的召回精度，值越高表示相关性要求越严格：
*   `searchGenerate.searchTextMinScore`: 文本搜索阈值
*   `searchGenerate.searchImageMinScore`: 图片搜索阈值
*   `searchGenerate.searchVideoMinScore`: 视频搜索阈值
*   `searchGenerate.searchAudioMinScore`: 音频搜索阈值

### 2. Prompt 模板配置 (String 类型)
用于自定义问答式搜索中的总结生成逻辑，分为“通用”和“深度”两种模式，以及纯文本和多模态（文本&图片）两种输入形式：
*   **通用模式**:
    *   `searchGenerate.sumQaAgentPrompt`: 纯文本 Prompt 模版
    *   `searchGenerate.sumQaAgentVlPrompt`: 文本 & 图片 Prompt 模版
*   **深度模式**:
    *   `searchGenerate.sumQaEnhanceAgentPrompt`: 纯文本 Prompt 模版
    *   `searchGenerate.sumQaEnhanceAgentVlPrompt`: 文本 & 图片 Prompt 模版

> **注意**：不同文档中对部分配置项的描述可能存在细微差异，建议以实际调用返回的 `ConfigDesc` 字段为准。例如在 [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) 中明确列出了上述所有 Key，确保在更新时传入正确的标识符。

## API 接口概览

该模块包含五个标准的 CRUD 接口，均归属于 `AiMiaoBi/2023-08-01` 版本。所有接口均需通过 RAM 权限授权，且资源类型为“全部资源”。

| 接口名称 | 方法描述 | 访问级别 | 主要用途 |
| :--- | :--- | :--- | :--- |
| **CreateGeneralConfig** | 创建配置 | create | 初始化新的配置项 |
| **ListGeneralConfigs** | 列表查询 | list | 分页获取当前空间下所有配置 |
| **GetGeneralConfig** | 详情查询 | get | 获取指定 Key 的配置详情 |
| **UpdateGeneralConfig** | 修改配置 | update | 更新已有配置的值 |
| **DeleteGeneralConfig** | 删除配置 | delete | 移除不再需要的配置项 |

详细接口定义可参考 [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md)。

## 关键参数说明

所有接口共享以下基础必填参数：

*   **WorkspaceId** (`string`, 必填): 百炼业务空间的唯一标识。需提前通过控制台或相关 API 获取，格式通常以 `llm-` 开头。
*   **ConfigKey** (`string`, 必填): 配置项的唯一标识符，必须严格匹配上述支持的 Key 列表。
*   **ConfigValue** (`string`, 必填): 配置的具体值。对于 Double 类型的阈值，需传入数字字符串；对于 String 类型的 Prompt，需传入完整的模板内容。

**分页参数**（仅适用于 List 接口）：
*   **PageSize** (`integer`, 选填): 每页条数。
*   **PageNumber** (`integer`, 选填): 当前页码，默认为 1。

## 使用方式与最佳实践

### 1. 调试与 SDK 生成
阿里云 OpenAPI Explorer 提供了在线调试功能。建议在正式集成前，先在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateGeneralConfig) 中运行请求，验证参数合法性并自动生成对应语言的 SDK 代码示例。

### 2. 典型工作流
1.  **查询现状**: 调用 `ListGeneralConfigs` 获取当前空间的所有配置，确认目标 `ConfigKey` 是否已存在。
2.  **创建或更新**:
    *   若不存在，调用 `CreateGeneralConfig`。
    *   若存在，调用 `UpdateGeneralConfig` 修改 `ConfigValue`。
3.  **验证结果**: 调用 `GetGeneralConfig` 检查返回值中的 `Success` 字段是否为 `true`，并核对 `Data.ConfigValue` 是否符合预期。

### 3. 错误处理
所有接口返回结构中包含 `Code`、`Message` 和 `HttpStatusCode`。
*   `Success: true` 表示操作成功。
*   `Success: false` 时，请结合 `Code`（如 `DataNotExists`）和 `Message` 进行排查。常见错误包括 WorkspaceId 无效、ConfigKey 不支持或 ConfigValue 格式错误。
*   更多错误码定义请参考各接口文档底部的“错误码”章节链接。

## 限制与注意事项

*   **权限要求**: 调用者必须具备对应的 RAM 权限（如 `aimiaobi:CreateGeneralConfig`）。若未授权，将返回 403 错误。
*   **配置生效延迟**: 修改配置后，可能需要一定时间才能在后续的推理请求中生效，具体取决于后端缓存策略。
*   **数据类型一致性**: `ConfigValue` 始终为 `string` 类型，但后端会根据 `ConfigKey` 解析其实际类型（如 double 或 string）。传入非数值字符串给阈值类 Key 可能导致解析失败。
*   **版本兼容性**: 本组 API 属于 `2023-08-01` 版本，新增于 2025-11-12。请确保使用的 SDK 版本支持该 API 定义。

## 来源文档

- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)


