# video generation api

百炼平台的视频生成 API 提供统一的异步调用接口，支持万相、HappyHorse、爱诗（PixVerse）、可灵（Kling）、Vidu、MiniMax 等多个模型家族。所有模型共享相同的"创建任务 → 轮询获取"调用模式，开发者通过文本提示词、图像、视频或音频等多模态输入，即可生成文生视频、图生视频、参考生视频、视频编辑等多种类型的视频内容。

## 支持的模型与功能

### 万相系列

万相是百炼平台的核心视频生成模型家族，覆盖从基础生成到高级编辑的完整能力链：

- **万相3.0**（All-in-One）：统一支持文生视频、图生视频（首帧/首尾帧）和参考生视频，最长可生成 30 秒视频，输出帧率 30fps。详见 [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)。
- **万相2.7**：分为文生视频、图生视频（支持首帧/首尾帧/视频续写三大任务）、参考生视频（多模态输入保持角色一致性）、视频编辑（指令编辑和视频迁移）四个独立接口。其中 [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) 为新版协议，推荐优先选用。
- **早期模型（2.1–2.6）**：仍可使用但建议迁移至新版本。包括基于首帧的图生视频、文生视频、首尾帧生视频（2.2）、参考生视频（2.6）和视频编辑（2.1）。
- **专项能力**：图生动作（`wan2.2-animate-move`，将参考视频动作迁移到人物图片）、视频换人（`wan2.2-animate-mix`，替换视频主角保留场景）、数字人（`wan2.2-s2v`，基于图片和音频生成说话/唱歌/表演视频）。

> **注意**：万相2.7的文生视频和图生视频接口采用**新版协议**，仅支持 wan2.7 模型；旧版协议支持 wan2.6 及更早系列（wan2.5/wan2.2/wanx2.1），两者不可混用。新项目应直接使用新版协议。

### HappyHorse

HappyHorse 模型强调物理真实感和运动流畅性，提供四项能力：文生视频、图生视频（基于首帧）、参考生视频（多张参考图融合主体角色）、视频编辑（风格变换与局部替换）。详见 [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)。

### 第三方模型

| 模型家族 | 核心能力 | 地域限制 |
|---------|---------|---------|
| **爱诗（PixVerse）** | 文生视频、图生视频（首帧/首尾帧）、参考生视频、视频对口型、动作模仿、视频超清（固定输出4K） | 仅华北2（北京） |
| **可灵（Kling）** | v3/v4 系列，支持文生视频、关键帧生视频、参考生视频、视频编辑；v4 固定生成有声视频，最长30秒，最高4K | 仅华北2（北京） |
| **Vidu** | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | 仅华北2（北京） |
| **MiniMax** | 文生视频、图生视频（首帧/尾帧/首尾帧）、多模态参考生视频 | 仅华北2（北京） |

### 人像驱动

- **声动人像 VideoRetalk**：基于人物视频和人声音频，生成口型匹配的新视频。按生成时长计费（0.08元/秒），同时处理中任务数量限制为 1。
- **视频风格重绘**：将输入视频转换为 8 种预设艺术风格（日式漫画、美式漫画、3D卡通、国风水墨等）。

## 调用方式

### 异步调用流程

所有视频生成 API 均采用异步调用，任务耗时通常为 1–5 分钟（视频编辑约 5–10 分钟）。流程分两步：

**步骤1：创建任务**

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -H 'X-DashScope-Async: enable' \
  -d '{
    "model": "wan2.7-t2v-plus",
    "input": {
      "prompt": "一只猫在草地上奔跑"
    },
    "parameters": {
      "duration": 5,
      "resolution": "720P"
    }
  }'
```

返回 `task_id`，有效期 24 小时。**请勿重复创建任务**，使用同一 `task_id` 轮询即可。

**步骤2：轮询获取结果**

使用 `task_id` 发送 GET 请求查询任务状态，直到状态为完成并获取视频 URL。

### Endpoint URL

推荐使用业务空间专属域名（性能更优、稳定性更高）：

| 地域 | Endpoint |
|------|----------|
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com` |
| 德国（法兰克福） | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com` |
| 日本（东京） | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com` |

`{WorkspaceId}` 为业务空间 ID，可在百炼控制台的**业务空间详情**页面查看。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用。

> **注意**：部分专项模型（如图生动作、视频换人、数字人、VideoRetalk）使用的路径为 `/api/v1/services/aigc/image2video/video-synthesis`，而非通用的 `/video-generation/video-synthesis`，请根据具体模型文档确认。

### SDK 支持

万相系列和爱诗、Vidu 的部分接口支持 DashScope SDK（Python/Java）调用。使用前需安装 SDK 并配置 API Key 到环境变量。可灵、MiniMax 等第三方模型目前仅支持 HTTP 调用。

## 关键参数

### 必选请求头

| Header | 值 | 说明 |
|--------|---|------|
| `Content-Type` | `application/json` | 固定值 |
| `Authorization` | `Bearer sk-xxxx` | API Key 认证 |
| `X-DashScope-Async` | `enable` | **必须设置**，缺少将报错 |

### 常用请求体参数

- **`model`**（string，必选）：模型名称，如 `wan2.7-t2v-plus`、`kling/kling-v3-video-generation` 等。
- **`input.prompt`**（string）：文本提示词，描述期望生成的视频内容。
- **`input.image_url`**（string）：首帧图像 URL（图生视频时使用）。
- **`input.video_url`**（string）：参考视频 URL（视频编辑/动作迁移时使用）。
- **`input.audio_url`**（string）：音频 URL（数字人/对口型时使用）。
- **`parameters.duration`**（number）：视频时长（秒），不同模型支持范围不同。
- **`parameters.resolution`**（string）：分辨率，常见值为 `480P`、`720P`、`1080P`、`4k`。
- **`parameters.template`**（string）：特效模板名称（仅早期万相图生视频的特效模式使用，此时无需传入 prompt）。

### 文件上传

输入素材（图片/视频/音频）需提供公网可访问的 HTTP/HTTPS 链接。本地文件可通过平台提供的临时存储空间上传获取 `oss://` 前缀 URL，此时必须在请求头中添加 `X-DashScope-OssResourceResolve: enable`。

## 限制与注意事项

1. **地域一致性**：模型、Endpoint URL 和 API Key 必须属于同一地域，跨地域调用将失败。第三方模型（爱诗、可灵、Vidu、MiniMax）及人像驱动类模型目前仅支持华北2（北京）地域。

2. **服务开通**：第三方模型需在百炼控制台搜索对应模型卡片并点击"立即开通"后方可调用。

3. **并发与限流**：各模型有独立的 RPS 限制和同时处理中任务数量限制。例如 VideoRetalk 同时仅允许 1 个运行中任务，其余排队。

4. **输入规范**：
   - VideoRetalk 视频要求：mp4/avi/mov，≤300MB，2–120秒，15–60fps，边长 640–2048px，人物正面近景。
   - 数字人图像检测（`wan2.2-s2v-detect`）：图像宽高范围 400–7000px，需先通过检测再提交生成任务。
   - 可灵 v4 系列固定生成有声视频，支持 21:9 宽高比。

5. **新旧协议区分**：万相2.7的文生视频、图生视频、参考生视频接口为新版协议，与早期模型（2.1–2.6）的旧版协议不兼容。请根据所选模型版本使用对应的接口文档。

6. **task_id 有效期**：创建任务后返回的 `task_id` 有效期为 24 小时，超时后需重新创建任务。

## 来源文档

- [视频生成](../../raw/model-api-reference/video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-api)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-text-to-video-api-reference)
- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-api-reference)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-image-to-video-api-reference)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-api-reference)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-video-edit-api-reference)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-reference-to-video-api-reference)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-api-reference)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-general-api-reference)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-models)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-to-video-api-reference)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk-api)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/video-style-transform-api-reference)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-text-to-video-api-reference)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-api-reference)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-reference-to-video-api-reference)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-image-to-video-api-reference)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-keyframe-to-video-api-reference)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-motioncontrol-api-reference)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-lipsync-api-reference)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-upscale-api-reference)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-api-reference)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-video-generation-api-reference)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-object-ids)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-text-to-video-api-reference)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-to-video-api-reference)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-api-reference)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-api-reference)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-keyframe-to-video-api-reference)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-reference-to-video-api-reference)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-generation-api-reference)



