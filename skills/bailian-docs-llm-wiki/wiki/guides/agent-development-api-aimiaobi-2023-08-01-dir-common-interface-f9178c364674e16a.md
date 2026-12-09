# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本下「通用接口 - 通用配置」模块的 5 个 OpenAPI，用于在指定百炼业务空间内对妙搜相关的搜索阈值与问答总结 Prompt 模板进行增删改查。所有接口均以 `WorkspaceId` + `ConfigKey` 作为定位维度，返回结构统一包含 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`。该组接口于 2025-11-12 首次发布。

## 接口清单

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateGeneralConfig | 创建配置项 | `aimiaobi:CreateGeneralConfig` | create |
| ListGeneralConfigs | 分页列出配置项 | `aimiaobi:ListGeneralConfigs` | list |
| GetGeneralConfig | 查询单个配置详情 | `aimiaobi:GetGeneralConfig` | get |
| UpdateGeneralConfig | 修改配置值 | `aimiaobi:UpdateGeneralConfig` | update |
| DeleteGeneralConfig | 删除配置项 | `aimiaobi:DeleteGeneralConfig` | delete |

完整目录见 [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md)。五个接口均不支持资源级授权，RAM 策略中资源需写为 `*`（全部资源），无关联操作和条件关键字。

## 支持的配置项（ConfigKey）

目前仅支持妙搜场景下的 8 个配置键，分为两类：

**搜索相似度阈值（double）**

| ConfigKey | 含义 |
| --- | --- |
| `searchGenerate.searchTextMinScore` | 数据源 - 文本搜索阈值 |
| `searchGenerate.searchImageMinScore` | 数据源 - 图片搜索阈值 |
| `searchGenerate.searchVideoMinScore` | 数据源 - 视频搜索阈值 |
| `searchGenerate.searchAudioMinScore` | 数据源 - 音频搜索阈值 |

**问答式搜索总结 Prompt 模板（string）**

| ConfigKey | 含义 |
| --- | --- |
| `searchGenerate.sumQaAgentPrompt` | 通用模式 - 纯文本总结模板 |
| `searchGenerate.sumQaAgentVlPrompt` | 通用模式 - 文本&图片总结模板 |
| `searchGenerate.sumQaEnhanceAgentPrompt` | 深度模式 - 纯文本总结模板 |
| `searchGenerate.sumQaEnhanceAgentVlPrompt` | 深度模式 - 文本&图片总结模板 |

> **注意**：虽然请求参数 `ConfigValue` 的类型统一声明为 `string`，但阈值类配置的实际语义类型为 `double`，写入时需传入可解析为浮点数的字符串；返回体中的 `ConfigValueType` 字段会标明真实类型。列表接口示例中出现的 `CustomSemanticSearch` 并未在 Create/Update 的支持列表中说明，属于文档未覆盖的取值，使用前建议先通过 List 接口确认。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识，形如 `llm-xxxx` |
| ConfigKey | string | 是（List 除外） | 配置项唯一标识，取值见上表 |
| ConfigValue | string | Create / Update 必填 | 配置值 |

`ListGeneralConfigs` 额外支持分页参数：`PageSize`（每页条数）、`PageNumber`（当前页，默认 1）。

### 公共返回结构

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true,
  "Code": "NoData",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": {
    "ConfigKey": "xx",
    "ConfigValue": "xx",
    "ConfigValueType": "xx",
    "ConfigDesc": "xx"
  }
}
```

- Create / Get / Update 返回 `Data` 对象，含 `ConfigKey`、`ConfigValue`、`ConfigValueType`、`ConfigDesc`。
- List 返回 `Data` 数组，并附带 `TotalCount`、`PageNumber`、`PageSize`。
- Delete 不返回 `Data`，仅返回状态字段。

> **注意**：判断调用是否成功请以 `Success` 布尔值为准，不要依赖 `Code`。[CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 的示例中出现 `HttpStatusCode: 200` 但 `Success: false`、`Code: DataNotExists` 的组合；而 [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) 等接口的成功示例里 `Code` 仍为 `NoData`、`Message` 为 `success`，示例值存在不一致，不可作为语义判据。

## 使用方式

1. **获取 WorkspaceId**：从百炼控制台的业务空间信息中取得，所有接口都必须携带。
2. **调试与 SDK**：可在 OpenAPI Explorer 中直接运行接口（产品名 `AiMiaoBi`，版本 `2023-08-01`），免去手工签名，运行成功后可自动生成各语言 SDK 代码。例如 Create 的调试入口为 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateGeneralConfig`，其余接口替换末段 Action 名即可。
3. **典型流程**：
   - 调优搜索召回：`GetGeneralConfig` 读取当前阈值 → `UpdateGeneralConfig` 写入新阈值；若该 Key 尚未创建过，先用 `CreateGeneralConfig` 初始化。
   - 定制问答总结风格：用 `UpdateGeneralConfig` 覆盖对应模式的 Prompt 模板（通用/深度 × 纯文本/多模态共 4 个 Key）。
   - 恢复默认：`DeleteGeneralConfig` 删除自定义配置项。
   - 巡检：`ListGeneralConfigs` 分页拉取空间内全部配置，核对 `ConfigValueType` 与 `ConfigDesc`。

关于写入语义，[UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) 与 Create 的请求参数完全一致（`WorkspaceId` + `ConfigKey` + `ConfigValue`），二者边界未在文档中明确区分。

> **注意**：原始文档未说明 Create 对已存在 Key 的行为（报错还是覆盖），也未说明 Update 对不存在 Key 是否会自动创建。建议在写入前先用 Get 探测，避免误覆盖线上阈值或 Prompt。

## 限制与注意事项

- **配置范围受限**：仅上述 8 个 `searchGenerate.*` 键被明确支持，不要将其当作通用 KV 存储使用；传入未列出的 Key 行为未定义。
- **作用域为业务空间**：配置以 `WorkspaceId` 隔离，跨空间不共享；同一空间内的妙搜调用会共享这些阈值与模板。
- **权限最小化**：只读场景授予 `aimiaobi:GetGeneralConfig` / `aimiaobi:ListGeneralConfigs` 即可；写入类 Action（create/update/delete）应仅授予运维角色。由于不支持资源级授权，无法按 WorkspaceId 在 RAM 层面做细粒度隔离，需在应用层校验。
- **Prompt 模板变更风险**：`sumQaAgent*Prompt` 直接影响问答式搜索的答案生成结果，修改前应备份原值（通过 Get 保存 `ConfigValue`），并在测试空间验证后再上线。
- **分页默认值**：`PageNumber` 默认 1，`PageSize` 无文档化默认值与上限，批量拉取时建议显式指定并结合 `TotalCount` 循环。
- **错误码**：各接口共用 AiMiaoBi 2023-08-01 的错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`），排查时以 `RequestId` 为线索。
- **版本时间线**：全部 5 个接口的变更历史均为 2025-11-12「新增 OpenAPI」，此前无历史版本，早期基于其他私有接口实现的配置逻辑需迁移到本组接口。

## 来源文档

- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)


