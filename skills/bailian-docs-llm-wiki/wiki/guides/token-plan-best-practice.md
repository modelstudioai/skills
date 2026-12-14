# token plan best practice

Token Plan 允许开发者在 Claude Code、Codex、Qwen Code 等 AI 编程工具中，通过 Slash Command、Skill 或 Agent 扩展机制接入图像生成、视频生成、语音合成/识别及决策模型等非文本原生能力。本文档旨在指导开发者如何配置 API Key、编写调用脚本以及处理异步任务，实现多模态能力的无缝集成。

## 支持的模型与功能

Agent 工具原生仅支持文本生成协议（OpenAI/Anthropic 兼容），其他模态需通过特定接口调用。以下是 Token Plan 支持的主要扩展能力及对应模型：

| 能力 | 推荐/默认模型 | 调用方式 | 备注 |
| :--- | :--- | :--- | :--- |
| **图像生成** | `qwen-image-3.0-pro` | 同步 HTTP POST | 支持文生图、图生图 |
| **视频生成** | `happyhorse-1.1-t2v`, `wan3.0-video` | 异步任务 (提交+轮询) | 需处理 `task_id` 状态查询 |
| **语音合成** | `qwen-audio-3.0-tts-plus` | 同步 HTTP POST | 返回音频 URL，需及时下载 |
| **语音识别** | `qwen-audio-3.0-asr-flash` | 同步 HTTP POST | 非实时，单次音频不超过 5 分钟 |
| **实时语音对话** | `qwen-audio-3.0-realtime-plus` | WebSocket | 需本地运行 Python 客户端脚本 |
| **决策模型** | `decision-model` | 同步 HTTP POST | 用于结构化判定（如评论审核） |
| **视觉理解** | `qwen4-max`, `qwen3.7-plus` | 原生支持或 Skill 代理 | 纯文本模型可通过 Skill 调用视觉模型 |

> **注意**：部分模型（如 `qwen-image-2.0-pro`）可能仅限团队版使用，具体可用模型请以控制台[个人版](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)和[团队版](../../raw/token-plan-user-guide/token-plan-team-edition/token-plan-team-overview.md)的订阅详情为准。

## 关键参数与鉴权

所有扩展接口均使用 Token Plan 专属 API Key 进行鉴权。

### 1. API Key 获取
*   **个人版**：在百炼控制台“我的订阅”页面获取以 `sk-sp-` 开头的 API Key。
*   **团队版**：管理员分配席位后，成员获取对应的 API Key。
*   **环境变量**：建议在本地配置环境变量 `$ANTHROPIC_AUTH_TOKEN` 或 `$TOKEN_PLAN_API_KEY`，避免硬编码密钥。

### 2. 通用请求头
```http
Authorization: Bearer $ANTHROPIC_AUTH_TOKEN
Content-Type: application/json
```

### 3. 核心接口地址
不同能力对应不同的 Endpoint，详见 [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md)：
*   **决策模型**: `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone`
*   **图像/语音识别**: `https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`
*   **视频生成(提交)**: `https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`
*   **语音合成**: `https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`
*   **实时语音**: `wss://token-plan.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen-audio-3.0-realtime-plus`

## 使用方式

根据使用的 AI 编程工具不同，配置路径有所差异。以下以 **Claude Code** 为例说明常见能力的接入步骤。

### 场景一：图像生成 (Slash Command)

在项目根目录创建 `.claude/commands/text-to-image.md`，内容如下：

```markdown
调用 Token Plan 图像生成 API，根据描述生成图片并下载到本地。

图片描述：$ARGUMENTS

## 步骤
1. 提取 prompt、model (默认 qwen-image-3.0-pro)、size (默认 1024*1024)。
2. 执行 curl 命令：
curl -s -X POST "https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $ANTHROPIC_AUTH_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "<model>",
    "input": {"messages": [{"role": "user", "content": [{"text": "<prompt>"}]}]},
    "parameters": {"size": "<size>"}
  }'
3. 从响应中提取 `output.choices[0].message.content[0].image` URL。
4. 下载图片到本地。
```

使用时输入 `/text-to-image 画一只猫`。更多细节参见 [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md)。

### 场景二：视频生成 (异步任务)

视频生成耗时较长，需采用“提交任务 -> 轮询状态 -> 下载结果”的模式。

1.  **提交任务**：POST 请求至视频生成接口，Header 需添加 `X-DashScope-Async: enable`。
2.  **获取 Task ID**：解析响应中的 `output.task_id`。
3.  **轮询状态**：GET 请求 `https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}`，直到 `output.task_status` 变为 `SUCCEEDED`。
4.  **下载视频**：获取 `output.video_url` 并下载。

示例代码逻辑可参考 [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) 中的 Python 脚本片段。

### 场景三：决策模型 (结构化输出)

适用于评论审核、意图分类等场景，直接返回 JSON 结构而非自然语言。

```bash
curl -s -X POST "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone" \
  -H "Authorization: Bearer $ANTHROPIC_AUTH_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "decision-model",
    "state": {"comments": [{"id": 1, "text": "垃圾广告..."}]},
    "questions": {
      "c1": {
        "type": "choice",
        "instructions": "判断是否为 spam",
        "criteria": {"pass": "正常", "spam": "广告"}
      }
    }
  }'
```

返回结果包含 `choice`、`confidence` 和 `probabilities`，便于程序化分流处理。详见 [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md)。

### 场景四：为纯文本模型添加视觉能力

若使用 `glm-5.2` 或 `deepseek-v4-pro` 等不支持视觉的模型，可通过配置 Skill 代理调用视觉模型（如 `qwen3.7-plus`）。

在 `.claude/skills/image-analyzer/SKILL.md` 中定义：
```yaml
---
name: image-analyzer
description: 分析图像内容
model: qwen3.7-plus
---
请直接使用 qwen3.7-plus 模型进行图片理解。
```

当主模型遇到图片时，会自动触发该 Skill 进行视觉分析。具体配置见 [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md)。

## 限制和注意事项

1.  **URL 时效性**：图像、视频、音频生成的结果 URL 均有有效期（通常较短），必须在获取后立即下载至本地存储，不可长期依赖远程链接。
2.  **计费差异**：
    *   图像按张数计费。
    *   视频按时长和分辨率计费，消耗 Credits 较高。
    *   语音合成按字符数计费。
    *   决策模型按 Token 消耗计费。
    *   具体额度请在控制台“用量统计”中查看。
3.  **安全规范**：严禁将 API Key 写入代码仓库、日志文件或明文配置文件中。务必使用环境变量注入。
4.  **实时语音限制**：
    *   需要本地安装 Python 3.9+ 及麦克风权限。
    *   建议使用耳机，避免扬声器声音被麦克风再次采集导致回声打断。
    *   Agent 工具的 Bash 执行有超时限制，长时间对话建议将脚本作为独立进程运行。
5.  **模型兼容性**：不同工具（Claude Code, Codex, OpenCode 等）对 Skill/Agent 的配置格式略有不同（如 YAML Front Matter 的要求），请参照各工具官方文档调整配置文件结构。

## 来源文档

- [接入其他模型](../../raw/token-plan-user-guide/token-plan-best-practice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-best-practice)
- [接入概览](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-integration-overview)
- [接入图像生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-image-generation)
- [接入语音合成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-synthesis)
- [接入决策模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-decision-model)
- [接入实时语音对话模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-realtime-voice.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-realtime-voice)
- [添加视觉理解能力](../../raw/token-plan-user-guide/token-plan-best-practice/add-vision-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/add-vision-skill)
- [接入语音识别模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-speech-recognition)
- [接入视频生成模型](../../raw/token-plan-user-guide/token-plan-best-practice/token-plan-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-video-generation)


