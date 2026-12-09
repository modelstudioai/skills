# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

泛企业线索挖掘是百炼平台全妙轻应用系列提供的 API 能力，用于从非结构化文本中按自定义标签体系提取结构化信息（如客户画像、需求线索等）。该模块包含两个接口：**GenerateOutputFormat**（生成输出格式示例）和 **RunTagMiningAnalysis**（执行标签挖掘分析），典型工作流为先获取输出格式模板，再调用分析接口完成打标。

## 接口概览

| 接口 | 用途 | 请求路径 |
|------|------|----------|
| GenerateOutputFormat | 根据标签体系自动生成 JSON 输出格式模板 | `POST /{workspaceId}/quanmiao/lightapp/generateOutputFormat` |
| RunTagMiningAnalysis | 对输入文本执行标签挖掘，返回结构化结果 | `POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis` |

详细接口定义参见 [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md)。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `workspaceId` | string（必填） | 业务空间 ID，路径参数 |
| `businessType` | string | 业务类型，固定传 `clueMining` |
| `taskDescription` | string | 任务描述，指导模型理解打标意图 |
| `tags` | array\<object\> | 标签体系列表，每个对象含 `tagName`（标签名）和 `tagDefinePrompt`（标签定义提示词） |
| `extraInfo` | string | 额外补充信息 |

### RunTagMiningAnalysis 特有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `content` | string | **是** | 待分析的原始文本 |
| `modelId` | string | 否 | 指定推理模型，如 `qwen-max` |
| `outputFormat` | string | 否 | 期望的 JSON 输出格式（可由 GenerateOutputFormat 生成） |
| `apiKey` | string | 否 | 集成接入的 API 密钥 |

完整参数与返回值定义见 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)。

### GenerateOutputFormat 特有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `tags` | array\<object\> | **是** | 标签体系列表（此接口中为必填） |
| `content` | string | 否 | 可选的示例文本，辅助生成更贴合的输出格式 |

返回值中 `data.outputFormat` 即为生成的 JSON 格式字符串，可直接传入 RunTagMiningAnalysis 的 `outputFormat` 字段。详见 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md)。

## 使用方式

### 推荐调用流程

```text
1. 定义标签体系 (tags)
       ↓
2. 调用 GenerateOutputFormat → 获取 outputFormat 模板
       ↓
3. 调用 RunTagMiningAnalysis(content + tags + outputFormat) → 获取结构化结果
```

### 请求示例（RunTagMiningAnalysis）

```http
POST /w-08a4a3ba7104917c/quanmiao/lightapp/runTagMiningAnalysis HTTP/1.1
Content-Type: application/json

{
  "businessType": "clueMining",
  "modelId": "qwen-max",
  "taskDescription": "按照标签体系对客户对话进行打标",
  "content": "客户表示近期想在杭州买一套三居室...",
  "tags": [
    {"tagName": "购房意向", "tagDefinePrompt": "是否有明确购房计划"},
    {"tagName": "目标城市", "tagDefinePrompt": "客户期望购房的城市"}
  ],
  "outputFormat": "{\"购房意向\":\"\",\"目标城市\":\"\"}"
}
```

### 响应结构（RunTagMiningAnalysis）

```json
{
  "header": {
    "event": "task-finished",
    "sessionId": "...",
    "taskId": "...",
    "traceId": "..."
  },
  "payload": {
    "output": { "text": "{\"购房意向\":\"是\",\"目标城市\":\"杭州\"}" },
    "usage": { "inputTokens": 100, "outputTokens": 50, "totalTokens": 150 }
  },
  "requestId": "..."
}
```

### 调试

两个接口均可通过 OpenAPI Explorer 在线调试，免去签名计算：
- [RunTagMiningAnalysis 调试入口](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunTagMiningAnalysis)
- [GenerateOutputFormat 调试入口](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/GenerateOutputFormat)

## 授权与权限

| 接口 | RAM Action | 访问级别 |
|------|-----------|---------|
| RunTagMiningAnalysis | `quanmiaolightapp:RunTagMiningAnalysis` | create |
| GenerateOutputFormat | `quanmiaolightapp:GenerateOutputFormat` | none |

两者均为全部资源级别授权，不支持资源级细粒度控制。

## 限制和注意事项

- **workspaceId 必须正确**：错误的 workspaceId 会返回 HTTP 403（`NoPermission`），请确认业务空间归属。
- **tags 必填性差异**：在 GenerateOutputFormat 中 `tags` 为必填；在 RunTagMiningAnalysis 中 `tags` 为选填，但建议始终传入以保证打标准确性。
- **modelId 默认行为**：RunTagMiningAnalysis 未指定 `modelId` 时使用平台默认模型，具体默认值未在文档中明确，建议显式指定（如 `qwen-max`）。
- **Token 计费**：响应中 `usage.totalTokens` 反映本次调用的 token 消耗，需纳入成本核算。
- **输出格式一致性**：`outputFormat` 中的 JSON key 应与 `tags[].tagName` 保持语义对应，否则模型输出可能不符合预期。

> **注意**：GenerateOutputFormat 的返回结构（`code` / `data` / `success`）与 RunTagMiningAnalysis 的返回结构（`header` / `payload`）风格不同，集成时需分别处理两种响应 schema，不要假设统一格式。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)


