# agent development api aimiaobi 2023 08 01 dir wonderful reading extraction class

妙读-抽取类是百炼平台全妙解决方案中用于从文档中提取结构化信息的 API 分类，当前包含关键词抽取接口 RunHotword。该接口基于指定文章内容，自动识别并输出具有领域代表性的专业术语、核心概念和关键实体，适用于内容标签生成、知识图谱构建等场景。

## 支持的模型与功能

根据 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) 目录，当前该分类下仅包含一个接口：

| 接口 | 功能 |
|------|------|
| **RunHotword** | 从文章中抽取关键词（热词），输出逗号分隔的术语列表 |

可选模型通过 `ModelName` 参数指定：
- `quanmiao-max` — 全妙旗舰模型
- `quanmiao-plus` — 全妙增强模型

## 关键参数

以下参数定义来自 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md)。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | **是** | 百炼业务空间 ID |
| `SessionId` | string | 否 | 会话 ID，用于多轮上下文关联 |
| `DocId` | string | 否 | 已上传文档的 ID |
| `ReferenceContent` | string | 否 | 直接传入的文档文本内容 |
| `Prompt` | string | 否 | 自定义提示词，引导抽取方向 |
| `ModelName` | string | 否 | 模型选择：`quanmiao-max` / `quanmiao-plus` |

> **注意**：`ReferenceContent` 与 `DocId` 存在优先级关系——当 `ReferenceContent` 非空时，接口按该内容提取关键词；为空时才回退到 `DocId` 对应的文档。两者至少提供一个，否则无法执行抽取。

### 返回结构

响应为 JSON，核心字段：

```json
{
  "RequestId": "...",
  "Header": {
    "ErrorCode": 200,
    "Event": "finished",
    "SessionId": "...",
    "TaskId": "..."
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
- `Payload.Usage`：本次调用的 token 消耗统计。
- `Header.Event`：值为 `finished` 表示生成完毕。

## 使用方式

### 请求入口

```
POST /miaodu/stream/runHotword HTTP/1.1
```

服务归属于 AiMiaoBi 产品（API 版本 `2023-08-01`）。可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunHotword) 在线调试，自动生成 SDK 代码示例。

### RAM 授权

调用前需确保 RAM 用户/角色具备权限：

| Action | 访问级别 | 资源范围 |
|--------|----------|----------|
| `aimiaobi:RunHotword` | get | 全部资源（`*`） |

### 典型调用流程

1. 获取 `WorkspaceId`（参考百炼控制台业务空间设置）。
2. 准备输入：上传文档获取 `DocId`，或直接拼装 `ReferenceContent` 文本。
3. 发起 POST 请求，按需指定 `ModelName` 和 `Prompt`。
4. 解析响应中 `Payload.Output.Content`，按逗号拆分得到关键词列表。

## 限制与注意事项

- **错误处理**：HTTP 403 + `NoPermission` 通常意味着 `WorkspaceId` 不正确或 RAM 权限未配置，详见 [RunHotword 接口文档](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 的错误码章节。
- **流式路径**：请求路径包含 `/stream/`，但文档示例展示的是完整 JSON 响应（`Event: finished`）。实际集成时请确认是否以 SSE 流式返回中间事件，建议以 OpenAPI Explorer 实测为准。
- **输入长度**：文档未明确标注 `ReferenceContent` 的最大字符/token 限制，超长文本建议先做分段处理或关注 `Usage.InputTokens` 返回值。
- **模型默认值**：`ModelName` 为非必填，未指定时的默认模型行为文档未说明，生产环境建议显式传值。

## 来源文档

- [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-extraction-class)
- [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runhotword)


