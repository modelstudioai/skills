# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本页面汇总百炼「妙笔轻应用」系列中 **传媒/零售文章风格与格式学习** 目录下的 API 能力，当前该目录仅包含一个接口 `RunStyleWriting`（API 版本 `2024-08-01`）。该接口用于从样本文章中学习文体特征，并按学习到的风格与格式生成新文章，支持"仅分析特点""仅创作""分析+创作"三种处理阶段。目录结构见 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md)。

## 功能与适用范围

| 能力 | 说明 |
| --- | --- |
| 文体特征分析 | 输入若干样本文章（`learningSamples`），输出标题形式、开篇方式、论证结构、结尾风格等特点总结 |
| 风格化创作 | 依据学习到的特点或显式传入的 `styleFeature`，围绕 `writingTheme` 生成文章 |
| 素材增强 | 通过 `referenceMaterials` 提供内容素材；`useSearch=true` 时自动检索互联网补充素材 |
| 流式输出 | 以事件流形式返回 `header` + `payload`，通过 `end` 标识结束 |

接口不暴露底层模型选择参数，模型由轻应用内部编排决定；用量信息通过返回的 `usage` 字段（`inputTokens` / `outputTokens` / `totalTokens`）观测。参数与返回字段定义详见 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md)。

## 关键参数

### 路径参数

| 名称 | 类型 | 必填 | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| `workspaceId` | string | 是 | 业务空间 ID | `llm-2setzb9xb8mx` |

### 请求体参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `learningSamples` | array\<string\> | 否 | 作为风格学习样本的文章集合，每个元素为一篇完整文章文本 |
| `writingTheme` | string | 否 | 写作主题，可自定义描述以调整生成效果，如"帮我写一篇关于妙笔产品的文案" |
| `styleFeature` | string | 否 | 文体特征标识符/描述文本。**指定后接口按该特征写作**，可跳过从样本重新归纳特点 |
| `referenceMaterials` | array\<string\> | 否 | 供大模型创作使用的内容素材集合 |
| `processStage` | string | 否 | 处理阶段：`full`（特点分析 + 创作）、`analysisStage`（仅特点分析）、`creationStage`（仅创作） |
| `useSearch` | boolean | 否 | 是否自动检索互联网补充素材 |

> **注意**：官方参数表中所有请求体字段均标记为"否"（非必填），但文档未说明全部省略时的行为。实际使用中，`analysisStage` 需要 `learningSamples`，`creationStage` 需要 `writingTheme` 配合 `styleFeature` 或 `learningSamples`，否则缺少风格/主题输入。建议按阶段显式传参，不要依赖默认值。

### 典型组合

- **先分析后创作（可复用风格）**：第一次调用 `processStage=analysisStage` + `learningSamples`，取得特点文本；后续调用 `processStage=creationStage` + `styleFeature`（上次分析结果）+ `writingTheme`，避免重复分析开销。
- **一次性生成**：`processStage=full` + `learningSamples` + `writingTheme`，可选 `useSearch=true`。

## 使用方式

### 请求语法

```text
POST /{workspaceId}/quanmiao/lightapp/runStyleWriting HTTP/1.1
```

可在 OpenAPI Explorer 中直接调试该接口（免手工签名），调试成功后可自动生成各语言 SDK 示例代码。

### RAM 授权

| 操作（Action） | 访问级别 | 资源类型 | 条件关键字 | 关联操作 |
| --- | --- | --- | --- | --- |
| `quanmiaolightapp:RunStyleWriting` | none | 全部资源 `*` | 无 | 无 |

该操作不支持资源级授权，权限策略中 `Resource` 需写 `*`。

### 返回结构

流式返回，每个数据块包含 `header` 与 `payload`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `end` | boolean | 输出是否完成，`true` 表示结束 |
| `header.event` | string | 事件类型，如 `task-progress-start-generating` |
| `header.eventInfo` | string | 事件描述 |
| `header.requestId` | string | 请求 ID |
| `header.sessionId` | string | 会话 ID |
| `header.taskId` | string | 单次生成任务 ID |
| `header.traceId` | string | 链路追踪 ID |
| `header.errorCode` / `errorMessage` | string | 异常错误码与信息 |
| `payload.output.text` | string | 输出文本（增量内容） |
| `payload.usage` | object | `inputTokens` / `outputTokens` / `totalTokens` |

`payload` 为 JSON 结构，**不同 `event` 对应的结构不同**，客户端应按 `event` 分支解析，不要假设所有事件都带 `output.text`。

返回示例（结构示意）：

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

> **注意**：[RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) 的"正常返回示例"中 `header` 仍带有 `errorCode: "403"` 与 `errorMessage: "Pop sign mismatch, please check log."`，这是文档示例拼接遗留，并非成功响应的真实字段。判断成功应以 HTTP 状态码及 `errorCode` 是否为空为准，不要照抄示例中的错误字段。

### 错误码

| HTTP status | 错误码 | 错误信息 | 排查方向 |
| --- | --- | --- | --- |
| 403 | `NoPermission` | You are not authorized to perform this action, Please check the assignment of the workspaceId. | 检查 `workspaceId` 是否属于当前账号/是否已授予 `quanmiaolightapp:RunStyleWriting` |

更多错误码参见阿里云错误中心（产品 `QuanMiaoLightApp`，版本 `2024-08-01`）。

## 限制与注意事项

1. **接口清单极简**：该目录下当前只有 `RunStyleWriting` 一个接口，没有其他风格学习相关接口，参见 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md)。若需其他文体能力，需查阅妙笔轻应用系列的其他 API 目录。
2. **`styleFeature` 优先级**：一旦传入 `styleFeature`，接口按指定特征写作，`learningSamples` 的归纳结果不再主导风格；需要"重新学习"时不要携带旧的 `styleFeature`。
3. **阶段与参数需匹配**：`analysisStage` 不产出文章正文，`creationStage` 不产出特点分析；下游解析逻辑应按 `processStage` 区分预期输出。
4. **流式消费**：以 `end=true` 作为终止条件，并保留 `taskId` / `sessionId` / `traceId` 便于问题定位与工单排查。
5. **联网检索副作用**：`useSearch=true` 会引入互联网素材，生成内容的事实性与时效性依赖检索结果，对合规敏感的传媒/零售场景建议人工复核。
6. **成本计量**：文档未给出样本数量、单篇长度上限与 QPS 限制；长样本会显著抬高 `inputTokens`，建议控制样本篇数并复用分析结果（`styleFeature`）以降低重复开销。
7. **版本固定**：路径与错误码均绑定 `2024-08-01` 版本，升级 API 版本时需同步核对参数变更历史。

## 来源文档

- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)
- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)


