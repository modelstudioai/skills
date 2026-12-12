# token plan best practice

Token Plan 的 Agent 工具（Claude Code、Codex、OpenCode、Qwen Code 等）原生只处理文本生成协议（OpenAI 兼容或 Anthropic 兼容），图像生成、视频生成、语音合成、语音识别、实时语音对话和决策模型都不在这套协议内。本页汇总这些能力的接入方式：通过 Slash Command、Skill 或 Agent 调用 Token Plan 原生接口，并给出模型清单、接口地址、关键参数与限制。整体思路见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

## 扩展机制与接口总览

| 能力 | 调用方式 | 接口 |
| --- | --- | --- |
| 决策模型 | 同步 | `POST /compatible-mode/v1/systemone` |
| 图像生成 | 同步 | `POST /api/v1/services/aigc/multimodal-generation/generation` |
| 视频生成（提交） | 异步 | `POST /api/v1/services/aigc/video-generation/video-synthesis` |
| 视频生成（查询） | 轮询 | `GET /api/v1/tasks/{task_id}` |
| 语音合成 | 同步 | `POST /api/v1/services/audio/tts/SpeechSynthesizer` |
| 语音识别 | 同步 | `POST /api/v1/services/aigc/multimodal-generation/generation` |
| 实时语音对话 | WebSocket | `wss://token-plan.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` |

除 WebSocket 外，Base URL 均为 `https://token-plan.cn-beijing.maas.aliyuncs.com`。图像生成与语音识别复用同一个 multimodal-generation 端点，靠 `model` 和请求体结构区分。

## 支持的模型

| 能力 | 模型 | 说明 |
| --- | --- | --- |
| 决策 | `decision-model` | 结构化判定，返回 choice/probabilities/confidence |
| 图像生成 | `qwen-image-3.0-pro` | 文生图 + 图生图 |
| 图像生成 | `qwen-image-2.0-pro`、`qwen-image-2.0` | 团队版专属 |
| 图像生成 | `wan2.7-image`、`wan2.7-image-pro` | 万相图像生成 |
| 视频生成 | `happyhorse-1.1-t2v` / `-i2v` / `-r2v` | 文生 / 首帧图生 / 参考生视频 |
| 视频生成 | `wan3.0-video` | 全能视频生成 |
| 视频生成 | `happywan` | 文生、图生、参考生、视频编辑、视频延长 |
| 语音合成 | `qwen-audio-3.0-tts-plus` | 非实时 TTS |
| 语音识别 | `qwen-audio-3.0-asr-flash` | 非实时 ASR |
| 实时语音 | `qwen-audio-3.0-realtime-plus` | 双向语音对话 |
| 视觉理解 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` | 原生支持图片输入 |

> **注意**：以上为各接入文档撰写时的快照，实际可用模型（含团队版专属模型）以个人版 / 团队版「支持的模型」表格为准，不要硬编码模型清单。

## 前提与鉴权

- 已订阅 Token Plan。个人版在控制台「我的订阅（个人版）」获取以 `sk-sp-` 开头的 API Key；团队版需先在「成员管理」分配席位再获取 Key。
- Key 配置为环境变量：脚本优先读取 `TOKEN_PLAN_API_KEY`，其次 `ANTHROPIC_AUTH_TOKEN`；请求头统一为 `Authorization: Bearer $ANTHROPIC_AUTH_TOKEN`。
- 视频生成、语音合成、语音识别、实时语音需要本地 Python 3.9+；实时语音还需要可用的麦克风和扬声器。
- 使用的工具需支持 Slash Command / Skill / Agent 之一。

## 使用方式

### 工具配置路径

同一份指令内容，按工具的扩展机制落到不同路径即可（下表以图像生成 `text-to-image` 为例，接入其他能力时替换命令名 / Skill 名）：

| 工具 | 扩展机制 | 配置文件路径 |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

Skill 类工具（Codex、Qwen Code、OpenClaw、Hermes Agent、Qoder）需在文件开头补 YAML front matter（`name` + `description`，description 中写明触发场景）；OpenCode Agent 的 front matter 使用 `description` / `mode: subagent` / `model` / `tools` 字段，且 `model` 必须写成配置中定义的 `provider/model`，例如 `bailian-token-plan/qwen3.7-plus`。

### 图像生成

命令文件描述「提取 prompt / model / size → curl 调用 → 取 URL → 下载」四步，核心请求：

```bash
curl -s -X POST "https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $ANTHROPIC_AUTH_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen-image-3.0-pro",
    "input": {"messages": [{"role": "user", "content": [{"text": "<prompt>"}]}]},
    "parameters": {"size": "1024*1024"}
  }'
```

- 必选：`model`、`input.messages[0].content[0].text`；可选：`parameters.size`（不传由模型自动选择）。
- 图片 URL：`output.choices[0].message.content[0].image`；用量：`usage.image_count` / `width` / `height`。
- 触发：`/text-to-image 画一只猫`，指定模型写 `/text-to-image 用 wan2.7-image 画一只猫`。

完整步骤见 [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)。

### 视频生成

提交任务时必须额外带 `X-DashScope-Async: enable`，返回 `output.task_id`，随后轮询 `GET /api/v1/tasks/{task_id}`，`task_status` 为 `SUCCEEDED` 时取 `output.video_url` 下载。状态集合：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`，建议轮询间隔 10 秒。

HappyHorse 文生视频主要参数：`input.prompt`（必选）、`parameters.resolution`（`480P`/`720P`/`1080P`）、`parameters.ratio`（`16:9`/`9:16`/`1:1` 等）、`parameters.duration`（3–15 秒）。

> **注意**：[接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) 中 Slash Command 示例默认 `720P`，而请求参数表标注 API 默认 `1080P`。二者不一致：示例是命令层的保守默认值，直接调 API 不传 `resolution` 时按 `1080P` 处理，对 Credits 敏感时请显式指定分辨率。

`happywan` 通过 `input.media`（元素含 `type` + `url`）传素材，`parameters.reference_task_type` 指定任务类型：

- `type` 取值：`first_frame`、`last_frame`、`reference_image`、`reference_video`、`reference_audio`；首尾帧与参考类素材**不能混用**。
- `reference_task_type`：`auto`（默认，文生 / 图生视频必须为 `auto`）、`reference`、`edit`、`extend`。
- `duration` 默认 `-1`（智能时长），可取 `-1` 或 2–45；`edit` 必须 `-1`。`ratio` 默认 `adaptive`，`edit` / `extend` 必须 `adaptive`。
- `prompt` 与 `input.media` 至少传一个，prompt 最多 25000 字符，用「图1」「视频1」「音频1」指代素材。
- 参考生视频最多 50 张图、10 段视频、10 段音频，参考视频与音频总时长各不超过 45 秒。

### 语音合成

请求体：`model` + `input.text`（必选）+ `input.voice`（必选，如 `longanhuan_v3.6`）+ `input.format`（`mp3`/`pcm`/`wav`/`opus`，默认 `mp3`）+ `input.sample_rate`（默认 `22050`）。

返回 `output.audio.url`、`output.audio.expires_at`、`usage.characters`。音色必须与模型版本匹配，可用音色以 Qwen-Audio-TTS 音色列表为准。触发示例：`/text-to-speech 用 longanlingxin 说：你好`。

### 语音识别

请求体走 DashScope 多模态协议：

```json
{
  "model": "qwen-audio-3.0-asr-flash",
  "input": {"messages": [{"role": "user", "content": [
    {"type": "input_audio", "input_audio": {"data": "<URL 或 data:audio/wav;base64,...>"}}
  ]}]},
  "parameters": {"format": "wav"}
}
```

- `parameters.format` 必填；可选 `sample_rate`（如 `16000`）、`language_hints`（最多 4 个，如 `["zh"]`）。
- 本地文件需转 Base64 Data URI，MIME 按扩展名映射（`m4a` → `audio/mp4`，`mp3` → `audio/mpeg` 等）。
- 返回 `output.text`；句级 / 词级时间戳在 `output.sentence.text`、`output.sentence.words`；`usage.duration` 为音频秒数。
- 单次音频不超过 5 分钟，格式与大小以语音识别「音频规格」为准。

### 实时语音对话

与前几类不同，实时语音是让 Agent 工具**生成并运行一个本地 Python 客户端**（`qwen_realtime_voice.py`），而不是逐次调用 HTTP：

- 依赖：`pip install "websockets>=15" sounddevice certifi`。
- 连接 `wss://.../api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus`，鉴权走 `Authorization` 请求头。
- 建连后先发 `session.update`：`modalities: ["audio","text"]`、`voice`、`input_audio_format`/`output_audio_format` 为 `pcm`、`turn_detection` 使用 `server_vad`（`threshold` 0.5、`silence_duration_ms` 600）。
- 上行 `input_audio_buffer.append`（16 kHz、单声道、int16、blocksize 1600）；下行处理 `response.audio.delta`（24 kHz 播放）、`response.audio_transcript.delta/done`、`conversation.item.input_audio_transcription.completed`、`error`。
- 语音数据在本地客户端与 Token Plan 之间直连传输，不经过 Agent 工具的文本模型。

完整脚本见 [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)。

### 决策模型

决策模型不生成自然语言，直接返回结构化判定，适合评论审核、工单分类、请求路由等高频判断。相比让对话模型输出 JSON：判定标准写在 `criteria` 里而非长 prompt，返回无代码围栏、无多余分析文字，输出 token 开销小。

请求体字段：

| 字段 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | `decision-model` |
| `state` | 是 | 待判定内容，String / Object / Array |
| `questions` | 是 | 问题表，key 自定义（不参与推理），value 为问题对象 |
| `image` | 否 | 单图，`url` 支持公网地址或 Base64 Data URL |
| `images` | 否 | 多图，每问题最多 4 张，每请求最多 16 张 |

问题对象的 `type` 支持 `choice`（选项中选择）、`noul`（返回 0–1 概率）、`score`（等级打分），一次调用可混合多个问题并行评估；`instructions` 写判定要求，`criteria` 写选项或等级定义。

返回 `answers.<key>`：`choice`（分支依据）、`probabilities`（各选项概率，和为 1）、`confidence`（判定把握，用于阈值分流）、`noul` / `score` / `legend`（对应类型），另有 `usage.input_tokens`、`request_id`、`latency_ms`。

典型分流策略：`confidence >= 0.9` 自动执行，`< 0.9` 转人工。阈值写在命令文件里，调高更保守、调低更自动；边界样本靠 `criteria` 描述清楚来减少人工量。注意判定看内容性质而非语气——批评、质疑、报错反馈应在 `criteria` 中明确归为正常讨论。完整评论审核示例见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

### 视觉理解

两条路径，优先第一条：

1. **直接切换视觉模型**（推荐）：`qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` 原生支持图片输入。Claude Code 用 `/model qwen4-max`，OpenCode 用 `/models` 搜索选择，Qwen Code 用 `/model` 选择，之后直接引用图片路径或拖拽 / 粘贴图片。
2. **给纯文本模型加 Skill / Agent**：使用 `glm-5.2`、`deepseek-v4-pro` 等模型时，配置一个指定视觉模型的子技能代调。Claude Code 在 `.claude/skills/image-analyzer/SKILL.md` 的 front matter 中写 `model: qwen3.7-plus`；OpenCode 在 `.opencode/agents/image-analyzer.md` 中写 `mode: subagent`、`model: bailian-token-plan/qwen3.7-plus`，用 `@image-analyzer` 唤起。

常见坑（详见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)）：

- OpenCode 默认不启用视觉，需在模型定义中显式声明 `modalities.input: ["text","image"]`。
- OpenClaw 依赖模型定义中的 `"input": ["text","image"]`；改完配置必须清缓存并重启，否则旧配置仍生效：`rm ~/.openclaw/agents/main/agent/models.json && openclaw gateway restart`。

## 限制与注意事项

**结果与时效**

- 图像 / 音频 / 视频 URL 均有时效（TTS 返回 `output.audio.expires_at`），生成后立即下载到本地。
- 视频为异步任务，`task_id` 有效期 24 小时，超时后无法再查询。

**输入约束**

- 决策模型：每问题最多 4 张图，每请求最多 16 张图。
- 语音识别：单次音频 ≤ 5 分钟，Token Plan 当前仅提供非实时模型 `qwen-audio-3.0-asr-flash`。
- `happywan`：首尾帧与参考素材不可混用；`edit` 任务 `duration` 必须 `-1`、`ratio` 必须 `adaptive`。
- 各模型支持的尺寸、分辨率、时长、宽高比、音色以对应模型 API 文档为准。

**运行环境**

- Agent 工具的 Bash 调用有超时限制，长时间实时语音对话建议把脚本作为独立进程运行，或封装为 MCP server。
- 首次运行实时语音需在系统设置中允许宿主应用（Terminal 等）访问麦克风；建议戴耳机，避免扬声器回采触发模型打断。
- 实时语音方案当前只处理语音输入输出。

**计费与安全**

- 各能力计费口径不同：图像按输出图片数量、TTS 按有效字符数、ASR 按音频时长、决策模型按 Credits；视频生成消耗显著高于图像和语音合成。实际消耗以控制台「用量统计」为准。
- API Key 只放在工具配置或环境变量中，不要写入命令文件、代码仓库或日志；脚本中不要打印 Key。

> **注意**：[接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) 作为索引页已标注决策模型上线，早期版本的「接入概览」能力列表可能未同步；另外 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) 的示例截图内容提及 Coding Plan / Qwen3.5 等旧套餐与模型名，仅为演示输出，不代表当前套餐权益，请以控制台订阅页和模型表格为准。

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)


