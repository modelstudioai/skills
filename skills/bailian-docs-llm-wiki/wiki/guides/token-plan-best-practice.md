# token plan best practice

Token Plan 的文本生成协议（OpenAI / Anthropic 兼容）只覆盖对话类模型，图像生成、视频生成、语音合成、语音识别、实时语音对话和决策模型都需要通过 Agent 工具的扩展机制（Slash Command / Skill / Agent）调用各自的原生接口。本页汇总各能力的模型、接口、关键参数与接入方式，便于在 Claude Code、Codex、Qwen Code、OpenCode 等工具中快速落地。整体接入思路与前提见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

## 前提条件

- 已订阅 Token Plan：个人版在「我的订阅」获取以 `sk-sp-` 开头的 API Key；团队版需先在「成员管理」分配席位再获取 Key。
- API Key 配置为环境变量 `$ANTHROPIC_AUTH_TOKEN`（部分脚本优先读取 `TOKEN_PLAN_API_KEY`）。Key 只放在环境变量或工具配置中，不要写入命令文件、代码仓库或日志。
- 视频生成、语音合成/识别、实时语音需要本地 Python ≥ 3.9；实时语音还需要可用的麦克风与扬声器。
- 所用工具支持 Slash Command、Skill 或 Agent 三种扩展机制之一。

## 能力与接口总览

所有 HTTP 接口统一前缀 `https://token-plan.cn-beijing.maas.aliyuncs.com`，鉴权头 `Authorization: Bearer $ANTHROPIC_AUTH_TOKEN`。

| 能力 | 代表模型 | 接口路径 | 调用模式 |
| --- | --- | --- | --- |
| 决策模型 | `decision-model` | `/compatible-mode/v1/systemone` | 同步 |
| 图像生成 | `qwen-image-3.0-pro`、`wan2.7-image(-pro)` | `/api/v1/services/aigc/multimodal-generation/generation` | 同步 |
| 视频生成 | `happyhorse-1.1-t2v/i2v/r2v`、`wan3.0-video` | 提交 `/api/v1/services/aigc/video-generation/video-synthesis`；查询 `/api/v1/tasks/{task_id}` | 异步 |
| 语音合成 | `qwen-audio-3.0-tts-plus` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 同步 |
| 语音识别 | `qwen-audio-3.0-asr-flash` | `/api/v1/services/aigc/multimodal-generation/generation` | 同步（非实时） |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | `wss://.../api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` | WebSocket |
| 视觉理解 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` | 走文本生成协议，直接切换模型 | 同步 |

> **注意**：图像生成与语音识别共用同一个 `multimodal-generation/generation` Endpoint，靠 `model` 与请求体结构区分，不要按路径判断能力类型。

模型清单会随套餐调整，实际可用范围以个人版/团队版「支持的模型」表格为准；`qwen-image-2.0-pro`、`qwen-image-2.0` 为团队版专属。

## 关键参数

### 决策模型

请求体核心字段：`model`、`state`（待判定内容，可为文本/对象/数组）、`questions`（问题表，key 自定义），可选 `image` / `images`。问题 `type` 支持三种，可在一次请求中混合并行评估：

| type | 返回 | 适用场景 |
| --- | --- | --- |
| `choice` | `choice` + `probabilities` + `confidence` | 分类、审核、路由 |
| `noul` | 0~1 的概率 | 「程度」类判断 |
| `score` | 等级加权期望 + `legend` | 分级打分 |

判定标准写在 `criteria` 中结构化传入，返回纯 JSON（无代码围栏、无分析文本），输出 token 开销小，适合高频调用。典型用法是按 `confidence` 阈值分流：≥0.9 自动执行，<0.9 转人工。完整字段与评论审核示例见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

图像输入限制：每个问题最多 4 张图，每个请求最多 16 张图；本地图片转 `data:image/png;base64,...` 传入。

### 图像生成

- `input.messages[0].content[0].text`：图片描述（必填）。
- `parameters.size`：如 `1024*1024`，不传由模型自选。
- 结果取 `output.choices[0].message.content[0].image`，用量看 `usage.image_count / width / height`。

### 视频生成

- `input.prompt` 必填；`parameters.resolution`（`480P`/`720P`/`1080P`）、`ratio`（`16:9`/`9:16`/`1:1`）、`duration`（3~15 秒）。
- 提交时必须带 `X-DashScope-Async: enable`，返回 `output.task_id`。
- 轮询任务状态：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`；成功后取 `output.video_url`。

> **注意**：[接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) 中参数表标注 `resolution` 默认 `1080P`，而示例脚本与 Slash Command 使用 `720P`。建议显式传入分辨率，不要依赖默认值。

### 语音合成

`input.text`、`input.voice`（如 `longanhuan_v3.6`）必填；`input.format` 支持 `mp3`/`pcm`/`wav`/`opus`（默认 `mp3`），`input.sample_rate` 默认 `22050`。返回 `output.audio.url` 与 `output.audio.expires_at`，计费看 `usage.characters`。音色需与模型版本匹配。

### 语音识别

- `input.messages[0].content[0].input_audio.data`：公网音频 URL 或 `data:audio/{format};base64,{data}`。
- `parameters.format` 必填；可选 `sample_rate`、`language_hints`（最多 4 个语言代码）。
- 返回 `output.text`，句子/词级时间戳在 `output.sentence.text`、`output.sentence.words`，时长计费看 `usage.duration`。

### 实时语音对话

WebSocket 建连后先发 `session.update`：`modalities: ["audio","text"]`、`voice`、`instructions`、输入/输出 `pcm`、`turn_detection.type = server_vad`（可调 `threshold`、`silence_duration_ms`）。麦克风采集 16 kHz 单声道 int16，播放 24 kHz；上行事件 `input_audio_buffer.append`，下行关注 `response.audio.delta`、`response.audio_transcript.done`、`conversation.item.input_audio_transcription.completed`。

## 使用方式

### 通用流程

1. 把 Key 写入环境变量。
2. 在工具对应路径创建扩展文件，内容为「提取参数 → 调接口 → 解析结果 → 下载/输出」的自然语言步骤（含 curl 或 Python 片段）。
3. 通过工具的触发方式调用，例如 Claude Code 的 `/text-to-image 画一只猫`、`/review-comments comments.txt`。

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

Skill 类工具需在文件开头加 YAML front matter（`name` + `description`，description 决定何时激活）；OpenCode Agent 的 front matter 不同，使用 `description`、`mode: subagent` 和 `tools` 白名单（如只开 `bash: true`）。

### 视觉理解的两种做法

- **推荐**：直接切换到原生支持视觉的模型（`/model qwen4-max` 等），随后在对话中引用图片路径或粘贴图片。
- 使用 `glm-5.2`、`deepseek-v4-pro` 等纯文本模型时，配置一个指定视觉模型的 Skill/Agent 代调，例如 Claude Code 的 `.claude/skills/image-analyzer/SKILL.md`（front matter 中 `model: qwen3.7-plus`），OpenCode 则用 `.opencode/agents/image-analyzer.md` 且 `model` 必须写成 `provider/模型名`（如 `bailian-token-plan/qwen3.7-plus`）。详见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)。

> **注意**：OpenCode 与 OpenClaw 默认不启用视觉能力，必须在配置中显式声明模态——OpenCode 用 `modalities.input: ["text","image"]`，OpenClaw 用模型定义的 `input: ["text","image"]`。OpenClaw 改完配置还需删除 `~/.openclaw/agents/main/agent/models.json` 并 `openclaw gateway restart`，否则旧缓存仍生效。

## 限制与注意事项

- **结果 URL 有时效**：图像、视频、音频 URL 生成后应立即下载；视频 `task_id` 有效期 24 小时。
- **异步与超时**：视频生成必须轮询；Agent 工具的 Bash 调用有超时上限，长时间实时语音会话建议作为独立进程运行或封装为 MCP server。
- **音频规格**：非实时语音识别单次音频不超过 5 分钟，格式与大小以官方音频规格为准；当前仅提供 `qwen-audio-3.0-asr-flash`。
- **实时语音回声**：外放时模型语音会被麦克风再次采集触发打断，建议使用耳机；首次运行需在系统设置中授予宿主应用麦克风权限。语音数据在本地客户端与 Token Plan 之间直传，不经过 Agent 工具的文本模型。
- **能力边界**：各模型支持的尺寸、分辨率、时长、宽高比、音色不同，以对应模型 API 文档为准；实时语音方案当前只处理语音输入输出。
- **计费**：各能力计费口径不同（图像按张数、语音合成按有效字符、语音识别按时长、决策模型按 Credits），视频生成消耗明显高于图像与语音合成，实际消耗以控制台「用量统计」为准。

## 来源文档

- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)


