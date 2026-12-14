# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本文档介绍百炼平台妙笔（AiMiaoBi）Agent 开发中关于系统配置与信源管理的 API 接口。主要包含保存和获取写作及通用搜索信源权重配置的功能，支持对 `miaobi` 和 `miaosou` 两种产品类型的信源进行精细化管理。开发者可通过这些接口动态调整数据源的启用状态、数量限制及生成技术策略。

## 核心功能与模型支持

该模块主要服务于 Agent 的知识检索与内容生成环节，允许开发者自定义信源权重。根据 [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) 的定义，目前支持以下两个核心操作：

1.  **SaveDataSourceOrderConfig**：用于保存用户配置的写作信源或通用搜索信源信息。
2.  **GetDataSourceOrderConfig**：用于获取当前已配置的信源权重数据。

支持的 `ProductCode`（产品类型）包括：
*   `miaobi`：妙笔，主要用于文本创作场景。
*   `miaosou`：妙搜，主要用于智能搜索场景。

## 关键参数说明

在调用相关 API 时，需重点关注以下请求参数。以 [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) 为例：

| 参数名称 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `AgentKey` | string | 是 | 业务空间唯一标识，需在控制台获取。 |
| `ProductCode` | string | 是 | 产品类型，可选值为 `miaobi` 或 `miaosou`。 |
| `UserConfigDataSourceList` | array<object> | 是 | 用户数据源配置列表，包含具体的信源对象。 |
| `GenerateTechnology` | string | 否 | 仅当 `ProductCode=miaosou` 时生效。可选值：<br>- `copilotPrecise`<br>- `copilotReference` |

**信源对象 (`UserConfigDataSourceList` 中的元素) 结构：**

| 字段 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `Code` | string | 是 | 信源代码，例如 `QuarkCommonNews`。 |
| `Name` | string | 否 | 信源显示名称，例如“夸克通用搜索”。 |
| `Number` | integer | 是 | 召回文档数量限制。 |
| `Type` | string | 是 | 信源类型，例如 `SystemSearch`。 |
| `Enable` | boolean | 否 | 是否启用该信源。 |

## 使用方式与返回结果

### 保存配置 (Save)
调用 `SaveDataSourceOrderConfig` 接口提交配置后，成功响应将返回布尔值 `Data: true`，表示配置已持久化。

```json
{
  "Code": "successful",
  "Data": true,
  "HttpStatusCode": 200,
  "Success": true
}
```

### 获取配置 (Get)
调用 `GetDataSourceOrderConfig` 接口可查询当前生效的配置。根据 [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md)，返回的 `Data` 对象中包含 `UserConfigDataSourceList` 数组以及 `TotalDocSize`（最大文档总数）。

> **注意**：在 `GetDataSourceOrderConfig` 的返回示例中，`TotalDocSize` 出现在 `Data` 层级下，而在部分旧版文档或不同上下文中可能未明确此字段的具体计算逻辑（如是否为所有启用信源的 Number 之和），建议在实际集成时通过测试验证该字段的准确含义。

## 限制与注意事项

1.  **权限要求**：调用这两个接口需要具备相应的 RAM 权限。
    *   Save 操作对应 Action: `aimiaobi:SaveDataSourceOrderConfig` (访问级别: create)。
    *   Get 操作对应 Action: `aimiaobi:GetDataSourceOrderConfig` (访问级别: get)。
2.  **条件依赖**：`GenerateTechnology` 参数仅在 `ProductCode` 为 `miaosou` 时有效。若设置为 `miaobi`，传入该参数将被忽略或导致校验失败。
3.  **调试工具**：推荐使用阿里云 OpenAPI Explorer 进行在线调试，它会自动处理签名计算并生成 SDK 代码示例，避免手动构造请求时的常见错误。
4.  **错误处理**：所有接口均遵循标准的 `PlainResult` 结构，务必检查 `Success` 字段和 `Code` 字段来判断业务逻辑是否执行成功，而非仅依赖 HTTP 状态码。

## 来源文档

- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)
- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)


