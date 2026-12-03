# video generation api

百炼平台的 Video Generation API 提供多模态视频生成与编辑能力，支持文生视频、图生视频（首帧/首尾帧）、参考生视频、视频编辑、动作迁移、口型同步等核心场景。所有模型均采用统一异步调用范式（创建任务 → 轮询获取），适用于生产环境集成。当前主流模型包括 HappyHorse、万相（WanX）、爱诗（PixVerse）、可灵（Kling）、Vidu 和 MiniMax。

## 支持的模型/功能

- **HappyHorse**：提供文生视频、图生视频（基于首帧）、参考生视频、视频编辑四类能力，强调物理真实性和运动流畅性 [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)。
- **万相（WanX）**：覆盖全栈视频能力，含万相2.7（推荐）、万相3.0（All-in-One）、早期2.1–2.6系列，以及专项模型如视频换人（`wan-animate-mix`）、图生动作（`wan-animate-move`）、数字人（`wan2.2-s2v`）和视频特效（仅限 legacy 首帧/首尾帧模型）[万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)。
- **爱诗（PixVerse）**：支持文生视频、首帧/首尾帧图生视频、参考生视频、视频对口型、动作模仿、视频超清六大能力，定位高可控性创作 [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md)。
- **可灵（Kling）**：提供 v3 与 v4 两代模型，v4 系列（`kling-v4-*`）支持关键帧任意组合（首/中/尾）、官方主体库调用及有声视频生成；v3 系列支持 4K 输出但不支持音频 [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)。
- **Vidu**：专注高质量长时序建模，支持文生视频、首帧/首尾帧图生视频、参考生视频，输出时长可达15秒，强调画面一致性与细节表现。
- **MiniMax**：支持文生视频、多模态参考生视频及首/尾/首尾帧图生视频，强调跨模态语义对齐能力。

> **注意**：万相2.7及以后版本已统一使用 `/api/v1/services/aigc/video-generation/video-synthesis` 接口路径；而部分早期模型（如万相2.2首尾帧）仍使用 `/api/v1/services/aigc/image2video/video-synthesis`（见[万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)），二者不可混用。

## 关键参数

所有视频生成接口共用以下核心参数结构：

- **请求头（Headers）**
  - `Content-Type: application/json`（必选）
  - `Authorization: Bearer <API_KEY>`（必选）
  - `X-DashScope-Async: enable`（必选，异步模式强制启用）

- **请求体（Body）**
  - `model`（string，必选）：模型标识符，例如 `"wan2.7"`、`"vidu/viduq3-pro_text2video"`、`"kling/kling-v4-omni-reference-video-generation"`。
  - `input`（object，必选）：根据任务类型变化：
    - 文生视频：`{"prompt": "描述文本"}`
    - 图生视频（首帧）：`{"image_url": "https://...", "prompt": "描述文本"}`
    - 图生视频（首尾帧）：`{"first_frame_url": "...", "last_frame_url": "...", "prompt": "..."}`  
    - 参考生视频：`{"reference_urls": ["..."], "prompt": "..."}`（支持图片/视频混合）
    - 视频编辑：`{"video_url": "...", "prompt": "编辑指令", "reference_image_url": "..."}`（可选）
  - `parameters`（object，可选）：控制生成质量与格式，常见字段：
    - `size`：宽高比，如 `"16:9"`、`"9:16"`、`"1:1"`
    - `duration`：视频时长（秒），范围因模型而异（如 Kling 为 3–30s，Vidu 为 3–15s）
    - `frame_rate`：帧率（默认 24 或 30）
    - `style` / `template`：预设风格或特效模板（如万相视频特效需传 `template: "flying"`）

## 使用方式

1. **开通服务与配置环境**  
   在阿里云百炼控制台开通对应模型（如 [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md) 或 [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md)），获取所属地域的 API Key，并配置至环境变量 `DASHSCOPE_API_KEY`。

2. **构造请求 URL**  
   使用业务空间专属域名（**强烈推荐**）：  
   `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`  
   其中 `{WorkspaceId}` 为控制台「业务空间详情」中查看的 ID，`{region}` 如 `cn-beijing`、`ap-southeast-1`。  
   > **注意**：旧版通用域名 `https://dashscope.aliyuncs.com` 仍可用，但性能与稳定性低于专属域名。

3. **发起异步任务**  
   发送 `POST` 请求提交任务，成功后返回 JSON 响应，含 `task_id` 字段（有效期 24 小时）。

4. **轮询获取结果**  
   使用 `GET https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/tasks/{task_id}` 查询状态，当 `status == "SUCCESS"` 时，`output.video_url` 即为生成视频的直链。

## 限制和注意事项

- **地域强绑定**：模型、Endpoint URL 与 API Key 必须属于同一地域（如华北2北京），跨地域调用将直接失败。各模型文档均明确要求此约束，是高频错误根源。
- **输入文件规范**：  
  - 图片：支持 JPG/JPEG/PNG/BMP/WEBP，≤10 MB，分辨率建议 720P–4K；  
  - 视频：支持 MP4/AVI/MOV，≤300 MB，时长 2–120 秒，帧率 15–60 fps；  
  - 音频：支持 WAV/MP3/AAC，≤30 MB，时长 2–120 秒，需纯净人声。
- **任务并发与配额**：多数模型（如 VideoRetalk）限制 RPS=1 且同时运行中任务数 ≤1；免费额度按模型独立计算（如 VideoRetalk 免费 1800 秒/月）。
- **模型协议差异**：万相2.7+、HappyHorse、Vidu、PixVerse、Kling、MiniMax 均使用统一 `/video-synthesis` 路径；但万相2.2首尾帧、数字人 `wan2.2-s2v`、VideoRetalk 等少数模型仍使用 `/image2video/video-synthesis` 或 `/face-detect`（见[数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)），调用前务必核对模型文档。
- **URL 安全要求**：所有媒体文件必须通过公网可访问的 HTTP/HTTPS 链接传入；若使用 OSS 临时 URL，需额外添加请求头 `X-DashScope-OssResourceResolve: enable`，否则报错 `No connection adapters were found for 'oss://...'`。

## 来源文档

- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)


