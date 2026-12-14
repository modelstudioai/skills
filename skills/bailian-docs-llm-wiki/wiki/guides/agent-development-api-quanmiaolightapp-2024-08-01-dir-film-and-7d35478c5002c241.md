# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本文档汇总了阿里云百炼平台“影视互娱剧本创作”系列 API 的技术规范，涵盖剧本策划、交互式创作、续写及整理四大核心功能。开发者可通过这些接口实现从故事构思到分镜细化、再到内容优化的全流程自动化辅助，适用于短剧、长剧集及互动叙事场景的开发集成。

## 核心功能与接口概览

该系列 API 基于 `QuanMiaoLightApp` 服务（版本 `2024-08-01`），主要包含以下四个子接口，分别对应剧本创作的不同阶段：

| 接口名称 | 功能描述 | 适用场景 |
| :--- | :--- | :--- |
| **RunScriptPlanning** | 剧本策划 | 根据简短输入生成梗概、分镜头描述及剧情冲突建议，用于快速构建框架。 |
| **RunScriptChat** | 交互式创作 | 支持长剧本的多轮对话式生成，适合逐步完善角色设定和情节细节。 |
| **RunScriptContinue** | 剧本续写 | 基于用户提供的上文内容，自动扩展后续剧情，保持风格连贯性。 |
| **RunScriptRefine** | 剧本整理 | 对已有的剧本对话内容进行结构化整理，输出大纲、梗概及分幕内容。 |

详细的功能定义可参考 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md)。

## 关键参数说明

所有接口均采用 POST 请求方式，基础路径为 `/{workspaceId}/quanmiao/lightapp/{action}`。以下是各接口的特有必填或关键参数：

### 1. RunScriptPlanning (剧本策划)
*   **scriptSummary** (String, 必填): 剧本的核心故事说明。
*   **scriptShotCount** (Integer, 可选): 期望生成的分镜数量，范围 1~10。
*   **plotConflict** (Boolean, 可选): 是否增加剧情冲突和反转情节。
*   **dialogueInScene** (Boolean, 可选): 是否需要具体分镜的对白内容。

### 2. RunScriptChat (交互式创作)
*   **prompt** (String, 必填): 用户输入的当前指令或角色设定（如“创建角色：林晓晓”）。
*   **taskId** (String, 可选但推荐): 用于关联上下文的任务 ID。若多次调用使用相同的 `taskId`，系统视为同一组连续对话。

### 3. RunScriptContinue (剧本续写)
*   **userProvidedContent** (String, 必填): 需要续写的剧本上文内容。
*   **scriptTypeKeyword** (String, 可选): 类型关键词（如“悬疑”、“都市”），用于引导续写风格。

### 4. RunScriptRefine (剧本整理)
*   **taskId** (String, 可选): 同样用于维持会话上下文，确保整理的是特定对话流的内容。

> **注意**：在 [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) 中，返回参数 `content` 字段结构较为复杂，包含 `key-value` 形式的剧幕内容；而在其他接口中，输出主要集中在 `payload.output.text` 字段。开发者需注意解析逻辑的差异。

## 使用方式与响应结构

### 通用请求头与授权
所有接口均需通过 RAM 权限策略进行授权，Action 格式为 `quanmiaolightapp:{InterfaceName}`。资源类型为全部资源 (`*`)。

### 流式响应处理
API 采用[流式输出](../concepts/streaming-output.md)机制，响应体中包含 `header` 和 `payload` 两部分：
*   **header**: 包含 `requestId`, `sessionId`, `taskId`, `traceId` 以及 `end` 标志位（`true` 表示输出完成）。
*   **payload**: 包含具体的生成内容 `output` 和 Token 用量 `usage`。

示例响应结构如下：
```json
{
  "end": true,
  "header": {
    "requestId": "...",
    "sessionId": "...",
    "taskId": "...",
    "event": "result-generated"
  },
  "payload": {
    "output": {
      "text": "生成的剧本内容...",
      "summary": "故事梗概...", 
      "outline": "剧本大纲..."
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  }
}
```
*注：`summary` 和 `outline` 字段主要在 `RunScriptRefine` 中出现，其他接口通常仅返回 `text`。*

### 调试工具
建议在开发初期使用 OpenAPI Explorer 进行接口调试，以自动生成 SDK 代码并验证签名逻辑。例如，[RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) 提供了在线调试入口，可直接查看请求与响应的完整 JSON 结构。

## 限制与注意事项

1.  **Workspace ID 配置**：
    所有接口必须传入正确的 `workspaceId`。若出现 `403 NoPermission` 错误，请首先检查业务空间 ID 是否正确以及 RAM 用户是否拥有对应 Action 的权限。

2.  **上下文管理 (Task ID)**：
    对于 `RunScriptChat` 和 `RunScriptRefine`，强烈建议手动维护 `taskId`。虽然系统默认自动生成，但显式指定相同的 `taskId` 是实现多轮对话记忆的关键。若未正确传递 `taskId`，模型将无法感知之前的对话历史，导致生成内容缺乏连贯性。

3.  **Token 计费与监控**：
    响应中的 `usage` 字段提供了实时的 Token 消耗数据。开发者应在应用层记录此信息，以便监控成本和处理潜在的配额限制。

4.  **字段保留状态**：
    在 `RunScriptRefine` 的返回结构中，`scene` 字段目前标记为“保留字段，暂无赋值”，请勿依赖该字段进行业务逻辑判断。

5.  **错误码统一性**：
    各接口均遵循统一的 HTTP 状态码和错误码规范。常见的 `403` 错误通常指向权限问题，而非参数格式错误。更多详细错误码请参考各文档底部的“错误码”章节或访问阿里云错误中心。

## 来源文档

- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)


