# agent development api aimiaobi 2023 08 01 dir universal interface

AI妙笔（AiMiaoBi）2023-08-01 版本 API 中的通用接口目录，提供在线推理场景下的基础能力：授权 Token 获取、生成历史查询、版本信息查询和配置信息获取。这些接口是调用 AI妙笔其他业务接口的前置依赖，所有接口均以 `AgentKey`（业务空间唯一标识）作为必填参数。

## 接口总览

根据 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)，该目录包含以下 4 个接口：

| 接口 | 功能 | RAM Action | 访问级别 |
|------|------|------------|----------|
| CreateToken | 创建在线推理 API 的临时 Token | `aimiaobi:CreateToken` | create |
| ListDialogues | 查询在线推理场景的历史记录 | `aimiaobi:ListDialogues` | list |
| ListVersions | 获取用户购买的版本信息 | `aimiaobi:ListVersions` | list |
| GetProperties | 获取智能配置风格、推理元数据等配置信息 | `aimiaobi:GetProperties` | get |

所有接口的资源类型均为"全部资源"，不支持资源级授权，无额外条件关键字或关联操作。

## 关键参数说明

### 公共请求参数

所有接口共享一个必填参数：

- **AgentKey**（string，必填）：业务空间唯一标识，格式示例 `xxxxx_p_efm`。获取方式参见阿里云文档中的 AccessKey/AppId/AgentKey 说明。

### CreateToken 返回结构

调用 [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) 后，核心返回字段：

```json
{
  "Data": {
    "ExpiredTime": 1705388704855,
    "Token": "1813ceee-7fe5-41b4-87e5-982a4d18cca5"
  }
}
```

- `Token`：后续在线推理请求所需的授权码。
- `ExpiredTime`：Token 过期时间戳（毫秒级），需在有效期内使用。

### ListDialogues 请求与分页

[ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) 支持以下可选过滤参数：

| 参数 | 类型 | 说明 |
|------|------|------|
| TaskId | string | 任务标识，相同 TaskId 的任务属于同一组对话；默认无需填写，系统自动生成 |
| StartTime / EndTime | string | 时间范围过滤，格式 `yyyy-MM-dd HH:mm:ss` |
| DialogueType | integer | 生成类型：1=创作，2=智搜（默认） |
| Current | integer | 当前页码 |
| Size | integer | 每页条数，默认 10 |

返回的每条历史记录包含 `User`（用户输入）、`Bot`（模型生成）、`CreateTime`、`DialogueType`、`TaskId` 等字段。

### ListVersions 版本状态

[ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) 返回的版本信息中，关键字段：

- **ProductType**：版本类型枚举 — `TRIAL`（试用版）、`STANDARD`（专业版）、`CUSTOMIZE`（定制版）
- **VersionStatus**：有效状态 — `0`=有效，`1`=版本过期（跳转续费页），`2`=版本不可用（跳转购买页）
- **ConcurrentCount**：并发数限制
- **Quota / UseQuota**：试用版限额次数与已使用次数

> **注意**：ListVersions 文档示例中 `VersionStatus` 值为 `87`，与描述的枚举值（0/1/2）不一致，疑为占位示例值。开发时应以实际返回值对照枚举定义进行判断。

### GetProperties 配置结构

[GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) 返回内容较为丰富，主要模块包括：

- **IntelligentSearchConfig**：智搜配置，含推荐样本（SearchSamples）、搜索源列表（SearchSources）、妙搜精准搜索源（CopilotPreciseSearchSources）
- **MiaosouConfig**：妙搜配置，含数据集用量（UseDocSize/MaxDocSize）及支持的模型列表（ModelInfos，如 `quanmiao-max`）
- **WanxiangImageSizeConfig / WanxiangImageStyleConfig**：万相图片尺寸与风格配置
- **SearchSourceList**：搜索源类型枚举 — `SystemSearch`（系统内置搜索）、`CustomSemanticSearch`（自建语义索引搜索）、`ThirdSearch`（三方 API 搜索）
- **UserInfo**：当前用户的 AgentId、TenantId、UserId、Username
- **SlrAuthorized**：SLR（服务关联角色）是否已授权

## 使用方式

1. **获取 AgentKey**：在百炼控制台获取业务空间标识。
2. **RAM 授权**：为调用账号授予对应的 `aimiaobi:*` Action 权限。
3. **调试**：所有接口均可通过 OpenAPI Explorer 在线调试，自动生成 SDK 代码示例，免去手动签名计算。
   - CreateToken: `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CreateToken`
   - ListDialogues: `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListDialogues`
   - ListVersions: `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListVersions`
   - GetProperties: `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetProperties`
4. **典型调用流程**：先调用 CreateToken 获取临时 Token → 携带 Token 调用在线推理接口 → 通过 ListDialogues 查询历史记录。

## 限制和注意事项

- **Token 有效期**：CreateToken 返回的 Token 为临时凭证，需在 `ExpiredTime` 之前使用，过期后需重新获取。
- **分页默认值**：ListDialogues 默认每页 10 条，大量历史数据需自行翻页。
- **版本可用性**：调用业务接口前应通过 ListVersions 确认 VersionStatus 为 0（有效），否则可能因版本过期或不可用导致请求失败。
- **错误码**：所有接口共享统一错误码体系，详见 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **响应判断**：以 `Success` 字段（boolean）判断请求是否成功，`Code` 为 `"successful"` 表示正常；`HttpStatusCode` 为 HTTP 层状态码。

## 来源文档

- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)


