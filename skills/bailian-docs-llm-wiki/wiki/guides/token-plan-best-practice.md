# token plan best practice

Token Plan 的 Agent 工具（Claude Code、Codex、Qwen Code、OpenCode 等）原生只处理文本生成协议，图像生成、视频生成、语音合成/识别、实时语音对话和决策模型需要通过 Slash Command、Skill 或 Agent 调用各自的原生接口。本文汇总各能力的支持模型、接口地址、关键参数与接入方式，并列出计费与安全方面的注意事项。完整的扩展机制说明见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)。

## 前提条件

- 已订阅 Token Plan：个人版在控制台「我的订阅」获取以 `sk-sp-` 开头的 API Key；团队版需先在「成员管理」分配席位后获取。
- API Key 配置为环境变量 `$ANTHROPIC_AUTH_TOKEN`（部分脚本优先读取 `TOKEN_PLAN_API_KEY`）。
- 语音合成、语音识别、视频生成、实时语音对话需要本地安装 Python 3.9+；实时语音对话还需要可用的麦克风和扬声器。

## 支持的能力与模型

| 能力 | 模型 | 调用方式 | 接口路径（Base URL 见下） |
| --- | --- | --- | --- |
| 决策模型 | `decision-model` | 同步 | `/compatible-mode/v1/systemone` |
| 图像生成 | `qwen-image-3.0-pro`、`qwen-image-2.0-pro`*、`qwen-image-2.0`*、`wan2.7-image`、`wan2.7-image-pro` | 同步 | `/api/v1/services/aigc/multimodal-generation/generation` |
| 视频生成 | `happyhorse-1.1-t2v/i2v/r2v`、`wan3.0-video`、`happywan` | 异步任务 | 提交 `/api/v1/services/aigc/video-generation/video-synthesis`；查询 `/api/v1/tasks/{task_id}` |
| 语音合成 | `qwen-audio-3.0-tts-plus` | 同步 | `/api/v1/services/audio/tts/SpeechSynthesizer` |
| 语音识别 | `qwen-audio-3.0-asr-flash`（非实时） | 同步 | `/api/v1/services/aigc/multimodal-generation/generation` |
| 实时语音对话 | `qwen-audio-3.0-realtime-plus` | WebSocket | `wss://.../api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus` |
| 视觉理解 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` | 切换模型或 Skill 代调 | 走文本生成协议 |

\* 团队版专属。HTTP Base URL 统一为 `https://token-plan.cn-beijing.maas.aliyuncs.com`。实际可用模型以个人版/团队版支持的模型列表为准。

> **注意**：[接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) 目录页标注"决策模型已上线"，早期版本的接入文档可能未包含该能力，请以最新文档为准。

## 关键参数速查

### 决策模型

请求体核心字段：`model`（固定 `decision-model`）、`state`（待判定内容，支持文本/对象/数组）、`questions`（问题表，key 自定义）。问题 `type` 支持三种：

- `choice`：从 `criteria` 定义的选项中选一个
- `noul`：返回 0~1 的概率
- `score`：按等级打分，返回加权期望

返回 `answers` 中每个问题包含 `choice`/`noul`/`score`、`probabilities`（概率分布，总和为 1）、`confidence`（置信度），可直接按阈值分流（如 confidence ≥ 0.9 自动执行，否则转人工）。支持图像输入：`image` 单图、`images` 多图，每个问题最多 4 张、每个请求最多 16 张。详见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

### 图像生成

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `model` | 是 | 模型 ID，默认建议 `qwen-image-3.0-pro` |
| `input.messages[0].content[0].text` | 是 | 图片描述 |
| `parameters.size` | 否 | 如 `1024*1024`，不指定时由模型选择 |

图片 URL 位于 `output.choices[0].message.content[0].image`，用量字段为 `usage.image_count`。

### 视频生成

提交任务时需额外携带请求头 `X-DashScope-Async: enable`。HappyHorse 文生视频主要参数：`input.prompt`（必填）、`parameters.resolution`（`480P`/`720P`/`1080P`）、`ratio`（`16:9`/`9:16`/`1:1` 等）、`duration`（3~15 秒）。

`happywan` 通过 `input.media` 传入素材（`first_frame`/`last_frame`/`reference_image`/`reference_video`/`reference_audio`），`parameters.reference_task_type` 指定任务类型（`auto`/`reference`/`edit`/`extend`），时长支持 `-1`（智能）或 2~45 秒。首尾帧素材与参考类素材不能混用；参考生视频最多 50 张图、10 段视频、10 段音频，参考视频/音频总时长各不超过 45 秒。详见 [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)。

> **注意**：视频文档中 Slash Command 示例将分辨率默认值设为 `720P`，而参数表标注模型默认值为 `1080P`，两者不一致。实际生效值取决于请求是否显式传参，编写命令时建议明确指定分辨率。

### 语音合成

`input.text`（必填）、`input.voice`（必填，如 `longanhuan_v3.6`，需与模型版本匹配）、`input.format`（`mp3`/`pcm`/`wav`/`opus`，默认 `mp3`）、`input.sample_rate`（默认 `22050`）。音频 URL 位于 `output.audio.url`，过期时间见 `output.audio.expires_at`，计费按 `usage.characters` 有效字符数。

### 语音识别

音频通过 `input.messages[0].content[0].input_audio.data` 传入，支持公网 URL 或 `data:audio/{format};base64,...` Data URI；`parameters.format` 必填，可选 `sample_rate`、`language_hints`（最多 4 个语言代码）。识别文本位于 `output.text`，词级时间戳见 `output.sentence.words`。单次音频不超过 5 分钟。

### 实时语音对话

WebSocket 连接后发送 `session.update` 配置会话：`modalities: ["audio", "text"]`、`voice`（如 `longanqian`）、输入/输出音频格式 `pcm`、`turn_detection`（server VAD，可配 `threshold` 和 `silence_duration_ms`）。麦克风采集 16kHz、播放 24kHz，均为单声道 int16。语音数据在本地客户端与 Token Plan 之间直连传输，不经过 Agent 工具的文本模型。

## 使用方式

### 通用接入模式

所有能力的接入流程一致：把调用逻辑（curl 或 Python 脚本）写入工具的扩展配置文件，Agent 触发后执行命令、解析返回 JSON、下载产物。各工具的扩展机制与路径：

| 工具 | 扩展机制 | 配置文件路径（以图像生成为例） |
| --- | --- | --- |
| Claude Code | Slash Command | `.claude/commands/text-to-image.md` |
| Codex | Skill | `~/.codex/skills/token-plan-image/SKILL.md` |
| Qwen Code | Skill | `~/.qwen/skills/text-to-image/SKILL.md` |
| OpenCode | Agent | `.opencode/agents/text-to-image.md` |
| OpenClaw | Skill | `~/.openclaw/workspace/skills/token-plan-image/SKILL.md` |
| Hermes Agent | Skill | `~/.hermes/skills/media/text-to-image/SKILL.md` |
| Qoder | Skill | `~/.qoder/skills/text-to-image/SKILL.md` |

Skill 类工具需在文件开头添加 YAML front matter（`name` + `description`）；OpenCode Agent 的 front matter 使用 `description`、`mode: subagent`、`model` 等字段，且 `model` 必须写成配置文件中定义的 `provider/模型名` 形式（如 `bailian-token-plan/qwen3.7-plus`）。

### 最小示例：图像生成

```bash
curl -s -X POST "https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $ANTHROPIC_AUTH_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen-image-3.0-pro",
    "input": {"messages": [{"role": "user", "content": [{"text": "画一只猫"}]}]},
    "parameters": {"size": "1024*1024"}
  }'
```

从返回中提取图片 URL 后用 curl 下载到本地。完整 Slash Command 模板见 [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)。

### 异步任务：视频生成

提交后拿到 `output.task_id`，轮询 `GET /api/v1/tasks/{task_id}`（建议间隔 10 秒），状态为 `SUCCEEDED` 时从 `output.video_url` 下载；`FAILED`/`CANCELED`/`UNKNOWN` 视为终止。`task_id` 有效期 24 小时。

### 视觉理解

两种方案（详见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)）：

1. **直接切换视觉模型（推荐）**：`/model qwen4-max` 等，之后可直接引用、拖拽或粘贴图片。
2. **Skill/Agent 代调**：主模型为 `glm-5.2`、`deepseek-v4-pro` 等纯文本模型时，配置一个指定视觉模型的 Skill（Claude Code 放 `.claude/skills/image-analyzer/SKILL.md`）或 subagent（OpenCode 放 `.opencode/agents/image-analyzer.md`），由视觉模型分析图片后返回文字描述。

> **注意**：OpenCode 和 OpenClaw 默认不启用模型视觉能力，即使切换到视觉模型也无法理解图片。需在配置文件的模型定义中显式声明 `modalities.input: ["text", "image"]`（OpenCode）或 `input: ["text", "image"]`（OpenClaw）；OpenClaw 修改后还需删除 `~/.openclaw/agents/main/agent/models.json` 缓存并执行 `openclaw gateway restart`。

## 限制和注意事项

**安全**

- API Key 只放在环境变量或工具配置中，不要写入命令文件、代码仓库或日志；脚本中也不要向用户展示 Key。
- 图像、音频、视频的产物 URL 均有时效，生成后立即下载。

**计费**

- 各能力计费口径不同：图像按输出图片数、语音合成按有效字符数、语音识别按音频时长、决策模型按 Credits，视频生成消耗显著高于图像和语音。实际消耗以控制台「用量统计」为准。

**运行时限制**

- 语音识别单次音频 ≤ 5 分钟，仅支持非实时模型。
- 决策模型每问题 ≤ 4 张图、每请求 ≤ 16 张图。
- 实时语音对话外放时模型语音可能被麦克风回采触发打断，建议使用耳机；首次运行需授权应用访问麦克风。
- Agent 工具的 Bash 调用有超时限制，长时间语音会话建议将脚本作为独立进程运行或封装为 MCP server。

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)


