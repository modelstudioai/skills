# video generation api

百炼平台提供多种视频生成模型的 API 接入能力，覆盖文生视频、图生视频（首帧/首尾帧）、参考生视频、视频编辑、对口型、动作模仿、风格重绘等核心场景。所有视频类 API 均采用统一异步调用范式（创建任务 → 轮询获取），支持多地域部署与业务空间专属域名，适用于生产级视频内容生成需求。

## 支持的模型/功能

当前平台提供四大主力视频模型系列，能力定位清晰，部分模型支持多模态融合输入：

- **HappyHorse**：专注物理真实感与运动流畅性，提供[文生视频](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)、[图生视频-基于首帧](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md)、[参考生视频](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md)和[视频编辑](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md)四类能力。
- **万相（WanX）**：功能最全的通用视频模型家族，包含：
  - `wan3.0`：All-in-One 统一模型，支持文生、图生（首帧/首尾帧）、参考生视频，最长30秒，30fps；
  - `wan2.7`：新版协议模型，全面替代早期版本，支持图生、文生、参考生、视频编辑；
  - `wan2.2` 及更早：提供数字人（s2v）、图生动作（animate-move）、视频换人（animate-mix）等垂直能力。
- **爱诗（PixVerse）**：强调创意表达与可控性，支持文生视频、首帧/首尾帧生视频、参考生视频、[视频对口型](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md)、[视频动作模仿](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md)及[视频超清](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md)。
- **可灵（Kling）与 Vidu**：面向高保真与长时序生成，Kling v4 支持关键帧（首/中/尾）任意组合与官方主体库调用；Vidu 提供专业级文生/图生/参考生能力，输出规格精细。

> **注意**：万相2.1–2.6 系列（如 `legacy-image-to-video-api-reference.md`）已被 `wan2.7` 新版协议取代，文档明确提示“推荐优先选用”新接口，旧版仅作兼容保留，不建议新项目接入。

## 关键参数

所有视频生成 API 共享以下核心参数结构（以 HTTP 请求为例）：

- **请求头（Headers）**
  - `Content-Type: application/json`（必选）
  - `Authorization: Bearer <API_KEY>`（必选，需与模型地域匹配）
  - `X-DashScope-Async: enable`（必选，异步模式强制启用；缺失将报错 `"current user api does not support synchronous calls"`）

- **请求体（Request Body）**
  - `model`（string，必选）：具体模型标识符，例如：
    - `happyhorse/happyhorse-t2v`（文生）
    - `wan3/wan3-video-generation`（万相3.0）
    - `pixverse/pixverse-text2video`（爱诗文生）
    - `kling/kling-v4-omni-reference-video-generation`（可灵v4全能）
    - `video-style-transform`（风格重绘）
  - `input`（object，结构依模型而异）：
    - 文生：`{"prompt": "描述文本"}`
    - 图生（首帧）：`{"image_url": "https://...", "prompt": "描述文本"}`
    - 首尾帧：`{"first_frame_url": "...", "last_frame_url": "...", "prompt": "..."}`  
    - 参考生：`{"reference_urls": ["img1.jpg", "vid.mp4"], "prompt": "..."}`（万相/爱诗支持多图/视频）
    - 数字人：`{"image_url": "...", "audio_url": "..."}`（wan2.2-s2v）
  - `parameters`（object，可选）：控制生成细节，如分辨率（`std`/`pro`/`4k`）、宽高比（`16:9`/`9:16`/`1:1`）、时长（秒）、风格模板（如 `template: "flying"` 用于万相特效）等。

## 使用方式

所有视频 API 均遵循标准异步流程，无例外：

1. **步骤1：创建任务获取 `task_id`**  
   向对应地域的 Endpoint 发起 `POST` 请求（URL 格式统一为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`）。  
   > **注意**：`{WorkspaceId}` 必须替换为控制台业务空间详情页中的真实 ID；北京地域 URL 为 `cn-beijing.maas.aliyuncs.com`，新加坡为 `ap-southeast-1.maas.aliyuncs.com`，其他地域同理。部分模型（如 `wan2.2-s2v-detect`、`videoretalk`）使用 `/aigc/image2video/...` 路径，属特例，详见各模型文档。

2. **步骤2：轮询获取结果**  
   使用返回的 `task_id`，向 `GET https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/tasks/{task_id}` 轮询状态（建议间隔 ≥5 秒）。  
   - 成功时响应含 `output.video_url`（直链，有效期通常为24小时）；
   - `task_id` 有效期统一为 **24 小时**，超时需重新提交任务。

> **注意**：`wan2.2-s2v` 数字人模型需额外前置调用 `face-detect` 接口校验图片合规性，该检测接口路径为 `/aigc/image2video/face-detect`，与主生成接口不同 [原文标题](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)。

## 限制和注意事项

- **地域强一致性**：模型、Endpoint URL 与 API Key **必须属于同一地域**（如北京地域模型 + 北京 URL + 北京 API Key），跨地域调用必然失败。此规则在所有模型文档中被反复强调，是首要排查点。
- **异步耗时**：典型任务处理时间为 1–5 分钟（数字人/超清等复杂任务可达 10 分钟），务必采用轮询而非同步等待。
- **输入文件要求**：
  - 图片：支持 JPG/JPEG/PNG/BMP/WEBP；公网可访问 URL；分辨率建议 512×512 至 1024×1024。
  - 视频/音频：需符合各模型文档明确限制（如 VideoRetalk 要求视频 2–120 秒、H.264 编码、人脸正面近景）。
- **配额与计费**：多数模型按生成视频时长（秒）或分辨率档位计费，免费额度有限（如 VideoRetalk 为 1800 秒/月），详情见各模型资费说明。
- **路径差异警示**：绝大多数视频生成接口使用 `/aigc/video-generation/video-synthesis` 路径，但 `wan2.2-s2v-detect`、`videoretalk`、`wan2.2-animate-move` 等模型使用 `/aigc/image2video/...` 路径，调用时需严格核对 [原文标题](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)。

## 来源文档

- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md)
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
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md)


