# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 OpenAPI 中「通用接口 - 通用配置」目录下的 5 个接口，用于在百炼[业务空间（Workspace）](../concepts/workspace.md)维度对妙搜（searchGenerate）相关的搜索阈值与 Prompt 模板做增删改查。这组接口属于配置管理类 API，不直接触发模型推理，配置生效后会作用于后续的妙搜数据源检索与问答式搜索总结环节。目录索引见 [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md)。

## 接口清单

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateGeneralConfig | 创建配置项 | `aimiaobi:CreateGeneralConfig` | create |
| ListGeneralConfigs | 分页列出配置项 | `aimiaobi:ListGeneralConfigs` | list |
| GetGeneralConfig | 按 ConfigKey 查询详情 | `aimiaobi:GetGeneralConfig` | get |
| UpdateGeneralConfig | 修改配置值 | `aimiaobi:UpdateGeneralConfig` | update |
| DeleteGeneralConfig | 删除配置项 | `aimiaobi:DeleteGeneralConfig` | delete |

5 个接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。RAM 用户/角色需在权限策略的 `Action` 中显式授予对应操作。

## 支持的配置项（ConfigKey）

`ConfigKey` 为枚举式字符串，创建与修改接口目前支持以下 8 项（详见 [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 与 [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md)）：

| ConfigKey | 值类型 | 含义 |
| --- | --- | --- |
| `searchGenerate.searchTextMinScore` | double | 妙搜-数据源-文本搜索阈值 |
| `searchGenerate.searchImageMinScore` | double | 妙搜-数据源-图片搜索阈值 |
| `searchGenerate.searchVideoMinScore` | double | 妙搜-数据源-视频搜索阈值 |
| `searchGenerate.searchAudioMinScore` | double | 妙搜-数据源-音频搜索阈值 |
| `searchGenerate.sumQaAgentPrompt` | string | 问答式搜索-通用-总结生成答案-纯文本 Prompt 模板 |
| `searchGenerate.sumQaAgentVlPrompt` | string | 问答式搜索-通用-总结生成答案-文本&图片 Prompt 模板 |
| `searchGenerate.sumQaEnhanceAgentPrompt` | string | 问答式搜索-深度-总结生成答案-纯文本 Prompt 模板 |
| `searchGenerate.sumQaEnhanceAgentVlPrompt` | string | 问答式搜索-深度-总结生成答案-文本&图片 Prompt 模板 |

要点：
- 阈值类配置语义为 double，但请求参数 `ConfigValue` 的类型统一为 **string**，需自行序列化为数值字符串（如 `"0.35"`）。
- Prompt 模板类配置直接传字符串；「通用」与「深度」两套问答链路各自独立，纯文本与图文（Vl）模板也各自独立，修改时不要混用。

## 关键参数

### 请求参数

| 参数 | 类型 | 必填 | 适用接口 | 说明 |
| --- | --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 全部 | 百炼业务空间唯一标识，形如 `llm-xxxx` |
| `ConfigKey` | string | 是 | Create / Get / Update / Delete | 配置项唯一标识，取值见上表 |
| `ConfigValue` | string | 是 | Create / Update | 配置值 |
| `PageNumber` | integer | 否 | List | 当前页，默认 1 |
| `PageSize` | integer | 否 | List | 每页条数 |

`WorkspaceId` 的获取方式参见原文中链接的「获取 workspaceId」说明（application-api-reference/application-call/obtain-the-app-id-and-workspace-id）。

### 返回结构

公共字段：`RequestId`、`Success`（boolean）、`Code`、`Message`、`HttpStatusCode`。

- Create / Get / Update：`Data` 为 object，含 `ConfigKey`、`ConfigValue`、`ConfigValueType`、`ConfigDesc`。
- List：`Data` 为 array&lt;object&gt;，元素字段同上；另返回 `PageNumber`、`PageSize`、`TotalCount`。
- Delete：仅返回公共字段，无 `Data`。

List 正常返回示例（摘自 [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md)）：

```json
{
  "Data": [
    {
      "ConfigKey": "xxx",
      "ConfigValue": "xxx",
      "ConfigValueType": "CustomSemanticSearch",
      "ConfigDesc": "xxx"
    }
  ],
  "PageNumber": 1,
  "PageSize": 10,
  "TotalCount": 100,
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true,
  "Code": "NoData",
  "Message": "success",
  "HttpStatusCode": 200
}
```

## 使用方式

1. **调试**：在 OpenAPI Explorer 中直接运行，免去签名计算，并可自动生成 SDK 示例代码。入口形如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ApiName>`，例如 `.../GetGeneralConfig`。
2. **典型流程**：
   - `ListGeneralConfigs` 查看当前空间已有配置（避免重复创建）；
   - 不存在则 `CreateGeneralConfig` 写入；已存在则 `UpdateGeneralConfig` 覆盖；
   - `GetGeneralConfig` 校验落库值；
   - 需要恢复默认行为时用 `DeleteGeneralConfig` 删除该 `ConfigKey`。
3. **幂等与判错**：以 `Success` 字段作为业务成功判据，不要仅依赖 `HttpStatusCode == 200`；失败时结合 `Code` / `Message` 定位，完整错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
4. **权限**：为调用方 RAM身份按需授予上表 5 个 Action；只读场景仅授予 `GetGeneralConfig` + `ListGeneralConfigs` 即可。

## 限制和注意事项

- 配置作用域为 `WorkspaceId`，跨业务空间不共享；同一空间内 `ConfigKey` 唯一。
- `ConfigKey` 为受限枚举，传入未列出的 key 预期会失败；新增 key 需以官方文档更新为准。
- `ConfigValueType`、`ConfigDesc` 仅在响应中出现，**不可**通过请求参数写入。
- 阈值为 double 语义但以 string 传输，注意精度与格式；Prompt 模板中的占位符需与妙搜链路约定保持一致，否则可能影响总结生成效果。
- 本组接口的变更历史均记录为 **2025-11-12 新增 OpenAPI**，属于较新的能力，旧版 SDK 可能不包含对应方法，需升级 SDK 或使用通用调用方式。

> **注意**：`CreateGeneralConfig` 文档的「正常返回示例」实际给出的是失败样例（`"Success": false`、`"Code": "DataNotExists"`、`"Message": "数据不存在"`），却仍携带完整 `Data`。该示例不能作为成功响应的参考，集成时请以 `Success` 字段判断结果。

> **注意**：多个接口示例中出现 `"Code": "NoData"` 与 `"Success": true`、`"Message": "success"` 并存的情况，`Code` 的语义与 `Success` 并不一致，疑为文档示例填充值。请勿用 `Code == "NoData"` 判定「无数据」或「失败」。

> **注意**：`ListGeneralConfigs` 示例中的 `ConfigValueType` 为 `CustomSemanticSearch`，与 Create/Update 文档列出的 8 个 `searchGenerate.*` 配置项及其 double/string 类型不对应，说明服务端可能存在未在创建/修改文档中公开的历史配置类型。列表结果可能包含无法通过 Create/Update 维护的 key。

> **注意**：`UpdateGeneralConfig` 返回参数表中 `Data` 的描述被写为「配置项唯一标识」，与其他接口中「结果/配置对象」的定义不符，应为文档笔误；实际结构为包含 4 个字段的对象。此外 Create 与 Update 的请求参数完全相同，文档未说明「配置已存在时 Create 的行为」与「配置不存在时 Update 是否自动创建」，建议先 List/Get 确认后再选择接口。

## 来源文档

- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)


