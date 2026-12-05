# agent development api aimiaobi 2023 08 01 dir wonderful reading extraction class

妙读-抽取类是百炼平台 AiMiaoBi API（版本 2023-08-01）下的一个接口分类，提供基于文章内容的关键词抽取能力。当前该分类下包含 `RunHotword` 接口，用于从指定文档中提取具有领域代表性的专业术语、关键人物、事件或技术名词。开发者可通过 REST API 调用该接口，将关键词抽取能力集成到自有应用中。

## 支持的模型与功能

根据 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) 的目录结构，当前仅包含一个接口：

| 接口 | 功能 | 说明 |
|------|------|------|
| `RunHotword` | 抽取关键词 | 从文章中提取核心术语、概念、人物、事件等关键词 |

**可选模型**（通过 `ModelName` 参数指定）：

- `quanmiao-max` — 全妙大模型（高精度）
- `quanmiao-plus` — 全妙增强模型

未指定时使用默认模型。

## 关键参数

以下参数定义来自 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md)。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | **是** | 百炼业务空间 ID，如 `llm-baw8as25ll3wnzjr` |
| `SessionId` | string | 否 | 会话 ID，用于关联上下文 |
| `DocId` | string | 否 | 已上传文档的 ID |
| `Prompt` | string | 否 | 自定义提示词，引导抽取方向 |
| `ReferenceContent` | string | 否 | 直接传入待抽取文本内容；非空时优先使用此字段，为空则按 `DocId` 获取文档 |
| `ModelName` | string | 否 | 模型名称，可选 `quanmiao-max`、`quanmiao-plus` |

> **注意**：`ReferenceContent` 和 `DocId` 存在优先级关系——当 `ReferenceContent` 非空时，接口直接基于该内容抽取关键词，忽略 `DocId`。两者至少需要提供一个有效输入源。

### 返回参数（核心字段）

| 字段路径 | 类型 | 说明 |
|----------|------|------|
| `Header.Event` | string | 事件类型，完成时为 `finished` |
| `Header.ErrorCode` | string | 状态码，成功为 `200` |
| `Payload.Output.Content` | string | 抽取结果，逗号分隔的关键词列表 |
| `Payload.Usage.TotalTokens` | long | 本次调用消耗的总 token 数 |

## 使用方式

### 请求语法

```
POST /miaodu/stream/runHotword HTTP/1.1
```

### RAM 授权

调用前需确保 RAM 用户/角色具备 `aimiaobi:RunHotword` 权限（访问级别：get，资源范围：全部资源）。

### 调试

可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunHotword) 中直接调试，自动生成 SDK 代码示例。

### 返回示例

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Header": {
    "ErrorCode": 200,
    "ErrorMessage": "success",
    "Event": "finished",
    "SessionId": "92e16ccb-92b6-4894-abbf-fc6e2929a0df",
    "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21"
  },
  "Payload": {
    "Output": {
      "Content": "全球影响,文化交流,孙悟空,动画改编"
    },
    "Usage": {
      "InputTokens": 100,
      "OutputTokens": 1,
      "TotalTokens": 101
    }
  }
}
```

## 限制和注意事项

1. **权限校验**：`WorkspaceId` 必须正确且当前账号有对应空间的访问权限，否则返回 HTTP 403（`NoPermission`）。详见 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 错误码章节。
2. **输入源要求**：`ReferenceContent` 和 `DocId` 不能同时为空，否则无法执行抽取。
3. **输出格式**：关键词以英文逗号分隔的字符串返回（非 JSON 数组），解析时需按 `,` 拆分。
4. **流式路径**：请求路径包含 `/stream/`，但返回示例为标准 JSON 单次响应。实际调用时请关注是否采用 SSE 流式传输，建议以 OpenAPI Explorer 调试结果为准。
5. **Token 计费**：每次调用会消耗 token（含输入和输出），请关注 `Usage` 字段以监控用量。

## 来源文档

- [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-extraction-class)
- [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runhotword)


