# token plan best practice

Token Plan 的 Agent 工具（Claude Code、Codex、Qwen Code、OpenCode 等）原生只处理文本生成协议，图像生成、视频生成、语音合成/识别、实时语音对话和决策模型需要通过 Slash Command、Skill 或 Agent 调用各自的原生接口。本页汇总这些扩展能力的模型、接口、关键参数、接入方式与限制，便于开发者按需选型和落地。

## 支持的模型与能力

| 能力 | 代表模型 | 调用方式 | 详细文档 |
| --- | --- | --- | --- |
| 决策（分类/打分/概率判定） | `decision-model` | 同步 HTTP | [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) |
| 图像生成 | `qwen-image-3.0-pro`、`qwen-image-2.0-pro`/`qwen-image-2.0`（团队版专属）、`wan2.7-image`、`wan2.7-image-pro` | 同步 HTTP | [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) |
| 视频生成 | `happyhorse-1.1-t2v/i2v/r2v`、`wan3.0-video`、`happywan` | 异步任务 + 轮询 | [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) |
| 语音合成 | `qwen-audio-3.0-tts-plus` | 同步 HTTP，返回音频 URL | [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) |
| 语音识别（非实时） | `qwen-audio-3.0-asr-flash` | 同步 HTTP | [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | WebSocket | [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) |
| 视觉理解 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` | 切换模型或 Skill/Agent 代调 | [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) |

模型清单会随版本变化，以个人版/团队版「支持的模型」表格为准。能力目录见 [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md)。

## 接口总览

所有 HTTP 接口统一使用 `Authorization: Bearer $ANTHROPIC_AUTH_TOKEN`（值为 `sk-sp-` 前缀的套餐 API Key）。

| 能力 | 接口 |
| --- | --- |
| 决策模型 | `POST https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 图像生成 / 语音识别 | `POST https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` |
| 视频生成（提交） | `POST https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`（需 `X-DashScope-Async: enable`） |
| 视频生成（查询） | `GET https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}` |
| 语音合成 | `POST https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer` |
| 实时语音对话 | `wss://token-plan.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` |

完整接口表见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

## 关键参数与返回

### 决策模型

- 请求：`model`、`state`（文本/对象/数组）、`questions`（key 自定义的问题表）；可选 `image`（单图）、`images`（多图）。
- 问题 `type`：`choice`（选项）、`noul`（0~1 概率）、`score`（等级打分）；`instructions` 写判定要求，`criteria` 写选项/等级定义。一次请求可混合多个问题并行评估。
- 返回：`answers.<key>.choice` / `noul` / `score`、`probabilities`（总和为 1）、`confidence`、`legend`、`usage.input_tokens`、`request_id`、`latency_ms`。
- 实践建议：用 `confidence` 做阈值分流（如 ≥0.9 自动执行，<0.9 转人工），边界规则写进 `criteria` 而不是长 [prompt](prompt.md)。
- 图片限制：每个问题最多 4 张，每个请求最多 16 张；本地图转 `data:image/png;base64,...`。

### 图像生成

- `model`、`input.messages[0].content[0].text`（描述）、`parameters.size`（如 `1024*1024`，不传由模型自选）。
- 返回图片 URL：`output.choices[0].message.content[0].image`；用量：`usage.image_count/width/height`。

### 视频生成

HappyHorse 文生视频：`input.prompt` 必填；`parameters.resolution`（`480P/720P/1080P`）、`ratio`（`16:9`、`9:16`、`1:1` 等）、`duration`（3~15 秒）。

`happywan` 支持文生/图生/参考生视频、视频编辑与延长：

- `input.prompt` 与 `input.media` 至少传一个，[prompt](prompt.md) 最多 25000 字符。
- `input.media[].type`：`first_frame`、`last_frame`、`reference_image`、`reference_video`、`reference_audio`；首尾帧与参考类素材不可混用。
- `parameters.reference_task_type`：`auto`（默认，文生/图生必须为 `auto`）、`reference`、`edit`、`extend`。
- `ratio` 默认 `adaptive`；编辑/延长任务必须为 `adaptive`。`duration` 默认 `-1`（智能时长），取值 `-1` 或 2~45；编辑任务必须 `-1`。`audio` 默认 `true`。
- 参考生视频最多 50 张图、10 段视频、10 段音频，参考视频/音频总时长各不超过 45 秒；[prompt](prompt.md) 中用「图1」「视频1」「音频1」指代。

返回：提交得 `output.task_id`；轮询状态 `PENDING/RUNNING/SUCCEEDED/FAILED/CANCELED/UNKNOWN`，成功后取 `output.video_url`。

> **注意**：[接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) 中示例 Slash Command 使用 `resolution=720P`，而参数表标注默认值为 `1080P`。示例默认值仅为演示配置，实际未显式传参时以参数表/模型 API 文档为准。

### 语音合成

- `input.text`、`input.voice`（必填，如 `longanhuan_v3.6`）、`input.format`（`mp3/pcm/wav/opus`，默认 `mp3`）、`input.sample_rate`（默认 `22050`）。
- 返回 `output.audio.url`、`output.audio.expires_at`；计费字符数 `usage.characters`。音色需与模型版本匹配。

### 语音识别

- `model` 固定 `qwen-audio-3.0-asr-flash`；`input.messages[0].content[0].input_audio.data` 传公网 URL 或 `data:audio/{format};base64,{data}`。
- `parameters.format` 必填；可选 `sample_rate`、`language_hints`（最多 4 个语言代码）。
- 返回 `output.text`、`output.sentence.text/words`（词级时间戳）、`usage.duration`。

### 实时语音对话

- WebSocket 握手用 `Authorization` 头；连接后发送 `session.update` 配置 `modalities`、`voice`、`input_audio_format`/`output_audio_format`（`pcm`）、`turn_detection`（`server_vad`，`threshold`、`silence_duration_ms`）。
- 上行 `input_audio_buffer.append`（Base64 PCM，16 kHz 采集）；下行 `response.audio.delta`（24 kHz 播放）、`response.audio_transcript.delta/done`、`conversation.item.input_audio_transcription.completed`。

## 使用方式

### 前提

- 已订阅 Token Plan：个人版在「我的订阅」获取 `sk-sp-` 开头的 API Key；团队版在「成员管理」分配席位后获取。
- Key 配置为环境变量：脚本优先读取 `TOKEN_PLAN_API_KEY`，其次 `ANTHROPIC_AUTH_TOKEN`。
- 视频、语音合成/识别、实时语音示例需本地 Python 3.9+；实时语音还需麦克风与扬声器，依赖 `websockets>=15`、`sounddevice`、`certifi`。

### 工具扩展机制与配置路径

以图像生成命令 `text-to-image` 为例，接入其他能力时替换命令名与 Skill 名即可（详见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)）。

| 工具 | 扩展机制 | 配置文件路径 |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

Skill 类工具（Codex、Qwen Code、OpenClaw、Hermes Agent、Qoder）需在文件开头添加 `name`/`description` 的 YAML front matter；OpenCode Agent 使用 `description`、`mode: subagent`、`model`、`tools` 等字段，且 `model` 必须写成配置中定义的 `provider/模型名`（如 `bailian-token-plan/qwen3.7-plus`）。

### 典型流程

1. 把「调用接口 → 解析返回 → 下载产物」的步骤写进命令文件，用 `$ARGUMENTS` 接收用户输入。
2. 在工具中触发，例如 `/text-to-image 画一只猫`、`/text-to-video 生成 10 秒、1080P、9:16 的城市夜景`、`/speech-to-text ./meeting.wav`、`/review-comments comments.txt`。
3. 同步能力直接解析 URL 并下载；视频需轮询 `task_id` 后再下载。
4. 实时语音由 Agent 生成并运行 `qwen_realtime_voice.py`，音频在本地客户端与 Token Plan 之间直连传输，不经过工具的文本模型。

### 视觉理解

- 推荐做法：直接切换到原生支持视觉的模型（Claude Code `/model qwen4-max`，OpenCode `/models`，Qwen Code `/model`）。
- 纯文本模型（`glm-5.2`、`deepseek-v4-pro`）可通过 Skill/Agent 代调视觉模型：Claude Code 在 `.claude/skills/image-analyzer/SKILL.md` 中声明 `model: qwen3.7-plus`；OpenCode 在 `.opencode/agents/image-analyzer.md` 中声明 `model: bailian-token-plan/qwen3.7-plus`，用 `@image-analyzer` 唤起。
- OpenCode 需在模型定义中显式声明 `modalities.input: ["text","image"]`；OpenClaw 需在 `~/.openclaw/openclaw.json` 中声明 `"input": ["text","image"]`，改完后删除 `~/.openclaw/agents/main/agent/models.json` 并 `openclaw gateway restart`，否则旧缓存仍生效。

## 限制与注意事项

- **异步与时效**：视频为异步任务，`task_id` 有效期 24 小时；图像、视频、音频结果 URL 均有时效，生成后立即下载。
- **输入限制**：语音识别单次音频不超过 5 分钟，格式/大小以音频规格文档为准；决策模型每问题最多 4 图、每请求最多 16 图；`happywan` 首尾帧与参考素材不可混用。
- **计费**：各能力计费口径不同（图像按输出图片数、TTS 按有效字符数、ASR 按时长、决策模型按 Credits），实际消耗以控制台「用量统计」为准；视频生成消耗高于图像和语音合成。
- **安全**：API Key 只放在工具配置或环境变量中，不要写入命令文件、代码仓库或日志；脚本中不要打印 Key。
- **实时语音**：外放时模型语音可能被麦克风回采导致打断，建议用耳机；首次运行需授予终端应用麦克风权限；Agent 的 Bash 调用有超时限制，长会话建议独立进程运行或封装为 MCP server；当前方案仅处理语音输入输出。
- **协议差异**：决策模型走 `compatible-mode/v1/systemone`，其余多模态能力走 DashScope 风格 `/api/v1/...` 接口，不能直接用 OpenAI/Anthropic SDK 的文本生成方法调用。

> **注意**：[添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) 的示例截图描述中出现「Coding Plan 已支持 Qwen3.5」等旧版本文案，仅为示例输出，不代表当前套餐的模型清单；可用模型请以个人版/团队版「支持的模型」表格为准。

## 来源文档

- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)


