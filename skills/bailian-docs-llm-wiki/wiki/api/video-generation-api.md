# video generation api

百炼平台的 Video Generation API 提供多种视频生成与编辑能力，支持文生视频、图生视频（首帧/首尾帧）、参考生视频、视频编辑、对口型、动作模仿、超分等场景。所有模型均采用统一异步调用范式，通过 `POST /api/v1/services/aigc/video-generation/video-synthesis` 创建任务，再轮询获取结果。开发者需确保模型、Endpoint URL 与 API Key 严格同地域。

## 支持的模型/功能

当前平台提供四大主力视频模型系列，覆盖不同能力侧重与版本演进：

- **HappyHorse**：提供文生视频、图生视频（基于首帧）、参考生视频、视频编辑四类基础能力，适用于物理真实感强、运动流畅的通用视频生成 [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)。
- **万相（WanX）**：能力最全的多模态视频模型家族，包含：
  - `wan3.0`（All-in-One）：统一支持文生、图生（首帧/首尾帧）、参考生视频，最长30秒，30fps [万相3.0-视频生成](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)；
  - `wan2.7`：新版协议，全面替代早期模型，支持图生、文生、参考生、视频编辑四大任务；
  - `wan2.2` 及更早版本（如 `wan2.1`）：已归入[早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)，仅建议存量用户维护，新项目应优先选用 wan2.7 或 wan3.0。
- **爱诗（PixVerse）**：专注创意表达，支持文生、图生（首帧/首尾帧）、参考生、对口型、动作模仿、超清六类能力，适合短视频创作与特效生成。
- **可灵（Kling）与 Vidu**：面向专业级生成，支持关键帧组合（首/中/尾帧任意组合）、官方主体库调用（如 Kling 的 `element_id`）、4K 输出（Kling v3）、有声视频（Kling v4）等高级特性。

> **注意**：万相 `wan2.2-animate-move`（图生动作）和 `wan2.2-animate-mix`（视频换人）使用 `/api/v1/services/aigc/image2video/video-synthesis` 路径，与主流 `/video-generation/` 路径不一致，属于历史遗留接口，需单独适配。

## 关键参数

所有视频生成 API 均遵循统一请求结构，核心参数如下：

- **HTTP 头部（Headers）**：
  - `Content-Type: application/json`（必选）
  - `Authorization: Bearer ${API_KEY}`（必选）
  - `X-DashScope-Async: enable`（必选，异步模式强制启用）

- **请求体（Request Body）**：
  - `model`（string，必选）：模型标识符，如 `"happyhorse-text-to-video"`、`"wan3-video-generation"`、`"kling/kling-v4-omni-reference-video-generation"`。
  - `input`（object，必选）：输入内容，结构因模型而异：
    - 文生视频：`{ "prompt": "描述文本" }`
    - 图生视频（首帧）：`{ "image_url": "https://...", "prompt": "描述文本" }`
    - 首尾帧：`{ "first_frame_url": "...", "last_frame_url": "...", "prompt": "..." }`
    - 参考生视频：`{ "reference_urls": ["..."], "prompt": "..." }`
  - `parameters`（object，可选）：控制生成细节，常见字段包括：
    - `size`（如 `"720P"`, `"1080P"`, `"4k"`）
    - `aspect_ratio`（如 `"16:9"`, `"9:16"`, `"1:1"`）
    - `duration`（秒数，如 `5`, `15`）
    - `style`（如 `"speech"`, `"singing"`，用于数字人）

> **注意**：数字人 `wan2.2-s2v` 模型要求**必须先调用 `/face-detect` 接口校验图片合规性**，再提交 `/video-synthesis` 任务；该流程在 [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) 中明确定义，跳过检测将导致任务失败。

## 使用方式

所有视频生成任务均采用标准两步异步流程：

1. **创建任务**：发送 `POST` 请求至对应地域的 Endpoint（如北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`），携带上述参数。成功响应返回 JSON，含 `task_id` 字段（有效期 24 小时）。
2. **轮询结果**：使用 `GET https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/tasks/{task_id}` 定期查询（建议间隔 ≥5 秒）。当 `status` 为 `"SUCCESS"` 时，`output.video_url` 即为生成视频的直链；若为 `"FAILED"`，`output.error` 提供具体错误原因。

> **重要**：务必使用业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），而非旧版 `dashscope.aliyuncs.com`。虽然旧域名仍可用，但[万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) 明确指出新域名“能够为推理请求提供卓越的性能和更高的稳定性”，生产环境必须迁移。

## 限制和注意事项

- **地域一致性强制要求**：模型开通地域、Endpoint URL 所属地域、API Key 所属地域三者必须完全一致，跨地域调用必然失败。此规则在 HappyHorse、万相、爱诗等全部文档中反复强调。
- **输入文件规范**：
  - 图片：支持 JPG/JPEG/PNG/BMP/WEBP，分辨率通常要求 400×400 至 7000×7000 像素（如 Wan2.2-s2v）；
  - 视频：MP4/AVI/MOV，≤300MB，时长 2–120 秒，帧率 15–60fps（VideoRetalk）；
  - 音频：WAV/MP3/AAC，≤30MB，时长 2–120 秒，需人声清晰无背景噪音（VideoRetalk、PixVerse Lipsync）。
- **资源与配额**：
  - 任务并发数受限（如 VideoRetalk 同时处理中任务数量为 1）；
  - 免费额度存在（如 VideoRetalk 提供 1800 秒免费额度）；
  - 长视频（>15秒）或高分辨率（4K）任务耗时显著增加，需延长轮询超时设置。
- **模型弃用提示**：万相 `wan2.6` 及更早模型（如 `wan2.1`、`wan2.2` 的部分子模型）已被明确标记为“早期模型”，其文档页头均注明“推荐优先选用 wan2.7”。新项目开发应避免依赖这些已停止增强的旧模型。

## 来源文档

- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md)


