# token plan best practice

[Token](../concepts/token.md) Plan 提供了文本生成之外的多模态能力（图像、视频、语音、决策等），但这些能力不通过标准 LLM 协议暴露，需通过专用接口和扩展机制接入。本文档汇总各能力的模型支持、关键参数、调用方式及限制，帮助开发者快速、安全、合规地集成。

## 支持的模型/功能

[Token](../concepts/token.md) Plan 当前提供以下核心多模态能力，均需通过独立接口调用：

- **决策模型**：`decision-model-preview`，专用于结构化判定（如评论审核、工单分类），通过 `/compatible-mode/v1/systemone` 接口提供 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)；
- **图像生成**：支持 `qwen-image-3.0-pro`、`wan2.7-image-pro` 等多款模型，通过 `/api/v1/services/aigc/multimodal-generation/generation` 接口实现文生图与图生图 [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)；
- **视频生成**：支持 `happyhorse-1.1-t2v`（文生视频）、`wan3.0-video`（全能视频）等，采用异步任务模式，需先提交再轮询 `/api/v1/services/aigc/video-generation/video-synthesis` 和 `/api/v1/tasks/{task_id}` [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)；
- **语音合成（TTS）**：`qwen-audio-3.0-tts-plus`，同步返回音频 URL；
- **语音识别（ASR）**：`qwen-audio-3.0-asr-flash`，非实时识别，同样复用 `/api/v1/services/aigc/multimodal-generation/generation` 接口（与图像生成共用 endpoint，但 `input` 结构不同）；
- **实时语音对话**：`qwen-audio-3.0-realtime-plus`，基于 WebSocket 的长连接流式交互；
- **视觉理解**：非独立模型能力，而是由 `qwen4-max`、`qwen3.7-plus` 等原生多模态模型提供；对纯文本模型（如 `glm-5.2`），可通过 Skill/Agent 代理调用视觉模型实现 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)。

> **注意**：文档 1 和文档 6 均指出语音识别使用 `/api/v1/services/aigc/multimodal-generation/generation` 接口，但文档 1 中表格将语音识别与图像生成列为同一 endpoint，而文档 6 明确其请求体结构（含 `input_audio`）与图像生成（含 `text`）完全不同。实际调用时必须严格按各自文档的 `input` 格式构造 payload，不可混用。

## 关键参数

各能力的关键请求参数如下（均需在 JSON body 中传递）：

| 能力 | 必选参数 | 说明 |
|------|----------|------|
| **决策模型** | `state`, `model`, `questions` | `state` 包含待判定数据（如 `comments` 数组）；`questions` 是键值对对象，每个 key 对应一个判定问题，value 含 `type`（`choice`/`score`/`noul`）、`instructions` 和 `criteria`（结构化判定规则） |
| **图像生成** | `model`, `input.messages[0].content[0].text` | `parameters.size`（如 `"1024*1024"`）为可选尺寸参数 |
| **视频生成** | `model`, `input.prompt` | `parameters.resolution`（`"720P"`）、`parameters.ratio`（`"16:9"`）、`parameters.duration`（3–15 秒整数）均为可选 |
| **语音合成** | `model`, `input.text`, `input.voice` | `input.format`（`"mp3"` 默认）、`input.sample_rate`（`22050` 默认）可选 |
| **语音识别** | `model`, `input.messages[0].content[0].input_audio.data`, `parameters.format` | `data` 字段支持公网 URL 或 `data:audio/{format};base64,{...}` Data URI；`parameters.format` 必填且需与实际音频格式一致 |
| **实时语音对话** | WebSocket query 参数 `model` | 连接 URL 为 `wss://.../api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus`，鉴权通过 `Authorization` header |

## 使用方式

所有能力均依赖 [Token](../concepts/token.md) Plan 订阅获取的 `sk-sp-` 开头 API Key，并通过环境变量（推荐 `$ANTHROPIC_AUTH_TOKEN` 或 `$TOKEN_PLAN_API_KEY`）注入，**严禁硬编码或写入日志/配置文件**。接入流程统一为三步：

1. **准备凭证**：在控制台订阅 Token Plan 后，个人版用户在 [我的订阅](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 获取 Key；团队版需在 [成员管理](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/members/list) 分配席位后获取；
2. **选择扩展机制**：根据所用工具（Claude Code/Codex/Qwen Code/OpenCode 等）选择 Slash Command、Skill 或 Agent 方式，配置路径见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)；
3. **编写调用逻辑**：在配置文件中嵌入 curl 或 Python 脚本，完成请求构造、响应解析与结果处理（如下载图片、播放音频、分流判定）。例如，决策模型需解析 `answers.c1.choice` 和 `answers.c1.confidence` 实现自动放行/隐藏/转人工；视频生成需轮询 `GET /api/v1/tasks/{task_id}` 直至状态为 `SUCCEEDED`。

## 限制和注意事项

- **计费与用量**：各能力独立计费，Credits 消耗以控制台 [用量统计](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 为准，非按 token 计算（如 TTS 按字符数、图像按张数、视频按时长与分辨率）；
- **资源时效性**：所有生成结果（图片 URL、音频 URL、视频 URL）均有较短有效期（通常数分钟至数小时），**必须及时下载并持久化**，不可长期缓存 URL；
- **模型可用性**：部分模型仅限团队版（如 `qwen-image-2.0-pro`），具体支持列表以 [个人版](../token-plan-personal/token-plan-personal-overview.md) 和 [团队版](../token-plan-team-edition/token-plan-team-overview.md) 文档为准；
- **安全红线**：API Key 仅限运行时环境变量注入；生成内容需符合法律法规，高风险操作（如账号封禁）必须保留人工复核环节；
- **实时语音特殊限制**：外放时易引发声学反馈导致模型打断，**强烈建议使用耳机**；长时间会话需考虑 Bash 超时限制，推荐封装为独立进程或 MCP server。

> **注意**：文档 2 明确指出“接入决策模型目前仅支持 Token Plan 个人版”，但文档 1 的“前提”部分未限定版本，且文档 4、5、6、7 均未提及版本限制。实践中团队版用户应优先验证控制台是否分配了对应能力的席位，若无权限则需联系管理员开通。

## 来源文档

- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)


