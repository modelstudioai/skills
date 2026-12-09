# video generation api

百炼平台的视频生成 API 提供统一的异步调用接口，支持文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑、数字人、口型替换、动作迁移等多种任务。平台聚合了万相（Wan）、HappyWan、HappyHorse、爱诗（PixVerse）、可灵（Kling）、Vidu、MiniMax 等多个模型系列，开发者可通过同一套 HTTP 协议按需选择模型。所有视频生成任务均采用"创建任务 → 轮询获取结果"的两步异步模式，单次任务通常耗时 1–5 分钟。

## 支持的模型与功能

各模型系列的能力覆盖范围如下（详见 [视频生成](../../raw/model-api-reference/video-generation-api.md) 总览）：

| 模型系列 | 主要能力 | 特点 |
| --- | --- | --- |
| **万相 3.0** | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | All-in-One 统一模型，最长 30 秒，30 fps |
| **万相 2.7** | 文生视频、图生视频（首帧/首尾帧/续写）、参考生视频、视频编辑 | 多模态输入（文本/图像/音频/视频），新版协议 |
| **万相早期（2.1–2.6）** | 文生视频、图生视频、首尾帧、参考生视频、视频编辑、视频特效 | 旧版协议，部分能力已被 2.7/3.0 取代 |
| **万相-图生动作 / 视频换人** | 动作迁移、角色替换 | `wan2.2-animate-move` / `wan2.2-animate-mix`，分标准/专业模式 |
| **万相-数字人（s2v）** | 图片+音频驱动说话/唱歌/表演 | 需先调用 `wan2.2-s2v-detect` 检测图片合规 |
| **HappyWan** | 文生/图生/参考生视频、视频编辑、视频延长 | All-in-One，最长 45 秒，24 fps，最多 70 个参考输入（50 图 + 10 视频 + 10 音频） |
| **HappyHorse** | 文生视频、图生视频（首帧）、参考生视频、视频编辑 | 物理真实、运动流畅 |
| **爱诗 PixVerse** | 文生/图生（首帧/首尾帧）/参考生视频、对口型、动作模仿、视频超清（4K） | 需先在控制台开通授权 |
| **可灵 Kling** | 文生/图生/参考生视频、视频编辑、关键帧组合 | v3/v4 系列，v4 固定输出有声视频，最长 30 秒，支持 4K |
| **Vidu** | 文生/图生（首帧/首尾帧）/参考生视频 | 需先开通授权 |
| **MiniMax** | 文生/图生（首帧/尾帧/首尾帧）/多模态参考生视频 | 需先开通授权 |
| **人像驱动** | VideoRetalk 口型替换、视频风格重绘（8 种预设风格） | 仅北京地域 |

关于万相各版本的能力差异与推荐选型，参见 [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md)。

> **注意**：万相 2.7 的图生视频 API 为新版协议，统一支持首帧生视频、首尾帧生视频和视频续写三大任务，官方推荐优先选用；原基于首帧的接口（wan2.6 及更早）仅支持首帧生视频。文生视频与参考生视频的新版协议同样仅支持 wan2.7 模型，旧版协议对应 wan2.6/wan2.5/wan2.2/wanx2.1，请勿混用。

## 使用方式

### 前提条件

1. **地域一致性**：必须保证**模型、Endpoint URL 和 API Key 属于同一地域**，跨地域调用会失败。
2. **配置 API Key**：在百炼控制台获取对应地域的 API Key，并设置为环境变量 `DASHSCOPE_API_KEY`。
3. **服务开通**：爱诗、可灵、Vidu、MiniMax 等第三方模型需先在模型广场搜索并单击"立即开通"完成授权。
4. **SDK（可选）**：部分模型支持 DashScope SDK 调用，需另行安装。

```bash
# macOS/Linux
export DASHSCOPE_API_KEY="YOUR_API_KEY"
# Windows PowerShell
$env:DASHSCOPE_API_KEY="YOUR_API_KEY"
```

### Endpoint 域名

平台推荐使用业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com`，其中 `{WorkspaceId}` 为业务空间 ID。常用地域包括北京（`cn-beijing`）、新加坡（`ap-southeast-1`）、日本东京（`ap-northeast-1`）、德国法兰克福（`eu-central-1`）、美国弗吉尼亚（`us-east-1`）等。

> **注意**：不同模型对域名的支持存在差异。HappyWan 系列**仅支持业务空间专属域名**，不支持 DashScope 域名（`dashscope.aliyuncs.com`）；而 HappyHorse、万相等文档说明现有 DashScope 域名仍可正常使用，但建议迁移至新域名以获得更高稳定性。此外，人像驱动（VideoRetalk、视频风格重绘）、数字人 s2v、爱诗、可灵、Vidu、MiniMax 等文档明确标注**仅适用于华北2（北京）地域**。请以各模型文档为准。

### 异步调用流程

所有视频生成接口均为异步，分两步执行：

**步骤 1：创建任务**

向对应接口发送 `POST` 请求，返回 `task_id`。多数视频合成接口路径为：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

图生动作、视频换人、数字人、VideoRetalk 等则使用 `image2video/video-synthesis` 路径；数字人图像检测使用 `image2video/face-detect`。

**步骤 2：轮询获取结果**

使用 `task_id` 通过 `GET` 请求查询任务状态，直到任务完成并获得视频 URL。`task_id` 有效期为 **24 小时**，请勿重复创建任务，轮询即可。

### 关键请求头

| Header | 必选 | 说明 |
| --- | --- | --- |
| `Content-Type` | 是 | 固定 `application/json` |
| `Authorization` | 是 | `Bearer sk-xxxx`，即 API Key |
| `X-DashScope-Async` | 是 | 固定 `enable`，缺失将报错 `current user api does not support synchronous calls` |
| `X-DashScope-OssResourceResolve` | 条件 | 使用 `oss://` 前缀临时存储 URL 时必须设为 `enable`，否则报错 `No connection adapters were found for 'oss://...'` |

### 关键请求体参数

- `model`（必选）：模型名称，如 `wan2.2-s2v`、`video-style-transform`、`kling/kling-v4-video-generation` 等。
- `input`：输入内容对象，按任务类型传入 `prompt`（文本提示词）、`image_url`（首帧/参考图）、`audio_url`（音频）、视频 URL 等。
- `parameters`：输出控制参数，如分辨率、时长、宽高比、`style`（数字人场景 speech/sing/perform）、`template`（视频特效模板）等。

以数字人为例（参见 [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)）：

```bash
curl 'https://dashscope.aliyuncs.com/api/v1/services/aigc/image2video/video-synthesis' \
 --header 'X-DashScope-Async: enable' \
 --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
 --header 'Content-Type: application/json' \
 --data '{
     "model": "wan2.2-s2v",
     "input": {
         "image_url": "https://.../portrait.jpg",
         "audio_url": "https://.../input_audio.MP3"
     },
     "parameters": { "style": "speech" }
 }'
```

## 限制与注意事项

### 输出规格

- **时长与帧率**：万相 3.0 最长 30 秒 / 30 fps；HappyWan 最长 45 秒 / 24 fps；可灵 v3 为 3–15 秒、v4 为 3–30 秒。
- **分辨率**：可灵支持 std（720P）、pro（1080P）、4k；爱诗视频超清固定输出 4K（3840×2160）；数字人 s2v 提供 480P、720P 两档。
- **格式**：多数模型输出 MP4（可灵 v4 为 H.264）。

### 输入限制（以 VideoRetalk 为例）

参见 [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)：

- **视频**：mp4/avi/mov，≤300MB，2 秒 < 时长 < 120 秒，15–60 fps，H.264/H.265，边长 640–2048，人物正面近景。
- **音频**：wav/mp3/aac，≤30MB，2 秒 < 时长 < 120 秒，需清晰人声、去除噪音与背景音乐。
- **参考图**：jpeg/jpg/png/bmp/webp，≤10MB，需清晰正脸且出现在视频中。
- **文件链接**：仅支持公网可访问的 HTTP/HTTPS 链接，不支持本地路径；可使用平台临时存储空间上传后获取 URL。

数字人图像检测（`wan2.2-s2v-detect`）要求图像宽 high 在 [400, 7000] 像素范围内，支持 jpg/jpeg/png/bmp/webp。

### 计费与限流

部分模型按生成视频时长后付费。例如 VideoRetalk 单价 0.08 元/秒，免费额度 1800 秒，任务下发接口 RPS 限制为 1，同时处理中任务数为 1（其余排队）。具体计费请查阅各模型的资费与限流章节。

### 其他注意事项

- **视频特效模式**：万相图生视频特效仅需一张首帧图像，无需提示词（模型会忽略 `prompt`），通过 `template` 参数选择效果，且不同模型支持的模板不同，需确保 template 值与模型匹配。
- **可灵主体与音色**：主体 ID（`element_id`）和音色 ID 仅可来自官方库，不支持自定义创建或音色定制接口。
- **旧版接口路径差异**：万相 2.2 首尾帧生视频使用的是 `image2video/video-synthesis` 路径，与新版 `video-generation/video-synthesis` 不同，迁移时需注意。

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
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-general-api-reference)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-api-reference)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-to-video-api-reference)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-models)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk-api)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/video-style-transform-api-reference)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-text-to-video-api-reference)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-image-to-video-api-reference)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-api-reference)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-keyframe-to-video-api-reference)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-lipsync-api-reference)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-motioncontrol-api-reference)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-upscale-api-reference)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-api-reference)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-object-ids)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-api-reference)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-text-to-video-api-reference)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-to-video-api-reference)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-keyframe-to-video-api-reference)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-reference-to-video-api-reference)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-api-reference)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-generation-api-reference)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-video-generation-api-reference)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-reference-to-video-api-reference)


