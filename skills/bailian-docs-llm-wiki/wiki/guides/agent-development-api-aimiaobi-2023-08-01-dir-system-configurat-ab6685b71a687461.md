# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本页面汇总 AiMiaoBi（全妙）API `2023-08-01` 版本中「系统配置 - 信源管理」目录下的接口，用于读写妙笔写作与妙搜通用搜索的信源权重配置。该目录当前包含两个接口：保存配置的 `SaveDataSourceOrderConfig` 与读取配置的 `GetDataSourceOrderConfig`，二者共用同一套数据源结构（`UserConfigDataSourceList`）。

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
| ProductCode | string | 是 | 产品类型 / 配置类型，可选 `miaobi`（妙笔）、`miaosou`（妙搜） |
| GenerateTechnology | string | 否 | 仅当 `ProductCode=miaosou` 时生效，可选 `copilotPrecise`、`copilotReference` |

> **注意**：`GenerateTechnology` 在两个接口中的位置不同——[GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) 将其作为顶层请求参数，而 [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) 将其放在 `UserConfigDataSourceList` 的数组元素内。写入与读取时需按各自文档的层级传参，不要直接复用同一份请求体。

### UserConfigDataSourceList（保存接口的请求体 / 查询接口的返回体）

| 名称 | 类型 | 保存时必填 | 说明 | 示例 |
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
- Get：`Data` 为对象，含 `UserConfigDataSourceList`（数组）与 `TotalDocSize`（integer，最大文档总数）。

> **注意**：`TotalDocSize` 仅在 Get 接口返回中出现，Save 接口的入参里没有对应字段；示例中其值为 `1`，而列表内 `Number` 为 `20`，两者语义不同，不要将 `TotalDocSize` 当作各信源 `Number` 之和来校验。

## 使用方式

1. 准备 `AgentKey`（业务空间标识）与 AccessKey，参考百炼「获取 AccessKey、AppId 与 AgentKey」文档。
2. 先调用 Get 拉取当前配置，基于返回的 `UserConfigDataSourceList` 修改 `Number` / `Enable` 等字段。
3. 调用 Save 提交完整的 `UserConfigDataSourceList`（`Code`、`Number`、`Type` 为必填），根据 `Data=true` 判断写入结果。
4. 可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetDataSourceOrderConfig`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveDataSourceOrderConfig`

Get 接口正常返回示例：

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

- **产品维度隔离**：`ProductCode` 决定操作的是妙笔写作信源还是妙搜通用搜索信源，二者配置互不通用；切换产品需分别读写。
- **妙搜专属参数**：`GenerateTechnology` 只在 `ProductCode=miaosou` 时有意义，取值限定 `copilotPrecise` / `copilotReference`，传入其他值的行为文档未定义。
- **权限**：RAM 用户/角色需分别授予 `aimiaobi:GetDataSourceOrderConfig` 与 `aimiaobi:SaveDataSourceOrderConfig`；只读账号无法保存配置。
- **字段描述不完整**：原始文档中 `Code`、`Type` 的描述仅为「code 描述」「type 类型」，除示例值 `QuarkCommonNews` / `SystemSearch` 外未给出完整枚举，接入前建议先通过 Get 接口获取实际可用取值。
- **错误处理**：以 `Success` 与 `HttpStatusCode` 判断调用结果，具体错误码参见 AiMiaoBi 2023-08-01 错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`）。

## 来源文档

- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)
- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)


