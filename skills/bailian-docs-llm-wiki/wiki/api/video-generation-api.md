# video generation api

百炼平台的 Video Generation API 提供多种视频生成与编辑能力，支持文生视频、图生视频（首帧/首尾帧）、参考生视频、视频编辑、对口型、动作模仿、超清增强等场景。所有模型均采用统一异步调用范式，通过任务创建与轮询获取结果，适用于生产环境集成。

## 支持的模型/功能

当前平台提供四大主力视频模型系列，覆盖不同能力维度与版本演进：

- **HappyHorse**：提供文生视频、图生视频（基于首帧）、参考生视频、视频编辑四类能力，全部基于 `video-synthesis` 统一接口路径 [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)。
- **万相（WanX）**：能力最全的系列，包含：
  - 新版（2.7+）：统一支持文生、图生（首帧/首尾帧/续写）、参考生、视频编辑、图生动作、视频换人、数字人（s2v）等；
  - 早期（2.1–2.6）：功能分散，如 `image2video/video-synthesis`（首尾帧）、`face-detect`（数字人检测）等独立路径，已明确标注为[万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)。
- **爱诗（PixVerse）**：聚焦创意表达，支持文生、图生（首帧/首尾帧）、参考生、对口型、动作模仿、视频超清共六类能力，全部使用 `video-synthesis` 接口。
- **可灵（Kling）与 Vidu**：均支持文生、图生（首帧/首尾帧）、参考生、视频编辑；Kling 还额外提供官方主体与音色库支持 [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)；Vidu 则强调物理真实与长时序一致性。

> **注意**：万相2.2-animate-move 和 wan2.2-animate-mix 等部分模型使用 `image2video/video-synthesis` 路径，而新版万相2.7+、HappyHorse、爱诗、Kling、Vidu 均统一使用 `aigc/video-generation/video-synthesis` 路径。开发者需根据所选模型版本严格匹配 endpoint，混用将导致 404 或参数错误。

## 关键参数

所有视频生成 API 共享以下核心参数结构（以 JSON Body 为例）：

- `model`（必填，string）：模型标识符，如 `"wan2.7-text-to-video"`、`"kling/kling-v4-omni-reference-video-generation"`、`"vidu-text-to-video"`。必须与开通的模型名称完全一致。
- `input`（必填，object）：输入内容，结构因模型而异：
  - 文生视频：`{"prompt": "描述文本"}`
  - 图生视频（首帧）：`{"image_url": "https://...", "prompt": "描述文本"}`
  - 首尾帧：`{"first_frame_url": "...", "last_frame_url": "...", "prompt": "..."}`（部分模型如 PixVerse、Vidu 明确支持）
  - 参考生视频：`{"reference_images": ["url1", "url2"], "prompt": "..."}` 或 `{"reference_video_url": "..."}`（依模型而定）
- `parameters`（可选，object）：控制生成细节，常见字段包括：
  - `size`：输出分辨率，如 `"720p"`、`"1080p"`、`"4k"`（Kling v3/v4、PixVerse upscale 支持）
  - `duration`：视频时长（秒），如 `5`（多数模型范围为 3–30 秒）
  - `aspect_ratio`：宽高比，如 `"16:9"`、`"9:16"`、`"1:1"`
  - `template`：仅限万相特效模式，如 `"flying"`、`"hanfu-1"`，此时 `prompt` 将被忽略 [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)。
- 请求头（Headers）：
  - `Content-Type: application/json`（必填）
  - `Authorization: Bearer <API_KEY>`（必填）
  - `X-DashScope-Async: enable`（必填，所有 HTTP 调用均强制异步）

## 使用方式

API 采用标准异步工作流，分两步完成：

1. **创建任务**：向对应地域的 `POST /api/v1/services/aigc/video-generation/video-synthesis` 发送请求（部分旧模型如 wan2.2-s2v 使用 `/aigc/image2video/video-synthesis`）。成功响应返回 JSON，含 `task_id` 字段（有效期 24 小时）。
2. **轮询结果**：使用 `GET /api/v1/tasks/{task_id}` 查询任务状态。当 `status` 为 `"SUCCESS"` 时，`output.video_url` 即为生成视频的直链（临时有效，建议及时下载）。

> **注意**：所有模型均要求 **模型、Endpoint URL 与 API Key 必须属于同一地域**。例如，若在华北2（北京）开通 HappyHorse 模型，则必须使用北京地域的 WorkspaceId 和该地域的 API Key，跨地域调用必然失败。

## 限制和注意事项

- **地域与域名**：推荐使用业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），性能与稳定性优于通用 `dashscope.aliyuncs.com` 域名。旧域名仍可用，但新项目应迁移。
- **输入文件要求**：
  - 图片：支持 JPG/JPEG/PNG/BMP/WEBP，尺寸建议 512×512 至 1024×1024，过大可能触发超时；
  - 视频/音频：需公网可访问的 HTTP/HTTPS URL；本地文件须先调用临时存储 API 获取 URL，并在请求头添加 `X-DashScope-OssResourceResolve: enable`（见 VideoRetalk 文档）。
- **任务管理**：`task_id` 24 小时后失效，且不可重复提交相同任务（会返回冲突错误），务必轮询而非重发。
- **计费与限流**：各模型单独计费，部分模型（如 VideoRetalk）有 RPS 与并发任务数硬限制（如 RPS=1，同时运行中任务数=1），需在业务侧做好队列控制。
- **模型弃用**：万相 2.1–2.6 系列已被 2.7+ 新版替代，文档中明确提示“推荐优先选用”新版。旧版接口虽仍可用，但不再迭代，新功能仅在新版发布。

## 来源文档

- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md)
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
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)


