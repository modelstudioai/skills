# video generation api

百炼平台的视频生成 API 覆盖万相（Wan）、HappyWan、HappyHorse 等自研模型，以及爱诗（PixVerse）、可灵（Kling）、Vidu、MiniMax 等第三方模型，能力包括文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑与延长、数字人、动作迁移、口型替换、风格重绘与视频超清。除少数检测类接口外，所有生成任务均为**异步调用**：先创建任务拿到 `task_id`，再轮询获取结果。各模型的能力矩阵与入口见 [视频生成](../../raw/model-api-reference/video-generation-api.md)。

## 支持的模型与功能

| 模型系列 | 主要能力 | 参考文档 |
| --- | --- | --- |
| HappyWan | All-in-One：文生/图生（首帧、尾帧、首尾帧）/参考生视频、视频编辑、视频延长 | [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md) |
| HappyHorse | 文生视频、图生视频（首帧）、参考生视频（多参考图）、视频编辑 | [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md) |
| 万相 3.0 | All-in-One：文生视频、图生视频（首帧/首尾帧）、参考生视频 | [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) |
| 万相 2.7 | 图生视频（首帧/首尾帧/视频续写）、文生视频、参考生视频（图/视频/音频多模态）、视频编辑（指令编辑、视频迁移） | [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) |
| 万相 2.1–2.6（早期） | 首帧生视频、首尾帧生视频（2.2）、文生视频、参考生视频（2.6）、视频编辑（2.1 VACE）、视频特效模板 | [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) |
| 万相 animate / s2v | 图生动作（`wan2.2-animate-move`）、视频换人（`wan2.2-animate-mix`）、数字人（`wan2.2-s2v` + `wan2.2-s2v-detect`） | [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) |
| 人像驱动 | 视频口型替换（`videoretalk`）、视频风格重绘（`video-style-transform`，8 种预设风格） | [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) |
| 爱诗 PixVerse | 文生、首帧、首尾帧、参考生视频、视频对口型、动作模仿、视频超清（4K） | [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) |
| 可灵 Kling | v3 turbo/v3/omni、v4/v4-omni：文生、关键帧、参考生视频、视频编辑；官方主体库与音色库 | [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md) |
| Vidu | 文生、首帧、首尾帧、参考生视频 | [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md) |
| MiniMax | 文生、首帧、尾帧、首尾帧、多模态参考生视频 | [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) |

第三方模型（PixVerse / Kling / Vidu / MiniMax）需先在百炼控制台模型广场搜索对应卡片并**立即开通**并确认授权，且**仅支持华北2（北京）地域**。

## 使用方式

### 1. 前置准备

- 模型、Endpoint URL、API Key **必须属于同一地域**，跨地域调用会鉴权失败或报错。
- 获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`：

```bash
export DASHSCOPE_API_KEY="YOUR_API_KEY"      # macOS/Linux
$env:DASHSCOPE_API_KEY="YOUR_API_KEY"        # Windows PowerShell
```

- 部分模型（万相 2.7、Vidu 文生、PixVerse 文生/图生等）同时支持 DashScope SDK 调用，需先安装 SDK；多数模型仅支持 HTTP。

### 2. Endpoint

业务空间专属域名格式为 `{WorkspaceId}.{region}.maas.aliyuncs.com`，`{WorkspaceId}` 在控制台**业务空间详情**页查看。

| 路径 | 适用模型 |
| --- | --- |
| `POST /api/v1/services/aigc/video-generation/video-synthesis` | 万相 3.0 / 2.7、HappyWan、HappyHorse、PixVerse、Kling、Vidu、MiniMax、视频风格重绘等主流生成接口 |
| `POST /api/v1/services/aigc/image2video/video-synthesis` | 万相首尾帧（2.2）、`wan2.2-animate-move`、`wan2.2-animate-mix`、`wan2.2-s2v`、`videoretalk` |
| `POST /api/v1/services/aigc/image2video/face-detect` | `wan2.2-s2v-detect` 图像合规检测（同步） |

已文档化的地域包括：北京 `cn-beijing`、新加坡 `ap-southeast-1`、东京 `ap-northeast-1`、法兰克福 `eu-central-1`、弗吉尼亚 `us-east-1`、中国香港 `cn-hongkong`（不同模型开放的地域不同，以各自 API 参考为准）。

> **注意**：域名要求在各文档中不一致。HappyWan 明确**仅支持业务空间专属域名**，不支持 `dashscope.aliyuncs.com`；万相/HappyHorse 等文档称旧域名“仍可正常使用”并建议迁移；而 [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)、数字人概览与视频风格重绘的示例仍直接使用 `dashscope.aliyuncs.com`。新接入建议统一使用专属域名。

### 3. 请求头

| Header | 必选 | 说明 |
| --- | --- | --- |
| `Content-Type` | 是 | 固定 `application/json` |
| `Authorization` | 是 | `Bearer sk-xxx` |
| `X-DashScope-Async` | 是 | 固定 `enable`；缺失会报 `current user api does not support synchronous calls` |
| `X-DashScope-OssResourceResolve` | 条件 | 使用平台临时存储返回的 `oss://` URL 时必须设为 `enable`，否则报 `No connection adapters were found for 'oss://...'` |

### 4. 异步流程示例

```bash
# 步骤1：创建任务（以数字人 wan2.2-s2v 为例，北京地域）
curl 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2video/video-synthesis' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "wan2.2-s2v",
    "input": {
      "image_url": "https://.../input.jpg",
      "audio_url": "https://.../input_audio.MP3"
    },
    "parameters": { "style": "speech" }
  }'
# 步骤2：用返回的 task_id 轮询任务状态，直到成功后取视频 URL
```

- `task_id` 有效期 **24 小时**，**请勿重复创建任务**，只需轮询。
- 典型耗时 1–5 分钟；万相 2.1 视频编辑（VACE）约 5–10 分钟。
- 数字人需两步：先调 `wan2.2-s2v-detect` 校验图片，通过后再提交 `wan2.2-s2v` 生成任务，见 [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)。

## 关键参数

请求体统一为 `model` + `input` + `parameters` 三段结构，具体字段名随模型/协议版本不同，务必对照对应 API 参考。

| 参数 | 说明 |
| --- | --- |
| `model` | 模型名，如 `wan2.2-s2v`、`video-style-transform`、`kling/kling-v3-omni-video-generation` |
| `input.prompt` | 文本提示词；特效模式下会被忽略 |
| `input.image_url` / 首帧、尾帧字段 | 图像输入，需公网可访问 HTTP/HTTPS 链接（部分模型支持 `oss://` 临时 URL） |
| `input.audio_url` / 视频 URL | 音频驱动、参考生视频、编辑类任务的素材输入 |
| `parameters.style` | 数字人场景：说话 / 唱歌 / 表演（示例值 `speech`） |
| `parameters.template` | 早期图生视频的视频特效模板，如 `flying`、`hanfu-1` |
| 分辨率 / 宽高比 / 时长 | Kling：`std`(720P)/`pro`(1080P)/`4k`，16:9、9:16、1:1（v4 增加 21:9）；s2v：480P/720P |
| 服务模式 | `wan2.2-animate-move` / `wan2.2-animate-mix` 提供 `wan-std`（标准）与 `wan-pro`（专业），效果与计费不同 |
| `element_id` | Kling 参考主体 ID，只能取自官方主体库，不支持自建主体/音色，见 [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md) |

## 输出规格与限制

- **HappyWan**：最长 45 秒，默认 24 fps；最多 70 个参考输入（50 张图片 + 10 个视频 + 10 个音频）。
- **万相 3.0**：最长 30 秒，30 fps。
- **Kling v3 系列**：3–15 秒，MP4；`kling-v3-turbo` 仅支持文生与首帧图生，`std`/`pro` 两档；`v3`/`v3-omni` 支持 `4k`。**Kling v4 系列**：3–30 秒，MP4（H.264），支持关键帧任意组合，**固定生成有声视频**，仅北京地域。
- **PixVerse 视频超清**：固定输出 4K（3840×2160）。
- **数字人 s2v**：480P/720P；输入图片支持 jpg/jpeg/png/bmp/webp，宽高需在 [400, 7000] 像素区间。
- **VideoRetalk 输入限制**：视频 mp4/avi/mov，≤300MB，2s<时长<120s，15–60 fps，H.264/H.265，边长 640–2048，需人物正面近景；音频 wav/mp3/aac，≤30MB，2s<时长<120s，人声清晰无噪声；参考图 ≤10MB 且人物需出现在视频中。
- **VideoRetalk 计费与限流**：0.08 元/秒，免费额度 1800 秒；下发接口 RPS=1，同时处理中任务数=1（其余排队），仅支持 API，不支持控制台在线体验。

> **注意**：万相图生视频存在新旧两套协议。wan2.7 使用**新版协议**（支持首帧、首尾帧、视频续写），wan2.6 及早期模型的接口为**旧版协议**，仅支持首帧生视频；参考生视频 2.6 亦为旧版协议。两者请求体不可混用，新业务优先选用 wan2.7 或万相 3.0，参见 [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md)。

> **注意**：视频特效（`template`）仅在早期“图生视频-基于首帧/首尾帧”模型上可用，且**只需一张首帧图**、**不要传 prompt**（会被忽略）；即使选用首尾帧模型也无需传尾帧。不同模型支持的模板集合不同，需按 [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) 校验 `template` 与模型的匹配关系。

## 其他注意事项

- 素材必须为公网可访问链接，不支持本地路径；本地文件可先上传至平台临时存储换取 URL，并按上文添加 `X-DashScope-OssResourceResolve`。
- 生成结果 URL 与 `task_id` 均有时效（`task_id` 24 小时），请及时下载转存。
- 轮询应设置合理间隔与超时上限，避免高频请求触发下发接口 RPS 限制。
- 各地域 API Key 与请求地址独立，不可混用；模型是否在某地域可用需在模型广场确认。

## 来源文档

- [视频生成](../../raw/model-api-reference/video-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generation-api)
- [HappyWan](../../raw/model-api-reference/video-generation-api/happywan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-api-reference)
- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-api-reference)
- [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-video-generation-api-reference)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-text-to-video-api-reference)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-reference-to-video-api-reference)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-image-to-video-api-reference)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-api-reference)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-general-api-reference)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-api-reference)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-to-video-api-reference)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-models)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-video-edit-api-reference)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk-api)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-api-reference)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/video-style-transform-api-reference)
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
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-keyframe-to-video-api-reference)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-to-video-api-reference)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-reference-to-video-api-reference)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-api-reference)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-generation-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)


