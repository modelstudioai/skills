# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本文档汇总了阿里云百炼平台“影视互娱剧本创作”轻量应用（QuanMiaoLightApp）的 API 接口规范，涵盖剧本策划、交互式创作、续写及整理四大核心功能。开发者可通过这些接口实现从故事构思到分镜细化、再到内容优化的全流程自动化辅助，适用于影视、游戏等互娱行业的剧本生产场景。

## 核心功能与接口概览

该模块提供四个主要 API，分别对应剧本创作的不同阶段。所有接口均基于 `POST` 请求，路径格式为 `/{workspaceId}/quanmiao/lightapp/{action}`。详细的功能列表可参考 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md)。

| 接口名称 | Action | 功能描述 | 典型应用场景 |
| :--- | :--- | :--- | :--- |
| **RunScriptPlanning** | `runScriptPlanning` | 剧本策划 | 根据简短梗概生成故事大纲、分镜头描述及角色设定。 |
| **RunScriptChat** | `runScriptChat` | 交互式创作 | 通过多轮对话逐步完善长剧本，支持上下文关联。 |
| **RunScriptContinue** | `runScriptContinue` | 剧本续写 | 基于已有上文内容，自动推导后续情节发展。 |
| **RunScriptRefine** | `runScriptRefine` | 剧本整理 | 对已有的剧本对话或片段进行结构化整理和优化。 |

## 关键参数说明

### 通用参数
*   **workspaceId** (String, 必填): 阿里云百炼业务空间唯一标识。需确保当前 RAM 用户拥有该空间的访问权限。
*   **taskId** (String, 选填): 任务唯一标识。
    *   若未填写，系统自动生成。
    *   **重要**：在需要保持上下文连贯的场景（如 `RunScriptChat`）中，建议手动指定相同的 `taskId` 以关联同一组对话。

### 各接口特有参数

#### 1. RunScriptPlanning (剧本策划)
参考文档：[RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md)

*   **scriptSummary** (String, 必填): 剧本的核心故事梗概。
*   **scriptName** (String, 选填): 剧本名称。
*   **scriptTypeKeyword** (String, 选填): 类型关键词，如“科幻”、“悬疑”、“都市爱情”。
*   **scriptShotCount** (Integer, 选填): 期望生成的分镜数量，范围 1~10。
*   **dialogueInScene** (Boolean, 选填): 是否包含具体对白，默认 `false`。
*   **plotConflict** (Boolean, 选填): 是否增强剧情冲突和反转，默认 `false`。
*   **additionalNote** (String, 选填): 额外的风格或情节调整指令。

#### 2. RunScriptChat (交互式创作)
参考文档：[RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md)

*   **prompt** (String, 必填): 用户输入的当前指令或对话内容。例如：“创建角色：林晓晓”或“继续描写下一场戏”。

#### 3. RunScriptContinue (剧本续写)
参考文档：[RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md)

*   **userProvidedContent** (String, 必填): 需要续写的上文内容。
*   **scriptSummary** (String, 选填): 整体故事背景，用于辅助模型理解全局逻辑。
*   **scriptTypeKeyword** (String, 选填): 剧本类型，帮助模型把握文风。

#### 4. RunScriptRefine (剧本整理)
参考文档：[RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md)

*   该接口主要用于整理对话内容，返回结构化的剧本元素（如 `summary`, `outline`, `content`）。注意其返回参数中包含 `role`（角色身份）、`scene`（场面描述）等特定字段。

## 响应结构与使用方式

所有接口均采用流式输出（Streaming），响应体包含以下核心部分：

1.  **header**: 包含 `requestId`, `sessionId`, `taskId`, `traceId` 以及错误信息 (`errorCode`, `errorMessage`)。
2.  **payload.output**:
    *   `text`: 主要的生成文本内容。
    *   `usage`: Token 消耗统计 (`inputTokens`, `outputTokens`, `totalTokens`)。
    *   *注*: `RunScriptRefine` 额外返回 `summary`, `outline`, `content` 数组等结构化数据。
3.  **end**: Boolean 值，标记流式输出是否结束。

**调用示例逻辑：**
```json
{
  "end": true,
  "header": {
    "event": "result-generated",
    "requestId": "..."
  },
  "payload": {
    "output": {
      "text": "生成的剧本内容...",
      "usage": {
        "inputTokens": 100,
        "outputTokens": 100,
        "totalTokens": 200
      }
    }
  }
}
```

## 限制与注意事项

> **注意**：关于 `RunScriptRefine` 接口的 `scene` 字段，原始文档中标注为“保留字段，暂无赋值”，但在示例 JSON 中却出现了 `"scene": "保留字段，暂无赋值"` 的具体字符串值。在实际开发解析时，建议对该字段做容错处理，不要依赖其具体内容，优先使用 `text` 或 `content` 字段获取有效信息。

1.  **权限配置**：所有接口均需配置 RAM 权限策略，Action 分别为 `quanmiaolightapp:RunScriptPlanning`、`quanmiaolightapp:RunScriptChat`、`quanmiaolightapp:RunScriptContinue` 和 `quanmiaolightapp:RunScriptRefine`。资源类型均为 `*全部资源`。
2.  **上下文管理**：对于 `RunScriptChat`，务必复用 `taskId` 以维持会话记忆；对于其他单次任务型接口（如 Planning, Continue），通常无需关注 `taskId` 的连续性，除非你需要追踪特定批次任务。
3.  **错误处理**：常见 HTTP 403 错误通常由 `workspaceId` 无效或权限不足引起，请检查业务空间 ID 是否正确以及 RAM 授权是否生效。
4.  **调试工具**：建议使用 OpenAPI Explorer 进行初步调试，它会自动处理签名计算并生成 SDK 代码示例。

## 来源文档

- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)


