# video generation api

百炼平台的视频生成 API 提供统一的异步调用接口，支持文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑、数字人驱动等多种任务类型。平台聚合了万相（Wan）、HappyWan、HappyHorse、爱诗（PixVerse）、可灵（Kling）、Vidu、MiniMax 等多个模型系列，开发者可通过同一套 HTTP 协议按需选择模型，完成从文本到视频、图片到视频、视频风格变换等全流程创作。

## 支持的模型与功能

### 万相系列（Wan）

万相是百炼自研的视频生成模型家族，覆盖从早期版本到最新的全能模型：

- **万相 3.0**：全能参考（All-in-One）模型，统一支持文生视频、图生视频（首帧/首尾帧）和参考生视频，最长生成 **30 秒**视频，输出帧率 **30 fps**。详见 [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)。
- **万相 2.7**：按任务拆分为独立接口——[文生视频](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)、[图生视频](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)（支持首帧/首尾帧/视频续写）、[参考生视频](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md)（多模态输入，保持角色形象和音色一致性）、[视频编辑](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md)（指令编辑和视频迁移）。
- **早期模型（2.1–2.6）**：仍可使用旧版协议调用，包括基于首帧的图生视频、首尾帧生视频（2.2）、文生视频、参考生视频（2.6）及视频编辑（2.1 VACE）。推荐优先选用 2.7 或 3.0 新版接口。
- **专项能力**：[图生动作](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md)（wan2.2-animate-move，将参考视频动作迁移到人物图片）、[视频换人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md)（wan2.2-animate-mix，保留原视频场景替换角色）、[数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)（wan2.2-s2v，单张图片+音频驱动说话/唱歌/表演视频）。

> **注意**：万相 2.7 图生视频采用**新版协议**，仅支持 wan2.7 模型；早期模型（wan2.6 及以下）需使用旧版协议接口，两者请求体结构不同，不可混用。

### HappyWan

HappyWan 是全能参考视频生成模型，支持文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑和视频延长。最长可生成 **45 秒**视频，默认输出帧率 **24 fps**，最多支持 **70 个参考输入**（50 张图片 + 10 个视频 + 10 个音频）。详见 [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md)。

> **注意**：HappyWan 系列**仅支持业务空间专属域名**（`{WorkspaceId}.{region}.maas.aliyuncs.com`），不支持 DashScope 域名（`dashscope.aliyuncs.com`）。这与其他部分模型仍兼容旧域名的情况不同。

### HappyHorse

HappyHorse 按功能拆分为四个独立接口：[文生视频](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)、[图生视频-基于首帧](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md)、[参考生视频](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md)（多张参考图像融合）、[视频编辑](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md)（风格变换、局部替换）。强调物理真实感和运动流畅性。

### 第三方模型

| 模型系列 | 核心能力 | 地域限制 |
|---------|---------|---------|
| **爱诗（PixVerse）** | 文生视频、图生视频（首帧/首尾帧）、参考生视频、视频对口型、动作模仿、视频超清（固定输出 4K） | 仅北京 |
| **可灵（Kling）** | v3 系列：文/图/参考/编辑；v4 系列：关键帧任意组合、有声视频、最高 4K、最长 30 秒 | 仅北京 |
| **Vidu** | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | 仅北京 |
| **MiniMax** | 文生视频、图生视频（首帧/尾帧/首尾帧）、多模态参考生视频 | 仅北京 |

### 人像驱动

- **VideoRetalk**：基于人物视频和人声音频，生成口型匹配的新视频。仅支持北京地域，按视频时长计费（0.08 元/秒），同时处理中任务数限制为 1。
- **视频风格重绘**：将输入视频转换为 8 种预设艺术风格（日式漫画、美式漫画、3D 卡通、国风水墨等）。仅支持北京地域。

## 关键参数

所有视频生成 API 共享以下核心请求结构：

### 请求头（Headers）

| 参数 | 必选 | 说明 |
|------|------|------|
| `Content-Type` | 是 | 固定 `application/json` |
| `Authorization` | 是 | `Bearer sk-xxxx`，使用对应地域的 API Key |
| `X-DashScope-Async` | 是 | 固定 `enable`，缺少将报错 "current user api does not [support](../guides/support.md) synchronous calls" |

### 请求体（Request Body）

| 参数 | 类型 | 说明 |
|------|------|------|
| `model` | string | 模型名称，如 `wanx3.0-t2v-plus`、`kling/kling-v3-video-generation` 等 |
| `input` | object | 输入内容，包含 `prompt`（文本提示词）、`image_url`（图片 URL）、`video_url`（视频 URL）、`audio_url`（音频 URL）等，具体字段因模型和任务而异 |
| `parameters` | object | 生成参数，常见字段包括 `duration`（时长）、`resolution`（分辨率）、`aspect_ratio`（宽高比）、`fps`（帧率）、`seed`（随机种子）等 |

### 各模型差异化参数示例

- **万相 3.0 / HappyWan**：支持 `ref_image_urls`（参考图片列表）、`ref_video_urls`（参考视频列表）、`ref_audio_urls`（参考音频列表）等多模态参考输入。
- **可灵 v4**：支持 `element_id`（官方主体库 ID）和音色 ID，固定生成有声视频；分辨率模式 `std`/`pro`/`4k`，宽高比新增 `21:9`。
- **爱诗-视频超清**：无需 [prompt](../guides/prompt.md)，固定输出 3840×2160 分辨率。
- **数字人 wan2.2-s2v**：`parameters.style` 支持 `speech`（说话）、`sing`（唱歌）、`perform`（表演）三种场景；分辨率可选 480P / 720P。
- **万相-图生动作 / 视频换人**：提供 `wan-std`（标准）和 `wan-pro`（专业）两种服务模式，画质和计费不同。

## 使用方式

### 调用流程

所有视频生成 API 均采用**异步调用**，流程统一为两步：

1. **创建任务**：发送 `POST` 请求提交生成参数，接口立即返回 `task_id`。
2. **轮询结果**：使用 `task_id` 发送 `GET` 请求查询任务状态，直到任务完成获取视频 URL。`task_id` 有效期为 **24 小时**，请勿重复创建任务。

典型耗时为 **1–5 分钟**（视频编辑类任务可能达 5–10 分钟）。

### Endpoint URL

大部分模型使用统一的视频合成路径：

```
POST https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

部分专项模型（图生动作、视频换人、数字人、首尾帧旧版）使用：

```
POST https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/image2video/video-synthesis
```

其中 `{WorkspaceId}` 为业务空间 ID，`{region}` 为地域标识（如 `cn-beijing`、`ap-southeast-1`）。

### 多地域支持

万相系列、HappyWan、HappyHorse 支持多地域部署：

| 地域 | region 标识 |
|------|------------|
| 华北2（北京） | `cn-beijing` |
| 新加坡 | `ap-southeast-1` |
| 日本（东京） | `ap-northeast-1` |
| 德国（法兰克福） | `eu-central-1` |
| 美国（弗吉尼亚） | `us-east-1` |

> **注意**：第三方模型（爱诗、可灵、Vidu、MiniMax）以及人像驱动、数字人等专项模型**仅支持华北2（北京）地域**。跨地域调用将导致鉴权失败。

### SDK 支持

部分模型（万相 2.7 文生/图生视频、爱诗文生/图生视频、Vidu 文生视频等）同时支持 DashScope SDK 调用，需提前安装 SDK。其余模型仅支持 HTTP 调用。

### 示例代码（curl）

```bash
# 步骤1：创建任务
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -H 'X-DashScope-Async: enable' \
  -d '{
    "model": "wanx3.0-t2v-plus",
    "input": {
      "prompt": "一只猫在草地上奔跑"
    },
    "parameters": {
      "duration": 5,
      "resolution": "720p"
    }
  }'

# 步骤2：查询结果（替换 TASK_ID）
curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/TASK_ID' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY'
```

## 限制和注意事项

### 地域与域名一致性

**模型、Endpoint URL 和 API Key 必须属于同一地域**，跨地域调用将失败。建议迁移至业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`），旧域名（`dashscope.aliyuncs.com`）目前仍可用但不推荐。

### 输入文件要求

- 上传的图片、视频、音频文件需为**公网可访问的 HTTP/HTTPS 链接**，不支持本地路径。可使用平台提供的临时存储空间上传本地文件获取 URL。
- 使用 `oss://` 前缀 URL 时，必须在请求头中添加 `X-DashScope-OssResourceResolve: enable`，否则报错。
- VideoRetalk 对输入有严格限制：视频 ≤300MB、2–120 秒、15–60fps、边长 640–2048；音频 ≤30MB、2–120 秒。

### 并发与限流

各模型的 RPS 限制和同时处理中任务数不同。例如 VideoRetalk 的任务下发 RPS 为 1，同时处理中任务数为 1（其余排队）。具体限流策略请查阅各模型的 API 文档。

### 新旧协议兼容

万相 2.7 的文生视频、图生视频、参考生视频接口采用**新版协议**，与早期模型（2.1–2.6）的旧版协议请求体结构不同。调用时务必确认 `model` 字段与协议版本匹配。

### 第三方模型开通

爱诗、可灵、Vidu、MiniMax 等第三方模型需在百炼控制台手动开通服务并确认授权后方可调用。

## 来源文档

- [HappyWan](../../raw/model-api-reference/video-generation-api/happywan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-api-reference)
- [视频生成](../../raw/model-api-reference/video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-api)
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
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk-api)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/video-style-transform-api-reference)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-api-reference)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-text-to-video-api-reference)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-image-to-video-api-reference)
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
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-keyframe-to-video-api-reference)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-reference-to-video-api-reference)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-api-reference)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-generation-api-reference)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)


