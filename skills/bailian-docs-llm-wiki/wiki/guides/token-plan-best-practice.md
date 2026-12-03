# token plan best practice

Token Plan 提供了文本生成之外的[多模态能力](../concepts/multimodal.md)（图像、视频、语音、决策等），但这些能力不通过标准 LLM 协议暴露，需通过专用接口和特定扩展机制接入。本文档汇总各能力的模型支持、关键参数、调用方式及限制，帮助开发者快速、安全、合规地集成。

## 支持的模型/功能

Token Plan 当前提供以下核心[多模态能力](../concepts/multimodal.md)，均需独立接入：

- **决策模型**：`decision-model`，用于结构化判定（如评论审核、工单分类），通过 `/compatible-mode/v1/systemone` 接口调用，返回 `choice`/`probabilities`/`confidence`，不生成自然语言文本 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。
- **图像生成**：支持 `qwen-image-3.0-pro`、`wan2.7-image-pro` 等模型，同步返回图片 URL，适用于文生图、图生图场景 [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)。
- **视频生成**：支持 `happyhorse-1.1-t2v`（文生视频）、`wan3.0-video`（全能视频）等模型，采用异步任务模式，需轮询 `/api/v1/tasks/{task_id}` 获取结果 [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)。
- **语音合成（TTS）**：`qwen-audio-3.0-tts-plus`，同步返回音频 URL，支持多音色与格式 [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)。
- **语音识别（ASR）**：`qwen-audio-3.0-asr-flash`，非实时识别，输入音频 URL 或 Base64 Data URI，返回转写文本 [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)。
- **实时语音对话**：`qwen-audio-3.0-realtime-plus`，基于 WebSocket 的长连接，需客户端处理音频流收发 [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)。
- **视觉理解**：`qwen4-max`、`qwen3.7-plus` 等原生支持图像输入；纯文本模型（如 `glm-5.2`）可通过 Skill/Agent 代理调用视觉模型实现 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)。

> **注意**：文档 1 和文档 6 均指出语音识别使用 `https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` 接口，但文档 1 表格中将语音识别与图像生成列为同一接口，而文档 6 明确该接口同时承载 ASR 和图像生成。实际调用时必须通过 `model` 字段区分（`qwen-audio-3.0-asr-flash` vs `qwen-image-3.0-pro`），不可复用相同请求体结构。

## 关键参数

所有能力均需 `Authorization: Bearer $ANTHROPIC_AUTH_TOKEN` 鉴权，API Key 为 `sk-sp-` 开头的 Token Plan 订阅密钥。

| 能力 | 必选参数 | 关键说明 |
|--------|-----------|----------|
| **决策模型** | `model`, `state`, `questions` | `questions` 中每个问题需指定 `type`（`choice`/`noul`/`score`）、`instructions` 和 `criteria`；`state` 可为字符串、对象或数组；支持 `image`/`images` 字段传入图片 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。 |
| **图像生成** | `model`, `input.messages[0].content[0].text` | `parameters.size` 控制尺寸（如 `1024*1024`），不指定则由模型自动选择。 |
| **视频生成** | `model`, `input.prompt` | `parameters.resolution`（`480P`/`720P`/`1080P`）、`ratio`（`16:9`/`9:16`）、`duration`（3–15 秒）均为可选，但建议显式指定。提交时必须携带 `X-DashScope-Async: enable` 头。 |
| **语音合成** | `model`, `input.text`, `input.voice` | `input.format`（`mp3`/`wav`/`opus`）和 `input.sample_rate`（默认 `22050`）影响输出质量与兼容性。 |
| **语音识别** | `model`, `input.messages[0].content[0].input_audio.data`, `parameters.format` | `data` 必须为公网 URL 或 `data:audio/{format};base64,...` 格式；`parameters.format` 必填且需与实际音频格式一致。 |
| **实时语音对话** | WebSocket URL query 参数 `model` | 连接后需先发送 `session.update` 消息配置 `modalities`、`voice`、`turn_detection` 等，详见 [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)。 |

## 使用方式

- **统一前提**：已订阅 Token Plan 并获取 `sk-sp-` 开头的 API Key；Key 应仅存于环境变量（如 `$ANTHROPIC_AUTH_TOKEN` 或 `$TOKEN_PLAN_API_KEY`），严禁硬编码、写入配置文件或日志。
- **工具适配**：
  - **Slash Command（Claude Code）**：在 `.claude/commands/` 下创建 `.md` 文件，内含 curl 或 Python 脚本逻辑。
  - **Skill（Codex/Qwen Code/OpenClaw/Hermes/Qoder）**：在对应 `skills/` 目录下创建 `SKILL.md`，需包含 YAML front matter（`name`、`description`）。
  - **Agent（OpenCode）**：在 `.opencode/agents/` 下创建 `.md` 文件，front matter 中需声明 `mode: subagent` 和 `tools` 权限。
- **典型流程**：
  1. 提取用户输入中的关键参数（prompt、model、size 等）；
  2. 构造符合目标接口规范的 HTTP 请求（注意 headers、body 结构）；
  3. 解析响应，提取业务字段（如 `output.choices[0].message.content[0].image`、`output.audio.url`、`output.text`）；
  4. 对异步能力（视频生成）实现轮询逻辑，超时或失败需有明确错误处理；
  5. 下载时效性资源（图片、音频、视频）并保存到本地，URL 不可缓存复用。

## 限制和注意事项

- **计费与用量**：各能力按不同维度计费（Credits、图片数、字符数、音频时长等），实际消耗以控制台 [用量统计](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 为准，不依赖客户端估算。
- **安全性**：
  - API Key 绝对禁止出现在命令文件、代码仓库、日志或前端代码中；
  - 生成的资源 URL（图片、音频、视频）均有有效期，必须及时下载，不得长期缓存或公开分享。
- **技术限制**：
  - 视频生成 `task_id` 有效期为 24 小时，轮询间隔建议 ≥10 秒；
  - 语音识别单次音频时长 ≤5 分钟，格式需符合 [音频规格](../../model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md#asr_audio_spec02)；
  - 实时语音对话需本地麦克风/扬声器，外放易导致回声打断，**强烈建议使用耳机**；
  - 视觉理解模型需在工具配置中显式声明 `modalities.input = ["text", "image"]`，否则即使模型支持也无法启用（见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) 中 OpenCode/OpenClaw 配置示例）。
- **兼容性注意**：文档 1 列出的“语音识别”接口 URL 与“图像生成”相同，但文档 6 明确其为 ASR 专用端点。实践中应严格按能力文档使用对应 `model` 值，避免因接口复用导致行为异常。

## 来源文档

- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)


