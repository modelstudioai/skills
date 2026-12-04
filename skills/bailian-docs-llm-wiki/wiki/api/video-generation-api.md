# video generation api

百炼平台的视频生成 API 提供统一的异步调用接口，支持文生视频、图生视频、参考生视频、视频编辑等多种能力。平台集成了万相（Wan）、HappyHorse、爱诗（PixVerse）、可灵（Kling）、Vidu、MiniMax 等多个模型系列，开发者可通过同一套 HTTP 协议按需选择不同模型。所有视频生成任务均采用"创建任务 → 轮询获取结果"的异步模式，典型耗时为 1–5 分钟。

## 支持的模型与功能

### 万相系列

万相是百炼自研的视频生成模型家族，当前推荐使用 **万相 3.0** 和 **万相 2.7**。

| 模型版本 | 核心能力 | 说明 |
|---------|---------|------|
| [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | All-in-One 统一模型，最长 30 秒，30fps |
| [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) | 首帧生视频、首尾帧生视频、视频续写 | 支持多模态输入（文本/图像/音频/视频） |
| 万相2.7-文生视频 | 基于文本提示词生成视频 | 新版协议，仅支持 wan2.7 |
| 万相2.7-参考生视频 | 多角色互动、角色一致性保持 | 支持图片、视频、音频多模态输入 |
| 万相2.7-视频编辑 | 指令编辑、视频迁移 | 多模态输入 |
| 万相-图生动作 (`wan2.2-animate-move`) | 将参考视频动作迁移到人物图片 | 标准模式 `wan-std` / 专业模式 `wan-pro` |
| 万相-视频换人 (`wan2.2-animate-mix`) | 替换视频主角，保留场景光照 | 标准模式 / 专业模式 |
| 万相-数字人 (`wan2.2-s2v`) | 单张图片 + 音频生成说话/唱歌视频 | 仅限北京地域，需先调用图像检测接口 |

> **注意**：万相 2.1–2.6 为早期模型，使用旧版协议。新项目建议优先选用万相 3.0 或 2.7。早期模型的图生视频仅支持首帧，不支持首尾帧和视频续写。详见 [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)。

### HappyHorse

HappyHorse 提供四种视频生成能力：

- **文生视频**：输入文本提示词生成物理真实、运动流畅的视频
- **图生视频（基于首帧）**：以首帧图片为基础，支持文本引导
- **参考生视频**：传入多张参考图像，融合主体角色生成视频
- **视频编辑**：输入视频与参考图，完成风格变换、局部替换等任务

详细参数参见 [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)。

### 爱诗（PixVerse）

爱诗系列功能最为丰富，包括：文生视频、图生视频（首帧/首尾帧）、参考生视频、视频对口型、视频动作模仿、视频超清（固定输出 4K）。使用前需在控制台开通 PixVerse 服务。仅限北京地域。

### 可灵（Kling）

可灵提供多个模型版本，能力逐级递增：

| 模型 | 能力 | 输出规格 |
|------|------|---------|
| `kling-v3-turbo` | 文生视频、图生视频（首帧） | 720P/1080P，3–15 秒 |
| `kling-v3` | + 首尾帧 | 720P/1080P/4K，3–15 秒 |
| `kling-v3-omni` | + 参考生视频、视频编辑 | 同上 |
| `kling-v4` | 关键帧任意组合（首帧/中间帧/尾帧） | 720P/1080P/4K，3–30 秒，固定有声 |
| `kling-v4-omni-reference` | + 参考生视频、视频编辑 | 同上 |

可灵还提供官方主体库与音色库，通过 `element_id` 引用预设角色和场景。

### Vidu

支持文生视频、图生视频（首帧/首尾帧）、参考生视频。仅限北京地域，需在控制台开通。

### MiniMax

支持文生视频、图生视频（首帧/尾帧/首尾帧）、多模态参考生视频。仅限北京地域。

### 人像驱动

- **VideoRetalk**：基于人物视频和人声音频，生成口型匹配的新视频。按视频时长计费（0.08 元/秒），同时处理任务数限制为 1。
- **视频风格重绘**：将视频转换为 8 种预设艺术风格（日式漫画、美式漫画、3D 卡通、国风水墨等）。

## 调用方式

### 异步调用流程

所有视频生成 API 均采用异步模式，分两步完成：

**步骤 1：创建任务**

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -H 'X-DashScope-Async: enable' \
  -d '{
    "model": "<模型名称>",
    "input": { ... },
    "parameters": { ... }
  }'
```

返回 `task_id`，有效期 24 小时。

**步骤 2：轮询获取结果**

使用 `task_id` 发送 GET 请求查询任务状态，直到任务完成并获取视频 URL。请勿重复创建任务。

### 关键请求头

| Header | 必选 | 说明 |
|--------|------|------|
| `Content-Type` | 是 | 固定 `application/json` |
| `Authorization` | 是 | `Bearer sk-xxx`，使用对应地域的 API Key |
| `X-DashScope-Async` | 是 | 固定 `enable`，缺少将报错 |

### Endpoint URL

大部分模型使用统一的 endpoint 路径：

```
POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

部分特殊模型（图生动作、视频换人、数字人、VideoRetalk）使用：

```
POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/services/aigc/image2video/video-synthesis
```

> **注意**：万相 2.2 首尾帧生视频的 endpoint 路径为 `/api/v1/services/aigc/image2video/video-synthesis`，与其他万相模型的 `/video-generation/video-synthesis` 不同，请注意区分。

### 地域与域名

支持的地域包括：华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）等，具体可用区域因模型而异。

> **注意**：爱诗、可灵、Vidu、MiniMax、数字人、VideoRetalk、视频风格重绘目前**仅支持华北2（北京）地域**。万相 3.0 和 HappyHorse 支持多地域部署。跨地域调用（模型、URL、API Key 不属于同一地域）将导致失败。

建议使用业务空间专属域名以获得更好的性能和稳定性：
- 北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用。

## 关键参数

各模型的请求体结构统一为 `model` + `input` + `parameters`，但具体字段因模型和能力而异：

- **`model`**（必选）：模型名称，如 `wanx3.0-t2v-turbo`、`kling/kling-v3-video-generation` 等
- **`input.prompt`**：文本提示词，描述期望生成的视频内容
- **`input.image_url`**：输入图像的公网 URL（图生视频场景）
- **`input.video_url`**：输入视频的公网 URL（视频编辑/续写场景）
- **`input.audio_url`**：输入音频的公网 URL（数字人/对口型场景）
- **`parameters.resolution`**：输出分辨率，如 `720P`、`1080P`、`4k`
- **`parameters.duration`**：视频时长（秒）
- **`parameters.aspect_ratio`**：宽高比，如 `16:9`、`9:16`、`1:1`

万相早期模型还支持 `template` 参数用于视频特效（如 `flying` 魔法悬浮、`hanfu-1` 唐韵翩然），此时无需传入 [prompt](../guides/prompt.md)。

## 限制与注意事项

1. **文件上传**：输入素材（图片/视频/音频）必须为公网可访问的 HTTP/HTTPS 链接，不支持本地路径。可使用平台提供的临时存储空间上传本地文件。使用 `oss://` 前缀 URL 时，必须在请求头添加 `X-DashScope-OssResourceResolve: enable`。

2. **任务耗时**：视频生成通常 1–5 分钟，视频编辑（万相 2.1）约 5–10 分钟。`task_id` 有效期 24 小时。

3. **并发限制**：不同模型的 RPS 和同时处理任务数不同。例如 VideoRetalk 的 RPS 限制为 1，同时处理中任务数为 1。

4. **第三方模型开通**：爱诗、可灵、Vidu、MiniMax 需要在百炼控制台手动开通服务并完成授权后方可调用。

5. **数字人前置检测**：调用 `wan2.2-s2v` 前，必须先调用 `wan2.2-s2v-detect` 接口验证输入图片是否符合规范（分辨率 400–7000 像素，支持 jpg/jpeg/png/bmp/webp）。

6. **VideoRetalk 输入要求**：视频 2–120 秒、≤300MB、H.264/H.265 编码、边长 640–2048；音频 2–120 秒、≤30MB；需包含清晰正面人物。

7. **SDK 支持**：部分模型（万相 2.7 文生/图生视频、爱诗文生视频、Vidu 文生视频等）支持通过 DashScope SDK 调用，其余仅支持 HTTP。

## 来源文档

- [视频生成](../../raw/model-api-reference/video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-api)
- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-api-reference)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-text-to-video-api-reference)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-reference-to-video-api-reference)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-image-to-video-api-reference)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-video-edit-api-reference)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-api-reference)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-general-api-reference)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-to-video-api-reference)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-api-reference)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-models)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk-api)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/video-style-transform-api-reference)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-api-reference)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-image-to-video-api-reference)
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
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-api-reference)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-generation-api-reference)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-keyframe-to-video-api-reference)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-reference-to-video-api-reference)



