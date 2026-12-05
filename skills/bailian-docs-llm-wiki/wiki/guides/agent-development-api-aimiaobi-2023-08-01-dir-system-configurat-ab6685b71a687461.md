# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本页面汇总 AiMiaoBi（全妙）API `2023-08-01` 版本中「系统配置 - 信源管理」目录下的接口，用于读取和保存写作（妙笔）与通用搜索（妙搜）场景的信源权重配置。该目录目前包含两个接口：`GetDataSourceOrderConfig`（查询）与 `SaveDataSourceOrderConfig`（保存），二者共用同一套数据源模型，可配合完成"先读后改再写回"的配置流程。

## 接口概览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| GetDataSourceOrderConfig | 获取写作信源、通用搜索信源的配置信息 | `aimiaobi:GetDataSourceOrderConfig` | get（读取） |
| SaveDataSourceOrderConfig | 保存用户写作信源、通用搜索信源配置 | `aimiaobi:SaveDataSourceOrderConfig` | create（写入） |

目录索引见 [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md)。两个接口的资源类型均为「全部资源」，不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，需从百炼控制台获取 |
| ProductCode | string | 是 | 产品/配置类型：`miaobi`（妙笔写作）、`miaosou`（妙搜） |
| GenerateTechnology | string | 否 | 仅当 `ProductCode=miaosou` 时生效，取值 `copilotPrecise` 或 `copilotReference` |

> **注意**：`ProductCode` 在 [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) 中被描述为"配置类型"，而在保存接口中描述为"产品类型"，但可选值一致（`miaobi` / `miaosou`），按同一语义使用即可。

### 数据源对象 UserConfigDataSourceList

保存接口以数组形式提交，查询接口以相同结构返回：

| 字段 | 类型 | 保存时必填 | 说明 / 示例 |
| --- | --- | --- | --- |
| Code | string | 是 | 数据源编码，如 `QuarkCommonNews` |
| Name | string | 否 | 显示名称，如 `夸克通用搜索` |
| Number | integer | 是 | 数量（权重条数），如 `20` |
| Type | string | 是 | 数据源类型，如 `SystemSearch` |
| Enable | boolean | 否 | 是否启用该信源 |

### 返回结构差异

- 查询接口：`Data` 为对象，包含 `UserConfigDataSourceList`（数组）与 `TotalDocSize`（最大文档总数）。
- 保存接口：`Data` 为 boolean，`true` 表示保存成功。
- 两者外层均返回 `Code`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。

查询返回示例：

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

1. **调试**：两个接口均可在 OpenAPI Explorer 中直接运行，免去手工签名，并可自动生成 SDK 示例代码。
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetDataSourceOrderConfig`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveDataSourceOrderConfig`
2. **授权**：在 RAM 权限策略的 `Action` 元素中填入对应 Action；由于不支持资源级授权，`Resource` 需写为 `*`。
3. **典型流程**：
   - 调用 Get 接口，传入 `AgentKey` + `ProductCode`（妙搜场景另传 `GenerateTechnology`），拿到当前信源列表；
   - 修改列表中各项的 `Number`、`Enable` 等字段；
   - 将完整列表通过 `UserConfigDataSourceList` 提交给 Save 接口，校验 `Data == true` 且 `Success == true`。
4. **错误处理**：以 `Success` / `Code` 判断业务结果，`RequestId` 用于排查；完整错误码见 AiMiaoBi `2023-08-01` 错误中心。

## 限制与注意事项

- `AgentKey` 与业务空间绑定，不同空间的配置互不通用；示例中的 `..._p_outbound_public`、`..._p_efm` 仅为示意值。
- `GenerateTechnology` 只在 `ProductCode=miaosou` 时有意义，妙笔场景传入无效。
- 保存接口的 `Code`、`Number`、`Type` 为必填，缺失会导致校验失败；`Name`、`Enable` 可省略。

> **注意**：[SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) 未说明提交列表是全量覆盖还是增量合并，也未给出 `Number` 上限与 `TotalDocSize` 的约束关系。建议按"全量提交"处理（先 Get 再整体回写），并在测试环境验证后再上线。

> **注意**：原始文档未列出 `Code` 与 `Type` 的完整枚举值（仅给出 `QuarkCommonNews` / `SystemSearch` 示例），接入自定义或新增信源前请以 Get 接口实际返回值为准。

## 来源文档

- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)
- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)


