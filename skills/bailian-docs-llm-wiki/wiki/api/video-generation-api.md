# video generation api

百炼平台的 Video Generation API 提供多种视频生成与编辑能力，支持文生视频、图生视频（首帧/首尾帧）、参考生视频、视频编辑、口型驱动、风格重绘等核心场景。所有模型均采用统一异步调用范式（创建任务 → 轮询获取），适用于生产环境集成。当前主流模型包括 HappyHorse、万相（WanX）、爱诗（PixVerse）、可灵（Kling）、Vidu 和 MiniMax 等。

## 支持的模型/功能

API 支持以下主流视频生成模型及其能力：

- **HappyHorse**：提供文生视频、图生视频（基于首帧）、参考生视频、视频编辑四类能力，强调物理真实性和运动流畅性 [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)。
- **万相（WanX）**：覆盖全栈能力，包括万相3.0（All-in-One，统一支持文/图/参考生视频）、万相2.7（新版协议，支持多模态输入与首尾帧续写）、以及早期版本（2.1–2.6）的专项能力（如图生动作、视频换人、数字人 s2v）。注意：万相2.7 已取代旧版，[万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) 明确推荐优先选用。
- **爱诗（PixVerse）**：支持文生视频、首帧/首尾帧生视频、参考生视频、视频对口型、动作模仿、视频超清六类能力，全部限定于华北2（北京）地域。
- **可灵（Kling）**：提供 v3 与 v4 两代模型，v4 支持关键帧任意组合（首/中/尾帧）、官方主体库调用及有声视频生成，仅限华北2（北京）地域 [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)。
- **Vidu**：支持文生视频、首帧/首尾帧生视频、参考生视频三类能力，模型名需显式指定（如 `vidu/viduq3-pro_text2video`）。
- **MiniMax**：支持文生视频、首帧/尾帧/首尾帧生视频及多模态参考生视频，仅限华北2（北京）地域。
- **人像驱动类**：包括 VideoRetalk（口型替换）、视频风格重绘、数字人 wan2.2-s2v（需先调用 `face-detect` 检测）等垂直能力。

> **注意**：万相2.7系列（如 [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)）与万相早期模型（2.1–2.6）使用相同 endpoint，但协议不兼容；文档明确指出“旧版协议”仅支持 wan2.6 及更早模型，而新版协议仅支持 wan2.7，开发者需严格按模型版本选择对应参数和流程。

## 关键参数

所有视频生成 API 均需以下通用参数：

- **`model`（必选，string）**：模型标识符，格式因厂商而异：
  - HappyHorse：`happyhorse-v1`
  - 万相3.0：`wanx-v3-video-generation`
  - 万相2.7：`wanx-v2.7-text-to-video`
  - 可灵 v4：`kling/kling-v4-video-generation`
  - Vidu：`vidu/viduq3-pro_text2video`
  - PixVerse：`pixverse-v1-text-to-video`
- **`input`（必选，object）**：根据任务类型结构化输入：
  - 文生视频：`{"prompt": "描述文本"}`
  - 图生视频（首帧）：`{"image_url": "https://...", "prompt": "描述文本"}`
  - 首尾帧：`{"first_frame_url": "...", "last_frame_url": "...", "prompt": "..."}`  
  - 参考生视频：`{"reference_urls": ["..."], "prompt": "..."}`（支持多图/多视频）
- **`parameters`（可选，object）**：控制生成效果：
  - `size`：宽高比（如 `"16:9"`、`"9:16"`、`"1:1"`）
  - `duration`：视频时长（秒），范围依模型而定（如 Kling v4 为 3–30s，万相3.0 最长 30s）
  - `quality` / `resolution`：分辨率模式（`std`/`pro`/`4k`）
  - `style`：数字人场景（`"speech"`/`"singing"`/`"performance"`）
- **HTTP Headers（必选）**：
  - `Content-Type: application/json`
  - `Authorization: Bearer <API_KEY>`
  - `X-DashScope-Async: enable`（**必须**，缺失将报错 `current user api does not support synchronous calls`）

## 使用方式

API 采用标准异步模式，分两步完成：

### 步骤1：创建任务获取 `task_id`
向对应地域 endpoint 发起 `POST` 请求：
```bash
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```
- `{WorkspaceId}` 为业务空间 ID，需从控制台获取；
- 所有主流模型（HappyHorse、万相、爱诗、可灵、Vidu、MiniMax）均复用同一 endpoint 路径 `/api/v1/services/aigc/video-generation/video-synthesis`；
- **例外**：万相数字人 `wan2.2-s2v`、VideoRetalk、图生动作（`animate-move`）、视频换人（`animate-mix`）等使用 `/api/v1/services/aigc/image2video/video-synthesis`（见 [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)）。

### 步骤2：轮询获取结果
使用返回的 `task_id` 向 `GET /api/v1/tasks/{task_id}` 查询状态，直至 `status == "SUCCESS"`，响应体中 `output.video_url` 即为生成视频直链。

> **注意**：`task_id` 有效期为 24 小时，且**禁止重复创建相同任务**，应通过轮询而非重试获取结果。

## 限制和注意事项

- **地域强一致性**：模型、Endpoint URL 与 API Key **必须属于同一地域**（如华北2（北京）），跨地域调用必然失败。各文档均反复强调此约束。
- **域名迁移建议**：华北2（北京）与新加坡地域已启用业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），性能与稳定性优于旧域名 `dashscope.aliyuncs.com`，强烈建议迁移。
- **输入文件要求**：
  - 图片/视频/音频须为公网可访问的 HTTP/HTTPS URL；
  - 本地文件需先调用临时存储接口获取 URL，且若使用 `oss://` 链接，请求头必须添加 `X-DashScope-OssResourceResolve: enable`（见 [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)）；
  - 视频时长通常限制在 2–120 秒，分辨率边长 640–2048 像素。
- **计费与限流**：部分模型（如 VideoRetalk）有明确 RPS 与并发任务数限制（如 RPS=1，同时处理中任务数=1），详见各模型资费文档。
- **模型弃用提示**：万相2.1–2.6 系列已被万相2.7 取代，文档明确标注“推荐优先选用”新版；旧版仅用于兼容场景。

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
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md)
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
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md)


