# token plan best practice

[Token](../concepts/token.md) Plan 提供多模态模型能力（图像、视频、语音、决策等），但这些能力不遵循标准文本生成协议，需通过 Slash Command、Skill 或 Agent 等扩展机制调用原生接口。本文档汇总各能力接入的核心共性实践，涵盖模型支持范围、关键参数、标准使用方式及关键限制，帮助开发者快速、安全、可维护地集成。

## 支持的模型/功能

[Token](../concepts/token.md) Plan 当前支持以下核心非文本生成类能力，对应不同接口协议和调用模式：

- **图像生成**：同步调用，支持 `qwen-image-3.0-pro`、`wan2.7-image-pro` 等模型，接口为 `POST /api/v1/services/aigc/multimodal-generation/generation`  
- **决策模型**：同步结构化判定，仅支持 `decision-model-preview`，接口为 `POST /compatible-mode/v1/systemone`  
- **视频生成**：异步任务，支持 `happyhorse-1.1-t2v`、`wan3.0-video` 等，需提交 + 轮询，接口为 `POST /api/v1/services/aigc/video-generation/video-synthesis` 和 `GET /api/v1/tasks/{task_id}`  
- **语音合成（TTS）**：同步返回音频 URL，仅支持 `qwen-audio-3.0-tts-plus`，接口为 `POST /api/v1/services/audio/tts/SpeechSynthesizer`  
- **语音识别（ASR）**：同步调用，仅支持 `qwen-audio-3.0-asr-flash`，复用图像生成同一路由 `POST /api/v1/services/aigc/multimodal-generation/generation`  
- **实时语音对话**：WebSocket 长连接，仅支持 `qwen-audio-3.0-realtime-plus`，接口为 `wss://token-plan.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=...`  
- **视觉理解**：分两类——原生支持模型（如 `qwen4-max`、`qwen3.7-plus`）可直接处理图片输入；纯文本模型（如 `glm-5.2`）需通过 Skill/Agent 代理调用视觉模型，详见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)

> **注意**：文档 6（语音识别）与文档 1（图像生成）均使用同一 Endpoint `POST /api/v1/services/aigc/multimodal-generation/generation`，但请求体结构、`input` 字段格式及语义完全不同，不可混用参数模板。实际开发中必须严格按 [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) 和 [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) 的规范构造请求。

## 关键参数

所有能力均需在请求头中携带 `Authorization: Bearer $ANTHROPIC_AUTH_TOKEN`（API Key 以 `sk-sp-` 开头）。各能力核心参数如下：

| 能力 | 必选参数 | 说明 | 示例值 |
|------|----------|------|--------|
| **图像生成** | `model`, `input.messages[0].content[0].text` | `model` 必须为列表中支持的 ID；`text` 为 prompt | `"qwen-image-3.0-pro"`, `"一只猫在太空船里"` |
| **决策模型** | `model`, `state`, `questions` | `model` 固定为 `decision-model-preview`；`questions` 定义判定逻辑，`state` 提供上下文数据 | `"decision-model-preview"`, `{"comments": [...]}`, `{"c1": {"type": "choice", ...}}` |
| **视频生成** | `model`, `input.prompt` | `model` 必须匹配输入类型（如 `t2v`/`i2v`）；`prompt` 为描述文本 | `"happyhorse-1.1-t2v"`, `"城市夜景，霓虹灯闪烁"` |
| **语音合成** | `model`, `input.text`, `input.voice` | `voice` 音色必须与模型版本兼容，见音色列表 | `"qwen-audio-3.0-tts-plus"`, `"你好"`, `"longanhuan_v3.6"` |
| **语音识别** | `model`, `input.messages[0].content[0].input_audio.data`, `parameters.format` | `data` 可为公网 URL 或 `data:audio/...;base64,...`；`format` 必须显式指定 | `"qwen-audio-3.0-asr-flash"`, `"https://x.mp3"`, `"mp3"` |
| **实时语音对话** | WebSocket query 参数 `model` | 仅通过 URL 查询参数传递，无 JSON body | `?model=qwen-audio-3.0-realtime-plus` |

## 使用方式

统一采用“环境变量 + 工具扩展”模式，避免硬编码 API Key：

1. **配置凭证**：将 [Token](../concepts/token.md) Plan API Key（`sk-sp-xxx`）设为环境变量 `$ANTHROPIC_AUTH_TOKEN`（或 `$TOKEN_PLAN_API_KEY`，脚本优先读取后者）  
2. **选择扩展机制**：根据工具类型选择 Slash Command（Claude Code）、Skill（Codex/Qwen Code/OpenClaw）或 Agent（OpenCode）  
3. **创建配置文件**：按 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) 中的路径规范存放配置（如 `.claude/commands/text-to-image.md`）  
4. **触发调用**：在工具中执行对应指令（如 `/text-to-image 画一只猫`）  

所有示例脚本均遵循最小权限原则：Key 仅在内存中使用，不写入文件、日志或命令历史；URL 下载后立即保存为本地文件，不缓存中间响应。

## 限制和注意事项

- **时效性**：所有生成类结果（图片、视频、音频）的 URL 均有时效，必须在返回后及时下载，过期后无法访问  
- **计费依据**：用量以控制台 [用量统计](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 为准，非请求次数——图像按 `usage.image_count`、语音识别按 `usage.duration`（秒）、TTS 按 `usage.characters` 计费  
- **安全红线**：API Key 绝对禁止写入配置文件、代码仓库、日志或明文命令；生成结果 URL 不得长期存储或公开分享  
- **模型边界**：`decision-model-preview` 仅支持 Token Plan 个人版，团队版暂不提供；`qwen-audio-3.0-asr-flash` 是当前唯一 ASR 模型，不支持实时流式识别  
- **工具适配**：视觉模型需显式声明 `modalities.input = ["text", "image"]`（如 OpenCode、OpenClaw 配置），否则即使模型支持也无法启用视觉能力，详见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) 中的配置示例  
- **错误处理**：HTTP 接口需按状态码处理：`401` 检查 Key、`422` 校验请求体字段、`429`/`529` 实施指数退避重试；WebSocket 连接失败需重建会话

## 来源文档

- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)


