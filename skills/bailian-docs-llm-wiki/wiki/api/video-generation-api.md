# video generation api

百炼平台视频生成 API 提供统一的异步调用接口，支持文生视频、图生视频（首帧/尾帧）、参考生视频及视频编辑等多种能力。开发者可通过该 API 调用 HappyWan、万相、HappyHorse、爱诗、可灵、Vidu 和 MiniMax 等多个主流模型系列，实现从创意构思到高质量视频输出的全流程自动化。

## 支持的模型与功能

百炼视频生成 API 聚合了多家厂商的模型，不同模型在输入模态、生成时长和功能侧重上有所差异：

*   **HappyWan**：全能参考模型，支持文生视频、图生视频（首/尾/首尾帧）、参考生视频、视频编辑及延长。最长可生成 45 秒视频，默认 24 fps，最多支持 70 个参考输入（图片/视频/音频）。详见 [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md)。
*   **万相 (Wan)**：
    *   **万相 3.0**：All-in-One 模型，统一支持文生、图生（首/首尾帧）和参考生视频，最长 30 秒，输出 30 fps。
    *   **万相 2.7**：推荐优先使用的新版协议，支持多模态输入（文本/图像/音频/视频），涵盖首帧生视频、首尾帧生视频及视频续写。
    *   **早期模型 (2.1-2.6)**：部分旧版接口仅支持特定任务（如仅首帧生视频），建议迁移至新版。
    *   **特殊功能**：包括数字人（wan2.2-s2v，需先检测图片合规性）、视频换人、图生动作等。
*   **HappyHorse**：分为文生视频、图生视频（基于首帧）、参考生视频和视频编辑四个子模块，强调物理真实感和运动流畅性。
*   **第三方模型**：
    *   **爱诗 (PixVerse)**：支持文生、图生（首/首尾帧）、参考生、对口型、动作模仿及视频超清（固定输出 4K）。
    *   **可灵 (Kling)**：支持 v3/v4 系列，具备文生、图生、参考生及视频编辑能力。v4 版本支持关键帧任意组合及有声视频生成。
    *   **Vidu**：支持文生、图生（首/首尾帧）及参考生视频。
    *   **MiniMax**：支持文生、图生（首/尾/首尾帧）及多模态参考生视频。

> **注意**：万相 2.7 及后续版本推荐使用“图生视频”统一接口，而早期的 wan2.6 及以下版本可能仍使用独立的“图生视频-基于首帧”接口。若发现文档中同时存在新旧接口描述，请优先查阅对应模型版本的最新 API 参考文档。

## 关键参数与请求规范

所有视频生成任务均采用 **HTTP 异步调用** 模式，流程分为“创建任务”和“轮询获取结果”两步。

### 1. 通用请求头 (Headers)
*   `Content-Type`: 必须设置为 `application/json`。
*   `Authorization`: 格式为 `Bearer {API_KEY}`。
*   `X-DashScope-Async`: **必选**，固定值为 `enable`。缺少此头将报错：“current user api does not [support](../guides/support.md) synchronous calls”。
*   `X-DashScope-OssResourceResolve`: 若使用临时存储空间上传文件（URL 以 `oss://` 开头），必须添加此头并设为 `enable`。

### 2. 核心请求体 (Body)
*   `model`: 指定模型名称（如 `happywan-v1`, `wan2.7-t2v`, `kling-v3-turbo-video-generation` 等）。
*   `input`: 包含提示词 (`prompt`)、负向提示词 (`negative_prompt`)、图像 URL (`image_url`)、音频 URL (`audio_url`) 或参考素材列表。不同模型对 input 结构要求略有不同，需参照具体模型文档。
*   `parameters`: 控制生成效果，常见参数包括：
    *   `resolution`: 分辨率（如 720P, 1080P, 4K）。
    *   `duration`: 视频时长（秒）。
    *   `fps`: 帧率。
    *   `style`: 风格预设（如万相的数字人风格、爱诗的特效模板）。

### 3. Endpoint URL
为确保成功，**模型、Endpoint URL 和 API Key 必须属于同一地域**。跨地域调用将失败。
*   **推荐域名**：业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com`，性能更优且稳定。
*   **兼容域名**：部分旧模型或特定场景仍支持 `dashscope.aliyuncs.com`（北京）或 `dashscope-intl.aliyuncs.com`（新加坡），但建议迁移至专属域名。
*   **路径示例**：
    *   通用视频合成：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`
    *   图生视频/数字人：`POST .../api/v1/services/aigc/image2video/video-synthesis`

## 使用方式

### 步骤 1：创建任务
发送 POST 请求提交生成参数，响应中将返回 `task_id`。
```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
-H 'X-DashScope-Async: enable' \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "happywan-v1",
    "input": {
        "prompt": "一只猫在草地上奔跑"
    },
    "parameters": {
        "resolution": "1080P",
        "duration": 5
    }
}'
```

### 步骤 2：轮询获取结果
使用返回的 `task_id` 定期查询任务状态。
*   **接口**：`GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}`
*   **状态流转**：`PENDING` -> `RUNNING` -> `SUCCEEDED` / `FAILED`。
*   **有效期**：`task_id` 有效期通常为 24 小时，请勿重复创建任务，应通过轮询获取最终结果。
*   **结果提取**：任务成功后，响应中的 `output.video_url` 即为生成的视频下载地址。

## 限制与注意事项

1.  **耗时预期**：视频生成任务通常耗时 1-5 分钟，复杂任务（如视频编辑、高分辨率生成）可能更长。客户端需设置合理的超时时间或采用非阻塞轮询策略。
2.  **地域一致性**：务必检查 API Key 所属地域与 Endpoint URL 是否匹配。例如，北京地域的 Key 不能用于调用新加坡地域的 Endpoint。
3.  **输入素材规范**：
    *   **图片**：通常支持 jpg/png/webp，分辨率有上下限要求（如宽/高在 400-7000 像素之间）。
    *   **视频**：部分模型（如 VideoRetalk）要求 H.264/H.265 编码，时长和文件大小有限制（如 <300MB, 2-120秒）。
    *   **音频**：需清晰无噪音，格式多为 wav/mp3/aac。
4.  **并发限制**：不同模型有不同的 RPS（每秒请求数）和最大并行任务数限制。例如，VideoRetalk 在同一时刻仅允许 1 个作业运行，其他请求会排队。
5.  **计费模式**：多数模型按生成视频的时长或分辨率后付费计费，部分模型提供免费额度。具体资费请参考各模型的计费说明。
6.  **内容安全**：所有输入和输出均经过内容审核，涉及违规内容的请求将被拒绝。

## 来源文档

- [视频生成](../../raw/model-api-reference/video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-api)
- [HappyWan](../../raw/model-api-reference/video-generation-api/happywan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-api-reference)
- [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-video-generation-api-reference)
- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-api-reference)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-text-to-video-api-reference)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-image-to-video-api-reference)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-reference-to-video-api-reference)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-video-edit-api-reference)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-api-reference)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-general-api-reference)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-api-reference)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-to-video-api-reference)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-models)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/video-style-transform-api-reference)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk-api)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-api-reference)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-text-to-video-api-reference)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-image-to-video-api-reference)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-keyframe-to-video-api-reference)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-reference-to-video-api-reference)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-lipsync-api-reference)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-motioncontrol-api-reference)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-api-reference)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-object-ids)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-api-reference)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-text-to-video-api-reference)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-to-video-api-reference)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-keyframe-to-video-api-reference)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-reference-to-video-api-reference)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-api-reference)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-generation-api-reference)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-upscale-api-reference)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-video-generation-api-reference)


