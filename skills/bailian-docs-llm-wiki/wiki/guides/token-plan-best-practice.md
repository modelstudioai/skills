# token plan best practice

Token Plan 的 Agent 工具（Claude Code、Codex、OpenCode 等）原生只处理文本生成协议，图像生成、视频生成、语音合成/识别、实时语音对话和决策模型需要通过 Slash Command、Skill 或 Agent 调用各自的原生接口。本文汇总各能力的支持模型、接口地址、关键参数与限制，便于开发者快速完成接入。完整的扩展机制说明见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

## 支持的模型与能力

| 能力 | 代表模型 | 调用方式 |
| --- | --- | --- |
| 决策模型 | `decision-model` | 同步 HTTP，返回结构化判定 |
| 图像生成 | `qwen-image-3.0-pro`、`qwen-image-2.0-pro`、`qwen-image-2.0`（团队版专属）、`wan2.7-image`、`wan2.7-image-pro` | 同步 HTTP |
| 视频生成 | `happyhorse-1.1-t2v/i2v/r2v`、`wan3.0-video`、`happywan` | 异步任务 + 轮询 |
| 语音合成 | `qwen-audio-3.0-tts-plus` | 同步 HTTP，返回音频 URL |
| 语音识别 | `qwen-audio-3.0-asr-flash`（非实时） | 同步 HTTP |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | WebSocket |
| 视觉理解 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` 原生支持；纯文本模型可通过 Skill/Agent 代调 | 切换模型或配置扩展 |

实际可用模型以个人版/团队版控制台的支持列表为准。

## 前提条件

- 已订阅 Token Plan：个人版在「我的订阅」获取以 `sk-sp-` 开头的 API Key；团队版在「成员管理」分配席位后获取。
- API Key 配置为环境变量 `$ANTHROPIC_AUTH_TOKEN`（部分脚本优先读取 `TOKEN_PLAN_API_KEY`）。Key 只在工具配置或环境变量中使用，不要写入命令文件、代码仓库或日志。
- 视频生成、语音识别、语音合成、实时语音对话需要本地 Python 3.9+；实时语音对话还需要可用的麦克风和扬声器。

## 接口总览

所有接口的 Base URL 为 `https://token-plan.cn-beijing.maas.aliyuncs.com`，鉴权统一使用 `Authorization: Bearer $ANTHROPIC_AUTH_TOKEN`。

| 能力 | Endpoint |
| --- | --- |
| 决策模型 | `/compatible-mode/v1/systemone` |
| 图像生成 / 语音识别 | `/api/v1/services/aigc/multimodal-generation/generation` |
| 视频生成（提交） | `/api/v1/services/aigc/video-generation/video-synthesis`，需附加请求头 `X-DashScope-Async: enable` |
| 视频生成（查询） | `GET /api/v1/tasks/{task_id}` |
| 语音合成 | `/api/v1/services/audio/tts/SpeechSynthesizer` |
| 实时语音对话 | `wss://.../api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` |

## 关键参数与使用方式

### 决策模型

通过 `state`（待判定内容）+ `questions`（类型化问题表）一次请求并行判定多条内容，直接返回 JSON，不生成自然语言文本。问题类型支持 `choice`（选项分类）、`noul`（0~1 概率）、`score`（等级打分），可在一次调用中混合使用。返回的 `choice`、`probabilities`、`confidence` 三个字段分别用于分支决策、展示排序和阈值分流（如 confidence ≥ 0.9 自动处理，否则转人工）。支持图像输入：单图用 `image`，多图用 `images`，每个问题最多 4 张、每个请求最多 16 张。典型场景（评论审核）的完整示例见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

### 图像生成

请求体核心字段：`model`、`input.messages[0].content[0].text`（图片描述）、`parameters.size`（如 `1024*1024`，可选）。图片 URL 从 `output.choices[0].message.content[0].image` 提取，有时效，生成后及时下载。详见 [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)。

### 视频生成

提交任务后返回 `output.task_id`，轮询查询接口直到 `task_status` 为 `SUCCEEDED`，从 `output.video_url` 下载。HappyHorse 文生视频主要参数：`resolution`（480P/720P/1080P）、`ratio`（16:9、9:16、1:1 等）、`duration`（3~15 秒）。`happywan` 额外支持 `input.media` 传入首帧/尾帧/参考素材，并通过 `parameters.reference_task_type` 指定 `auto`/`reference`/`edit`/`extend`；注意 `first_frame`/`last_frame` 与参考类素材不能混用，参考生视频最多 50 张图、10 段视频、10 段音频。完整参数与轮询脚本见 [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)。

> **注意**：HappyHorse 的 `resolution` 默认值在文档中不一致——Slash Command 示例默认 `720P`，而请求参数表标注默认 `1080P`。建议显式传入分辨率，避免依赖默认值。

### 语音合成

必填 `input.text` 和 `input.voice`（如 `longanhuan_v3.6`），可选 `format`（mp3/pcm/wav/opus，默认 mp3）和 `sample_rate`（默认 22050）。音频 URL 位于 `output.audio.url`，过期时间见 `output.audio.expires_at`。音色需与模型版本匹配，详见 [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)。

### 语音识别

音频通过 `input.messages[0].content[0].input_audio.data` 传入，支持公网 URL 或 `data:audio/{format};base64,...` Data URI；`parameters.format` 必填，可选 `language_hints`（最多 4 个语言代码）。识别文本在 `output.text`，词级时间戳在 `output.sentence.words`。单次音频不超过 5 分钟，详见 [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)。

### 实时语音对话

WebSocket 连接后发送 `session.update` 配置会话（`voice`、`instructions`、`turn_detection` 等），麦克风采集 16kHz PCM 上行、24kHz PCM 下行播放。让 Agent 工具自动生成并运行客户端脚本即可，无需手写代码，完整脚本见 [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)。

### 视觉理解

两种方案：

1. **直接切换视觉模型（推荐）**：`/model qwen4-max` 等，之后可直接引用、拖拽或粘贴图片。
2. **Skill/Agent 代调**：为 `glm-5.2`、`deepseek-v4-pro` 等纯文本模型配置一个指定视觉模型的 Skill（Claude Code）或 subagent（OpenCode），由视觉模型代为分析图片。

配置示例见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)。

> **注意**：OpenCode 和 OpenClaw 默认不启用视觉能力，即使切换到视觉模型也无法理解图片。需在配置文件中显式声明：OpenCode 添加 `modalities.input: ["text", "image"]`；OpenClaw 添加 `"input": ["text", "image"]`，且修改后必须删除模型缓存（`~/.openclaw/agents/main/agent/models.json`）并重启 gateway 才能生效。

## 工具配置路径

各工具的扩展机制不同，将同一份指令内容保存到对应路径即可：

| 工具 | 扩展机制 | 路径示例（图像生成） |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

Skill 类工具（Codex、Qwen Code、OpenClaw、Hermes Agent、Qoder）需要在配置文件开头添加 YAML front matter（`name`、`description`）；OpenCode Agent 的 front matter 格式不同（`description`、`mode`、`model`、`tools`）。

## 限制与注意事项

- **URL 时效**：图像、视频、音频的生成结果 URL 均有时效，生成后立即下载到本地。
- **异步任务**：视频生成为异步任务，`task_id` 有效期 24 小时；任务状态包括 `PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`。
- **计费差异**：各能力计费口径不同（决策模型按 Credits、图像按输出张数、语音合成按有效字符数、语音识别按音频时长），视频生成消耗高于图像和语音合成，实际以控制台用量统计为准。
- **实时语音**：外放时模型语音可能被麦克风再次采集触发打断，建议使用耳机；首次运行需授权应用访问麦克风。Agent 工具的 Bash 调用有超时限制，长时间对话建议独立进程运行或封装为 MCP server。
- **语音识别**：当前仅提供非实时模型，单次音频 ≤ 5 分钟，格式和大小限制以音频规格文档为准。
- **安全**：API Key 不要展示、写入文件或日志；脚本中优先读取环境变量。

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)


