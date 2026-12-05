# token plan best practice

Token Plan 除文本生成外还支持决策、图像生成、视频生成、语音合成、语音识别和实时语音对话等能力。由于 Claude Code、Codex、OpenCode、Qwen Code 等 Agent 工具原生只处理 OpenAI/Anthropic 兼容的文本协议，这些能力需要通过 Slash Command、Skill 或 Agent 调用各自的原生接口接入。本文汇总各能力的模型、接口、关键参数与限制，便于快速选型和配置。

## 前提条件

- 已订阅 Token Plan：个人版在控制台「我的订阅」获取以 `sk-sp-` 开头的 API Key；团队版需先在「成员管理」分配席位再获取 Key。
- 将 Key 配置为环境变量（脚本优先读取 `TOKEN_PLAN_API_KEY`，其次 `ANTHROPIC_AUTH_TOKEN`），请求头统一使用 `Authorization: Bearer <API Key>`。
- 视频生成、语音合成/识别、实时语音对话的示例脚本依赖 Python 3.9+；实时语音还需要可用的麦克风和扬声器。

## 支持的能力与接口总览

所有接口的 Base URL 为 `https://token-plan.cn-beijing.maas.aliyuncs.com`，详见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

| 能力 | 代表模型 | 接口路径 | 调用方式 |
| --- | --- | --- | --- |
| 决策模型 | `decision-model` | `/compatible-mode/v1/systemone` | 同步 |
| 图像生成 | `qwen-image-3.0-pro`、`wan2.7-image` 等 | `/api/v1/services/aigc/multimodal-generation/generation` | 同步 |
| 视频生成 | `happyhorse-1.1-t2v/i2v/r2v`、`wan3.0-video` | 提交 `/api/v1/services/aigc/video-generation/video-synthesis`，查询 `/api/v1/tasks/{task_id}` | 异步任务 |
| 语音合成 | `qwen-audio-3.0-tts-plus` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 同步 |
| 语音识别 | `qwen-audio-3.0-asr-flash` | `/api/v1/services/aigc/multimodal-generation/generation` | 同步（非实时） |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | `wss://.../api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` | WebSocket |
| 视觉理解 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` | 走文本协议，直接切换模型或 Skill 代调 | — |

> **注意**：图像生成与语音识别共用同一个 multimodal-generation Endpoint，靠请求体中的 `model` 和 `input` 结构区分，不要按路径判断能力类型。

各能力的完整模型列表以个人版/团队版「支持的模型」页面为准；`qwen-image-2.0-pro`、`qwen-image-2.0` 为团队版专属。

## 关键参数速查

### 决策模型

通过 `state`（待判定内容）+ `questions`（类型化问题表）一次并行判定多条内容，返回纯 JSON，无自然语言输出。问题 `type` 支持三种：

- `choice`：从 `criteria` 定义的选项中选一个，返回 `choice`、`probabilities`、`confidence`
- `noul`：返回 0~1 的概率 P(yes)
- `score`：按等级打分，返回加权期望值（可落在两级之间）和 `legend` 映射

典型用法是按 `confidence` 阈值分流（如 ≥0.9 自动执行，否则转人工）。支持图像输入：`image` 单图、`images` 多图，每个问题最多 4 张、每个请求最多 16 张，本地图片可转 Base64 Data URL。完整字段与评论审核示例见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

### 图像生成

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | 模型 ID，默认示例 `qwen-image-3.0-pro` |
| `input.messages[0].content[0].text` | 是 | 图片描述 |
| `parameters.size` | 否 | 如 `1024*1024`，不指定时由模型自动选择 |

图片 URL 位于 `output.choices[0].message.content[0].image`，用量看 `usage.image_count/width/height`。

### 视频生成

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | 如 `happyhorse-1.1-t2v`（文生）、`happyhorse-1.1-i2v`（图生） |
| `input.prompt` | 是 | 视频描述 |
| `parameters.resolution` | 否 | `480P` / `720P` / `1080P` |
| `parameters.ratio` | 否 | `16:9` / `9:16` / `1:1` 等，默认 `16:9` |
| `parameters.duration` | 否 | 3~15 秒，默认 5 秒 |

提交任务时必须携带请求头 `X-DashScope-Async: enable`，随后轮询 `GET /api/v1/tasks/{task_id}`，状态为 `SUCCEEDED` 时取 `output.video_url` 下载。任务状态还包括 `PENDING`、`RUNNING`、`FAILED`、`CANCELED`、`UNKNOWN`。

> **注意**：[接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) 中分辨率默认值存在不一致——Slash Command 示例默认 `720P`，而请求参数表标注默认 `1080P`。建议在请求中显式指定 `resolution`，不要依赖默认值。

### 语音合成

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | `qwen-audio-3.0-tts-plus` |
| `input.text` | 是 | 待合成文本 |
| `input.voice` | 是 | 音色，如 `longanhuan_v3.6`，需与模型版本匹配 |
| `input.format` | 否 | `mp3` / `pcm` / `wav` / `opus`，默认 `mp3` |
| `input.sample_rate` | 否 | 默认 `22050` |

音频 URL 位于 `output.audio.url`，过期时间见 `output.audio.expires_at`，计费按 `usage.characters` 有效字符数。

### 语音识别

| 参数 | 说明 |
| --- | --- |
| `model` | 固定 `qwen-audio-3.0-asr-flash` |
| `input.messages[0].content[0].input_audio.data` | 公网音频 URL 或 `data:audio/{format};base64,...` |
| `parameters.format` | 必填，如 `wav`、`mp3` |
| `parameters.language_hints` | 可选，语言代码最多 4 个，如 `["zh"]` |

识别文本在 `output.text`，词级时间戳在 `output.sentence.words`，音频时长在 `usage.duration`（秒）。单次音频不超过 5 分钟。

### 实时语音对话

WebSocket 连接后发送 `session.update` 配置会话：`modalities: ["audio","text"]`、`voice`（如 `longanqian`）、输入/输出音频格式 `pcm`、`turn_detection` 使用 `server_vad`。客户端麦克风采集 16kHz、播放 24kHz，均为单声道 int16。关键事件：`input_audio_buffer.append`（上行音频）、`response.audio.delta`（下行音频）、`response.audio_transcript.done`（回复文本）。

## 使用方式：工具扩展机制

同一份指令内容按工具的扩展机制保存到不同路径即可复用：

| 工具 | 扩展机制 | 配置文件路径（以图像生成为例） |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

要点：

- Skill 类工具（Codex、Qwen Code、OpenClaw、Hermes Agent、Qoder）需在文件开头添加 YAML front matter（`name`、`description`）；OpenCode Agent 的 front matter 格式不同（`description`、`mode: subagent`、`model` 等）。
- Claude Code 中通过 `/<命令名> <参数>` 触发，如 `/text-to-image 画一只猫`、`/text-to-video 生成 10 秒、1080P、9:16 的城市夜景`、`/speech-to-text ./meeting.wav`。
- 视觉理解有两条路径：直接切换到 `qwen4-max` 等视觉模型（推荐），或为 `glm-5.2`、`deepseek-v4-pro` 等纯文本模型配置 image-analyzer Skill/Agent 代调视觉模型，详见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)。

> **注意**：OpenCode 和 OpenClaw 默认不启用模型视觉能力。OpenCode 需在模型定义中显式声明 `modalities.input: ["text","image"]`；OpenClaw 需声明 `input: ["text","image"]`，且修改后要删除 `~/.openclaw/agents/main/agent/models.json` 缓存并重启 gateway，否则旧配置仍生效。

## 限制和注意事项

- **URL 时效**：图像、视频、音频的生成结果 URL 均有时效，生成后及时下载；视频 `task_id` 有效期 24 小时。
- **Key 安全**：API Key 只放在环境变量或工具配置中，不要写入命令文件、代码仓库或日志。
- **计费**：各能力计费口径不同（图像按张数、语音合成按字符数、语音识别按音频时长、决策模型按 Credits），视频生成消耗高于图像和语音合成，实际以控制台用量统计为准。
- **异步与超时**：视频生成必须轮询；实时语音受 Agent 工具 Bash 超时限制，长对话建议独立进程运行或封装为 MCP server。
- **实时语音回声**：外放时模型语音可能被麦克风再次采集触发打断，建议使用耳机；首次运行需在系统设置中授予麦克风权限。
- **模型差异**：分辨率、时长、音色、音频格式等支持范围因模型而异，以对应模型的 API 文档为准。

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)



