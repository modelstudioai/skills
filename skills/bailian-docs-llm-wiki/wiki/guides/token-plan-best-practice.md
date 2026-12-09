# token plan best practice

Token Plan 除文本生成外还提供图像生成、视频生成、语音合成/识别、实时语音对话和决策模型，但 Claude Code、Codex、Qwen Code 等 Agent 工具原生只处理 OpenAI/Anthropic 兼容的文本协议，无法直接调用这些能力。本文汇总各能力的接口、关键参数与接入方式：通过 Slash Command、Skill 或 Agent 扩展机制让工具代调原生接口，统一使用 `sk-sp-` 前缀的套餐 API Key 鉴权，按 Credits 计费。

## 前提条件

- 已订阅 Token Plan。个人版在控制台「我的订阅」获取以 `sk-sp-` 开头的 API Key；团队版需先在「成员管理」分配席位再获取 Key。
- 将 Key 配置为环境变量 `$ANTHROPIC_AUTH_TOKEN`（部分脚本优先读取 `TOKEN_PLAN_API_KEY`）。Key 只放在环境变量或工具配置中，不要写入命令文件、代码仓库或日志。
- 涉及 Python 脚本的能力（视频、语音识别、实时语音）需本地安装 Python 3.9+；实时语音还需可用的麦克风和扬声器。

## 支持的能力与接口

所有接口的 Base URL 为 `https://token-plan.cn-beijing.maas.aliyuncs.com`，完整清单见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

| 能力 | 代表模型 | 接口路径 | 调用方式 |
| --- | --- | --- | --- |
| 决策模型 | `decision-model` | `/compatible-mode/v1/systemone` | 同步 |
| 图像生成 | `qwen-image-3.0-pro`、`wan2.7-image`、`wan2.7-image-pro` | `/api/v1/services/aigc/multimodal-generation/generation` | 同步 |
| 视频生成 | `happyhorse-1.1-t2v/i2v/r2v`、`wan3.0-video`、`happywan` | 提交 `/api/v1/services/aigc/video-generation/video-synthesis`，查询 `/api/v1/tasks/{task_id}` | 异步任务 |
| 语音合成 | `qwen-audio-3.0-tts-plus` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 同步 |
| 语音识别 | `qwen-audio-3.0-asr-flash` | `/api/v1/services/aigc/multimodal-generation/generation` | 同步（非实时） |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | `wss://.../api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` | WebSocket |
| 视觉理解 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` | 走文本协议，切换模型即可 | — |

注意：`qwen-image-2.0-pro`、`qwen-image-2.0` 为团队版专属。各版本实际可用模型以个人版/团队版概览页为准。

## 关键参数速查

### 决策模型

请求体核心字段：`model`（固定 `decision-model`）、`state`（待判定内容，可为文本/对象/数组）、`questions`（问题表，key 自定义）。问题 `type` 支持三种，可在一次请求中混合并行评估：

- `choice`：从 `criteria` 定义的选项中选一个
- `noul`：返回 0~1 的概率 P(yes)
- `score`：按等级打分，返回加权期望

返回 `answers` 中每个问题包含 `choice`/`noul`/`score`、`probabilities`（概率分布，总和为 1）、`confidence`（置信度），可直接用阈值分流（如 confidence ≥ 0.9 自动执行，否则转人工）。支持图像输入：`image.url` 传公网地址或 Base64 Data URL，多图用 `images` 数组，每个问题最多 4 张、每个请求最多 16 张。详见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

### 图像生成

`input.messages[0].content[0].text` 传描述，`parameters.size` 指定尺寸（如 `1024*1024`，不传由模型自选）。图片 URL 在 `output.choices[0].message.content[0].image`，用量看 `usage.image_count`。

### 视频生成

HappyHorse 文生视频主要参数：`input.prompt`（必填）、`parameters.resolution`（`480P`/`720P`/`1080P`）、`ratio`（`16:9`/`9:16`/`1:1` 等）、`duration`（3~15 秒，默认 5）。

`happywan` 功能更全：通过 `input.media` 传入素材（`type` 支持 `first_frame`、`last_frame`、`reference_image`、`reference_video`、`reference_audio`），`parameters.reference_task_type` 指定任务类型（`auto`/`reference`/`edit`/`extend`），`duration` 可取 `-1`（智能时长）或 2~45 秒，`audio` 控制是否输出音频。约束：首尾帧与参考类素材不能混用；参考素材上限 50 图 + 10 视频 + 10 音频，参考视频/音频总时长各不超过 45 秒；编辑任务 `ratio` 必须 `adaptive`、`duration` 必须 `-1`。完整参数见 [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)。

> **注意**：视频文档中 Slash Command 示例默认 `resolution` 为 `720P`，而参数表标注默认值为 `1080P`。示例是命令层显式传参覆盖了 API 默认值，实际不传该参数时以 API 默认 `1080P` 为准。

### 语音合成

`input.text`（必填）、`input.voice`（必填，如 `longanhuan_v3.6`，需与模型版本匹配）、`input.format`（`mp3`/`pcm`/`wav`/`opus`，默认 `mp3`）、`input.sample_rate`（默认 `22050`）。音频 URL 在 `output.audio.url`，过期时间见 `output.audio.expires_at`，计费按 `usage.characters` 有效字符数。

### 语音识别

`input.messages[0].content[0].input_audio.data` 传音频 URL 或 `data:audio/{format};base64,...`；`parameters.format` 必填（如 `wav`、`mp3`）；可选 `sample_rate`、`language_hints`（最多 4 个语言代码）。结果在 `output.text`，词级时间戳在 `output.sentence.words`。单次音频不超过 5 分钟，详见 [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)。

### 实时语音对话

WebSocket 连接后发送 `session.update` 配置会话：`modalities: ["audio", "text"]`、`voice`（如 `longanqian`）、输入/输出音频格式 `pcm`、`turn_detection` 使用 `server_vad`。麦克风采集 16kHz、播放 24kHz，均为单声道 int16。客户端脚本与完整接入指令见 [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)。

## 使用方式

### 通用流程

1. 把 API Key 配置为环境变量。
2. 在工具对应的配置路径创建扩展文件，内容为「调用说明 + curl/Python 脚本」，让 Agent 通过 Bash 工具执行。
3. 通过工具的触发方式调用，如 Claude Code 中 `/text-to-image 画一只猫`、`/review-comments comments.txt`。

各工具的扩展机制与配置路径（以图像生成为例，其他能力替换命令名/Skill 名即可）：

| 工具 | 扩展机制 | 配置文件路径 |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

Skill 类工具（Codex、Qwen Code、OpenClaw、Hermes Agent、Qoder）需在文件开头添加 YAML front matter（`name` + `description`）；OpenCode Agent 的 front matter 格式不同（`description`、`mode: subagent`、`model` 等），且 `model` 字段须使用配置文件中定义的 provider 前缀，如 `bailian-token-plan/qwen3.7-plus`。

### 视频生成的异步模式

提交任务的请求头需额外携带 `X-DashScope-Async: enable`，返回 `output.task_id` 后轮询 `GET /api/v1/tasks/{task_id}`（建议间隔 10 秒）。状态为 `SUCCEEDED` 时从 `output.video_url` 下载；`FAILED`/`CANCELED`/`UNKNOWN` 视为失败终止。`task_id` 有效期 24 小时。

### 视觉理解的两种方案

- **推荐**：直接切换到原生支持视觉的模型（`qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus`），如 Claude Code 中 `/model qwen4-max`，之后可直接引用图片路径或粘贴图片。
- 使用 `glm-5.2`、`deepseek-v4-pro` 等纯文本模型时，配置一个指定视觉模型的 Skill/Agent（如 `image-analyzer`）代调图片理解。详见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)。

> **注意**：OpenCode 和 OpenClaw 默认不启用模型视觉能力，即使模型本身支持。OpenCode 需在模型定义中显式声明 `modalities.input: ["text", "image"]`；OpenClaw 需声明 `input: ["text", "image"]`，且修改后要删除 `~/.openclaw/agents/main/agent/models.json` 缓存并执行 `openclaw gateway restart`，否则旧配置仍生效。

## 限制和注意事项

- **URL 时效**：图像、视频、语音合成的结果 URL 均有时效，生成后立即下载到本地。
- **计费差异**：各能力计费口径不同（图像按张数、语音合成按字符数、语音识别按时长、决策模型按 Credits），视频生成消耗显著高于图像和语音合成，实际消耗以控制台「用量统计」为准。
- **安全**：API Key 仅通过环境变量传递，脚本中不要打印、落盘或写入日志。
- **实时语音**：外放时模型语音可能被麦克风回采触发打断，建议使用耳机；首次运行需在系统设置中授予终端应用麦克风权限；Agent 工具的 Bash 调用有超时限制，长时间对话应将脚本作为独立进程运行或封装为 MCP server。语音数据在本地客户端与 Token Plan 之间直连传输，不经过 Agent 工具的文本模型。
- **协议区分**：决策模型走 `/compatible-mode/v1/systemone`，图像/语音识别共用 multimodal-generation 端点（DashScope 协议），不要与文本生成的 chat completions 端点混淆。
- **模型可用性**：本文列出的模型为编写时的快照，各能力支持的模型持续更新，以个人版/团队版概览页的模型表格为准。

## 来源文档

- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)


