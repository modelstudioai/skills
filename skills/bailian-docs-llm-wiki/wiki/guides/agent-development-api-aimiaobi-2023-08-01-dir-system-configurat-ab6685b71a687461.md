# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本页面汇总 AiMiaoBi（全妙）API `2023-08-01` 版本中「系统配置 - 信源管理」目录下的接口，用于读写妙笔写作与妙搜通用搜索的信源权重配置。该目录当前包含两个接口：保存配置的 `SaveDataSourceOrderConfig` 与读取配置的 `GetDataSourceOrderConfig`，二者共用同一套数据源结构（`UserConfigDataSourceList`）。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveDataSourceOrderConfig | 保存用户写作信源、通用搜索信源的配置信息 | `aimiaobi:SaveDataSourceOrderConfig` | create |
| GetDataSourceOrderConfig | 获取写作信源、通用搜索信源的配置信息 | `aimiaobi:GetDataSourceOrderConfig` | get |

目录索引见 [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md)。两个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，需从百炼控制台获取 |
| ProductCode | string | 是 | 产品/配置类型，可选 `miaobi`（妙笔）、`miaosou`（妙搜） |
| GenerateTechnology | string | 否 | 仅 `ProductCode=miaosou` 时生效，可选 `copilotPrecise`、`copilotReference` |

> **注意**：`GenerateTechnology` 在两个接口中的位置不同——[GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) 将其作为顶层请求参数，而 [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) 将其放在 `UserConfigDataSourceList` 的元素内。写入与读取时需按各自文档的层级传参，不要直接复用同一份参数结构。

### UserConfigDataSourceList（数组元素）

| 名称 | 类型 | 必填（Save） | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| Code | string | 是 | 数据源编码 | `QuarkCommonNews` |
| Name | string | 否 | 显示名称 | `夸克通用搜索` |
| Number | integer | 是 | 数量（该信源的取用条数/权重） | `20` |
| Type | string | 是 | 数据源类型 | `SystemSearch` |
| Enable | boolean | 否 | 是否启用 | `true` |
| GenerateTechnology | string | 否 | 妙搜生成技术，见上文 | `copilotReference` |

### 返回结构

两个接口均返回 `PlainResult` 包装：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`。差异在于 `Data`：

- Save：`Data` 为 `boolean`，`true` 表示保存成功。
- Get：`Data` 为对象，包含 `UserConfigDataSourceList`（字段同上）与 `TotalDocSize`（最大文档总数）。

> **注意**：`TotalDocSize` 仅在 Get 的返回中出现，Save 的请求参数中没有对应字段；如需了解当前配额上限，只能先调用 Get 读取。此外 Get 的返回示例中未包含 `GenerateTechnology`，妙搜场景下建议以实际响应为准。

## 使用方式

1. 准备 `AgentKey` 与目标 `ProductCode`。
2. 先调用 Get 拉取现有配置，基于返回的 `UserConfigDataSourceList` 修改 `Number` / `Enable` 等字段。
3. 将完整列表回传给 Save 完成保存。Save 语义为「保存配置」，建议提交全量列表而非增量片段，避免未提交的信源被覆盖或丢失。
4. 再次调用 Get 校验结果。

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

Save 正常返回示例：

```json
{
  "Code": "successful",
  "Data": true,
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

调试可直接在 OpenAPI Explorer 中运行，免去签名计算并自动生成 SDK 示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveDataSourceOrderConfig`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetDataSourceOrderConfig`

## 限制与注意事项

- **权限**：需在 RAM 策略中分别授予 `aimiaobi:SaveDataSourceOrderConfig` 与 `aimiaobi:GetDataSourceOrderConfig`；只读账号仅能调用 Get。
- **业务空间隔离**：配置以 `AgentKey` 为维度，切换业务空间需重新读取和保存。
- **产品类型区分**：`miaobi` 与 `miaosou` 的配置互不通用；`GenerateTechnology` 只对 `miaosou` 有意义，对 `miaobi` 传入无效果。
- **枚举值不完整**：原始文档未给出 `Code` 与 `Type` 的完整可选值列表（仅提供 `QuarkCommonNews` / `SystemSearch` 示例）。建议通过 Get 获取当前环境实际支持的信源集合，不要硬编码猜测值。
- **错误处理**：以 `Success` 与 `Code` 判断业务结果，不要仅依赖 `HttpStatusCode`；完整错误码见 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 来源文档

- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)
- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)


