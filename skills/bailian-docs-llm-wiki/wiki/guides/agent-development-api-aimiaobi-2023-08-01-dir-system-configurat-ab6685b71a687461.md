# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本页汇总 AiMiaoBi（妙笔/妙搜）`2023-08-01` 版本 API 中「系统配置 - 信源管理」目录下的两个接口：保存信源权重配置与获取信源权重配置。它们用于按业务空间（AgentKey）维护写作与通用搜索场景下的数据源列表、数量权重和启用状态。目录结构见 [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md)。

## 接口概览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveDataSourceOrderConfig | 保存用户写作信源配置、通用搜索信源配置 | `aimiaobi:SaveDataSourceOrderConfig` | create |
| GetDataSourceOrderConfig | 获取写作信源、通用搜索信源的配置信息 | `aimiaobi:GetDataSourceOrderConfig` | get |

两个接口均**不支持资源级授权**，资源类型为「全部资源」（`*`），无条件关键字与关联操作。

## 支持的产品与配置维度

- `ProductCode`（必填）：
  - `miaobi`：妙笔写作信源配置。
  - `miaosou`：妙搜通用搜索信源配置。
- `GenerateTechnology`：仅当 `ProductCode=miaosou` 时有意义，可选 `copilotPrecise`（精准）或 `copilotReference`（参考）。
- 数据源条目字段：`Code`（如 `QuarkCommonNews`）、`Name`（如「夸克通用搜索」）、`Number`（数量权重，如 20）、`Type`（如 `SystemSearch`）、`Enable`（是否启用）。

## 关键参数

### SaveDataSourceOrderConfig

详见 [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，示例 `c160c841c8e54295bf2f441432785944_p_efm` |
| ProductCode | string | 是 | `miaobi` / `miaosou` |
| UserConfigDataSourceList | array&lt;object&gt; | 是 | 用户数据源配置列表 |
| ├ Code | string | 是 | 数据源标识，如 `QuarkCommonNews` |
| ├ Name | string | 否 | 显示名称 |
| ├ Number | integer | 是 | 数量 |
| ├ Type | string | 是 | 类型，如 `SystemSearch` |
| ├ Enable | boolean | 否 | 是否启用 |
| └ GenerateTechnology | string | 否 | `copilotPrecise` / `copilotReference`，仅妙搜 |

返回为 `PlainResult`：`Code`、`Data`（boolean，保存结果）、`HttpStatusCode`、`Message`、`RequestId`、`Success`。

### GetDataSourceOrderConfig

详见 [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md)。

请求参数：`AgentKey`（必填）、`ProductCode`（必填）、`GenerateTechnology`（可选，顶层参数）。

返回 `Data` 为对象，包含：
- `UserConfigDataSourceList`：条目字段与保存接口一致（`Code`/`Name`/`Number`/`Type`/`Enable`）。
- `TotalDocSize`：最大文档总数（示例值 1）。

```json
{
  "Code": "successful",
  "Data": {
    "UserConfigDataSourceList": [
      { "Code": "QuarkCommonNews", "Name": "夸克通用搜索", "Number": 20, "Type": "SystemSearch", "Enable": true }
    ],
    "TotalDocSize": 1
  },
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "428DCC0D-3C63-5306-BD1B-124396AB97BE",
  "Success": true
}
```

## 使用方式

1. 获取业务空间的 `AgentKey`（参见阿里云文档「获取 AccessKey、AppId 与 AgentKey」）。
2. 在 OpenAPI Explorer 中直接调试，免去签名计算，并可自动生成 SDK 示例代码：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveDataSourceOrderConfig`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetDataSourceOrderConfig`
3. 典型流程：先调用 Get 拉取当前配置 → 修改 `Number`/`Enable` 等字段 → 调用 Save 提交完整列表 → 再次 Get 校验。
4. 为 RAM 用户/角色授予对应 `aimiaobi:*DataSourceOrderConfig` 权限（资源写 `*`）。
5. 以 `Success`/`Code` 判断结果，失败时携带 `RequestId` 排查；错误码见 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制和注意事项

- `AgentKey` 与 `ProductCode` 为两个接口的强制参数；配置按业务空间 + 产品类型隔离，切换产品需分别保存。
- 保存接口的 `UserConfigDataSourceList` 为必填数组，`Code`、`Number`、`Type` 必填；建议提交完整列表而非增量片段，避免覆盖丢失。
- `GenerateTechnology` 仅在 `ProductCode=miaosou` 时生效，`miaobi` 场景传入无意义。
- `TotalDocSize` 只在 Get 的返回中出现，Save 的请求参数中没有对应字段，无法通过该接口直接设置。

> **注意**：`GenerateTechnology` 的位置在两个接口中不一致——Save 文档将其列在 `UserConfigDataSourceList` 数组元素内（条目级），Get 文档将其列为顶层请求参数。集成时请以 OpenAPI Explorer 中的实际元数据为准，必要时两处都传。

> **注意**：授权信息表中「访问级别」实际取值为 `create` / `get`，与同页文字说明的「写入（Write）、读取（Read）、列出（List）」枚举不一致，属于文档描述滞后；编写 RAM 策略时以 Action 名称为准，不要依赖访问级别枚举。

> **注意**：`Enable` 在 Save 中标记为「否」（非必填）且无示例值，但 Get 的返回示例中为 `true`。未显式传值时的默认行为文档未说明，建议显式设置以避免歧义。

## 来源文档

- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)
- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)


