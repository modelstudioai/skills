# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本文档介绍了百炼平台妙笔轻应用系列中，针对传媒与零售行业的文章风格与格式学习 API。该功能允许开发者通过提供样本文章或指定文体特征，让大模型学习并生成符合特定风格的内容，适用于自动化文案创作场景。核心接口为 `RunStyleWriting`，支持流式输出及多阶段处理控制。

## 核心功能与适用场景

该 API 主要服务于需要保持品牌调性或模仿特定媒体风格的写作任务。根据 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 的定义，它属于妙笔轻应用开发文档的一部分，旨在解决传统通用大模型在垂直领域（如新闻、电商文案）风格把控不足的问题。

开发者可以通过上传“学习样本”让模型隐式学习风格，或通过显式定义“文体特征”来精确控制生成结果的结构和语气。

## 关键参数说明

调用 `RunStyleWriting` 接口时，需重点关注以下请求参数，详细定义参见 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md)：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 业务空间 ID，需在路径中指定。 |
| `learningSamples` | array | 否 | 作为风格学习参考的文章集合。模型将从中提取隐含的风格特征。 |
| `styleFeature` | string | 否 | 显式的文体特征标识符。若指定，模型将严格遵循此描述进行写作（如标题格式、开篇方式、论证结构等）。 |
| `writingTheme` | string | 否 | 用户输入的写作主题或指令。 |
| `referenceMaterials` | array | 否 | 用于辅助生成的内容素材集合，可包含事实数据或背景信息。 |
| `processStage` | string | 否 | 处理阶段控制：<br>- `full`: 生成特点分析和创作内容<br>- `analysisStage`: 仅生成特点分析<br>- `creationStage`: 仅生成创作内容 |
| `useSearch` | boolean | 否 | 是否自动检索互联网以补充素材。 |

> **注意**：`learningSamples` 和 `styleFeature` 均可影响最终风格。建议优先使用 `styleFeature` 进行精确控制，或在缺乏明确规则时使用 `learningSamples` 进行少样本学习。两者同时存在时，具体优先级行为需结合测试验证。

## 使用方式与响应结构

### 请求语法
```http
POST /{workspaceId}/quanmiao/lightapp/runStyleWriting HTTP/1.1
```

### 响应解析
接口返回 JSON 格式数据，采用流式事件机制。关键字段包括：
*   `end`: 布尔值，标记输出是否完成。
*   `header`: 包含会话 ID (`sessionId`)、任务 ID (`taskId`) 及错误码等信息。
*   `payload.output.text`: 实际生成的文本内容。
*   `payload.usage`: Token 消耗统计，包含 `inputTokens`、`outputTokens` 和 `totalTokens`。

开发者应监听 `event` 字段的变化来处理流式数据，并在 `end` 为 `true` 时结束接收。

## 权限与限制

*   **RAM 授权**：调用此 API 需要拥有 `quanmiaolightapp:RunStyleWriting` 操作权限。该权限对应资源类型为全部资源 (`*`)，无特殊条件关键字。
*   **错误处理**：常见错误码 `403 NoPermission` 通常表示 `workspaceId` 赋值错误或当前用户无权访问该业务空间。请检查 RAM 策略配置及 Workspace ID 的有效性。
*   **调试工具**：建议使用阿里云 OpenAPI Explorer 进行初步调试，它可以自动生成 SDK 代码示例并处理签名计算，降低集成难度。

## 来源文档

- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)
- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)


