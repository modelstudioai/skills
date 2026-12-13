# video generation api

百炼平台的视频生成 API 统一采用「创建异步任务 → 轮询任务结果」的调用模式，覆盖文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑与延长、数字人、口型替换、动作迁移、风格重绘、视频超清等能力。同一套 HTTP 协议下接入多个模型系列（HappyWan、HappyHorse、万相、爱诗 PixVerse、可灵 Kling、Vidu、MiniMax 等），差异主要体现在 `model` 取值、`input` 素材字段和 `parameters` 规格上。模型入口清单见 [视频生成](../../raw/model-api-reference/video-generation-api.md)。

## 支持的模型与能力

| 模型系列 | 主要能力 | 关键规格 |
| --- | --- | --- |
| HappyWan | 全能参考（All-in-One）：文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑、视频延长 | 最长 45 秒，默认 24 fps；最多 70 个参考输入（50 图 + 10 视频 + 10 音频） |
| HappyHorse | 文生视频、图生视频（首帧）、参考生视频（多参考图）、视频编辑（风格变换/局部替换） | 拆分为 4 个独立 API 文档 |
| 万相 3.0 | All-in-One：文生视频、图生视频（首帧/首尾帧）、参考生视频 | 最长 30 秒，30 fps |
| 万相 2.7 | 文生视频、图生视频（首帧/首尾帧/视频续写）、参考生视频（图/视频/音频，保持形象与音色一致）、视频编辑（指令编辑/视频迁移） | 新版协议，仅支持 wan2.7 |
| 万相 2.1–2.6（早期） | 文生视频、图生视频（首帧、首尾帧）、参考生视频（2.6）、视频编辑（2.1 VACE） | 旧版协议；视频编辑耗时约 5–10 分钟 |
| 万相 animate | 图生动作 `wan2.2-animate-move`、视频换人 `wan2.2-animate-mix` | 提供 `wan-std` / `wan-pro` 两档模式，画质与计费不同 |
| 万相数字人 | `wan2.2-s2v-detect` 图像检测 + `wan2.2-s2v` 音频驱动生成 | 说话/唱歌/表演三种场景，480P / 720P；仅北京地域 |
| 人像驱动 | VideoRetalk 口型替换、`video-style-transform` 视频风格重绘 | 风格重绘支持 8 种预设风格；仅北京地域 |
| 爱诗 PixVerse | 文生视频、图生视频（首帧/首尾帧）、参考生视频、视频对口型、动作模仿、视频超清 | 超清固定输出 4K（3840×2160）；仅北京地域 |
| 可灵 Kling | v3 / v3-turbo / v3-omni、v4 / v4-omni-reference | v3：3–15 秒，std(720P)/pro(1080P)/4k；v4：3–30 秒，支持 21:9，固定生成有声视频 |
| Vidu | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | 仅北京地域 |
| MiniMax | 文生视频、图生视频（首帧/尾帧/首尾帧）、多模态参考生视频 | 仅北京地域 |

详细能力矩阵可参考 [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md)、[万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) 与 [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)。

## 使用方式

### 1. 前置准备

1. 在百炼控制台模型广场开通模型（第三方模型如 PixVerse、Vidu、Kling、MiniMax 需点击「立即开通」并确认授权）。
2. 获取对应地域的 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`。
3. **模型、Endpoint URL、API Key 必须属于同一地域**，跨地域调用会鉴权失败或报错。
4. 如使用 DashScope SDK（部分模型支持），需先安装 SDK；多数第三方模型与编辑类模型仅支持 HTTP。

### 2. Endpoint

业务空间专属域名格式：`https://{WorkspaceId}.{region}.maas.aliyuncs.com`，`{WorkspaceId}` 为业务空间 ID。

常用地域：`cn-beijing`（北京）、`ap-southeast-1`（新加坡）、`ap-northeast-1`（东京）、`eu-central-1`（法兰克福）、`us-east-1`（弗吉尼亚）、`cn-hongkong`。不同模型开放的地域不同，以各自文档为准。

路径分两类：

- 通用视频生成/编辑：`/api/v1/services/aigc/video-generation/video-synthesis`
- 图生动作、视频换人、数字人、VideoRetalk、万相 2.2 首尾帧：`/api/v1/services/aigc/image2video/video-synthesis`
- 数字人图像检测：`/api/v1/services/aigc/image2video/face-detect`

### 3. 创建任务

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "<模型名称>",
    "input": {
      "prompt": "<文本提示词>",
      "image_url": "<首帧图片 URL>"
    },
    "parameters": {}
  }'
```

返回 `task_id`，有效期 24 小时。

### 4. 轮询结果

使用 `task_id` 通过 `GET` 查询任务状态，直到任务完成后获取视频 URL。**不要重复创建任务**，任务通常耗时 1–5 分钟（万相 2.1 视频编辑约 5–10 分钟）。

## 关键参数

### 请求头

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `Content-Type` | 是 | 固定 `application/json` |
| `Authorization` | 是 | `Bearer sk-xxx` |
| `X-DashScope-Async` | 是 | 固定 `enable`；缺失将报错 `current user api does not support synchronous calls` |
| `X-DashScope-OssResourceResolve` | 条件 | 使用平台临时存储返回的 `oss://` URL 时必须设为 `enable`，否则报 `No connection adapters were found for 'oss://...'` |

### 请求体

- `model`（必选）：模型名称，如 `wan2.2-s2v`、`video-style-transform`、`kling/kling-v4-video-generation` 等。
- `input`（必选）：素材与提示词容器，常见字段包括 `prompt`、`image_url`（首帧）、尾帧图、参考图/参考视频列表、`audio_url`、待编辑视频 URL 等，字段名随模型而异。
- `parameters`（可选）：输出控制，如分辨率/分辨率模式（`std`/`pro`/`4k`、480P/720P）、宽高比（16:9、9:16、1:1、21:9）、时长、帧率、`style`（数字人 `speech` 等）、`template`（特效模板）。

### 特殊用法

- **视频特效**：万相早期图生视频（首帧/首尾帧）支持 `template` 预设特效，此时**只需一张首帧图**、**不要传 prompt**（会被忽略），且 template 取值必须与模型匹配，见 [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)。
- **数字人两步调用**：先调 `wan2.2-s2v-detect` 校验图片合规（jpg/jpeg/png/bmp/webp，宽高均在 [400, 7000] 像素，公网 HTTP/HTTPS 链接），通过后再提交 `wan2.2-s2v` 生成任务，见 [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)。
- **可灵主体/音色**：`element_id` 与音色 ID 只能取自官方库，不支持主体创建与音色定制接口，见 [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)。

## 限制和注意事项

### 地域与域名

> **注意**：HappyWan 系列**仅支持**业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`），不支持 `dashscope.aliyuncs.com`；而 HappyHorse、万相、爱诗等文档仍写明「现有 DashScope 域名可正常使用，建议迁移」。请以目标模型文档为准，新接入统一使用专属域名。

> **注意**：部分文档（如 [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)、[视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md)、万相数字人概览）的示例代码仍使用旧的 `https://dashscope.aliyuncs.com` 地址，与同页推荐的专属域名不一致，属待更新的示例，建议按专属域名格式改写。

- 爱诗、可灵、Vidu、MiniMax、数字人、人像驱动等文档明确**仅适用于华北2（北京）地域**，必须使用该地域 API Key。
- 北京与新加坡的 API Key 与请求地址相互独立，不可混用。

### 协议版本

> **注意**：万相文生/图生/参考生视频存在**新旧两套协议**，URL 相同但请求体结构不同：新版协议仅支持 wan2.7（见 [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)），旧版协议支持 wan2.6 及更早（wan2.5/wan2.2/wanx2.1，见 [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md)）。切换模型版本时必须同步调整请求体，不能只改 `model`。

> **注意**：万相 2.7 图生视频已合并首帧、首尾帧、视频续写三大任务，官方推荐优先选用；早期「图生视频-基于首帧」（wan2.6 及以前）仅支持首帧，「首尾帧生视频」为独立的 wan2.2 接口且使用 `image2video` 路径，勿与新版混用。

### 输入素材限制（以 VideoRetalk 为例）

- 视频：mp4/avi/mov，≤300MB，2 秒 < 时长 < 120 秒，15–60 fps，H.264/H.265，边长 640–2048；需人物正面近景。
- 音频：wav/mp3/aac，≤30MB，2 秒 < 时长 < 120 秒；需清晰人声，去除噪音与背景音乐。
- 人物参考图：jpeg/jpg/png/bmp/webp，≤10MB，需清晰正脸且人物出现在视频中。
- 所有素材仅支持公网可访问的 HTTP/HTTPS 链接或平台临时存储 URL，**不支持本地路径**。

### 计费与并发

- 多数模型按生成视频时长后付费；部分模型提供免费额度（如 videoretalk 单价 0.08 元/秒、免费额度 1800 秒）。
- 存在任务下发 RPS 与同时处理中任务数限制（如 videoretalk 下发 RPS=1、同时处理中任务数=1，其余排队），批量场景需自行做队列与退避重试。
- animate 系列的 `wan-std` / `wan-pro`、可灵的 `std` / `pro` / `4k` 会影响画质与计费。

### 其他

- 输出规格差异较大：HappyWan 最长 45 秒 / 24 fps，万相 3.0 最长 30 秒 / 30 fps，可灵 v3 为 3–15 秒、v4 为 3–30 秒且固定有声，爱诗超清固定 4K。跨模型迁移时需重新校验时长、帧率与宽高比参数。
- 生成视频 URL 与 `task_id` 均有时效（`task_id` 24 小时），请及时下载或转存结果文件。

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
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk-api)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/video-style-transform-api-reference)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-api-reference)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-text-to-video-api-reference)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-image-to-video-api-reference)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-reference-to-video-api-reference)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-motioncontrol-api-reference)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-upscale-api-reference)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-keyframe-to-video-api-reference)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-video-generation-api-reference)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/pixverse-lipsync-api-reference)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-object-ids)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-api-reference)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-text-to-video-api-reference)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-keyframe-to-video-api-reference)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-api-reference)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-reference-to-video-api-reference)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-api-reference)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-video-generation-api-reference)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-to-video-api-reference)


