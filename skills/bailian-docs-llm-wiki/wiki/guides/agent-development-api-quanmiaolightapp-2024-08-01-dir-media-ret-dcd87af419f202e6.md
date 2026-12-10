# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本页面整理百炼「妙笔轻应用系列」（QuanMiaoLightApp，API 版本 `2024-08-01`）中**传媒/零售文章风格与格式学习**目录下的接口能力。该目录当前仅包含一个接口 `RunStyleWriting`：传入若干篇范文作为学习样本，接口先分析其文体特征，再按该风格生成新文章。以下内容面向调用方，覆盖请求参数、流式返回结构、鉴权与常见错误。

## 功能概览

根据 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md)，该目录下的接口清单为：

| 接口 | 说明 |
| --- | --- |
| `RunStyleWriting` | 传媒/零售文章风格与格式学习：学习样本文章的文体特征，并按该风格创作 |

能力可拆成两个阶段（由 `processStage` 控制）：

- **特点分析**：从 `learningSamples` 中抽取标题形式、开篇方式、论证结构、价值观导向等文体特征。
- **风格创作**：结合 `writingTheme`、`referenceMaterials`（可选联网检索素材）生成新文章。

模型由服务端托管，接口不暴露模型选择参数；调用方只控制样本、主题、素材与处理阶段。

## 请求语法与路径参数

```text
POST /{workspaceId}/quanmiao/lightapp/runStyleWriting HTTP/1.1
```

| 名称 | 类型 | 必填 | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| `workspaceId` | string | 是 | 业务空间 ID | `llm-2setzb9xb8mx` |

## 关键请求参数

以下参数定义来自 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md)：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `learningSamples` | array\<string\> | 否 | 作为风格学习样本的文章集合，每个元素为一篇完整文章文本 |
| `writingTheme` | string | 否 | 写作主题，可用自然语言描述并微调效果，如「帮我写一篇关于妙笔产品的文案」 |
| `styleFeature` | string | 否 | 文体特征标识符/描述。**指定后接口按该特征写作**，可跳过或覆盖样本分析结果 |
| `referenceMaterials` | array\<string\> | 否 | 供大模型生成内容时使用的事实素材集合 |
| `processStage` | string | 否 | `full`：特点分析 + 创作；`analysisStage`：仅特点分析；`creationStage`：仅创作 |
| `useSearch` | boolean | 否 | 是否自动检索互联网补充素材 |

实践建议：

- 首次调用用 `processStage=analysisStage` 拿到风格分析文本，人工确认后作为 `styleFeature` 传入 `creationStage`，可稳定复用同一风格、减少重复分析开销。
- 一次性出稿用 `processStage=full` + `learningSamples` + `writingTheme`。
- 对事实性要求高的传媒/零售稿件，优先显式提供 `referenceMaterials`，谨慎开启 `useSearch`。

> **注意**：原文中所有请求参数（含 `learningSamples`、`writingTheme`）均标注为「否」（非必填），但未说明全部留空时的行为。实际调用应至少提供 `learningSamples` 或 `styleFeature` 之一用于确定风格，并提供 `writingTheme` 或 `referenceMaterials` 用于确定内容，否则无法产出有效结果。

## 返回结构（流式）

返回为流式输出，包含 `header`（通用信息）与 `payload`（随 `event` 变化的结果体）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `end` | boolean | 输出是否完成，`true` 表示结束 |
| `header.event` | string | 事件类型，如 `task-progress-start-generating` |
| `header.eventInfo` | string | 事件描述 |
| `header.errorCode` / `header.errorMessage` | string | 异常错误码与信息 |
| `header.requestId` | string | 请求 ID |
| `header.sessionId` | string | 会话 ID |
| `header.taskId` | string | 生成任务 ID |
| `header.traceId` | string | 链路 traceId |
| `payload.output.text` | string | 输出文本（增量内容） |
| `payload.usage` | object | `inputTokens` / `outputTokens` / `totalTokens` |

正常返回示例（单帧）：

```json
{
  "end": true,
  "header": {
    "event": "task-progress-start-generating",
    "eventInfo": "模型生成事件",
    "requestId": "0EB27AE3-CA53-5FAE-83C6-EE66CA4DF5DF",
    "sessionId": "3cd10828-0e42-471c-8f1a-931cde20b035",
    "taskId": "d3be9981-ca2d-4e17-bf31-1c0a628e9f99",
    "traceId": "2150451a17191950923411783e2927"
  },
  "payload": {
    "output": { "text": "这是测试输出" },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

客户端处理要点：按 `event` 分发逻辑，累积 `payload.output.text`，以 `end=true` 作为终止条件，并记录 `requestId` / `traceId` 便于排障。

> **注意**：原文的「正常返回示例」中 `header` 仍带有 `errorCode: "403"` 与 `errorMessage: "Pop sign mismatch..."`，与「正常返回」语义矛盾；同时 `payload` 字段说明里的 usage 示例（1816/96/1912）与示例代码中的（100/100/200）不一致。这些均为文档示例残留，不应作为判断成功与否的依据——请以 `header.errorCode` 是否为空及 HTTP 状态码为准。

## 使用方式

1. **在线调试**：在 OpenAPI Explorer 中直接运行 `RunStyleWriting`，免去签名计算，运行成功后可自动生成 SDK 示例代码。
2. **RAM 授权**：在权限策略的 `Action` 中授予 `quanmiaolightapp:RunStyleWriting`。该操作访问级别为 `none`，资源类型为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。
3. **业务空间**：路径中的 `workspaceId` 必须与调用凭证所属业务空间匹配，否则返回 403。

## 错误码

| HTTP status code | 错误码 | 错误信息 | 处理建议 |
| --- | --- | --- | --- |
| 403 | `NoPermission` | You are not authorized to perform this action, Please check the assignment of the workspaceId. | 检查 `workspaceId` 取值及 RAM 授权 |

更多错误码参见阿里云错误中心（QuanMiaoLightApp / 2024-08-01）。

## 限制与注意事项

- **接口范围有限**：该目录当前只有 `RunStyleWriting` 一个接口，参见 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md)；不存在批量任务、结果查询等配套接口，需自行保存流式结果。
- **无模型/采样参数**：不能指定模型、温度、最大长度等；输出长度与风格只能通过样本和 `styleFeature` 间接影响。
- **样本质量决定效果**：`learningSamples` 应为风格一致、结构完整的文章；混杂多种文体会导致特征分析结果发散。
- **`styleFeature` 优先级**：一旦传入，接口按指定特征写作，此时样本分析结果不再是唯一依据。
- **联网检索**：`useSearch=true` 会引入互联网素材，可能带来时效性与事实准确性风险，正式稿件建议人工复核。
- **计费与用量**：以 `payload.usage` 中的 token 统计为准；多帧流式输出中 usage 的累计口径原文未明确说明，建议以末帧数据核对。
- **文档勘误**：原文返回参数表中「总 oken 数量」应为「总 Token 数量」；`referenceMaterials` 的示例值为截断的 JSON 片段，不能直接复制使用。字段语义请以 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) 的参数描述列为准，并以 OpenAPI Explorer 的实际返回校验。
- **版本演进**：接口变更以官方变更历史（QuanMiaoLightApp 2024-08-01 / RunStyleWriting）为准，升级前建议回归验证 `processStage` 各分支行为。

## 来源文档

- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)
- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)


