# token plan best practice

Token Plan 允许开发者在 Claude Code、Codex、Qwen Code 等 Agent 工具中，通过 Slash Command、Skill 或 Agent 扩展机制接入图像生成、视频生成、语音合成/识别及决策模型等非文本能力。由于这些模型不遵循标准的 OpenAI/Anthropic 文本协议，需调用特定的原生接口并配置相应的环境变量与脚本。本文档梳理了各能力的接入方式、关键参数及最佳实践，帮助开发者高效集成多模态功能。

## 支持的模型与功能概览

Agent 工具原生仅处理文本生成协议，其他多模态能力需通过扩展机制调用独立接口。以下是 Token Plan 支持的主要能力及对应模型：

| 能力 | 推荐模型示例 | 调用方式 | 说明 |
| :--- | :--- | :--- | :--- |
| **决策模型** | `decision-model` | HTTP POST (同步) | 用于评论审核、分类等结构化判定，返回 JSON。 |
| **图像生成** | `qwen-image-3.0-pro`, `wan2.7-image` | HTTP POST (同步) | 文生图、图生图。 |
| **视频生成** | `happyhorse-1.1-t2v`, `happywan` | HTTP POST (异步) | 提交任务后轮询状态，下载视频 URL。 |
| **语音合成** | `qwen-audio-3.0-tts-plus` | HTTP POST (同步) | 文本转音频，返回音频 URL。 |
| **语音识别** | `qwen-audio-3.0-asr-flash` | HTTP POST (同步) | 音频转文本，支持本地文件或 URL。 |
| **实时语音** | `qwen-audio-3.0-realtime-plus` | WebSocket | 双向实时语音对话。 |
| **视觉理解** | `qwen4-max`, `qwen3.7-plus` | 原生对话 / Skill | 部分模型原生支持；纯文本模型可通过 Skill 代调。 |

> **注意**：具体支持的模型列表可能随版本更新变化，请以控制台 [个人版](../token-plan-personal/token-plan-personal-overview.md) 和 [团队版](../token-plan-team-edition/token-plan-team-overview.md) 的模型表格为准。

## 关键参数与鉴权

### API Key 获取与配置
所有扩展调用均依赖 Token Plan 的专用 API Key（以 `sk-sp-` 开头）。
*   **个人版**：在百炼控制台“我的订阅”页面获取。
*   **团队版**：由管理员在“成员管理”中分配席位后获取。

**安全建议**：API Key 应配置为环境变量（如 `$ANTHROPIC_AUTH_TOKEN` 或 `$TOKEN_PLAN_API_KEY`），严禁硬编码在命令文件、代码仓库或日志中。详见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

### 通用请求头
大多数 HTTP 接口使用以下鉴权头：
```http
Authorization: Bearer $ANTHROPIC_AUTH_TOKEN
Content-Type: application/json
```

### 核心接口地址
不同能力对应不同的 Endpoint，基础域名均为 `https://token-plan.cn-beijing.maas.aliyuncs.com`：
*   **决策模型**: `/compatible-mode/v1/systemone`
*   **图像/语音识别**: `/api/v1/services/aigc/multimodal-generation/generation`
*   **视频生成**: `/api/v1/services/aigc/video-generation/video-synthesis` (提交), `/api/v1/tasks/{task_id}` (查询)
*   **语音合成**: `/api/v1/services/audio/tts/SpeechSynthesizer`
*   **实时语音**: `wss://.../api-ws/v1/realtime?model=...`

## 使用方式与最佳实践

### 1. 接入决策模型 (Decision Model)
适用于需要结构化输出（如分类、评分）的场景，避免让 LLM 生成自然语言再解析 JSON 的不稳定性。

*   **优势**：直接返回 `choice`、`probabilities`、`confidence`，无代码围栏，Token 开销小。
*   **实践**：在 `criteria` 字段中明确定义判定标准，而非依赖长 Prompt。利用 `confidence` 阈值进行自动分流（如 >0.9 自动处理，<0.9 转人工）。
*   **参考**：[接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)

### 2. 接入图像与视频生成
*   **图像生成**：同步调用。提取 `output.choices[0].message.content[0].image` 中的 URL 并立即下载，因为 URL 有时效性。
*   **视频生成**：**异步任务**。
    1.  提交任务时添加 Header `X-DashScope-Async: enable`。
    2.  获取 `task_id`。
    3.  轮询 `/api/v1/tasks/{task_id}` 直到状态为 `SUCCEEDED`。
    4.  下载 `video_url`。
    *   **注意**：`task_id` 有效期为 24 小时。视频生成消耗 Credits 较高，建议在脚本中加入重试机制和超时控制。
*   **参考**：[接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)、[接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)

### 3. 接入语音能力
*   **语音合成 (TTS)**：同步调用。指定 `voice`（音色）、`format`（mp3/wav 等）。返回 `output.audio.url`，需及时下载。
*   **语音识别 (ASR)**：同步调用。支持公网 URL 或 Base64 Data URI。单次音频时长不超过 5 分钟。
*   **实时语音对话**：基于 WebSocket。需本地安装 Python 依赖 (`websockets`, `sounddevice`)。建议使用耳机以避免回声干扰。
*   **参考**：[接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)、[接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)、[接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)

### 4. 添加视觉理解能力
对于不支持视觉的模型（如 glm-5.2, deepseek-v4-pro），可通过以下方式获得视觉能力：
*   **方法一（推荐）**：直接切换至原生支持视觉的模型（如 `qwen4-max`, `qwen3.7-plus`）。
*   **方法二**：配置 Skill 或 Agent，将图片分析任务路由给视觉模型。例如在 Claude Code 中创建 `.claude/skills/image-analyzer/SKILL.md`，指定 `model: qwen3.7-plus`。
*   **OpenCode 特殊配置**：需在配置文件中显式声明 `modalities: { input: ["text", "image"] }`，否则无法识别图片输入。
*   **参考**：[添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)

## 限制与注意事项

1.  **计费差异**：各能力计费方式不同（按 Token、按图片数量、按字符数、按时长等）。实际消耗以控制台用量统计为准。视频生成通常成本最高。
2.  **URL 时效性**：图像、视频、音频生成的结果 URL 均有过期时间，必须在脚本中实现即时下载逻辑，不要仅保存 URL。
3.  **工具兼容性**：
    *   **Claude Code**：主要使用 Slash Command (`.claude/commands/*.md`)。
    *   **Codex/Qwen Code/OpenClaw**：主要使用 Skill (`SKILL.md`)，需注意 YAML Front Matter 格式。
    *   **OpenCode**：使用 Agent (`.opencode/agents/*.md`)。
4.  **环境依赖**：视频、语音类功能通常依赖本地 Python 环境（3.9+）及特定库（`requests`, `websockets`, `sounddevice`）。确保 Agent 工具有权限执行 Bash 命令并安装依赖。
5.  **隐私与安全**：在处理敏感数据（如内部文档截图、会议录音）时，注意数据流向。虽然 Token Plan 提供隔离环境，但仍需遵守企业数据安全规范。

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)


