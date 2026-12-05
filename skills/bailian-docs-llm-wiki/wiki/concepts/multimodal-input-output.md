# 多模态输入与输出

多模态输入与输出指模型能够接收文本之外的图像、音频、视频、文档等数据作为输入，并生成图像、语音、视频等非文本内容作为输出的能力。在百炼平台中，这一概念贯穿模型调用、向量检索、翻译、实时交互和 CLI 工具链，是区别于纯文本对话的核心能力维度。

## 平台中的多模态场景

### 1. 视觉理解（多模态输入 → 文本输出）

通过 `qwen-vl-max`、`qwen4-max` 等视觉语言模型，将图像或文档与文本一起送入模型，获得文本形式的分析结果。请求体在 `messages` 的 `content` 数组中混合 `text` 和 `image_url` 字段即可：

```json
{
  "model": "qwen-vl-max",
  "messages": [{
    "role": "user",
    "content": [
      {"type": "image_url", "image_url": {"url": "https://example.com/photo.jpg"}},
      {"type": "text", "text": "描述这张图片的内容"}
    ]
  }]
}
```

走 OpenAI 兼容的 Chat Completions 接口，无需额外 endpoint。决策模型同样支持图像输入（`image` / `images` 字段），每个问题最多 4 张图、每次请求最多 16 张。

### 2. 图像生成与编辑（文本/图像输入 → 图像输出）

覆盖文生图（T2I）、图生图/编辑（I2I）、多图参考、组图输出等模式。主要模型系列：

| 系列 | 代表模型 | 特点 |
|------|---------|------|
| 千问 Qwen-Image | `qwen-image-3.0-pro`、`qwen-image-2.1-turbo` | T2I + I2I 统一 API，擅长文字渲染 |
| 万相 Wan | `wan2.7-image-pro`、`wan2.6-t2i` | Pro 版支持 4K，覆盖涂鸦/局部重绘 |
| Z-Image | `z-image-turbo` | 轻量快速，支持 HTTP 同步 |
| 可灵 Kling | `kling/kling-v4-image-generation` | 最高 8K，组图 2–10 张 |

**关键参数**：`input.messages[0].content[0].text`（描述）、`parameters.size`（如 `1024*1024`）、`parameters.n`（输出张数）。图像编辑时额外传入参考图 URL。输出位于 `output.choices[0].message.content[0].image`。

> **注意**：千问 3.0/2.1 系列合并了文生图与编辑为统一 API；2.0 及更早版本两者使用不同 endpoint，迁移时需注意。万相 `wan2.6-t2i` 支持同步调用，`wan2.5` 及以下仅支持异步。

### 3. 视频生成（文本/图像/视频/音频输入 → 视频输出）

所有视频生成 API 采用统一的**异步调用**模式：创建任务获取 `task_id` → 轮询状态直到完成。典型耗时 1–5 分钟。

支持的输入组合：
- **文生视频**：纯文本 prompt
- **图生视频**：首帧图片 / 首尾帧图片 + prompt
- **参考生视频**：多张参考图保持角色一致性
- **视频编辑**：输入视频 + 编辑指令
- **数字人**：人物图片 + 音频 → 说话/唱歌视频

**关键参数**：`model`、`input.prompt`、`parameters.resolution`（`720P`/`1080P`）、`parameters.duration`（秒）、`parameters.ratio`（`16:9`/`9:16`/`1:1`）。提交时必须携带 `X-DashScope-Async: enable` 请求头。

### 4. 语音处理（音频 ↔ 文本）

分为非实时和实时两套接口体系：

| 场景 | 方向 | 协议 | 代表模型 |
|------|------|------|---------|
| 语音识别 ASR | 音频 → 文本 | HTTP（非实时）/ WebSocket（实时） | `qwen-audio-3.0-asr-flash` |
| 语音合成 TTS | 文本 → 音频 | HTTP（非实时）/ WebSocket（实时） | `qwen-audio-3.0-tts-plus` |
| 音频打标 | 音频 → 文本描述 | HTTP | Qwen-Audio 系列 |
| 实时多模态对话 | 音频+视频 ↔ 音频+文本 | WebSocket | `qwen-audio-3.0-realtime-plus` |

非实时接口支持 WAV、MP3、PCM 等格式，长音频需切片分批提交。实时接口基于 WebSocket 长连接，需关注采样率、编码格式、声道数等音频参数，并实现超时重连机制。

### 5. 多模态向量（跨模态检索）

多模态向量模型将文本、图片、视频映射到**同一语义空间**，实现跨模态匹配——例如用文本查询检索相关图片。通过 DashScope HTTP/SDK 调用，与纯文本向量模型（`text-embedding-v4` 等）使用不同的接口和模型 ID。

### 6. 多模态翻译

| 模型 | 输入模态 | 说明 |
|------|---------|------|
| `qwen-mt-image-2.0` | 图片 | 55 语种互译，无方向限制 |
| `qwen-mt-uni` | 文本/文档/图片/音频 | 全模态统一入口，自动识别输入类型 |

全模态翻译通过 `input.fileUrl`（文件 URL）或 `input.source_texts`（文本）二选一传入，服务端自动判断模态。术语干预字段在不同模型间命名不同：文本翻译用 `terms`（`source`/`target`），图片翻译用 `terminologies`（`src`/`tgt`），全模态用 `glossary`（`src`/`tgt`）。

### 7. 全模态模型（Omni）

平台提供全模态（Omni Modal）类别，支持多种模态的联合理解与生成，适用于端到端多模态对话场景。实时版本（Omni Realtime）通过 WebSocket 接入，可同时处理音频和视频流。

## 通用参数与配置要点

### 输入构造

不同模态的请求体结构差异较大，但共享以下通用字段：

| 字段 | 说明 |
|------|------|
| `model` | 模型标识符，决定调用的具体模型和能力边界 |
| `input` / `messages` | 输入内容载体；文本类用 `messages` 数组，视觉类在 `content` 中混合 `text` 和 `image_url`，音视频类使用专属字段 |
| `parameters` | 生成控制参数集合，因模态而异 |

### 各模态特有参数速查

| 模态 | 关键参数 | 备注 |
|------|---------|------|
| 图像生成 | `size`、`n`、`seed`、`negative_prompt` | `size` 接受比例或像素值 |
| 视频生成 | `resolution`、`duration`、`ratio` | 必须异步调用 |
| 语音合成 | 音色、语速、采样率 | 不接受 `temperature` |
| 语音识别 | 音频格式、采样率、语言 | 区分实时与非实时接口 |
| 多模态向量 | `dimensions` | 取值范围随模型和地域变化 |

### 调用模式选择

- **同步**：文本对话、视觉理解、部分图像生成（`wan2.6-t2i`、`z-image-turbo`）、非实时 ASR/TTS
- **异步任务**：所有视频生成、大部分图像生成（旧版万相、可灵等）、批处理向量——提交后轮询 `task_id`
- **WebSocket 流式**：实时 ASR、实时 TTS、实时多模态对话、实时翻译

### Endpoint 与鉴权

所有模态统一使用 API Key 鉴权（`Authorization: Bearer <key>`）。推荐使用业务空间专属域名：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com
```

部分第三方模型（可灵、爱诗、Vidu、MiniMax）仅限华北2（北京）地域。Token Plan 订阅用户使用独立 Base URL `https://token-plan.cn-beijing.maas.aliyuncs.com`，图像生成与语音识别共用同一个 multimodal-generation endpoint，靠 `model` 字段区分能力。

## CLI 快捷入口

百炼 CLI（`bl`）为各模态提供专用子命令：

```bash
bl image generate --prompt "描述" --size 16:9 --n 2
bl image edit --image photo.jpg --prompt "改成夜景"
bl video generate --

## 关联主题页

- [get started with models](../guides/get-started-with-models.md)
- [model experience](../guides/model-experience.md)
- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [audio api directory](../api/audio-api-directory.md)
- [realtime api directory](../api/realtime-api-directory.md)
- [vector and sort](../api/vector-and-sort.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)
- [cli capabilities](../guides/cli-capabilities.md)
- [token plan best practice](../guides/token-plan-best-practice.md)



