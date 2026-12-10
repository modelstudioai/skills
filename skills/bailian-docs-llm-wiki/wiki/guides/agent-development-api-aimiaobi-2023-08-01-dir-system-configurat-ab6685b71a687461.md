# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本页汇总 AiMiaoBi（AI 妙笔）2023-08-01 版本 API 中「系统配置 - 信源管理」目录下的接口，用于读取和保存写作（妙笔）与通用搜索（妙搜）场景下的信源权重配置。目录本身仅作为索引，实际能力由 `SaveDataSourceOrderConfig` 与 `GetDataSourceOrderConfig` 两个接口提供，详见 [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md)。

## 接口清单与适用场景

| 接口 | 作用 | RAM Action | 访问级别（文档标注） |
| --- | --- | --- | --- |
| `SaveDataSourceOrderConfig` | 保存用户写作信源、通用搜索信源的配置信息 | `aimiaobi:SaveDataSourceOrderConfig` | create |
| `GetDataSourceOrderConfig` | 获取写作信源、通用搜索信源的配置信息 | `aimiaobi:GetDataSourceOrderConfig` | get |

两个接口均**不支持资源级授权**，资源类型为「全部资源（`*`）」，无条件关键字、无关联操作。典型用法是「先 Get 读取当前配置 → 修改列表 → Save 回写」。

- 保存接口参数与返回结构见 [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md)。
- 查询接口参数与返回结构见 [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md)。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间唯一标识，如 `c160c841c8e54295bf2f441432785944_p_efm` |
| `ProductCode` | string | 是 | 配置所属产品：`miaobi`（妙笔写作）/ `miaosou`（妙搜通用搜索） |
| `GenerateTechnology` | string | 否 | 仅 `ProductCode=miaosou` 时生效，取值 `copilotPrecise`、`copilotReference` |

### 信源配置项（`UserConfigDataSourceList` 元素）

| 名称 | 类型 | 必填（Save） | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| `Code` | string | 是 | 信源编码 | `QuarkCommonNews` |
| `Name` | string | 否 | 显示名称 | 夸克通用搜索 |
| `Number` | integer | 是 | 该信源的取用数量（权重） | `20` |
| `Type` | string | 是 | 信源类型 | `SystemSearch` |
| `Enable` | boolean | 否 | 是否启用该信源 | `true` |

`SaveDataSourceOrderConfig` 中 `UserConfigDataSourceList` 为必填的 `array<object>`；`GetDataSourceOrderConfig` 将其放在 `Data` 下返回，并额外返回 `Data.TotalDocSize`（最大文档总数）。

### 返回结构

两接口均返回 `PlainResult` 包装：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`。差异在于 `Data`：

- Save：`Data` 为 `boolean`，`true` 表示保存成功。
- Get：`Data` 为 `object`，含 `UserConfigDataSourceList` 与 `TotalDocSize`。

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

## 使用方式

1. 获取业务空间 `AgentKey`，确认目标产品是 `miaobi` 还是 `miaosou`。
2. 调用 `GetDataSourceOrderConfig` 拉取当前信源列表（妙搜场景需按 `GenerateTechnology` 分别读取）。
3. 调整各信源的 `Number`、`Enable` 后，调用 `SaveDataSourceOrderConfig` 提交完整列表。
4. 可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetDataSourceOrderConfig`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveDataSourceOrderConfig`
5. 错误码统一查阅 AiMiaoBi 2023-08-01 错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制和注意事项

- 保存接口按提交内容整体覆盖用户配置，建议先 Get 再改再 Save，避免漏传信源导致配置丢失。
- `GenerateTechnology` 只对 `miaosou` 有意义；`miaobi` 场景传入该字段不应产生效果。
- `TotalDocSize` 仅在查询结果中返回，保存接口的请求参数里没有对应字段，无法通过 Save 直接设置。
- 两接口均为「全部资源」授权，无法按业务空间做资源级隔离，权限控制需结合 `AgentKey` 在业务侧校验。

> **注意**：`GenerateTechnology` 的参数层级在两份文档中不一致——[GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) 将其列为顶层请求参数，而 [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) 的参数表中它排在 `Enable` 之后、疑似属于 `UserConfigDataSourceList` 元素内部。集成前请以 OpenAPI 元数据/SDK 模型为准。

> **注意**：授权信息表的说明将访问级别定义为写入（Write）/读取（Read）/列出（List），但实际取值标注为 `create` 与 `get`，与说明不符；编写 RAM 策略时以 `Action` 名称为准，不要依赖访问级别字段。

> **注意**：`ProductCode` 在保存接口中描述为「产品类型」，在查询接口中描述为「配置类型」，取值范围一致（`miaobi`/`miaosou`），属文档措辞差异而非语义差异。

## 来源文档

- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)
- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)


