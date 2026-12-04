# token plan best practice

Token Plan 除文本生成外还提供决策、图像生成、视频生成、语音合成、语音识别、实时语音对话等能力，但 Claude Code、Codex、OpenCode、Qwen Code 等 Agent 工具原生只处理 OpenAI/Anthropic 兼容的文本协议，无法直接调用这些能力。本页汇总各能力的接口、模型、关键参数与在 Agent 工具中的落地方式：通过 Slash Command、Skill 或 Agent 封装原生接口调用，并说明计费、时效与安全方面的限制。

## 前提与鉴权

- 已订阅 Token Plan。个人版在控制台「我的订阅（个人版）」获取以 `sk-sp-` 开头的 API Key；团队版需先在「成员管理」分配席位再获取 Key。
- Key 统一放在环境变量中：脚本优先读取 `TOKEN_PLAN_API_KEY`，其次读取 `ANTHROPIC_AUTH_TOKEN`；请求头为 `Authorization: Bearer $ANTHROPIC_AUTH_TOKEN`。
- 视频生成、语音合成、语音识别、实时语音对话的示例脚本依赖本地 Python 3.9+；实时语音还需要可用的麦克风与扬声器。

完整的接入前提与工具适配说明见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

## 能力、模型与接口

所有接口的域名均为 `https://token-plan.cn-beijing.maas.aliyuncs.com`（实时语音为 `wss://`）。

| 能力 | 代表模型 | 路径 | 调用模式 |
| --- | --- | --- | --- |
| 决策模型 | `decision-model` | `/compatible-mode/v1/systemone` | 同步，返回结构化 JSON |
| 图像生成 | `qwen-image-3.0-pro`、`qwen-image-2.0-pro`/`qwen-image-2.0`（团队版专属）、`wan2.7-image`、`wan2.7-image-pro` | `/api/v1/services/aigc/multimodal-generation/generation` | 同步 |
| 视频生成 | `happyhorse-1.1-t2v`/`-i2v`/`-r2v`、`wan3.0-video` | 提交 `/api/v1/services/aigc/video-generation/video-synthesis`；查询 `/api/v1/tasks/{task_id}` | 异步任务 |
| 语音合成 | `qwen-audio-3.0-tts-plus` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 同步，返回音频 URL |
| 语音识别 | `qwen-audio-3.0-asr-flash`（非实时） | `/api/v1/services/aigc/multimodal-generation/generation` | 同步 |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | `/api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` | WebSocket |

> **注意**：图像生成与语音识别复用同一个 `multimodal-generation/generation` Endpoint，区分靠请求体中的 `model` 与 `input` 结构，不要按路径判断能力。模型清单会随版本变化，实际可用范围以个人版/团队版「支持的模型」为准。

## 关键参数与返回字段

### 决策模型

请求体核心字段：`model`（`decision-model`）、`state`（待判定内容，可为字符串/对象/数组）、`questions`（问题表，key 自定义且不参与推理）。可选 `image`（单图，`url` 支持公网地址或 Base64 Data URL）与 `images`（多图）。

问题 `type` 三种：

- `choice`：从 `criteria` 定义的选项中选，返回 `choice`、`probabilities`、`confidence`。
- `noul`：返回 0~1 的 P(yes)。
- `score`：按等级打分，返回等级索引加权期望（可落在两级之间）与 `legend` 映射。

判定标准写在 `criteria` 中结构化传入，一次请求可混合多种类型、多个问题并行评估。返回还包含 `usage.input_tokens`、`request_id`、`latency_ms`。典型用法是按 `confidence` 阈值分流（如 ≥0.9 自动执行，<0.9 转人工），阈值写在 Command 里可随时调整。详见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

> **注意**：`confidence` 与 `probabilities` 中的最大概率并不相等（文档示例中 spam 概率 0.96、confidence 0.93）。做阈值分流时明确以哪个字段为准，不要混用。

### 图像生成

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | 图像生成模型 ID |
| `input.messages[0].content[0].text` | 是 | 图片描述 |
| `parameters.size` | 否 | 如 `1024*1024`，不传由模型自动选择 |

返回图片 URL 位于 `output.choices[0].message.content[0].image`，用量为 `usage.image_count`/`width`/`height`。

### 视频生成

提交任务需额外请求头 `X-DashScope-Async: enable`。参数：`model`、`input.prompt`（必填），`parameters.resolution`（`480P`/`720P`/`1080P`）、`parameters.ratio`（`16:9`/`9:16`/`1:1` 等）、`parameters.duration`（3~15 秒）。

提交返回 `output.task_id`、`output.task_status`；轮询 `GET /api/v1/tasks/{task_id}`，状态取值 `PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`，成功后取 `output.video_url`。

> **注意**：[接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) 的参数表标注 `resolution` 默认 `1080P`，而同页 Slash Command 示例脚本硬编码为 `720P`。以模型 API 文档的默认值为准，并在脚本中显式传值以避免歧义。

### 语音合成

`model`、`input.text`、`input.voice`（必填，如 `longanhuan_v3.6`）、`input.format`（`mp3`/`pcm`/`wav`/`opus`，默认 `mp3`）、`input.sample_rate`（默认 `22050`）。返回 `output.audio.url`、`output.audio.expires_at`、`usage.characters`。音色需与模型版本匹配，参见 [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)。

### 语音识别

`model` 固定 `qwen-audio-3.0-asr-flash`；音频通过 `input.messages[0].content[0].input_audio.data` 传入，值为公网 URL 或 `data:audio/{format};base64,{data}`；`parameters.format` 必填，可选 `parameters.sample_rate`、`parameters.language_hints`（最多 4 个语言代码）。返回 `output.text`、句子级 `output.sentence.text`/`words`（词级时间戳）、`usage.duration`（秒）。本地文件需按扩展名映射 MIME 类型后再 Base64 编码，实现见 [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)。

### 实时语音对话

WebSocket 建连后先发 `session.update`：`modalities: ["audio","text"]`、`voice`、`instructions`、`input_audio_format`/`output_audio_format` 为 `pcm`、`turn_detection` 使用 `server_vad`（`threshold`、`silence_duration_ms`）。上行事件 `input_audio_buffer.append`（Base64 PCM，采集 16 kHz 单声道），下行处理 `response.audio.delta`（播放 24 kHz）、`conversation.item.input_audio_transcription.completed`、`response.audio_transcript.delta`/`done`、`error`。

## 使用方式：在 Agent 工具中封装

### 扩展机制与配置路径

同一份指令内容保存到对应工具的路径即可复用，命令名/Skill 名按能力替换。

| 工具 | 扩展机制 | 路径示例（图像生成） |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

- Skill 类工具（Codex、Qwen Code、OpenClaw、Hermes Agent、Qoder）需在文件开头加 YAML front matter：`name` + `description`（description 中写清触发场景，便于自动激活）。
- OpenCode Agent 的 front matter 不同：`description`、`mode: subagent`、`tools`（如 `bash: true`、`write: false`、`edit: false`）；指定模型时须用配置中定义的 provider 前缀，如 `bailian-token-plan/qwen3.7-plus`。
- Claude Code Slash Command 用 `$ARGUMENTS` 接收用户输入。

### 通用封装骨架

以图像生成为例，Command 正文按以下步骤描述即可（其他能力同构）：

1. 从 `$ARGUMENTS` 提取参数（prompt、model、size 等），未指定时用默认值。
2. 用 Bash 执行 `curl`（或 Python 脚本）调用对应接口，鉴权读环境变量。
3. 从返回 JSON 的固定路径提取结果 URL 或文本。
4. 下载产物到本地（如 `generated_$(date +%Y%m%d_%H%M%S).png`）。
5. 输出文件路径或结果文本。

异步能力（视频）在第 2~3 步之间加入轮询循环：建议 10 秒间隔，命中 `SUCCEEDED` 下载，命中 `FAILED`/`CANCELED`/`UNKNOWN` 直接抛出完整响应便于排查。

### 实时语音的特殊做法

实时语音不适合写成一次性 curl，推荐把「安装依赖（`websockets>=15`、`sounddevice`、`certifi`）+ 生成 `qwen_realtime_voice.py` + 运行」的完整指令交给 Agent 工具执行，再让其保存为 Skill/Slash Command/Agent 复用。运行时 Bash 需设置较长 timeout（示例为 600000 ms）。首次运行要在系统设置中允许宿主应用访问麦克风。方案细节见 [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)。

## 为纯文本模型补视觉理解

- **方法 1（推荐）**：直接切换到原生支持视觉的模型，如 `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus`（Claude Code `/model`、OpenCode `/models`、Qwen Code `/model`），随后可直接引用图片路径或粘贴图片。
- **方法 2**：为 `glm-5.2`、`deepseek-v4-pro` 等纯文本模型配置 Skill/Agent 代调视觉模型。Claude Code 在 `.claude/skills/image-analyzer/SKILL.md` 的 front matter 中指定 `model: qwen3.7-plus`；OpenCode 在 `.opencode/agents/image-analyzer.md` 中设 `mode: subagent`、`model: bailian-token-plan/qwen3.7-plus`，通过 `@image-analyzer` 唤起。

工具侧还需显式声明视觉模态，否则即使模型支持也读不到图：

- OpenCode：模型定义中加 `modalities.input: ["text","image"]`。
- OpenClaw：`~/.openclaw/openclaw.json` 中模型加 `"input": ["text","image"]`，改完需删除模型缓存并重启（`rm ~/.openclaw/agents/main/agent/models.json` + `openclaw gateway restart`），否则旧配置仍生效。

配置示例见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)。

> **注意**：该文档的示例截图与回复文本仍引用 Coding Plan、Qwen3.5、GLM-4.7 等旧套餐/模型信息，仅用于演示输出形态，不代表当前 Token Plan 的模型清单；请以个人版/团队版「支持的模型」为准。

## 限制与注意事项

**时效与产物**

- 图像、视频、音频结果 URL 均有时效（TTS 返回 `expires_at`），生成后立即下载。
- 视频 `task_id` 有效期 24 小时，超时后无法再查询。

**输入限制**

- 决策模型图像：每个问题最多 4 张，每个请求最多 16 张。
- 语音识别：单次音频不超过 5 分钟，格式/大小以语音识别「音频规格」为准；Token Plan 当前仅提供非实时 ASR。
- 图像尺寸、视频分辨率/时长/宽高比的支持范围随模型不同，以各模型 API 文档为准。

**运行环境**

- Agent 工具的 Bash 调用有超时上限，长会话或长任务建议独立进程运行，或封装为 MCP server。
- 实时语音外放时模型语音会被麦克风回采并触发打断，建议戴耳机；当前方案只处理语音输入输出。

**计费与安全**

- 各能力计费口径不同：图像按输出图片数、TTS 按有效字符数、ASR 按音频时长、决策模型按 Credits；视频消耗显著高于图像与语音合成。实际消耗以控制台「用量统计」为准。
- API Key 只放在工具配置或环境变量中，不要写入命令文件、代码仓库或日志；脚本中不要打印 Key。

## 来源文档

- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)


