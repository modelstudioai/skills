# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

AiMiaoBi（妙笔）2023-08-01 版本 API 中的通用配置接口组，提供对业务空间级别配置项的 CRUD 操作。当前主要用于管理"妙搜"功能的搜索阈值和问答式搜索 Prompt 模版等运行时参数。所有接口均于 2025-11-12 新增上线。

## 接口总览

[通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) 包含以下五个接口：

| 接口 | 操作 | RAM Action | 访问级别 |
|------|------|-----------|---------|
| CreateGeneralConfig | 创建配置 | `aimiaobi:CreateGeneralConfig` | create |
| ListGeneralConfigs | 分页查询配置列表 | `aimiaobi:ListGeneralConfigs` | list |
| GetGeneralConfig | 查询单个配置详情 | `aimiaobi:GetGeneralConfig` | get |
| UpdateGeneralConfig | 修改配置值 | `aimiaobi:UpdateGeneralConfig` | update |
| DeleteGeneralConfig | 删除配置 | `aimiaobi:DeleteGeneralConfig` | delete |

所有接口的资源类型均为"全部资源"，不支持资源级授权，无条件关键字和关联操作依赖。

## 支持的配置项（ConfigKey）

根据 [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 文档，当前支持以下 ConfigKey：

### 搜索阈值类（double）

| ConfigKey | 说明 |
|-----------|------|
| `searchGenerate.searchTextMinScore` | 文本搜索最低分数阈值 |
| `searchGenerate.searchImageMinScore` | 图片搜索最低分数阈值 |
| `searchGenerate.searchVideoMinScore` | 视频搜索最低分数阈值 |
| `searchGenerate.searchAudioMinScore` | 音频搜索最低分数阈值 |

### Prompt 模版类（string）

| ConfigKey | 说明 |
|-----------|------|
| `searchGenerate.sumQaAgentPrompt` | 问答式搜索-通用-纯文本总结 Prompt |
| `searchGenerate.sumQaAgentVlPrompt` | 问答式搜索-通用-文本&图片总结 Prompt |
| `searchGenerate.sumQaEnhanceAgentPrompt` | 问答式搜索-深度-纯文本总结 Prompt |
| `searchGenerate.sumQaEnhanceAgentVlPrompt` | 问答式搜索-深度-文本&图片总结 Prompt |

> **注意**：ConfigValue 统一为 string 类型传入，但搜索阈值类配置的实际语义为 double，调用时需确保传入合法的数值字符串。

## 关键参数说明

### 公共必填参数

- **WorkspaceId**（string）：百炼业务空间唯一标识，格式如 `llm-xxx`。所有接口均需此参数。

### 各接口特有参数

| 接口 | 额外必填参数 | 可选参数 |
|------|-------------|---------|
| CreateGeneralConfig | `ConfigKey`, `ConfigValue` | — |
| ListGeneralConfigs | — | `PageSize`(int), `PageNumber`(int, 默认1) |
| GetGeneralConfig | `ConfigKey` | — |
| UpdateGeneralConfig | `ConfigKey`, `ConfigValue` | — |
| DeleteGeneralConfig | `ConfigKey` | — |

### 返回结构

所有接口返回统一的顶层字段：

```json
{
  "RequestId": "string",
  "Success": true,
  "Code": "string",
  "Message": "string",
  "HttpStatusCode": 200,
  "Data": { ... }
}
```

其中 `Data` 对象（单条配置）包含：`ConfigKey`、`ConfigValue`、`ConfigValueType`、`ConfigDesc`。

[ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) 的 `Data` 为数组，并额外返回 `TotalCount`、`PageNumber`、`PageSize` 分页信息。DeleteGeneralConfig 不返回 `Data` 字段。

## 使用方式

1. **调试入口**：所有接口均可通过 OpenAPI Explorer 在线调试，自动生成 SDK 代码示例。例如：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateGeneralConfig`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListGeneralConfigs`

2. **典型工作流**：
   - 先调用 `ListGeneralConfigs` 查看当前空间已有配置
   - 用 `CreateGeneralConfig` 创建新配置项（如设置搜索阈值）
   - 用 `GetGeneralConfig` 确认配置生效
   - 需要调整时用 `UpdateGeneralConfig` 修改值
   - 不再需要时用 `DeleteGeneralConfig` 清理

3. **RAM 授权**：在权限策略的 `Action` 中配置对应的 `aimiaobi:*GeneralConfig*` 权限点即可。

## 限制和注意事项

- 所有接口仅支持"全部资源"级别授权，无法按单个 ConfigKey 做细粒度权限控制。
- ConfigKey 为枚举值，仅支持上述列出的 8 个配置项，传入未定义的 Key 预期会返回错误。
- 错误码详见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- 该组接口于 **2025-11-12** 首次发布，属于较新的 API，使用时注意 SDK 版本兼容性。

## 来源文档

- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)


