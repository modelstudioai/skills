# token plan best practice

Token Plan 的 API Key 除了驱动 Agent 工具的文本对话外，还可调用图像生成、视频生成、语音合成、语音识别、实时语音对话和决策模型。由于 Claude Code、Codex、OpenCode、Qwen Code 等工具原生只处理文本生成协议（OpenAI / Anthropic 兼容），这些能力需要通过 Slash Command、Skill 或 Agent 调用各自的原生接口。本页汇总各能力的模型、接口、关键参数与限制，便于开发者快速接入。

## 支持的模型与能力

| 能力 | 代表模型 | 调用方式 |
| --- | --- | --- |
| 决策模型 | `decision-model` | 同步，返回结构化 JSON |
| 图像生成 | `qwen-image-3.0-pro`、`qwen-image-2.0-pro`（团队版）、`qwen-image-2.0`（团队版）、`wan2.7-image`、`wan2.7-image-pro` | 同步 |
| 视频生成 | `happyhorse-1.1-t2v` / `-i2v` / `-r2v`、`wan3.0-video`、`happywan` | 异步任务 + 轮询 |
| 语音合成 | `qwen-audio-3.0-tts-plus` | 同步，返回音频 URL |
| 语音识别 | `qwen-audio-3.0-asr-flash`（非实时） | 同步 |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | WebSocket |
| 视觉理解 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` | 直接切换模型，或 Skill/Agent 代调 |

模型清单会随版本变化，以个人版 / 团队版「支持的模型」为准。各能力的完整接入步骤见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) 及其子文档。

## 接口与鉴权

统一域名：`https://token-plan.cn-beijing.maas.aliyuncs.com`

| 能力 | 路径 |
| --- | --- |
| 决策模型 | `POST /compatible-mode/v1/systemone` |
| 图像生成 | `POST /api/v1/services/aigc/multimodal-generation/generation` |
| 语音识别 | `POST /api/v1/services/aigc/multimodal-generation/generation` |
| 视频生成（提交） | `POST /api/v1/services/aigc/video-generation/video-synthesis` |
| 视频生成（查询） | `GET /api/v1/tasks/{task_id}` |
| 语音合成 | `POST /api/v1/services/audio/tts/SpeechSynthesizer` |
| 实时语音对话 | `wss://.../api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` |

- 鉴权头统一为 `Authorization: Bearer $ANTHROPIC_AUTH_TOKEN`，值为以 `sk-sp-` 开头的套餐 API Key。个人版在控制台「我的订阅」获取，团队版需先在「成员管理」分配席位。
- 脚本中建议按 `TOKEN_PLAN_API_KEY` → `ANTHROPIC_AUTH_TOKEN` 的顺序读取 Key。
- 视频生成提交任务时额外需要 `X-DashScope-Async: enable`。

> **注意**：图像生成与语音识别复用同一个 `multimodal-generation/generation` Endpoint，区分靠 `model` 与请求体结构（图像用 `content[].text`，语音识别用 `content[].input_audio`），不要按路径判断能力。

## 关键参数

### 决策模型

请求体核心字段：`model`（`decision-model`）、`state`（待判定内容，可为文本/对象/数组）、`questions`（问题表，key 自定义）。可选 `image`（单图）与 `images`（多图，每问题最多 4 张、每请求最多 16 张，支持公网 URL 或 Base64 Data URL）。

问题 `type` 三种：`choice`（选项判定）、`noul`（返回 0~1 概率）、`score`（等级打分）；判定标准写在 `criteria`，要求写在 `instructions`，一次请求可混合多个问题并行评估。

返回：`answers.<key>.choice` / `noul` / `score`、`probabilities`（总和为 1）、`confidence`（0~1）、`legend`、`usage.input_tokens`、`request_id`、`latency_ms`。典型用法是按 `confidence` 阈值分流（如 ≥0.9 自动执行，<0.9 转人工），详见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

### 图像生成

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | 图像模型 ID |
| `input.messages[0].content[0].text` | 是 | 图片描述 |
| `parameters.size` | 否 | 如 `1024*1024`，不传由模型自动选择 |

返回图片 URL：`output.choices[0].message.content[0].image`；用量：`usage.image_count` / `width` / `height`。

### 视频生成

HappyHorse 文生视频：`input.prompt` 必填；`parameters.resolution`（`480P`/`720P`/`1080P`）、`ratio`（`16:9`/`9:16`/`1:1` 等）、`duration`（3~15 秒）。

`happywan` 支持文生/图生/参考生视频、视频编辑与延长：

- `input.prompt` 与 `input.media` 至少传一个，prompt 最多 25000 字符。
- `input.media[].type`：`first_frame`、`last_frame`、`reference_image`、`reference_video`、`reference_audio`；首尾帧与参考类素材不可混用。
- `parameters.reference_task_type`：`auto`（默认，文生/图生必须为 `auto`）、`reference`、`edit`、`extend`。
- `ratio`：默认 `adaptive`；`edit`/`extend` 必须为 `adaptive`。
- `duration`：默认 `-1`（智能时长），或 2~45；`edit` 必须 `-1`。
- `audio`：默认 `true`。
- 参考生视频最多 50 张图、10 段视频、10 段音频，参考视频/音频总时长各不超过 45 秒，prompt 中用「图1」「视频1」「音频1」指代。

> **注意**：[接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) 中 Slash Command 示例把 `resolution` 默认写成 `720P`，而参数表标注 API 默认值为 `1080P`；`duration` 也存在「3~15 秒（HappyHorse）」与「-1 或 2~45（happywan）」两套取值。以对应模型的参数表为准，示例脚本中的默认值仅为演示配置。

### 语音合成

`input.text`、`input.voice` 必填（如 `longanhuan_v3.6`）；`input.format` 支持 `mp3`/`pcm`/`wav`/`opus`，默认 `mp3`；`input.sample_rate` 默认 `22050`。返回 `output.audio.url`、`output.audio.expires_at`、`usage.characters`。音色需与模型版本匹配。

### 语音识别

`model` 固定 `qwen-audio-3.0-asr-flash`；音频通过 `input.messages[0].content[0].input_audio.data` 传入，可为公网 URL 或 `data:audio/{format};base64,...`；`parameters.format` 必填，`sample_rate`、`language_hints`（最多 4 个语言代码）可选。返回 `output.text`、句子级 `output.sentence.text` / `words`（词级时间戳）、`usage.duration`。

### 实时语音对话

WebSocket 连接后发送 `session.update`，关键项：`modalities: ["audio","text"]`、`voice`、`input_audio_format`/`output_audio_format` 为 `pcm`、`turn_detection`（`server_vad`，`threshold`、`silence_duration_ms`）。上行 16 kHz 单声道 PCM（`input_audio_buffer.append`），下行 24 kHz PCM（`response.audio.delta`）。

## 使用方式

### 通用流程

1. 订阅 Token Plan 并获取 `sk-sp-` Key，配置为环境变量 `ANTHROPIC_AUTH_TOKEN`（或 `TOKEN_PLAN_API_KEY`）。
2. 按工具的扩展机制创建配置文件，把「调用接口 → 解析返回 → 下载产物」的步骤写入其中。
3. 在工具中触发命令，例如 `/text-to-image 画一只猫`、`/text-to-video 一只白色的猫在阳台上晒太阳`、`/text-to-speech 你好，欢迎使用百炼`、`/speech-to-text ./meeting.wav`、`/review-comments comments.txt`。
4. 需要 Python 的能力（视频、语音识别、实时语音）要求本地 Python 3.9+，依赖分别为 `requests`、`websockets>=15 sounddevice certifi`。

### 工具配置路径

以图像生成为例，接入其他能力时替换命令名与 Skill 名即可：

| 工具 | 扩展机制 | 配置文件路径 |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

Skill 类工具（Codex、Qwen Code、OpenClaw、Hermes Agent、Qoder）需在文件开头添加 `name` / `description` 的 YAML front matter；OpenCode Agent 的 front matter 使用 `description`、`mode: subagent`、`model`、`tools` 等字段，格式与 Skill 不同。

### 视觉理解的两种做法

- **方法 1（推荐）**：直接切换到具备视觉能力的模型，如 Claude Code `/model qwen4-max`、OpenCode `/models`、Qwen Code `/model`，随后在对话中引用图片路径或粘贴图片。
- **方法 2**：为 `glm-5.2`、`deepseek-v4-pro` 等纯文本模型配置代调 Skill/Agent。Claude Code 在 `.claude/skills/image-analyzer/SKILL.md` 中通过 front matter 指定 `model: qwen3.7-plus`；OpenCode 在 `.opencode/agents/image-analyzer.md` 中设置 `mode: subagent` 与 `model: bailian-token-plan/qwen3.7-plus`（必须带 provider 前缀），用 `@image-analyzer` 唤起。配置细节见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)。

若视觉模型在 OpenCode 中读不到图片，需在模型定义中显式声明 `modalities.input: ["text","image"]`；OpenClaw 则需 `"input": ["text","image"]`，并在改配置后删除 `~/.openclaw/agents/main/agent/models.json` 并 `openclaw gateway restart`，否则旧缓存仍生效。

## 限制与注意事项

- **异步与时效**：视频生成为异步任务，`task_id` 有效期 24 小时，状态含 `PENDING`/`RUNNING`/`SUCCEEDED`/`FAILED`/`CANCELED`/`UNKNOWN`；图像、音频、视频的结果 URL 均有时效，生成后立即下载。
- **音频规格**：非实时语音识别单次音频不超过 5 分钟，格式与大小以官方音频规格为准；Token Plan 当前仅提供非实时 ASR 模型。
- **实时语音**：外放时模型语音可能被麦克风回采触发打断，建议戴耳机；首次运行需授权终端应用访问麦克风；Agent 的 Bash 调用有超时限制，长会话应作为独立进程运行或封装为 MCP server；当前方案只处理语音输入输出。
- **计费**：各能力计费口径不同（图像按输出张数、语音合成按有效字符数、决策模型按 Credits），视频消耗高于图像与语音合成，实际以控制台「用量统计」为准。
- **安全**：API Key 只放在工具配置或环境变量中，不要写入命令文件、代码仓库或日志；脚本中不要打印 Key。

> **注意**：部分文档示例中的截图描述仍引用早期版本信息（如「Coding Plan 已支持 Qwen3.5」），与当前 `qwen4-max`、`qwen3.7-plus` 等模型清单不一致，属示例输出而非能力说明；模型支持范围一律以个人版/团队版「支持的模型」表格为准。

> **注意**：各能力文档的「前提」多写为「工具支持 Slash Command」，但 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) 已列出 Skill / Agent 类工具的配置路径。非 Claude Code 用户按对应扩展机制保存同样内容即可，无需工具原生支持 Slash Command。

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)


