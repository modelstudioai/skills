# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本页面汇总 AiMiaoBi（2023-08-01 版本）「系统配置 - 信源管理」目录下的 API，用于读写妙笔写作与妙搜通用搜索场景的信源（数据源）权重配置。该目录当前包含两个接口：`SaveDataSourceOrderConfig`（保存）与 `GetDataSourceOrderConfig`（获取），二者配合可完成"先读取现有配置、再修改回写"的典型流程。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveDataSourceOrderConfig | 保存用户写作信源 / 通用搜索信源配置 | `aimiaobi:SaveDataSourceOrderConfig` | create |
| GetDataSourceOrderConfig | 获取写作信源 / 通用搜索信源配置 | `aimiaobi:GetDataSourceOrderConfig` | get |

目录索引见 [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md)。两个接口均不支持资源级授权，资源类型为「全部资源」（`*`），无条件关键字与关联操作。

> **注意**：文档中「访问级别」的说明文字定义取值为 Write / Read / List，但实际表格给出的是 `create` 与 `get`。配置 RAM 策略时请以 Action 名称为准，不要依赖访问级别字段做推断。

## 关键参数

### 公共请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，如 `c160c841c8e54295bf2f441432785944_p_efm` |
| ProductCode | string | 是 | 产品/配置类型，取值 `miaobi`（妙笔写作）或 `miaosou`（妙搜） |
| GenerateTechnology | string | 否 | 仅 `ProductCode=miaosou` 时生效，取值 `copilotPrecise` 或 `copilotReference` |

### 信源条目（UserConfigDataSourceList 元素）

| 字段 | 类型 | 必填（Save） | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| Code | string | 是 | 信源编码 | `QuarkCommonNews` |
| Name | string | 否 | 显示名称 | 夸克通用搜索 |
| Number | integer | 是 | 该信源取用的文档数量（权重） | 20 |
| Type | string | 是 | 信源类型 | `SystemSearch` |
| Enable | boolean | 否 | 是否启用 | true |

`GetDataSourceOrderConfig` 的返回中，`Data.UserConfigDataSourceList` 结构与上表一致，并额外返回 `Data.TotalDocSize`（最大文档总数）。

> **注意**：`GenerateTechnology` 的位置在两篇文档中不一致——[SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) 将其列在 `UserConfigDataSourceList` 数组元素内部，而 [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) 将其列为顶层请求参数。调用妙搜场景前建议先在 OpenAPI Explorer 中验证实际入参层级。

## 使用方式

1. 获取业务空间的 `AgentKey`。
2. 调用 `GetDataSourceOrderConfig`，传入 `AgentKey` + `ProductCode`，读取当前信源列表与 `TotalDocSize`。
3. 在返回的列表基础上调整 `Number`（数量/权重）、`Enable`（启用开关）。
4. 调用 `SaveDataSourceOrderConfig`，传入完整的 `UserConfigDataSourceList` 回写。

调试入口（免签名、可自动生成 SDK 示例）：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetDataSourceOrderConfig`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveDataSourceOrderConfig`

### 返回结构

两个接口均返回 `PlainResult` 包装：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`、`Data`。区别在于 `Data` 类型：

- Save：`Data` 为 boolean，`true` 表示保存成功。
- Get：`Data` 为 object，包含 `UserConfigDataSourceList` 与 `TotalDocSize`。

Get 正常返回示例：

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

## 限制与注意事项

- **判断成功以 `Success` 为准**：`HttpStatusCode=200` 不代表业务成功，需同时校验 `Success=true` 与 `Code="successful"`。
- **Save 为整体覆盖语义**：请求中 `UserConfigDataSourceList` 为必填数组，建议基于 Get 的结果做增量修改后整体提交，避免漏传条目导致配置丢失。
- **必填字段**：Save 时每个条目的 `Code`、`Number`、`Type` 均必填；`Name`、`Enable` 可选，但省略 `Enable` 时的默认行为文档未说明，建议显式传值。
- **`TotalDocSize` 只读**：该字段仅出现在 Get 的返回中，Save 无对应入参，不能通过本接口修改文档总数上限。
- **枚举值范围有限**：文档仅给出 `ProductCode`（miaobi/miaosou）、`GenerateTechnology`（copilotPrecise/copilotReference）与示例 `Type=SystemSearch`、`Code=QuarkCommonNews`，未提供完整信源编码表；实际可用信源建议通过 Get 接口枚举。
- **错误码**：统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 来源文档

- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)
- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)


