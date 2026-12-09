# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本页面汇总 AiMiaoBi（全妙）API `2023-08-01` 版本中「系统配置 - 信源管理」目录下的接口，用于读写用户写作与通用搜索场景的信源权重配置。该目录当前包含两个接口：保存配置的 `SaveDataSourceOrderConfig` 与读取配置的 `GetDataSourceOrderConfig`，二者共用同一套数据源结构（Code / Name / Number / Type / Enable）。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveDataSourceOrderConfig | 保存用户写作信源、通用搜索信源的配置信息 | `aimiaobi:SaveDataSourceOrderConfig` | create |
| GetDataSourceOrderConfig | 获取写作信源、通用搜索信源的配置信息 | `aimiaobi:GetDataSourceOrderConfig` | get |

目录索引见 [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md)。两个接口均不支持资源级授权，资源类型为「全部资源」（`*`），无条件关键字与关联操作。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，如 `c160c841c8e54295bf2f441432785944_p_efm` |
| ProductCode | string | 是 | 产品类型 / 配置类型，可选 `miaobi`、`miaosou` |
| GenerateTechnology | string | 否 | 仅 `ProductCode=miaosou` 时生效，可选 `copilotPrecise`、`copilotReference` |

> **注意**：`GenerateTechnology` 在两个接口中的位置不同——[GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) 将其作为顶层请求参数；而 [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) 将其放在 `UserConfigDataSourceList` 的数组元素内。写入与读取时需按各自文档的层级传参，不要直接复用同一份请求体。

### UserConfigDataSourceList（数据源条目）

保存接口中为必填的 `array<object>`；读取接口中位于返回结果的 `Data.UserConfigDataSourceList`。

| 名称 | 类型 | 保存时必填 | 说明 / 示例 |
| --- | --- | --- | --- |
| Code | string | 是 | 数据源编码，如 `QuarkCommonNews` |
| Name | string | 否 | 显示名称，如 `夸克通用搜索` |
| Number | integer | 是 | 数量（权重条数），如 `20` |
| Type | string | 是 | 数据源类型，如 `SystemSearch` |
| Enable | boolean | 否 | 是否启用 |
| GenerateTechnology | string | 否 | 仅保存接口、`miaosou` 场景使用 |

### 返回结构

两个接口均返回统一的 PlainResult 包装：`Code`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。差异在于 `Data`：

- SaveDataSourceOrderConfig：`Data` 为 `boolean`，`true` 表示保存成功。
- GetDataSourceOrderConfig：`Data` 为 `object`，包含 `UserConfigDataSourceList` 与 `TotalDocSize`（最大文档总数）。

> **注意**：`TotalDocSize` 仅在读取接口的返回中出现，保存接口既不接受也不返回该字段；如需校验总量上限，请在保存后调用读取接口确认。

## 使用方式

1. 获取业务空间的 `AgentKey`（参见阿里云文档「获取 AccessKey、AppId 与 AgentKey」）。
2. 先调用 `GetDataSourceOrderConfig` 拉取当前配置，确认 `ProductCode`（`miaobi` 或 `miaosou`）及现有数据源列表。
3. 在返回的列表基础上修改 `Number`、`Enable` 等字段，再调用 `SaveDataSourceOrderConfig` 提交完整的 `UserConfigDataSourceList`。
4. 可在 OpenAPI Explorer 中直接调试并自动生成 SDK 代码示例：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveDataSourceOrderConfig`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetDataSourceOrderConfig`

读取接口正常返回示例：

```json
{
  "Code": "successful",
  "Data": {
    "UserConfigDataSourceList": [
      {
        "Code": "QuarkCommonNews",
        "Name": "夸克通用搜索",
        "Number": 20,
        "Type": "SystemSearch",
        "Enable": true
      }
    ],
    "TotalDocSize": 1
  },
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "428DCC0D-3C63-5306-BD1B-124396AB97BE",
  "Success": true
}
```

保存接口成功时 `Data` 直接为 `true`，无数据源明细回显。

## 限制与注意事项

- **权限**：调用前需为 RAM 用户/角色授予对应 Action；由于不支持资源级授权，策略中的 `Resource` 只能写 `*`。
- **产品区分**：`miaobi`（写作）与 `miaosou`（搜索）的配置相互独立，切换 `ProductCode` 即切换配置集合；`GenerateTechnology` 对 `miaobi` 无效。
- **覆盖语义**：保存接口以传入的 `UserConfigDataSourceList` 为准，建议采用「先读后写」的方式，避免遗漏未修改的数据源条目。
- **结果判定**：不要仅依赖 `HttpStatusCode=200`，应同时检查 `Success` 与 `Code`（成功为 `successful`）。
- **错误码**：完整列表见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 来源文档

- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)
- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)


