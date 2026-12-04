# video generation api

百炼平台的视频生成 API 提供统一的异步调用接口，支持文生视频、图生视频（首帧/首尾帧）、参考生视频、视频编辑、数字人、动作迁移、口型替换、风格重绘等多种任务。平台聚合了万相（Wan）、HappyHorse、爱诗（PixVerse）、可灵（Kling）、Vidu、MiniMax 等多个模型系列，开发者可通过同一套 HTTP 协议按需选择模型。所有视频生成任务均采用"创建任务 → 轮询获取结果"的两步异步流程，单次任务通常耗时 1–5 分钟。

## 支持的模型与功能

### 万相（Wan）系列

万相是平台自研的视频生成模型族，覆盖从早期 2.1 到最新 3.0 的多个版本，详见 [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md)。

| 模型版本 | 核心能力 | 说明 |
|---|---|---|
| **万相 3.0** | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | All-in-One 统一模型，最长 30 秒，30fps |
| **万相 2.7** | 文生视频、图生视频（首帧/首尾帧/续写）、参考生视频、视频编辑 | 新版协议，支持多模态输入（文本/图像/音频/视频），推荐优先选用 |
| **万相 2.1–2.6** | 文生视频、图生视频（首帧）、首尾帧生视频（2.2）、参考生视频（2.6）、视频编辑（2.1） | 旧版协议，各子任务使用独立模型 |
| **wan2.2-animate-move** | 图生动作 | 将参考视频的动作迁移到人物图片，提供 `wan-std` / `wan-pro` 两种模式 |
| **wan2.2-animate-mix** | 视频换人 | 保留原视频场景，替换主角为指定人物图片 |
| **wan2.2-s2v** | 数字人 | 基于单张图片 + 音频生成说话/唱歌/表演视频，需先调用 `wan2.2-s2v-detect` 检测图片合规性 |

> **注意**：万相 2.7 的图生视频 API 已统一支持首帧、首尾帧和视频续写三大任务，而早期版本（2.1–2.6）的首帧生视频和首尾帧生视频分别使用不同的模型和接口路径（`image2video` vs `video-generation`）。新项目建议直接使用万相 2.7 或 3.0，参见 [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) 中的升级说明。

### HappyHorse 系列

HappyHorse 提供四个独立的视频生成能力，详见 [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)：

- **文生视频**：输入文本提示词生成视频
- **图生视频（基于首帧）**：以首帧图片为基础，结合文本引导生成视频
- **参考生视频**：传入多张参考图像，融合主体角色生成视频
- **视频编辑**：输入视频与参考图，结合文本指令完成风格变换、局部替换等编辑任务

### 爱诗（PixVerse）系列

爱诗提供丰富的视频生成与处理能力，仅限华北2（北京）地域，使用前需在控制台开通服务：

- 文生视频、图生视频（首帧/首尾帧）、参考生视频
- **视频对口型**：输入视频 + 音频（或 TTS 文本），生成口型同步视频
- **视频动作模仿**：将参考视频的动作迁移到目标角色
- **视频超清**：将输入视频超分辨率处理至 4K（3840×2160）

### 可灵（Kling）系列

可灵提供多个版本的视频生成模型，仅限华北2（北京）地域：

| 模型 | 能力 | 输出规格 |
|---|---|---|
| kling-v3-turbo | 文生视频、图生视频（首帧） | 720P/1080P，3–15 秒 |
| kling-v3 | 文生视频、图生视频（首帧/首尾帧） | 720P/1080P/4K，3–15 秒 |
| kling-v3-omni | 文生视频、图生视频、参考生视频、视频编辑 | 720P/1080P/4K，3–15 秒 |
| kling-v4 | 文生视频、关键帧生视频（任意组合） | 720P/1080P/4K，3–30 秒，固定有声 |
| kling-v4-omni-reference | 文生视频、关键帧、参考生视频、视频编辑 | 720P/1080P/4K，3–30 秒，固定有声 |

可灵还提供官方主体库与音色库，通过 `element_id` 引用预设角色和场景，不支持自定义主体创建。

### Vidu 系列

Vidu 支持文生视频、图生视频（首帧/首尾帧）、参考生视频，仅限华北2（北京）地域。

### MiniMax

MiniMax 支持文生视频、图生视频（首帧/尾帧/首尾帧）及多模态参考生视频，仅限华北2（北京）地域。

### 人像驱动

- **VideoRetalk（声动人像）**：基于人物视频 + 人声音频，生成口型匹配的新视频。按生成视频时长计费（0.08 元/秒），同时仅允许 1 个任务运行。
- **视频风格重绘**：将视频转换为 8 种预设艺术风格（日式漫画、美式漫画、3D 卡通、国风水墨等）。

## 调用方式

### 异步两步流程

所有视频生成 API 均采用异步调用，流程统一为：

1. **创建任务**：发送 POST 请求，获取 `task_id`
2. **轮询结果**：使用 `task_id` 发送 GET 请求，直到任务完成并返回视频 URL

`task_id` 有效期为 **24 小时**，请勿重复创建任务。

### Endpoint URL

大部分模型使用统一的 endpoint 路径：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

部分模型（如万相早期的首尾帧生视频、图生动作、视频换人、数字人、VideoRetalk）使用不同路径：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2video/video-synthesis
```

> **注意**：万相 2.2 首尾帧生视频使用的是 `image2video/video-synthesis` 路径，而万相 2.7 及 3.0 的所有任务（包括首尾帧）统一使用 `video-generation/video-synthesis` 路径。迁移时请注意区分。

### 请求头

| Header | 值 | 必选 |
|---|---|---|
| `Content-Type` | `application/json` | 是 |
| `Authorization` | `Bearer sk-xxxx`（API Key） | 是 |
| `X-DashScope-Async` | `enable` | 是 |

缺少 `X-DashScope-Async: enable` 将报错：`current user api does not support synchronous calls`。

若使用平台临时存储空间上传文件后获取的 `oss://` 前缀 URL，还需添加 `X-DashScope-OssResourceResolve: enable`。

### 请求体结构

```json
{
  "model": "模型名称",
  "input": {
    "prompt": "文本提示词",
    "image_url": "首帧图片URL",
    "video_url": "参考视频URL",
    "audio_url": "音频URL"
  },
  "parameters": {
    // 模型特定参数，如分辨率、时长、风格等
  }
}
```

具体的 `input` 字段和 `parameters` 因模型而异，请查阅各模型的 API 参考文档。

### SDK 支持

部分模型（万相系列、爱诗文生视频/图生视频、Vidu 文生视频等）支持通过 DashScope SDK 调用，需提前安装 SDK。其余模型仅支持 HTTP 调用。

## 地域与域名

### 地域一致性要求

**模型、Endpoint URL 和 API Key 必须属于同一地域**，跨地域调用将失败。

### 各地域支持情况

| 地域 | 支持的模型系列 |
|---|---|
| 华北2（北京） | 全部模型 |
| 新加坡 | 万相系列、HappyHorse |
| 美国（弗吉尼亚） | 万相系列、HappyHorse |
| 德国（法兰克福） | 万相系列、HappyHorse |
| 日本（东京） | 万相系列、HappyHorse |
| 中国香港 | 万相 3.0 |

爱诗、可灵、Vidu、MiniMax、VideoRetalk、视频风格重绘、数字人等模型**仅限华北2（北京）地域**。

### 域名迁移

平台推荐使用业务空间专属域名以获得更好的性能和稳定性：

- 北京：`https://dashscope.aliyuncs.com` → `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`https://dashscope-intl.aliyuncs.com` → `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

`{WorkspaceId}` 为业务空间 ID，可在百炼控制台的**业务空间详情**页面查看。旧域名仍可正常使用。

> **注意**：部分早期文档（如 [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) 和 VideoRetalk）的示例代码仍使用旧域名 `dashscope.aliyuncs.com`，实际开发中建议统一使用新的业务空间专属域名。

## 限制与注意事项

### 通用限制

- 视频生成任务通常耗时 **1–5 分钟**，万相 2.1 视频编辑约 **5–10 分钟**
- `task_id` 有效期 **24 小时**，过期后无法查询结果
- 输入文件（图片/视频/音频）仅支持公网可访问的 HTTP/HTTPS 链接，本地文件需通过平台临时存储空间上传获取 URL
- 第三方模型（爱诗、可灵、Vidu、MiniMax）需先在百炼控制台搜索对应模型并**开通服务**

### 模型特定限制

- **万相 3.0**：最长生成 30 秒视频，输出帧率 30fps
- **可灵 v3 系列**：视频时长 3–15 秒；v4 系列扩展至 3–30 秒，且固定生成有声视频
- **VideoRetalk**：输入视频 ≤300MB、2–120 秒、15–60fps、边长 640–2048px；音频 ≤30MB、2–120 秒；同时仅 1 个任务运行
- **数字人 wan2.2-s2v**：输入图片分辨率宽高范围 [400, 7000] 像素；需先调用 `wan2.2-s2v-detect` 接口验证图片合规
- **爱诗视频超清**：固定输出 4K（3840×2160）分辨率
- **万相早期特效模式**：使用 `template` 参数选择预设特效，此时无需传入 prompt，仅需一张首帧图像

### 新旧协议差异

万相 2.7 的文生视频、图生视频、参考生视频接口标注为**新版协议**，仅支持 wan2.7 模型；万相 2.6 及更早版本的对应接口为**旧版协议**。两套协议的请求体结构存在差异，不可混用。万相 3.0 作为 All-in-One 模型，进一步统一了多种任务的调用方式。

## 来源文档

- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md)


