# token plan best practice

Token Plan 除文本对话外，还提供图像生成、视频生成、语音合成/识别、实时语音对话和决策模型等能力。这些能力不在 Agent 工具原生支持的 OpenAI/Anthropic 兼容协议内，需要通过 Slash Command、Skill 或 Agent 调用各自的原生接口。本文汇总各能力的支持模型、接口、关键参数与限制，便于开发者按需接入。

## 前提条件

- 已订阅 Token Plan：个人版在「我的订阅」获取以 `sk-sp-` 开头的 API Key；团队版需在「成员管理」分配席位后获取。
- 将 API Key 配置为环境变量（`TOKEN_PLAN_API_KEY` 或 `ANTHROPIC_AUTH_TOKEN`），请求头统一使用 `Authorization: Bearer <Key>`。**不要**把 Key 写入命令文件、代码仓库或日志。
- 涉及 Python 脚本的能力（视频生成、语音识别/合成、实时语音）需本地安装 Python 3.9+。

完整的接口清单与工具配置路径见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

## 支持的模型与接口总览

所有 HTTP 接口的 Base URL 为 `https://token-plan.cn-beijing.maas.aliyuncs.com`。

| 能力 | 代表模型 | 接口路径 | 调用方式 |
| --- | --- | --- | --- |
| 图像生成 | `qwen-image-3.0-pro`、`wan2.7-image`（`qwen-image-2.0` 系列为团队版专属） | `/api/v1/services/aigc/multimodal-generation/generation` | 同步 |
| 视频生成 | `happyhorse-1.1-t2v/i2v/r2v`、`wan3.0-video` | 提交 `/api/v1/services/aigc/video-generation/video-synthesis`；查询 `/api/v1/tasks/{task_id}` | 异步轮询 |
| 语音合成 | `qwen-audio-3.0-tts-plus` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 同步 |
| 语音识别 | `qwen-audio-3.0-asr-flash` | `/api/v1/services/aigc/multimodal-generation/generation` | 同步（非实时） |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | `wss://.../api-ws/v1/realtime?model=...` | WebSocket |
| 决策模型 | `decision-model` | `/compatible-mode/v1/systemone` | 同步 |
| 视觉理解 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` | 走原生对话协议 | 直接切换模型或 Skill 代调 |

模型列表随套餐更新，以个人版/团队版概览页的模型表格为准。

## 关键参数速查

### 图像生成

- `model`（必填）、`input.messages[0].content[0].text`（图片描述，必填）、`parameters.size`（如 `1024*1024`，可选）。
- 返回图片 URL 位于 `output.choices[0].message.content[0].image`，用量字段为 `usage.image_count/width/height`。
- 详见 [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)。

### 视频生成

- `model`、`input.prompt`（必填）；`parameters.resolution`（`480P/720P/1080P`）、`parameters.ratio`（`16:9/9:16/1:1` 等）、`parameters.duration`（3–15 秒）。
- 提交任务必须携带请求头 `X-DashScope-Async: enable`；轮询任务状态直到 `SUCCEEDED`，从 `output.video_url` 下载。`task_id` 有效期 24 小时。
- 详见 [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)。

> **注意**：视频文档中参数表标注 `resolution` 默认值为 `1080P`，但示例 Slash Command 使用的是 `720P`。实际默认值以模型 API 文档为准，建议在请求中显式指定分辨率。

### 语音合成（TTS）

- `input.text`、`input.voice`（必填，如 `longanhuan_v3.6`，需与模型版本匹配）；`input.format`（`mp3/pcm/wav/opus`，默认 `mp3`）、`input.sample_rate`（默认 `22050`）。
- 返回 `output.audio.url` 与过期时间 `output.audio.expires_at`，按有效字符数计费（`usage.characters`）。
- 详见 [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)。

### 语音识别（ASR）

- `input.messages[0].content[0].input_audio.data`：公网音频 URL 或 `data:audio/{format};base64,...` Data URI。
- `parameters.format` 必填；`sample_rate`、`language_hints`（最多 4 个语言代码）可选。
- 返回 `output.text`，句子级结果含词级时间戳（`output.sentence.words`）。单次音频不超过 5 分钟。
- 详见 [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)。

### 决策模型

一次请求可并行判定多条内容，直接返回结构化 JSON，不生成自然语言文本，适合评论审核、工单分类、请求路由等高频判断场景：

- `state`：待判定内容（文本/对象/数组）；`questions`：问题表，key 自定义。
- 问题类型三种：`choice`（选项判定）、`noul`（0–1 概率）、`score`（等级打分），可在一次调用中混合。判定标准写在 `criteria` 字段中结构化传入。
- 返回 `choice`（结论）、`probabilities`（概率分布）、`confidence`（置信度），可按阈值分流（如 confidence ≥ 0.9 自动处理，否则转人工）。
- 支持图像输入：`image`（单图）或 `images`（多图），每个问题最多 4 张、每个请求最多 16 张。
- 完整示例见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

### 实时语音对话

- WebSocket 连接后发送 `session.update` 配置会话：`voice`、`instructions`、输入/输出音频格式（PCM）、`turn_detection`（server VAD）。
- 麦克风采集 16kHz PCM，播放 24kHz PCM；通过 `input_audio_buffer.append` 上行、`response.audio.delta` 下行。
- 依赖 `websockets>=15`、`sounddevice`、`certifi`，需可用麦克风和扬声器。
- 详见 [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)。

## 使用方式：通过工具扩展机制接入

通用模式是：把「调用说明 + curl/Python 脚本」保存为工具的扩展配置文件，之后用命令触发。以 Claude Code 为例，在项目根目录创建 `.claude/commands/text-to-image.md`，写入调用步骤后即可用 `/text-to-image 画一只猫` 触发。

各工具的扩展机制与配置路径：

| 工具 | 扩展机制 | 配置文件路径（以图像生成为例） |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

注意事项：

- Skill 类工具（Codex、Qwen Code、OpenClaw、Hermes Agent、Qoder）需在文件开头添加 YAML front matter（`name` + `description`）；OpenCode Agent 的 front matter 不同，使用 `description`、`mode: subagent` 和 `tools` 字段。
- 接入其他能力时替换命令名/Skill 名即可，脚本内容通用。

### 视觉理解的两种方案

对于 `glm-5.2`、`deepseek-v4-pro` 等纯文本模型，有两种方式获得图片理解能力（详见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)）：

1. **直接切换到视觉模型（推荐）**：如 `/model qwen4-max`，之后可直接引用图片路径或粘贴图片。
2. **配置 Skill/Agent 代调**：创建 `image-analyzer` Skill，front matter 中指定 `model: qwen3.7-plus`，由视觉模型代为分析图片。OpenCode 中 model 字段须写完整 provider 前缀，如 `bailian-token-plan/qwen3.7-plus`。

> **注意**：OpenCode 和 OpenClaw 默认不启用模型视觉能力，即使模型本身支持视觉也可能无法读图。需在工具配置文件中显式声明：OpenCode 添加 `modalities.input: ["text", "image"]`；OpenClaw 添加 `"input": ["text", "image"]`，且修改后必须删除模型缓存（`~/.openclaw/agents/main/agent/models.json`）并重启 gateway，否则旧配置仍生效。

## 限制与注意事项

- **URL 时效**：图像、视频、语音合成的结果 URL 均有时效，生成后应立即下载到本地。
- **异步任务**：视频生成为异步任务，需轮询 `task_id`（有效期 24 小时）；任务状态包括 `PENDING/RUNNING/SUCCEEDED/FAILED/CANCELED/UNKNOWN`。
- **计费差异**：各能力计费口径不同——图像按输出张数、语音合成按有效字符数、决策模型按 Credits、视频消耗显著高于图像和语音。实际消耗以控制台用量统计为准。
- **Key 安全**：API Key 只放在环境变量或工具配置中；脚本优先读取 `TOKEN_PLAN_API_KEY`，其次 `ANTHROPIC_AUTH_TOKEN`，不要展示或落盘。
- **实时语音**：外放时模型语音可能被麦克风回采导致打断，建议戴耳机；Agent 工具的 Bash 调用有超时限制，长对话建议独立进程运行或封装为 MCP server；首次运行需在系统设置中授予麦克风权限。
- **模型能力边界**：各模型支持的尺寸、分辨率、时长、音色、音频格式不同，以对应模型的 API 文档为准；ASR 当前仅提供非实时模型。

## 来源文档

- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)


