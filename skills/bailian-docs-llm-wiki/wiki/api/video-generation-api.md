# video generation api

百炼平台的视频生成 API 提供统一的异步调用接口，支持文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑、数字人等多种能力。平台集成了万相（Wan）、HappyWan、HappyHorse、爱诗（PixVerse）、可灵（Kling）、Vidu、MiniMax 等多个模型系列，开发者可通过同一套 HTTP 协议按需选择不同模型。所有视频生成任务均采用"创建任务 → 轮询获取结果"的两步异步模式，典型耗时为 1–5 分钟。

## 支持的模型与功能

### 万相系列

万相是平台自研的核心视频生成模型家族，按版本分为当前主力版和早期版本：

| 模型 | 核心能力 | 最长时长 | 输出帧率 |
|------|---------|---------|---------|
| **万相 3.0**（All-in-One） | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | 30 秒 | 30 fps |
| **万相 2.7** | 文生视频、图生视频（首帧/首尾帧/续写）、参考生视频、视频编辑 | — | — |
| **万相 2.1–2.6**（旧版协议） | 文生视频、图生视频（首帧）、首尾帧生视频（2.2）、参考生视频（2.6）、视频编辑（2.1） | — | — |

此外还有专用子模型：
- **wan2.2-animate-move**：图生动作，将参考视频的动作迁移到人物图片，提供 `wan-std` / `wan-pro` 两种模式。
- **wan2.2-animate-mix**：视频换人，保留原视频场景替换角色。
- **wan2.2-s2v**：数字人，基于单张图片 + 音频生成说话/唱歌/表演视频，支持 480P/720P。调用前需先通过 `wan2.2-s2v-detect` 检测图片合规性。

详见 [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) 和 [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)。

> **注意**：万相 2.7 的文生视频、图生视频、参考生视频接口使用**新版协议**，仅支持 wan2.7 模型；万相 2.6 及更早模型使用**旧版协议**，两者请求体结构不同，不可混用。推荐新项目优先选用万相 3.0 或 2.7。

### HappyWan

全能参考（All-in-One）视频生成模型，统一支持文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑和视频延长。最长可生成 **45 秒**视频，默认输出帧率 **24 fps**。最多支持 70 个参考输入（50 张图片 + 10 个视频 + 10 个音频）。

详见 [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md)。

> **注意**：HappyWan 系列**仅支持业务空间专属域名**（`{WorkspaceId}.{region}.maas.aliyuncs.com`），不支持 DashScope 公共域名（`dashscope.aliyuncs.com`）。这与其他部分模型仍兼容旧域名的情况不同。

### HappyHorse

按功能拆分为独立接口的模型系列：
- **文生视频**：文本提示词生成物理真实、运动流畅的视频。
- **图生视频（首帧）**：以首帧图片为基础，结合文本引导生成视频。
- **参考生视频**：传入多张参考图像，融合主体角色生成视频。
- **视频编辑**：输入视频与参考图，完成风格变换、局部替换等编辑任务。

### 第三方模型

| 模型系列 | 支持能力 | 地域限制 |
|---------|---------|---------|
| **爱诗（PixVerse）** | 文生视频、图生视频（首帧/首尾帧）、参考生视频、视频对口型、动作模仿、视频超清（固定输出 4K） | 仅北京 |
| **可灵（Kling）** | v3-turbo/v3/v3-omni：文生/图生/参考/编辑；v4/v4-omni：关键帧任意组合、参考生视频、视频编辑，固定有声输出 | 仅北京 |
| **Vidu** | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | 仅北京 |
| **MiniMax** | 文生视频、图生视频（首帧/尾帧/首尾帧）、多模态参考生视频 | 仅北京 |

可灵 v4 系列支持最长 30 秒视频，分辨率最高 4K，宽高比包括 21:9、16:9、9:16、1:1。可灵还提供[官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)，可通过 `element_id` 引用预设角色。

### 人像驱动

- **VideoRetalk**：基于人物视频 + 音频生成口型匹配的新视频。仅支持北京地域，按视频时长计费（0.08 元/秒），同时处理任务数限制为 1。
- **视频风格重绘**：将视频转换为 8 种预设艺术风格（日式漫画、美式漫画、3D 卡通、国风水墨等）。

## 关键参数

### 请求头（Headers）

| 参数 | 必选 | 说明 |
|------|------|------|
| `Content-Type` | 是 | 固定 `application/json` |
| `Authorization` | 是 | `Bearer sk-xxxx`，使用对应地域的 API Key |
| `X-DashScope-Async` | 是 | 固定 `enable`，缺少将报错 `current user api does not support synchronous calls` |
| `X-DashScope-OssResourceResolve` | 条件 | 使用 `oss://` 前缀 URL 时必须设为 `enable` |

### 请求体核心字段

```json
{
  "model": "wan3.0-t2v-turbo",
  "input": {
    "prompt": "描述文本",
    "image_url": "首帧图片URL（图生视频时）",
    "audio_url": "音频URL（数字人/对口型时）",
    "video_url": "视频URL（编辑/续写时）"
  },
  "parameters": {
    "resolution": "720P",
    "duration": 5,
    "aspect_ratio": "16:9",
    "style": "speech"
  }
}
```

具体可用参数因模型而异，请查阅各模型的 API 参考文档。

### 响应与轮询

创建任务成功后返回 `task_id`（有效期 24 小时），通过 GET 请求轮询任务状态：

```
GET https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/tasks/{task_id}
```

任务完成后响应中包含生成视频的下载 URL。**请勿重复创建任务**，轮询即可。

## 使用方式

### 1. 前置准备

1. 在[百炼控制台模型广场](https://bailian.console.aliyun.com/cn-beijing/model/market)开通目标模型（第三方模型需单独点击"立即开通"并确认授权）。
2. 获取对应地域的 API Key，配置为环境变量 `DASHSCOPE_API_KEY`。
3. 确认模型所属地域，选择匹配的 Endpoint URL。

### 2. Endpoint URL 格式

**业务空间专属域名（推荐）**：
```
https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

支持的地域包括：`cn-beijing`（北京）、`ap-southeast-1`（新加坡）、`ap-northeast-1`（东京）、`eu-central-1`（法兰克福）、`us-east-1`（弗吉尼亚）等，具体可用区域因模型而异。

部分特殊接口路径不同：
- 图生动作 / 视频换人 / 数字人 / VideoRetalk：`/api/v1/services/aigc/image2video/video-synthesis`
- 数字人图像检测：`/api/v1/services/aigc/image2video/face-detect`
- 万相 2.2 首尾帧（旧版）：`/api/v1/services/aigc/image2video/video-synthesis`

### 3. 调用示例（curl）

```bash
# 步骤1：创建任务
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{
    "model": "wan3.0-t2v-turbo",
    "input": {
      "prompt": "一只猫在草地上奔跑"
    },
    "parameters": {
      "resolution": "720P",
      "duration": 5
    }
  }'

# 步骤2：轮询结果（替换 task_id）
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

部分模型（如万相 2.7 文生/图生视频）还支持通过 DashScope SDK 调用，需提前[安装 SDK](../../raw/preparations/install-sdk.md)。

## 限制和注意事项

### 地域一致性

**模型、Endpoint URL 和 API Key 必须属于同一地域**，跨地域调用将导致鉴权失败。华北2（北京）和新加坡拥有独立的 API Key 与请求地址，不可混用。

### 域名迁移

> **注意**：平台正在推动从 DashScope 公共域名迁移至业务空间专属域名。北京地域从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，新加坡从 `dashscope-intl.aliyuncs.com` 迁移至 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。现有公共域名仍可正常使用，但 HappyWan 等新模型已不再支持公共域名。建议所有新项目直接使用专属域名。

### 输入文件要求

- 上传的图片/视频/音频文件须为**公网可访问的 HTTP/HTTPS 链接**，不支持本地路径。可使用平台提供的临时存储空间上传本地文件。
- 使用临时存储获得的 `oss://` 前缀 URL 时，必须在请求头添加 `X-DashScope-OssResourceResolve: enable`。
- VideoRetalk 对输入有严格限制：视频 ≤300MB、2–120 秒、15–60fps、边长 640–2048；音频 ≤30MB、2–120 秒。
- 数字人图像检测要求图片宽高在 400–7000 像素范围内。

### 并发与限流

各模型的 RPS 限制和同时处理任务数不同。例如 VideoRetalk 的任务下发 RPS 为 1，同时处理中任务数为 1（其余排队）。高并发场景请关注各模型文档中的限流说明。

### 新旧协议区分

万相系列存在新旧两套请求协议。万相 2.7 及 3.0 使用新版协议，万相 2.6 及更早版本使用旧版协议，请求体结构不兼容。开发时务必根据所选模型版本使用对应的协议格式。

## 来源文档

- [HappyWan](../../raw/model-api-reference/video-generation-api/happywan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-api-reference)
- [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-video-generation-api-reference)
- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-api-reference)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-text-to-video-api-reference)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-image-to-video-api-reference)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-reference-to-video-api-reference)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-video-edit-api-reference)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-api-reference)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference)
- [视频生成](../../raw/model-api-reference/video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-api)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-api-reference)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-general-api-reference)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-models)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-to-video-api-reference)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk-api)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/video-style-transform-api-reference)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-api-reference)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-text-to-video-api-reference)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-image-to-video-api-reference)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-reference-to-video-api-reference)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-keyframe-to-video-api-reference)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-motioncontrol-api-reference)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-upscale-api-reference)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-lipsync-api-reference)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-api-reference)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-video-generation-api-reference)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-object-ids)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-text-to-video-api-reference)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-api-reference)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-keyframe-to-video-api-reference)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-to-video-api-reference)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-reference-to-video-api-reference)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-api-reference)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-generation-api-reference)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)


