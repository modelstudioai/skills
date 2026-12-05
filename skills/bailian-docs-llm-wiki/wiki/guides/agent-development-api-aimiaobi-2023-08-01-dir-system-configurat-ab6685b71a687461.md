# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本页面汇总 AiMiaoBi（全妙）API `2023-08-01` 版本中「系统配置 - 信源管理」目录下的接口，用于读取和保存写作（妙笔）与通用搜索（妙搜）场景的信源权重配置。该目录包含两个接口：`GetDataSourceOrderConfig`（查询）与 `SaveDataSourceOrderConfig`（保存），二者共用同一套数据源模型，可配合实现"先读后改再写"的配置管理流程。

## 接口概览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| GetDataSourceOrderConfig | 获取写作信源、通用搜索信源的配置信息 | `aimiaobi:GetDataSourceOrderConfig` | get（读取） |
| SaveDataSourceOrderConfig | 保存用户写作信源、通用搜索信源配置 | `aimiaobi:SaveDataSourceOrderConfig` | create（写入） |

两个接口的资源类型均为**全部资源**（不支持资源级授权），无条件关键字与关联操作。目录索引见 [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md)。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，需先在控制台获取 |
| ProductCode | string | 是 | 产品类型：`miaobi`（妙笔写作）/ `miaosou`（妙搜） |
| GenerateTechnology | string | 否 | 仅当 `ProductCode=miaosou` 时生效，取值 `copilotPrecise` / `copilotReference` |

> **注意**：`ProductCode` 在 [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) 中被描述为"配置类型"，而在 [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) 中被描述为"产品类型"。两处枚举值一致（`miaobi` / `miaosou`），按同一语义使用即可。

### UserConfigDataSourceList（数据源条目）

保存接口中为**必填数组**；查询接口中作为返回结构出现。

| 字段 | 类型 | 保存时必填 | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| Code | string | 是 | 数据源编码 | `QuarkCommonNews` |
| Name | string | 否 | 显示名称 | `夸克通用搜索` |
| Number | integer | 是 | 数量（该信源的取用条数/权重） | `20` |
| Type | string | 是 | 数据源类型 | `SystemSearch` |
| Enable | boolean | 否 | 是否启用该信源 | `true` |

### 返回结构差异

- **GetDataSourceOrderConfig**：`Data` 为对象，包含 `UserConfigDataSourceList`（数组）与 `TotalDocSize`（最大文档总数）。
- **SaveDataSourceOrderConfig**：`Data` 为 boolean，`true` 表示保存成功。

两者外层均返回 `Code`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。判断调用结果建议以 `Success` + `HttpStatusCode` 为准，不要仅依赖 `Code == "successful"`。

## 使用方式

### 典型流程

1. 调用 `GetDataSourceOrderConfig`，传入 `AgentKey` 与 `ProductCode`，拿到当前信源列表。
2. 在本地修改列表中各条目的 `Number`、`Enable` 等字段。
3. 将完整列表通过 `SaveDataSourceOrderConfig` 的 `UserConfigDataSourceList` 回写。

> **注意**：原始文档未明确说明保存接口是全量覆盖还是增量合并。由于 `UserConfigDataSourceList` 为必填数组且无"删除标记"字段，建议按**全量覆盖**处理——始终基于查询结果构造完整列表提交，避免遗漏条目导致配置丢失。

### 查询返回示例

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

### 保存返回示例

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

### 调试入口

两个接口均可在 OpenAPI Explorer 中直接运行，免去签名计算，并可自动生成 SDK 代码示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetDataSourceOrderConfig`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveDataSourceOrderConfig`

## 限制与注意事项

- **权限**：需在 RAM 策略中分别授予 `aimiaobi:GetDataSourceOrderConfig` 与 `aimiaobi:SaveDataSourceOrderConfig`；只读账号无法完成保存。两接口均不支持资源级授权，授权范围只能为 `*`。
- **AgentKey 隔离**：配置按业务空间维度存储，不同 `AgentKey` 之间互不影响。文档示例中的 `..._p_outbound_public`、`..._p_efm` 仅为格式示意，不可直接使用。
- **GenerateTechnology 的条件依赖**：该参数仅在 `ProductCode=miaosou` 时有意义；对 `miaobi` 传入该参数的行为文档未定义，建议不传。
- **TotalDocSize 语义**：查询返回中的 `TotalDocSize` 标注为"最大文档总数"，示例值为 `1`，与列表中 `Number=20` 并非同一量纲，不要将其当作各信源 `Number` 之和来校验。
- **错误码**：统一参见 AiMiaoBi 2023-08-01 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)，原文未列出接口专属错误码。

## 来源文档

- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)
- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)


