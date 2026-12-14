# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本文档介绍了百炼平台“全妙轻应用”系列中，针对传媒与零售行业的文章风格与格式学习 API。该功能允许开发者通过提供样本文章或指定文体特征，让大模型学习并生成符合特定风格的内容，适用于品牌文案、新闻综述等场景的自动化创作。核心接口为 `RunStyleWriting`，支持[流式输出](../concepts/streaming-output.md)及多阶段处理控制。

## 核心功能与适用场景

该 API 主要服务于需要保持统一文风或模仿特定媒体/零售风格的写作任务。根据 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 的定义，它属于全妙轻应用开发文档的一部分，旨在降低高质量垂直领域内容生成的门槛。

开发者可以利用以下能力：
*   **风格迁移**：基于提供的 `learningSamples`（学习样本）提取隐含的写作风格。
*   **特征定制**：通过 `styleFeature` 显式定义标题结构、开篇方式、论证逻辑等文体特征。
*   **素材融合**：结合 `referenceMaterials` 和互联网检索（`useSearch`）丰富生成内容的信息密度。

## 关键参数说明

调用 `RunStyleWriting` 接口时，需重点关注以下请求参数。详细定义请参考 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md)。

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 业务空间 ID，需在路径中指定。 |
| `learningSamples` | array | 否 | 作为风格学习基准的文章集合。 |
| `writingTheme` | string | 否 | 用户输入的写作主题，用于引导生成方向。 |
| `styleFeature` | string | 否 | 文体特征标识符。若指定，模型将严格遵循此特征进行写作（如标题形式、段落结构等）。 |
| `referenceMaterials` | array | 否 | 大模型生成时的内容素材集合，用于补充事实或观点。 |
| `processStage` | string | 否 | 处理阶段控制：<br>- `full`: 生成特点分析和创作内容<br>- `analysisStage`: 仅生成特点分析<br>- `creationStage`: 仅生成创作内容 |
| `useSearch` | boolean | 否 | 是否自动检索互联网以补充素材。 |

> **注意**：`learningSamples` 和 `styleFeature` 均可影响最终风格。建议优先使用 `styleFeature` 进行精确控制，或在缺乏明确特征描述时使用 `learningSamples` 让模型自行归纳。两者同时存在时，具体优先级行为取决于后端实现，建议在测试环境中验证效果。

## 使用方式与响应结构

### 请求语法
```http
POST /{workspaceId}/quanmiao/lightapp/runStyleWriting HTTP/1.1
```

### 响应解析
接口返回 JSON 格式数据，包含[流式输出](../concepts/streaming-output.md)的头部信息和负载内容。关键字段包括：
*   `end`: 布尔值，表示输出是否完成。
*   `payload.output.text`: 生成的文本内容。
*   `payload.usage`: Token 用量统计（`inputTokens`, `outputTokens`, `totalTokens`）。
*   `header.event`: 事件类型，如 `task-progress-start-generating`，用于前端进度展示。

开发者可通过 OpenAPI Explorer 直接调试接口，系统会自动生成 SDK 代码示例，简化签名计算过程。

## 权限与限制

### RAM 授权
调用此 API 需要具备相应的 RAM 权限。操作名称为 `quanmiaolightapp:RunStyleWriting`，访问级别为 `none`（通常指无需特定资源级授权，但需基础服务权限），资源类型为 `*全部资源`。请确保 RAM 用户或角色已授予此 Action 权限。

### 错误处理
常见错误码包括：
*   **403 NoPermission**: 提示 `You are not authorized to perform this action...`。请检查 `workspaceId` 是否正确赋值，以及当前账号是否具有该业务空间的访问权限。

更多错误码详情可参考阿里云 API 错误中心。

## 最佳实践建议

1.  **分阶段调试**：在正式集成前，先设置 `processStage` 为 `analysisStage`，查看模型对输入样本的风格分析结果是否符合预期，再切换至 `creationStage` 生成正文。
2.  **特征结构化**：在填写 `styleFeature` 时，建议使用清晰的列表形式描述特征（如“标题采用话题标签”、“开篇引用热点”），这比自然语言描述更能提升模型遵循度。
3.  **Token 监控**：由于涉及长文本学习和生成，`inputTokens` 可能较高。建议在生产环境中监控 `usage` 字段，优化样本长度以平衡成本与效果。

## 来源文档

- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)
- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)


