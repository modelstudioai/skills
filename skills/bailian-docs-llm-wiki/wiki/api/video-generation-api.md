# video generation api

百炼平台的 Video Generation API 提供多种视频生成与编辑能力，支持文生视频、图生视频（首帧/首尾帧）、参考生视频、视频编辑、风格重绘、口型替换、动作模仿等核心场景。所有模型均采用统一的异步调用范式，通过任务创建与轮询获取结果完成请求。

## 支持的模型/功能

当前平台提供四大主力视频模型系列，覆盖不同能力边界与技术代际：

- **万相（WanX）**：全能型视频模型，推荐使用 **万相3.0-视频生成**（`wan3-video-generation`），统一支持文生视频、图生视频（首帧/首尾帧）、参考生视频，最长可生成30秒、30fps视频 [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)。早期版本（2.1–2.6）已归档为遗留模型，仅建议用于兼容性维护。
- **HappyHorse**：专注物理真实感与运动流畅性，提供文生视频、图生视频（基于首帧）、参考生视频、视频编辑四类能力，各能力独立接口 [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)。
- **爱诗（PixVerse）**：强调多模态控制与细分功能，除基础生成外，还提供视频对口型、视频动作模仿、视频超清等垂直能力 [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md)。
- **可灵（Kling）与 Vidu**：均支持文生/图生/参考生/编辑全链路，其中可灵4.0新增关键帧（首/中/尾任意组合）与官方主体库支持；Vidu则聚焦首帧/首尾帧及参考生视频 [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)。

> **注意**：万相2.7系列（如 `image-to-video-general-api-reference`）与万相3.0在协议层面不兼容，且3.0已明确替代2.7成为主推版本；但二者共用同一Endpoint路径，需严格通过 `model` 参数区分，不可混用参数格式。

## 关键参数

所有视频生成API均遵循以下通用参数规范：

- **必选请求头**：
  - `Content-Type: application/json`
  - `Authorization: Bearer <API_KEY>`
  - `X-DashScope-Async: enable`（缺失将报错 `current user api does not support synchronous calls`）
- **必选请求体字段**：
  - `model`: 字符串，指定模型标识符（如 `"wan3-video-generation"`、`"kling/kling-v4-omni-reference-video-generation"`），**必须与所选模型完全一致**。
  - `input`: 对象，结构因模型而异（如文生视频含 `prompt`；图生视频含 `image_url`；参考生视频含 `reference_images` 等）。
  - `parameters`: 对象，控制生成细节（如 `size`、`duration`、`style`），具体字段需查阅对应模型文档。

> **注意**：部分模型（如 `video-style-transform`、`videoretalk`、`wan2.2-s2v`）使用 `/api/v1/services/aigc/image2video/...` 路径而非 `/video-generation/...`，例如 `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2video/video-synthesis` [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md)。路径差异反映底层服务分类，调用前务必确认模型所属服务域。

## 使用方式

所有视频生成任务均为**异步调用**，流程严格分为两步：

1. **创建任务**：发送 `POST` 请求至对应地域的 Endpoint URL（如北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`），携带完整参数。成功响应返回 JSON，含唯一 `task_id`（有效期24小时）。
2. **轮询获取结果**：使用 `GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}` 查询任务状态（`status` 字段为 `SUCCESS` 时，`output.video_url` 即为生成视频地址）。

- **地域与 WorkspaceId 绑定**：所有模型、Endpoint URL 和 API Key 必须属于同一地域；`{WorkspaceId}` 需替换为控制台业务空间详情页中查看的真实ID。
- **域名迁移建议**：华北2（北京）和新加坡地域已启用业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），性能与稳定性优于旧域名 `dashscope.aliyuncs.com`，**强烈建议迁移**。

## 限制和注意事项

- **地域强约束**：跨地域调用（如北京模型配新加坡URL）必然失败，错误码通常为 `InvalidParameter` 或鉴权拒绝。
- **输入文件要求**：图像/视频/音频需为公网可访问的 HTTP/HTTPS URL；本地文件须先通过 [临时存储空间](../../../more-about-models/get-temporary-file-url.md) 上传并获取URL；若使用 `oss://` URL，请求头必须添加 `X-DashScope-OssResourceResolve: enable`。
- **任务并发与限流**：多数模型单用户并发任务数限制为1（如 `videoretalk`），排队中任务不计入并发上限；具体RPS与队列深度请查阅各模型资费与限流章节。
- **模型废弃提示**：万相2.1–2.6、HappyHorse旧版等模型已标注“推荐优先选用新版”，其文档明确提示功能覆盖不足（如仅支持首帧生视频），新项目应避免接入 [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)。

## 来源文档

- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md)


