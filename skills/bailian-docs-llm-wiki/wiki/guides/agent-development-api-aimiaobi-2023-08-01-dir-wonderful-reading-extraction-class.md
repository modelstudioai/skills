# agent development api aimiaobi 2023 08 01 dir wonderful reading extraction class

妙读-抽取类是百炼平台 AiMiaoBi API（版本 2023-08-01）下的一个接口分类，提供基于文档内容的关键词抽取能力。当前该分类下包含 `RunHotword` 接口，可从指定文章中提取具有领域代表性的专业术语、核心概念和关键事件等热词。本文档汇总该接口的调用方式、参数说明及注意事项，供开发者集成参考。

## 支持的模型与功能

根据 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) 目录，当前仅包含一个接口：

| 接口 | 功能 | 说明 |
|------|------|------|
| **RunHotword** | 抽取关键词 | 从文章或文本中提取行业术语、重要人物、关键事件、技术名词等 |

可选模型通过 `ModelName` 参数指定：

- `quanmiao-max` — 全妙大模型（高精度）
- `quanmiao-plus` — 全妙增强模型

## 关键参数

以下参数信息来源于 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md)。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | **是** | 百炼业务空间 ID，如 `llm-baw8as25ll3wnzjr` |
| `SessionId` | string | 否 | 会话 ID，用于关联上下文 |
| `DocId` | string | 否 | 已上传文档的 ID |
| `Prompt` | string | 否 | 自定义提示词，引导抽取方向 |
| `ReferenceContent` | string | 否 | 直接传入待抽取文本；非空时优先使用此内容，为空则按 `DocId` 对应文档抽取 |
| `ModelName` | string | 否 | 模型名称，可选 `quanmiao-max`、`quanmiao-plus` |

> **注意**：`ReferenceContent` 和 `DocId` 存在优先级关系——当 `ReferenceContent` 非空时，接口将忽略 `DocId`，直接对传入文本进行关键词抽取。两者至少需要提供一个有效值。

### 返回结构

```json
{
  "RequestId": "1813ceee-...",
  "Header": {
    "ErrorCode": 200,
    "ErrorMessage": "success",
    "Event": "finished",
    "SessionId": "...",
    "TaskId": "...",
    "TraceId": "..."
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

- `Payload.Output.Content`：逗号分隔的关键词字符串。
- `Payload.Usage`：本次调用的 Token 消耗统计。
- `Header.Event`：值为 `finished` 表示生成完成。

## 使用方式

### 请求语法

```
POST /miaodu/stream/runHotword HTTP/1.1
```

路径中包含 `stream`，表明该接口支持流式响应。

### RAM 授权

调用前需为 RAM 用户/角色授予以下权限：

| Action | 访问级别 | 资源范围 |
|--------|----------|----------|
| `aimiaobi:RunHotword` | get | 全部资源（`*`） |

### 调试入口

可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunHotword) 在线调试，自动生成 SDK 代码示例，无需手动计算签名。

### 典型调用流程

1. 获取 `WorkspaceId`（参见百炼控制台业务空间设置）。
2. 准备输入：上传文档获取 `DocId`，或直接构造 `ReferenceContent` 文本。
3. 发起 POST 请求，按需指定 `ModelName` 和 `Prompt`。
4. 解析响应中 `Payload.Output.Content` 获取关键词列表。

## 限制和注意事项

- **权限校验**：`WorkspaceId` 填写错误会返回 HTTP 403（`NoPermission`），请确认业务空间 ID 正确且已授权。详细错误码可查阅 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **输入互斥逻辑**：如上文所述，`ReferenceContent` 优先于 `DocId`，开发时注意避免同时传入导致预期外的行为。
- **输出格式**：关键词以英文逗号分隔的纯文本返回（非 JSON 数组），客户端需自行 split 处理。
- **Token 计量**：返回的 `Usage` 字段可用于成本监控，`InputTokens` + `OutputTokens` = `TotalTokens`。
- **接口分类扩展**：根据 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) 目录页，当前仅有 `RunHotword` 一个接口，后续可能新增其他抽取类能力，建议关注官方文档更新。

## 来源文档

- [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-extraction-class)
- [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runhotword)


