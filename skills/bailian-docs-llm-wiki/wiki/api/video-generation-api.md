# video generation api

百炼平台的视频生成 API 统一采用「异步任务」模式：先提交任务获取 `task_id`，再轮询查询结果视频 URL。平台聚合了自研的万相（Wan）、HappyWan、HappyHorse 系列，以及爱诗（PixVerse）、可灵（Kling）、Vidu、MiniMax 等第三方模型，覆盖文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑、数字人与口型替换等能力。各模型族的请求协议、支持地域和参数细节不同，调用前需确认模型、Endpoint URL 与 API Key 属于同一地域。

## 支持的模型与能力

总入口见 [视频生成](../../raw/model-api-reference/video-generation-api.md)。

| 模型族 | 主要能力 | 说明 |
| --- | --- | --- |
| HappyWan | 文生视频、图生视频（首/尾/首尾帧）、参考生视频、视频编辑、视频延长 | All-in-One 单接口；最长 45 秒，默认 24 fps；最多 70 个参考输入（50 图 + 10 视频 + 10 音频） |
| HappyHorse | 文生视频、图生视频（首帧）、参考生视频、视频编辑 | 按能力拆分为 4 篇独立 API 文档 |
| 万相 3.0 | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | All-in-One；最长 30 秒，30 fps |
| 万相 2.7 | 文生视频、图生视频（首帧/首尾帧/视频续写）、参考生视频、视频编辑 | 新版协议，支持文本/图像/音频/视频多模态输入 |
| 万相 2.1–2.6（早期） | 文生视频、图生视频（首帧）、首尾帧（2.2）、参考生视频（2.6）、视频编辑（2.1，VACE） | 旧版协议，仅维护存量场景 |
| 万相 Animate | 图生动作（`wan2.2-animate-move`）、视频换人（`wan2.2-animate-mix`） | 提供 `wan-std` / `wan-pro` 两档模式，画质与计费不同 |
| 万相数字人 | `wan2.2-s2v-detect` 图像检测 + `wan2.2-s2v` 音频驱动生成 | 支持说话/唱歌/表演，480P、720P |
| 人像驱动 | VideoRetalk 口型替换、`video-style-transform` 视频风格重绘（8 种预设风格） | 仅北京地域 |
| 爱诗 PixVerse | 文生/图生（首帧、首尾帧）/参考生视频、对口型、动作模仿、视频超清（固定 4K） | 需先在控制台开通 |
| 可灵 Kling | v3-turbo / v3 / v3-omni / v4 / v4-omni-reference | v3：3–15 秒，std/pro（v3、v3-omni 支持 4k）；v4：3–30 秒，支持 21:9，固定输出有声视频 |
| Vidu | 文生视频、图生视频（首帧、首尾帧）、参考生视频 | 需先开通 |
| MiniMax | 文生视频、图生视频（首帧/尾帧/首尾帧）、多模态参考生视频 | 需先开通 |

模型选型建议：

- 新项目优先使用 [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) 或 [HappyWan-视频生成API参考](../../raw/model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md) 这类 All-in-One 接口，一个模型即可覆盖多种任务。
- 图生视频场景优先选 wan2.7 新版接口（支持首帧、首尾帧、视频续写），早期首帧接口仅支持首帧生视频，详见 [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)。

> **注意**：万相 2.7 系列文档明确标注「此接口为新版协议，仅支持 wan2.7 模型」，而 [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) 为旧版协议（wan2.6/wan2.5/wan2.2/wanx2.1）。两者 URL 路径相同但请求体结构不兼容，切换模型版本时必须同步更换请求体协议。

## 使用方式

### 1. 前置准备

1. 在模型广场确认模型所属地域；第三方模型（PixVerse、Kling、Vidu、MiniMax）需先在控制台点击「立即开通」并确认授权。
2. 获取该地域的 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`。
3. 使用 SDK 时安装 DashScope SDK（部分模型仅支持 HTTP，如 VideoRetalk、万相视频编辑 2.1、Animate 系列）。

```bash
# macOS / Linux
export DASHSCOPE_API_KEY="YOUR_API_KEY"
```

### 2. Endpoint

推荐使用业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com`，`{WorkspaceId}` 为业务空间 ID。已支持地域包括：`cn-beijing`、`ap-southeast-1`（新加坡）、`ap-northeast-1`（东京）、`eu-central-1`（法兰克福）、`us-east-1`（弗吉尼亚）、`cn-hongkong`（各模型支持的地域集合不同）。

| 用途 | 路径 |
| --- | --- |
| 通用视频合成（文生/图生/参考生/编辑/对口型/超清等） | `POST /api/v1/services/aigc/video-generation/video-synthesis` |
| 万相首尾帧 2.2、Animate（move/mix）、数字人 s2v、VideoRetalk | `POST /api/v1/services/aigc/image2video/video-synthesis` |
| 数字人图像检测 | `POST /api/v1/services/aigc/image2video/face-detect` |
| 查询任务结果 | `GET /api/v1/tasks/{task_id}` |

> **注意**：HappyWan 系列**仅支持**业务空间专属域名，不支持 `dashscope.aliyuncs.com`；其他模型文档中旧域名仍标注为「可正常使用」，但部分文档（如 [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)、[VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)）的示例代码仍使用旧域名。新接入建议统一使用专属域名。

### 3. 请求头

| Header | 必选 | 值 |
| --- | --- | --- |
| `Content-Type` | 是 | `application/json` |
| `Authorization` | 是 | `Bearer sk-xxx` |
| `X-DashScope-Async` | 是 | `enable`（HTTP 仅支持异步，缺失会报 `current user api does not support synchronous calls`） |
| `X-DashScope-OssResourceResolve` | 条件必选 | `enable`，当素材 URL 为平台临时存储的 `oss://` 前缀时必须添加，否则报 `No connection adapters were found for 'oss://...'` |

### 4. 请求体骨架

```json
{
  "model": "<模型名称>",
  "input": {
    "prompt": "文本提示词",
    "image_url": "https://.../first_frame.jpg",
    "audio_url": "https://.../audio.mp3"
  },
  "parameters": { }
}
```

`input` 与 `parameters` 的具体字段随模型/任务而变（如首尾帧任务需传首帧与尾帧、参考生视频需传参考素材列表、数字人需传 `style`），务必以对应模型的 API 参考为准。

### 5. 轮询结果

创建成功后返回 `task_id`，**有效期 24 小时**。请勿重复创建任务，按固定间隔轮询任务状态直至 `SUCCEEDED` / `FAILED`，成功后从响应中获取视频 URL。典型耗时 1–5 分钟；万相视频编辑 2.1（VACE）约 5–10 分钟。

## 关键参数与取值

- `model`：模型名称，如 `wan2.2-s2v`、`wan2.2-s2v-detect`、`wan2.2-animate-move`、`wan2.2-animate-mix`、`video-style-transform`、`videoretalk`、`kling/kling-v3-omni-video-generation`、`kling/kling-v4-video-generation` 等。
- 时长与帧率：HappyWan 最长 45 秒 / 24 fps；万相 3.0 最长 30 秒 / 30 fps；Kling v3 为 3–15 秒，v4 为 3–30 秒。
- 分辨率 / 画质档位：Kling 使用 `std`（720P）、`pro`（1080P）、`4k`；宽高比 16:9、9:16、1:1（v4 增加 21:9）；输出 MP4（v4 为 H.264）。数字人 s2v 提供 480P、720P。爱诗视频超清固定输出 3840×2160。
- 服务模式：Animate 系列通过 `wan-std` / `wan-pro` 区分标准与专业模式，影响画质与计费。
- 数字人 `parameters.style`：`speech`（说话）等，支持说话、唱歌、表演三类场景。
- 视频特效 `template`：仅早期「图生视频-基于首帧 / 首尾帧」支持。特效模式下**只需一张首帧图**、**不传 [prompt](../guides/prompt.md)**（会被忽略），且 template 必须与模型匹配，见 [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)。
- 可灵主体与音色：`element_id` 只能取自官方主体库，音色 ID 只能取自官方音色库，**不支持主体创建与音色定制接口**，清单见 [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)。

## 限制与注意事项

**地域一致性**：模型、Endpoint URL、API Key 必须同地域，跨地域调用会鉴权失败或报错。爱诗、可灵、Vidu、MiniMax、VideoRetalk、视频风格重绘、数字人 s2v 系列文档均标注**仅适用于华北2（北京）**。

**素材输入限制**（以 VideoRetalk 为例，其他模型请查各自文档）：

- 视频：mp4/avi/mov，≤300 MB，2 s < 时长 < 120 s；15–60 fps；H.264/H.265；边长 640–2048；需人物正面近景。
- 音频：wav/mp3/aac，≤30 MB，2 s < 时长 < 120 s；人声清晰、无背景噪音与音乐。
- 参考图：jpeg/jpg/png/bmp/webp，≤10 MB，需清晰正脸且人物出现在视频中。
- 数字人图像检测：jpg/jpeg/png/bmp/webp，宽高均在 [400, 7000] 像素。
- 素材仅支持公网可访问的 HTTP/HTTPS 链接，不支持本地路径；本地文件需先上传至平台临时存储换取 URL。

**流程约束**：

- 数字人必须先调用 `wan2.2-s2v-detect` 通过图像合规检测，再提交 `wan2.2-s2v` 生成任务。
- HTTP 只支持异步，`X-DashScope-Async: enable` 不可省略。
- 不要重复提交同一任务；`task_id` 超过 24 小时后无法查询。

**计费与限流**：VideoRetalk 按生成视频时长后付费（0.08 元/秒，免费额度 1800 秒），任务下发接口 RPS 限制为 1，同时处理中任务数为 1，其余排队；仅支持 API 调用，控制台不提供在线体验。Animate 的 `wan-std` / `wan-pro` 计费不同，详见各模型计费文档。

> **注意**：万相早期模型（2.1–2.6）文档已被标记为存量维护，官方推荐迁移至 2.7 / 3.0；同时首尾帧 2.2、Animate、s2v、VideoRetalk 使用 `image2video/video-synthesis` 路径，而多数新模型使用 `video-generation/video-synthesis`，混用路径会导致调用失败。

## 来源文档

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
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-to-video-api-reference)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-models)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-api-reference)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-video-effects)
- [HappyWan](../../raw/model-api-reference/video-generation-api/happywan-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-api-reference)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-text-to-video-api-reference)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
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
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md) · [官网](https://help.aliyun.com/zh/model-studio/videoretalk)


