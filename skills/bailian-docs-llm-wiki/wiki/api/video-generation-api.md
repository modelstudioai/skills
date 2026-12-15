# video generation api

百炼平台视频生成 API 提供统一的异步调用接口，支持文生视频、图生视频（首帧/尾帧）、参考生视频及视频编辑等多种任务类型。开发者可通过该 API 调用 HappyWan、万相、HappyHorse、爱诗、可灵、Vidu 和 MiniMax 等多个主流模型，实现从创意构思到高质量视频输出的全流程自动化。

## 支持的模型与功能

平台集成了多家厂商的视频生成能力，不同模型在输入模态、最大时长及特效支持上存在差异：

*   **HappyWan**：全能参考模型，支持文生视频、图生视频（首/尾/首尾帧）、参考生视频、视频编辑及延长。最长支持 45 秒视频，默认 24 fps，最多接受 70 个参考输入（图片/视频/音频）。详见 [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md)。
*   **万相 (Wan)**：
    *   **万相 3.0**：All-in-One 模型，统一支持文生、图生（首/首尾帧）及参考生视频，最长 30 秒，30 fps。
    *   **万相 2.7**：推荐优先使用的新版协议，支持多模态输入（文本/图像/音频/视频），涵盖首帧生视频、首尾帧生视频及视频续写。
    *   **早期模型 (2.1-2.6)**：部分仅支持特定任务（如仅首帧生视频），建议迁移至新版。
    *   **特殊功能**：包括图生动作（动作迁移）、视频换人、数字人（音频驱动口型/表情）等。
*   **HappyHorse**：分为文生视频、图生视频（基于首帧）、参考生视频及视频编辑四个子模块，强调物理真实感与运动流畅性。
*   **第三方模型**：
    *   **爱诗 (PixVerse)**：支持文生、图生（首/尾帧）、参考生、对口型、动作模仿及超清处理（固定输出 4K）。
    *   **可灵 (Kling)**：支持 v3/v4 系列，涵盖文生、图生、参考生及视频编辑，v4 版本支持关键帧任意组合及有声视频生成。
    *   **Vidu**：支持文生、图生（首/尾帧）及参考生视频。
    *   **MiniMax**：支持文生、图生（首/尾/首尾帧）及多模态参考生视频。

> **注意**：万相 2.7 及后续版本采用了“新版协议”，而万相 2.6 及更早版本使用“旧版协议”。虽然 Endpoint URL 路径可能相似，但请求体结构及参数定义存在差异，开发时请务必确认所用模型对应的 API 文档版本，避免混用导致报错。

## 关键参数与请求规范

所有视频生成任务均采用 **HTTP 异步调用** 模式，核心流程为：**创建任务 -> 轮询获取结果**。

### 1. 通用请求头 (Headers)
无论调用哪个模型，以下头部信息均为必选：
*   `Content-Type`: `application/json`
*   `Authorization`: `Bearer {YOUR_API_KEY}`
*   `X-DashScope-Async`: `enable` （**重要**：缺少此参数将报错 "current user api does not [support](../guides/support.md) synchronous calls"）

### 2. 请求体 (Request Body)
主要包含 `model`、`input` 和 `parameters` 三个字段：
*   **model**: 指定具体模型名称（如 `happywan-v1`, `wan2.7-t2v`, `kling/kling-v3-turbo-video-generation` 等）。
*   **input**: 根据任务类型传入不同数据：
    *   **文生视频**: `prompt` (文本提示词)。
    *   **图生视频**: `image_url` (首帧), `last_image_url` (尾帧, 若支持)。
    *   **参考生视频**: `reference_images` 或 `reference_videos` 数组。
    *   **视频编辑**: `video_url` (原始视频) + `prompt` (编辑指令)。
*   **parameters**: 控制输出规格，常见参数包括：
    *   `resolution`: 分辨率（如 720P, 1080P, 4K）。
    *   `duration`: 视频时长（秒）。
    *   `fps`: 帧率（部分模型支持自定义，如 HappyWan 默认 24fps）。
    *   `aspect_ratio`: 宽高比（如 16:9, 9:16, 1:1）。

### 3. 地域与域名配置
为确保调用成功，**模型、Endpoint URL 和 API Key 必须属于同一地域**。跨地域调用将失败。

*   **推荐域名（业务空间专属）**：
    *   北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`
    *   新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`
    *   其他地域（美国、德国、日本等）需替换对应的 Region ID。
*   **传统域名**：部分文档仍提及 `dashscope.aliyuncs.com`，但官方强烈建议迁移至上述业务空间专属域名以获得更高稳定性和性能。

> **注意**：HappyWan 系列模型**仅支持**业务空间专属域名调用，不支持传统的 DashScope 公共域名。请参见 [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md) 中的适用范围说明。

## 使用方式示例

以 **HappyWan 文生视频** 为例，展示标准的异步调用流程：

### 步骤 1：创建任务

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis \
-H 'X-DashScope-Async: enable' \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "happywan-v1",
    "input": {
        "prompt": "一只猫在草地上奔跑，阳光明媚，高清画质"
    },
    "parameters": {
        "resolution": "1080P",
        "duration": 5
    }
}'
```

响应中会返回 `task_id`，有效期为 24 小时。

### 步骤 2：轮询获取结果

使用返回的 `task_id` 查询任务状态，直到状态变为 `SUCCEEDED` 并获取视频 URL。

```bash
curl -X GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/tasks/{task_id} \
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

对于特定功能如 **万相数字人**，需先调用检测接口确认图片合规，再调用生成接口。具体流程请参考 [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)。

## 限制与注意事项

1.  **耗时与超时**：视频生成任务通常耗时 1-5 分钟（复杂编辑或长视频可能更久）。严禁同步等待，必须采用轮询机制。
2.  **Task ID 有效期**：生成的 `task_id` 仅在 **24 小时** 内有效，过期后无法查询结果，请勿重复创建任务。
3.  **输入文件要求**：
    *   上传的图片、视频、音频必须通过公网可访问的 HTTP/HTTPS 链接提供。
    *   若使用阿里云 OSS 临时存储，需在 Header 中添加 `X-DashScope-OssResourceResolve: enable`。
    *   不同模型对文件大小、格式、分辨率有严格限制（例如 VideoRetalk 要求视频 ≤300MB，时长 2-120 秒）。
4.  **地域隔离**：华北2（北京）和新加坡等地域的 API Key 与 Endpoint 不可混用。部分模型（如万相数字人、VideoRetalk）目前仅支持华北2（北京）地域。
5.  **服务开通**：调用第三方模型（如 PixVerse, Kling, Vidu, MiniMax）前，需前往百炼控制台搜索对应模型卡片并手动点击“立即开通”完成授权。

## 来源文档

- [视频生成](../../raw/model-api-reference/video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-api)
- [HappyWan](../../raw/model-api-reference/video-generation-api/happywan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-api-reference)
- [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-video-generation-api-reference)
- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-api-reference)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-image-to-video-api-reference)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-reference-to-video-api-reference)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-video-edit-api-reference)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-api-reference)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-general-api-reference)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-api-reference)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-to-video-api-reference)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-models)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-text-to-video-api-reference)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk-api)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/video-style-transform-api-reference)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-api-reference)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-text-to-video-api-reference)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-keyframe-to-video-api-reference)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-reference-to-video-api-reference)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-lipsync-api-reference)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-motioncontrol-api-reference)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-upscale-api-reference)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-api-reference)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-video-generation-api-reference)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-object-ids)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-api-reference)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-text-to-video-api-reference)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-to-video-api-reference)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-image-to-video-api-reference)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-api-reference)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-generation-api-reference)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-keyframe-to-video-api-reference)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-reference-to-video-api-reference)


