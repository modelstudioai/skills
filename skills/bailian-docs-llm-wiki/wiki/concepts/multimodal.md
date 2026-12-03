# 多模态能力

多模态能力指百炼平台支持模型同时理解、生成或处理文本、图像、音频、视频等多种类型数据的能力，涵盖视觉理解、文生图、图生图、语音合成与识别、视频生成、多模态翻译等场景，既包括原生多模态大模型（如 Qwen-VL、Qwen4-Max、Qwen-Omni），也包含通过专用接口调用的垂直多模态服务（如 Token Plan 下的图像/视频/语音/决策模型）。

## 在百炼平台的不同场景中，这个概念如何使用

- **原生多模态理解（视觉问答、图文推理）**：使用 `qwen-vl-plus`、`qwen4-max`、`qwen3.8-omni-flash-realtime` 等模型，通过标准 `/generation` 接口调用；图像以 base64 编码或公网 URL 形式传入 `input.messages[0].content` 数组中的 `image_url` 或 `image_data` 字段，支持图文混合输入（如 `"content": [{"type": "text", "text": "描述这张图"}, {"type": "image_url", "image_url": "https://..."}]`）。

- **多模态生成（文生图/图生图/视频/语音）**：需调用 Token Plan 专属接口（如 `/api/v1/services/aigc/multimodal-generation/generation` 或 `/compatible-mode/v1/systemone`），模型 ID 明确标识模态类型（如 `qwen-image-3.0-pro`、`happyhorse-1.1-t2v`、`qwen-audio-3.0-tts-plus`），请求体结构与纯文本模型不兼容，必须按能力类型组织参数（如 `parameters.size` 控制图像尺寸，`input.format` 指定音频格式）。

- **多模态翻译**：`qwen-mt-image-*` 和 `qwen-mt-uni` 支持图像、PDF、PPTX、音频等非文本输入的端到端翻译；图像翻译需提供 `input.image_url`，文档翻译需提供 `input.fileUrl`，音频翻译需提供 `input.audio_url` 或 base64 数据；`qwen-mt-uni` 可自动识别输入格式并保持输出排版。

- **实时多模态交互**：`qwen3.8-omni-flash-realtime` 和 `qwen-audio-3.0-realtime-plus` 基于 WebSocket 协议，支持音频流 + 文本 + 图像（可选）的低延迟双向交互；客户端需按 AOQ 协议规范发送 `audio` 轨与 `data` 轨消息，并配置 `modalities: ["audio", "text", "image"]`。

- **代理式多模态增强**：纯文本模型（如 `glm-5.2`）可通过 Skill/Agent 机制调用视觉模型完成图像理解任务，开发者无需直接对接多模态接口，由平台自动路由并融合结果。

## 关键参数和配置

| 场景 | 关键参数 | 说明 |
|------|----------|------|
| **原生视觉理解** | `input.messages[0].content[n].type`, `input.messages[0].content[n].image_url` / `image_data` | `type` 必须为 `"image_url"` 或 `"image_data"`；`image_data` 需为 `data:image/{format};base64,...` 格式；单次最多支持 4 张图。 |
| **Token Plan 多模态生成** | `model`, `X-DashScope-Async`（异步必需）, `parameters.*`（依能力而异） | 所有 Token Plan 能力均需 `sk-sp-` 开头的 API Key；异步任务（视频/大文档/长音频）必须携带 `X-DashScope-Async: enable` 请求头。 |
| **多模态翻译** | `model`, `input.image_url` / `input.fileUrl` / `input.audio_url`, `input.target_lang` | `qwen-mt-image` 系列必须指定 `input.source_lang`（不能为 `"auto"`）；`qwen-mt-uni` 支持 `source_lang: "auto"`；敏感词过滤需通过 `ext.sensitives` 传入。 |
| **实时音视频** | WebSocket query 参数 `model`, `modalities`, `voice`, `turn_detection` | 连接后首条消息必须是 `session.update`，用于声明支持的模态、音色及轮次控制策略（`server_vad` 或 `null`）。 |
| **通用约束** | `X-DashScope-Source: bailian`, `Authorization: Bearer <key>` | 所有多模态请求均需此 header；API Key 类型需匹配服务（DashScope Key 用于原生模型，Token Plan Key 用于 `sk-sp-` 接口）。 |

> ⚠️ 注意：图像输入建议尺寸 ≤ 1024×1024；视频生成任务最大时长 15 秒；所有多模态 URL 必须可被百炼服务端公网访问（内网地址或私有 COS/Bucket 需配置公开读或临时签名 URL）。

## 面向开发者，简洁实用

- ✅ **优先选型**：  
  - 简单图文理解 → `qwen4-max`（同步、低延迟）；  
  - 实时音视频对话 → `qwen3.8-omni-flash-realtime`（WebSocket）；  
  - 高保真图像翻译 → `qwen-mt-uni`（支持 PDF/排版保留）；  
  - 快速文生图 → `qwen-image-3.0-pro`（Token Plan 同步接口）。

- ✅ **调试技巧**：  
  - 使用 `bailian-cli` 快速验证：`bailian chat --model qwen4-max --message "描述这张图" --image ./test.jpg`；  
  - 多模态错误常见于 `400 Bad Request`：检查 `content` 数组结构、`image_url` 可访问性、`X-DashScope-Async` 是否漏设；  
  - 异步任务务必轮询 `/api/v1/tasks/{task_id}`，超时时间默认 30 分钟（视频类可延长至 2 小时）。

- ✅ **生产建议**：  
  - 避免在客户端硬编码 API Key；音视频方案必须申请 `RECORD_AUDIO` 权限；  
  - 图像/视频类请求启用服务端排队：添加 `X-DashScope-Queue-Enable: enable` 头防 `429`；  
  - 敏感业务（如审核、医疗）务必开启 `ext.sensitives` 和领域提示 `ext.domainHint` 提升鲁棒性。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [get started with models](../guides/get-started-with-models.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [use cases](../guides/use-cases.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)


