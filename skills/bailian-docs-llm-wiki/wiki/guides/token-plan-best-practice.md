# token plan best practice

Token Plan 提供了文本生成之外的多模态能力扩展，包括图像、视频、语音、实时对话和决策模型。这些能力需通过 Slash Command、Skill 或 Agent 等工具扩展机制调用原生接口，而非统一的文本生成协议。本文档汇总各能力的接入共性、关键参数、使用方式及注意事项，帮助开发者高效、安全地集成。

## 支持的模型/功能

Token Plan 当前支持以下核心多模态能力，均需通过独立接口调用：

- **决策模型**：`decision-model-preview`，用于结构化判定（如评论审核），接口为 `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone`，返回 `choice`/`probabilities`/`confidence` 三字段，不生成自然语言文本 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)  
- **图像生成**：支持 `qwen-image-3.0-pro`、`wan2.7-image` 等模型，接口为 `https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`  
- **视频生成**：支持 `happyhorse-1.1-t2v`（文生视频）、`wan3.0-video`（全能视频）等，采用异步任务模式，提交接口为 `.../video-synthesis`，查询接口为 `.../tasks/{task_id}` [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)  
- **语音合成（TTS）**：`qwen-audio-3.0-tts-plus`，同步返回音频 URL  
- **语音识别（ASR）**：`qwen-audio-3.0-asr-flash`，非实时识别，同样复用 `multimodal-generation/generation` 接口 [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)  
- **实时语音对话**：`qwen-audio-3.0-realtime-plus`，基于 WebSocket 协议，需客户端处理音频流收发  
- **视觉理解**：`qwen4-max`、`qwen3.7-plus` 等模型原生支持；纯文本模型（如 `glm-5.2`）可通过 Skill/Agent 代理调用视觉模型实现 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)

> **注意**：文档 1 和文档 7 均指出语音识别接口为 `.../multimodal-generation/generation`，但文档 1 中表格将语音识别与图像生成列为同一接口，而文档 7 明确其请求体结构（含 `input.messages[0].content[0].input_audio`）与图像生成（`input.messages[0].content[0].text`）不同。实际使用应以文档 7 的请求格式为准，避免混淆输入类型。

## 关键参数

各能力的关键参数如下，需在请求体中显式指定：

| 能力 | 必选参数 | 说明 |
|------|----------|------|
| **决策模型** | `state`, `model`, `questions` | `state` 为待判定数据（如评论列表）；`questions` 中每个 key 对应一个判定问题，`type` 可为 `choice`/`score`/`noul`；`criteria` 定义选项语义，直接控制判定边界 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) |
| **图像生成** | `model`, `input.messages[0].content[0].text` | `parameters.size`（如 `1024*1024`）可选，影响输出分辨率和计费 |
| **视频生成** | `model`, `input.prompt`, `parameters.duration` | `duration`（3–15 秒）、`resolution`（`480P`/`720P`/`1080P`）、`ratio`（`16:9`/`9:16`）均为可选但强烈建议显式设置，不同模型支持范围不同 |
| **语音合成** | `model`, `input.text`, `input.voice` | `input.format`（`mp3`/`wav`/`opus`）和 `input.sample_rate`（默认 `22050`）影响输出质量与兼容性 |
| **语音识别** | `model`, `input.messages[0].content[0].input_audio.data`, `parameters.format` | `data` 字段必须为公网 URL 或 `data:audio/{format};base64,...` 格式；`format` 必填且需与实际音频匹配 |
| **实时语音对话** | WebSocket URL query 参数 `model` | 连接时通过 `?model=qwen-audio-3.0-realtime-plus` 指定，会话内通过 `session.update` 设置 `voice`、`instructions`、`turn_detection` 等 |

## 使用方式

1. **API Key 获取与配置**：所有能力均需 `sk-sp-` 开头的 Token Plan API Key。个人版在 [我的订阅（个人版）](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 获取；团队版需管理员在 [成员管理](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/members/list) 分配席位后获取。Key 应配置为环境变量（如 `$ANTHROPIC_AUTH_TOKEN` 或 `$TOKEN_PLAN_API_KEY`），**严禁硬编码或写入配置文件、日志** [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)  
2. **工具扩展配置**：根据所用工具选择对应机制：
   - Slash Command（Claude Code）：创建 `.claude/commands/<name>.md`  
   - Skill（Codex/Qwen Code/OpenClaw/Hermes/Qoder）：创建 `~/.<tool>/skills/<name>/SKILL.md`，需包含 YAML front matter  
   - Agent（OpenCode）：创建 `.opencode/agents/<name>.md`，需声明 `mode: subagent` 和 `tools`  
   配置路径详见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) 的“工具配置路径”表  
3. **异步任务处理（视频生成）**：提交 `video-synthesis` 后获取 `task_id`，需轮询 `GET /api/v1/tasks/{task_id}` 直至 `task_status == "SUCCEEDED"`，再提取 `video_url` 下载。`task_id` 有效期 24 小时 [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)  
4. **视觉能力启用（OpenCode/OpenClaw）**：若使用 `qwen3.7-plus` 等视觉模型，需在工具全局配置中显式声明 `modalities.input = ["text", "image"]`，否则模型无法解析图片输入 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)

## 限制和注意事项

- **URL 时效性**：图像、视频、语音合成返回的 `url` 均有时效，必须及时下载，不可长期缓存或分享 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)  
- **计费差异**：各能力计费单位不同（如决策模型按判定次数、图像按张数、语音按字符数、视频按时长），实际消耗以控制台 [用量统计](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 为准，非统一 token 计量  
- **实时语音注意事项**：外放时模型语音易被麦克风采集导致打断，**必须使用耳机**；Agent 工具 Bash 调用有超时限制，长时间会话建议封装为独立进程 [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)  
- **决策模型分流逻辑**：`confidence` 低（如 < 0.9）表示模型明确不确定，此时转人工比重试更有效；阈值应根据误判成本调整，而非固定使用示例值 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)  
- **模型兼容性**：音色（TTS）、分辨率/时长（视频）、尺寸（图像）等参数必须与所选模型版本匹配，具体支持范围以各模型文档为准，不匹配将导致 `422` 错误  
- **安全红线**：API Key 绝对不可写入代码仓库、命令文件或日志；高风险动作（如账号封禁、资金处置）必须保留人工复核环节，模型输出仅为辅助判定 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)

## 来源文档

- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)


