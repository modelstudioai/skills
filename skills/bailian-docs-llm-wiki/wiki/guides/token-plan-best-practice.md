# token plan best practice

Token Plan 除文本生成外，还提供决策、图像生成、视频生成、语音合成、语音识别和实时语音对话等能力。这些能力不在 Agent 工具原生支持的 OpenAI/Anthropic 兼容协议内，需要通过 Slash Command、Skill 或 Agent 调用各自的原生接口。本文汇总各能力的模型、接口、关键参数与接入方式，便于开发者按需配置。

## 前提条件

- 已订阅 Token Plan：个人版在「我的订阅」获取以 `sk-sp-` 开头的 API Key；团队版需先在成员管理中分配席位再获取 Key。
- 将 Key 配置为环境变量（`TOKEN_PLAN_API_KEY` 或 `ANTHROPIC_AUTH_TOKEN`），请求头统一使用 `Authorization: Bearer <API Key>`。
- 视频生成、语音合成/识别、实时语音对话的示例脚本依赖 Python 3.9+；实时语音对话还需要可用的麦克风和扬声器。

## 支持的能力与接口总览

所有接口的 Base URL 为 `https://token-plan.cn-beijing.maas.aliyuncs.com`，详见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

| 能力 | 代表模型 | 接口路径 | 调用模式 |
| --- | --- | --- | --- |
| 决策模型 | `decision-model` | `/compatible-mode/v1/systemone` | 同步 |
| 图像生成 | `qwen-image-3.0-pro`、`wan2.7-image` 等 | `/api/v1/services/aigc/multimodal-generation/generation` | 同步 |
| 视频生成 | `happyhorse-1.1-t2v/i2v/r2v`、`wan3.0-video` | 提交 `/api/v1/services/aigc/video-generation/video-synthesis`；查询 `/api/v1/tasks/{task_id}` | 异步任务 |
| 语音合成 | `qwen-audio-3.0-tts-plus` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 同步 |
| 语音识别 | `qwen-audio-3.0-asr-flash` | `/api/v1/services/aigc/multimodal-generation/generation` | 同步（非实时） |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | `wss://.../api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` | WebSocket |

> **注意**：图像生成与语音识别共用同一个 multimodal-generation Endpoint，靠请求体中的 `model` 和消息结构区分，不要按路径判断能力类型。另外 `qwen-image-2.0-pro`、`qwen-image-2.0` 为团队版专属模型，个人版不可用。

## 关键参数速查

### 决策模型

通过 `state`（待判定内容）+ `questions`（类型化问题表）一次并行判定多条内容，直接返回结构化 JSON，无自然语言输出，适合评论审核、工单分类、请求路由等高频判断场景。完整字段与示例见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

- 问题 `type` 支持三种：`choice`（从 `criteria` 定义的选项中选）、`noul`（返回 0~1 概率）、`score`（按等级打分），可在一次调用中混合。
- 返回核心字段：`choice`（结论）、`probabilities`（分布，总和为 1）、`confidence`（置信度）。典型用法是按 confidence 阈值分流：≥0.9 自动执行，<0.9 转人工。
- 图像输入：`image.url` 传公网地址或 Base64 Data URL；多图用 `images` 数组，每个问题最多 4 张、每个请求最多 16 张。

### 图像生成

- `input.messages[0].content[0].text`：图片描述（必填）。
- `parameters.size`：如 `1024*1024`，不指定时由模型自选。
- 结果取 `output.choices[0].message.content[0].image`（URL），用量看 `usage.image_count`。

### 视频生成

- `input.prompt`：视频描述；`parameters.resolution`（480P/720P/1080P）、`ratio`（16:9、9:16、1:1 等）、`duration`（3~15 秒）。
- 提交时必须带请求头 `X-DashScope-Async: enable`，返回 `output.task_id` 后轮询查询接口，状态为 `SUCCEEDED` 时取 `output.video_url`。

> **注意**：[接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) 的参数表标注分辨率默认 `1080P`，但同文示例脚本实际传入 `720P`。建议显式指定分辨率，不要依赖默认值。

### 语音合成 / 语音识别

- TTS：`input.text`、`input.voice`（如 `longanhuan_v3.6`，需与模型版本匹配）必填；`format` 支持 mp3/pcm/wav/opus，`sample_rate` 默认 22050。结果取 `output.audio.url`，注意 `expires_at` 过期时间。
- ASR：音频通过 `input_audio.data` 传 URL 或 `data:audio/{format};base64,...`；`parameters.format` 必填，可选 `language_hints`（最多 4 个语言代码）。单次音频不超过 5 分钟，结果取 `output.text`，词级时间戳在 `output.sentence.words`。

### 实时语音对话

WebSocket 连接后发送 `session.update` 配置会话：`modalities: ["audio","text"]`、`voice`、输入/输出 PCM 格式、`turn_detection`（server_vad）。麦克风采集 16kHz、播放 24kHz，均为单声道 int16。

## 使用方式：工具扩展机制

Agent 工具（Claude Code、Codex、Qwen Code、OpenCode、OpenClaw、Hermes Agent、Qoder）通过各自的扩展机制承载调用逻辑，配置文件路径如下（以图像生成为例，其他能力替换命令名/Skill 名即可）：

| 工具 | 扩展机制 | 配置文件路径 |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

典型流程（以 Claude Code 图像生成为例）：

1. 在 `.claude/commands/text-to-image.md` 中写入指令：解析 `$ARGUMENTS` 提取 [prompt](prompt.md)/model/size → 用 Bash 执行 curl 调用接口 → 从返回 JSON 提取图片 URL → 下载到本地。
2. 在工具中输入 `/text-to-image 画一只猫` 触发；指定模型时在指令中写明，如 `/text-to-image 用 wan2.7-image 画一只猫`。

Skill 类工具（Codex、Qwen Code、OpenClaw 等）需在文件开头添加 YAML front matter（`name`、`description`）；OpenCode Agent 的 front matter 使用 `description`、`mode: subagent`、`model` 等字段，且 `model` 必须写成配置文件中定义的 `provider/模型名` 形式（如 `bailian-token-plan/qwen3.7-plus`）。

### 视觉理解的两种方案

对于图片理解需求，参考 [添加视觉理解能力](../../raw/token-plan-user-guide/add-vision-skill.md)：

- **推荐**：直接切换到原生支持视觉的模型（`qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus`），如 Claude Code 中 `/model qwen4-max`。
- 使用纯文本模型（`glm-5.2`、`deepseek-v4-pro`）时，配置一个指定视觉模型的 Skill/Agent（如 `image-analyzer`）代调图片理解，主模型消费其文字描述。

> **注意**：OpenCode 和 OpenClaw 默认不启用视觉能力，即使选了视觉模型也无法读图。需在工具配置文件的模型定义中显式声明 `modalities.input: ["text","image"]`（OpenCode）或 `input: ["text","image"]`（OpenClaw）；OpenClaw 修改后还需删除模型缓存（`~/.openclaw/agents/main/agent/models.json`）并重启 gateway 才能生效。

## 限制和注意事项

- **计费**：各能力计费口径不同（图像按张数、TTS 按有效字符数、ASR 按时长、决策模型按 Credits），实际消耗以控制台用量统计为准。视频生成消耗显著高于图像和语音合成。
- **Key 安全**：API Key 只放在环境变量或工具配置中，不要写入命令文件、代码仓库或日志；示例脚本均遵循「优先读 `TOKEN_PLAN_API_KEY`，其次 `ANTHROPIC_AUTH_TOKEN`，不展示不落盘」的约定。
- **结果时效**：图像/视频/音频的返回 URL 均有时效，生成后立即下载；视频 `task_id` 有效期 24 小时。
- **异步与超时**：视频生成必须轮询任务状态（PENDING/RUNNING/SUCCEEDED/FAILED/CANCELED/UNKNOWN）；实时语音对话受 Agent 工具 Bash 超时限制，长会话建议独立进程运行或封装为 MCP server。
- **音频硬件**：实时语音对话首次运行需授权麦克风；外放时模型语音可能被回采触发打断，建议使用耳机。
- **模型范围**：各能力的可用模型、尺寸/分辨率/时长/音色支持范围以个人版/团队版模型列表和各模型 API 文档为准，本文所列仅为当前快照。

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)



