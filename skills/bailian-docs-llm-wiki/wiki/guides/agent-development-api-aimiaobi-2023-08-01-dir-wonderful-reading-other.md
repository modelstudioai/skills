# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本文档汇总了阿里云百炼平台“妙读”（AiMiaoBi）API 中关于文档翻译及智能卡片生成的接口规范。主要包含 `RunDocTranslation`、`RunDocSmartCard` 和 `RunBookSmartCard` 三个核心接口，支持中英文互译及基于文档或书籍内容的自动化标签与摘要生成。开发者可通过这些接口实现流式响应处理，并自定义模型以提升特定场景下的生成效果。

## 支持的模型与功能

该模块提供以下三种主要能力，均通过 POST 请求以流式方式返回结果：

1.  **文档翻译 (`RunDocTranslation`)**
    *   支持中文、英文、日文、俄文、法文、德文、意大利文、韩文、西班牙文、葡萄牙文之间的互译。
    *   可通过 `TransType` 参数指定目标语言方向。
    *   参考 [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 获取详细参数定义。

2.  **文档智能卡片 (`RunDocSmartCard`)**
    *   针对划选文字或指定 Chat 内容，自动生成标题和标签笔记。
    *   支持传入自定义 `Prompt` 以调整生成风格。
    *   参考 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) 了解具体用法。

3.  **书籍智能卡片 (`RunBookSmartCard`)**
    *   基于整本书籍或长文档 ID，生成结构化的卡片信息（标题+标签）。
    *   适用于快速提取书籍核心观点或分类标签。
    *   参考 [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) 查看接口详情。

## 关键参数说明

所有接口均需基础鉴权参数，部分接口支持高级配置：

| 参数名 | 类型 | 必填 | 描述 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| `WorkspaceId` | string | 是 | 业务空间唯一标识 | 需确保 RAM 用户拥有对应权限 |
| `SessionId` | string | 是 | 对话/会话 ID | 用于关联上下文或追踪任务 |
| `DocId` | string | 视接口而定 | 文档 ID | `RunDocTranslation` 中为可选，其他两个通常为必填 |
| `ModelName` | string | 否 | 自定义模型名称 | 支持 `quanmiao-max`、`quanmiao-plus` 等 |
| `TransType` | string | 否 | 翻译方向 | 仅 `RunDocTranslation` 使用，如 `toChinese` |
| `Prompt` | string | 否 | 提示词 | 仅 `RunDocSmartCard` 使用，用于引导生成内容 |

> **注意**：在 [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 中，`DocId` 为非必填项，若未提供则依赖 `RecommendContent`；而在 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) 和 [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) 中，`DocId` 均为必填项，调用前请确认文档已上传并获取有效 ID。

## 使用方式与响应结构

### 请求语法
所有接口均采用 HTTP POST 方法，路径如下：
*   文档翻译: `/miaodu/stream/runDocTranslation`
*   文档智能卡片: `/miaodu/stream/runDocSmartCard`
*   书籍智能卡片: `/miaodu/stream/runBookSmartCard`

### 响应解析
返回数据为 JSON 格式，包含 `Header` 和 `Payload` 两部分：
*   **Header**: 包含 `ErrorCode` (成功时为 "success")、`Event` (如 "task-started" 或 "finished")、`TaskId` 和 `TraceId`。
*   **Payload.Output**: 包含实际生成内容。
    *   翻译接口返回 `Content` (字符串)。
    *   智能卡片接口返回 `Content` (标题) 和 `Tags` (数组)。
*   **Usage**: 记录 Token 消耗情况 (`InputTokens`, `OutputTokens`, `TotalTokens`)。

建议通过 OpenAPI Explorer 进行调试，可自动生成 SDK 代码示例并验证签名逻辑。

## 限制与注意事项

1.  **权限控制**：调用失败常见原因为 `403 NoPermission`，请检查 `WorkspaceId` 是否正确以及当前 RAM 账号是否授予了 `aimiaobi:RunDocTranslation` 等相关 Action 权限。
2.  **流式处理**：由于接口路径包含 `/stream/`，客户端应支持 Server-Sent Events (SSE) 或分块传输编码，以便实时接收生成内容而非等待完整响应。
3.  **缓存管理**：`RunDocTranslation` 支持 `CleanCache` 参数，设为 `true` 时可清除当前会话缓存，避免旧上下文干扰新翻译任务。

## 来源文档

- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)
- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)


