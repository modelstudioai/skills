# agent development api aimiaobi 2023 08 01 dir common interface f9178c364674e16a

AiMiaoBi（妙笔）2023-08-01 版本 API 中的通用配置接口组，提供对业务空间级别配置项的完整 CRUD 操作。当前主要用于管理"妙搜"产品的搜索阈值和问答生成 Prompt 模板等参数，支持通过 OpenAPI Explorer 在线调试并自动生成 SDK 代码。

## 接口总览

本接口组包含 5 个 API，详见 [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md)：

| 接口 | 功能 | RAM Action | 访问级别 |
|------|------|------------|----------|
| CreateGeneralConfig | 创建配置项 | `aimiaobi:CreateGeneralConfig` | create |
| ListGeneralConfigs | 分页查询配置列表 | `aimiaobi:ListGeneralConfigs` | list |
| GetGeneralConfig | 查询单个配置详情 | `aimiaobi:GetGeneralConfig` | get |
| UpdateGeneralConfig | 修改配置项 | `aimiaobi:UpdateGeneralConfig` | update |
| DeleteGeneralConfig | 删除配置项 | `aimiaobi:DeleteGeneralConfig` | delete |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

## 支持的配置项（ConfigKey）

根据 [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) 文档，当前支持以下 ConfigKey：

### 搜索阈值类（值类型：double）

| ConfigKey | 说明 |
|-----------|------|
| `searchGenerate.searchTextMinScore` | 妙搜数据源 - 文本搜索阈值 |
| `searchGenerate.searchImageMinScore` | 妙搜数据源 - 图片搜索阈值 |
| `searchGenerate.searchVideoMinScore` | 妙搜数据源 - 视频搜索阈值 |
| `searchGenerate.searchAudioMinScore` | 妙搜数据源 - 音频搜索阈值 |

### Prompt 模板类（值类型：string）

| ConfigKey | 说明 |
|-----------|------|
| `searchGenerate.sumQaAgentPrompt` | 问答式搜索（通用）- 纯文本总结 Prompt |
| `searchGenerate.sumQaAgentVlPrompt` | 问答式搜索（通用）- 文本&图片总结 Prompt |
| `searchGenerate.sumQaEnhanceAgentPrompt` | 问答式搜索（深度）- 纯文本总结 Prompt |
| `searchGenerate.sumQaEnhanceAgentVlPrompt` | 问答式搜索（深度）- 文本&图片总结 Prompt |

## 关键参数说明

### 公共必填参数

- **WorkspaceId**（string）：百炼业务空间唯一标识，格式如 `llm-xxx`。所有接口均需传入。

### 各接口特有参数

| 接口 | 额外必填参数 | 可选参数 |
|------|-------------|---------|
| CreateGeneralConfig | `ConfigKey`, `ConfigValue` | — |
| GetGeneralConfig | `ConfigKey` | — |
| UpdateGeneralConfig | `ConfigKey`, `ConfigValue` | — |
| DeleteGeneralConfig | `ConfigKey` | — |
| ListGeneralConfigs | — | `PageSize`, `PageNumber`（默认第 1 页） |

### 返回结构

所有接口共享以下响应字段：

```json
{
  "RequestId": "string",
  "Success": true,
  "Code": "string",
  "Message": "string",
  "HttpStatusCode": 200
}
```

Create / Get / Update 接口额外返回 `Data` 对象，包含 `ConfigKey`、`ConfigValue`、`ConfigValueType`、`ConfigDesc`。[ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) 返回 `Data` 数组及分页信息（`TotalCount`、`PageNumber`、`PageSize`）。

## 使用方式

1. **获取 WorkspaceId**：在百炼控制台的业务空间设置中获取。
2. **RAM 授权**：为调用账号授予对应的 `aimiaobi:*GeneralConfig*` Action 权限。
3. **调用接口**：可通过阿里云 SDK 或直接在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateGeneralConfig) 中调试。

典型流程示例——自定义搜索阈值：

```text
1. CreateGeneralConfig(WorkspaceId="llm-xxx", ConfigKey="searchGenerate.searchTextMinScore", ConfigValue="0.6")
2. GetGeneralConfig(WorkspaceId="llm-xxx", ConfigKey="searchGenerate.searchTextMinScore")  // 验证
3. UpdateGeneralConfig(WorkspaceId="llm-xxx", ConfigKey="searchGenerate.searchTextMinScore", ConfigValue="0.7")  // 调整
```

## 限制与注意事项

- 所有接口于 **2025-11-12** 新增上线，属于较新 API，SDK 版本需确认已包含该接口。
- `ConfigValue` 统一以 string 类型传入，即使实际语义为 double（如搜索阈值），也需序列化为字符串。
- 配置项作用域为 WorkspaceId 级别，不同业务空间的配置互相隔离。
- 错误码请参考 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：CreateGeneralConfig 文档中的"正常返回示例"实际展示的是失败响应（`Success: false`, `Code: DataNotExists`），开发者应以 `Success` 字段判断调用结果，不要依赖示例中的 Code 值作为成功标志。

## 来源文档

- [通用接口-通用配置](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-com-e9e7451a686c58c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-common-configuration)
- [ListGeneralConfigs - 通用配置-列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneralconfigs-630d0961286433c3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneralconfigs)
- [CreateGeneralConfig - 通用配置-创建](../../raw/_short/api-aimiaobi-2023-08-01-creategeneralconfig-86f4dc453b9743a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneralconfig)
- [GetGeneralConfig - 通用配置-详情](../../raw/_short/api-aimiaobi-2023-08-01-getgeneralconfig-f2ee935b25738158.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneralconfig)
- [UpdateGeneralConfig - 通用配置-修改](../../raw/_short/api-aimiaobi-2023-08-01-updategeneralconfig-045ba8737985ed17.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneralconfig)
- [DeleteGeneralConfig - 通用配置-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneralconfig-fd8c5615923b9ff2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneralconfig)


