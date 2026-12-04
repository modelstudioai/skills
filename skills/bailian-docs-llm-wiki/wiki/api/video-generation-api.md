# video generation api

百炼平台的视频生成 API 提供统一的异步调用接口，支持万相（Wan）、HappyHorse、可灵（Kling）、爱诗（PixVerse）、Vidu、MiniMax 等多个模型家族，覆盖文生视频、图生视频、参考生视频、视频编辑、数字人、口型替换等能力。所有模型共享"创建任务 → 轮询获取结果"的两步调用模式，开发者只需切换 `model` 字段和对应的输入参数即可使用不同模型。

## 支持的模型与功能

### 万相系列（Wan）

万相是平台自研的核心视频生成模型，当前推荐版本为 **3.0** 和 **2.7**。

| 模型 | 核心能力 | 备注 |
|------|----------|------|
| [万相3.0-视频生成](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | All-in-One 统一模型，最长 30 秒，30fps |
| [万相2.7-图生视频](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md) | 首帧生视频、首尾帧生视频、视频续写 | 支持多模态输入（文本/图像/音频/视频），新版协议 |
| 万相2.7-文生视频 | 文本提示词生成视频 | 新版协议，仅支持 wan2.7 |
| 万相2.7-参考生视频 | 多模态输入保持角色一致性 | 支持图片、视频、音频输入 |
| 万相2.7-视频编辑 | 指令编辑、视频迁移 | 多模态输入 |
| 万相-图生动作 (`wan2.2-animate-move`) | 将参考视频动作迁移到人物图片 | 标准模式 `wan-std` / 专业模式 `wan-pro` |
| 万相-视频换人 (`wan2.2-animate-mix`) | 替换视频主角，保留场景光照 | 标准模式 / 专业模式 |
| [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) (`wan2.2-s2v`) | 单张图片 + 音频生成说话/唱歌/表演视频 | 需先调用 `wan2.2-s2v-detect` 检测图片合规性；仅北京地域 |

> **注意**：万相早期模型（2.1–2.6）使用旧版协议，与 2.7 新版协议的请求体结构不同。新项目建议直接使用万相 3.0 或 2.7。旧版图生视频仅支持首帧，新版已扩展为首帧 + 首尾帧 + 视频续写。

### HappyHorse

HappyHorse 提供四种视频生成能力：文生视频、图生视频（基于首帧）、参考生视频（多张参考图融合）、视频编辑（风格变换/局部替换）。支持华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）五个地域。

### 可灵（Kling）

[可灵-视频生成](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md) 提供多个版本：

| 模型 | 能力 | 输出规格 |
|------|------|----------|
| `kling-v3-turbo` | 文生视频、首帧图生视频 | 720P/1080P，3–15 秒 |
| `kling-v3` | + 首尾帧 | 720P/1080P/4K，3–15 秒 |
| `kling-v3-omni` | + 参考生视频、视频编辑 | 同上 |
| `kling-v4` | 文生视频、关键帧任意组合 | 720P/1080P/4K，3–30 秒，固定有声 |
| `kling-v4-omni-reference` | + 参考生视频、视频编辑 | 同上 |

可灵还提供官方主体库与音色库（`element_id`），不支持自定义主体创建。仅北京地域可用。

### 爱诗（PixVerse）

支持文生视频、首帧/首尾帧图生视频、参考生视频、视频对口型（支持 TTS 文本输入）、视频动作模仿、视频超清（固定输出 4K 3840×2160）。仅北京地域，需在控制台开通服务。

### Vidu

支持文生视频、首帧/首尾帧图生视频、参考生视频。仅北京地域，需在控制台开通服务。

### MiniMax

支持文生视频、首帧/尾帧/首尾帧图生视频、多模态参考生视频。仅北京地域。

### 人像驱动

- **VideoRetalk**：基于人物视频 + 音频生成口型匹配视频。输入视频 2–120 秒，≤300MB；音频 ≤30MB。按生成时长计费 0.08 元/秒，同时处理任务数限制为 1。
- **视频风格重绘**（`video-style-transform`）：8 种预设风格（日式漫画、美式漫画、3D 卡通、国风水墨等）。

以上均仅北京地域可用。

## 关键参数

### 通用请求头

| Header | 值 | 说明 |
|--------|-----|------|
| `Content-Type` | `application/json` | 必选 |
| `Authorization` | `Bearer sk-xxxx` | 百炼 API Key |
| `X-DashScope-Async` | `enable` | **必须设置**，缺少将报错 `current user api does not support synchronous calls` |

### 通用请求体结构

```json
{
  "model": "<模型名称>",
  "input": {
    "prompt": "文本描述",
    "image_url": "首帧图片URL",
    "audio_url": "音频URL（部分模型）"
  },
  "parameters": {
    // 模型特定参数：分辨率、时长、宽高比等
  }
}
```

### 模型特有参数示例

- **万相 3.0**：最长 30 秒，30fps 输出
- **可灵 v4**：`std`/`pro`/`4k` 分辨率模式；宽高比 21:9、16:9、9:16、1:1；3–30 秒
- **数字人 s2v**：`style` 参数可选 `speech`/`sing`/`performance`；分辨率 480P/720P
- **视频特效**（旧版万相）：通过 `template` 参数选择预设特效，无需 [prompt](../guides/prompt.md)
- **VideoRetalk**：需额外传入人物参考图；使用 `oss://` URL 时须添加 `X-DashScope-OssResourceResolve: enable` 请求头

## 使用方式

### 异步调用流程

所有视频生成 API 均为异步，典型耗时 1–5 分钟（视频编辑约 5–10 分钟）。

**步骤 1：创建任务**

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -H 'X-DashScope-Async: enable' \
  -d '{
    "model": "wan3.0-t2v-turbo",
    "input": { "prompt": "一只猫在草地上奔跑" }
  }'
```

返回 `task_id`，有效期 24 小时。**请勿重复创建任务**。

**步骤 2：轮询获取结果**

使用 `task_id` 通过 GET 请求查询任务状态，直到状态为完成并获取视频 URL。

### Endpoint URL

大部分模型使用统一路径：
```
POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

部分模型（图生动作、视频换人、数字人、VideoRetalk、旧版首尾帧）使用：
```
POST .../api/v1/services/aigc/image2video/video-synthesis
```

> **注意**：`{WorkspaceId}` 为业务空间 ID，可在百炼控制台的业务空间详情页面查看。旧域名 `dashscope.aliyuncs.com` 仍可使用，但建议迁移至业务空间专属域名以获得更好的性能和稳定性。

### SDK 支持

部分模型（万相 2.7 文生/图生视频、爱诗文生/首尾帧、Vidu 文生视频等）支持 DashScope SDK 调用，需提前安装 SDK。其余模型仅支持 HTTP 调用。

## 限制和注意事项

### 地域约束

**模型、Endpoint URL 和 API Key 必须属于同一地域**，跨地域调用将失败。各地域支持情况：

| 地域 | 支持的模型 |
|------|-----------|
| 华北2（北京） | 全部模型 |
| 新加坡 | 万相系列、HappyHorse |
| 美国（弗吉尼亚） | 万相 3.0、HappyHorse |
| 德国（法兰克福） | 万相 3.0、HappyHorse |
| 日本（东京） | 万相 3.0、HappyHorse |

可灵、爱诗、Vidu、MiniMax、数字人、VideoRetalk、视频风格重绘**仅限北京地域**。

### 输入文件要求

- 图片/视频/音频仅支持公网可访问的 HTTP/HTTPS URL，不支持本地路径
- 可通过平台临时存储空间上传本地文件获取 URL
- 使用 `oss://` 前缀 URL 时，必须在请求头添加 `X-DashScope-OssResourceResolve: enable`
- 数字人模型需先调用 `wan2.2-s2v-detect` 接口验证图片合规（分辨率 400–7000px）

### 并发与计费

- VideoRetalk：RPS 限制 1，同时处理任务数 1，按视频时长 0.08 元/秒计费
- 其他模型的并发限制和计费请参考各模型文档及控制台定价页
- 第三方模型（可灵、爱诗、Vidu、MiniMax）需先在控制台搜索并开通服务

### 协议版本差异

> **注意**：万相 2.7 的文生视频、图生视频、参考生视频使用**新版协议**，与 2.6 及更早版本的旧版协议请求体结构不兼容。请根据所选模型版本查阅对应的 API 文档，避免混用。

## 来源文档

- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md)
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md)
- [万相](../../raw/model-api-reference/video-generation-api/wan-api-reference.md)
- [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)
- [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)
- [万相2.7-文生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/text-to-video-api-reference.md)
- [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md)
- [万相2.7-视频编辑API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-editing-api-reference.md)
- [万相-图生视频-基于首帧API参考（2.1-2.6）](../../raw/_short/legacy-image-to-video-api-reference-8b02dd673da405f1.md)
- [万相-图生视频-视频特效列表](../../raw/_short/wanx-video-effects-5b23bdd72b8e7944.md)
- [万相-文生视频API参考（2.1-2.6）](../../raw/_short/legacy-wan-text-to-video-api-reference-9b1be2a560b41925.md)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md)
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md)
- [视频口型替换-声动人像VideoRetalk](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk.md)
- [VideoRetalk 视频生成 API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/videoretalk/videoretalk-api.md)
- [视频风格重绘API参考](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference/video-style-transform-api-reference.md)
- [万相2.7-参考生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-video-to-video-api-reference.md)
- [爱诗](../../raw/model-api-reference/video-generation-api/pixverse-api-reference.md)
- [爱诗-文生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-text-to-video-api-reference.md)
- [爱诗-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-image-to-video-api-reference.md)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md)
- [爱诗-视频对口型API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-lipsync-api-reference.md)
- [爱诗-视频动作模仿API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-motioncontrol-api-reference.md)
- [爱诗-视频超清API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-upscale-api-reference.md)
- [可灵](../../raw/model-api-reference/video-generation-api/kling-api-reference.md)
- [可灵-视频生成API文档](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-video-generation-api-reference.md)
- [可灵-官方主体与音色库](../../raw/model-api-reference/video-generation-api/kling-api-reference/kling-object-ids.md)
- [Vidu](../../raw/model-api-reference/video-generation-api/vidu-api-reference.md)
- [Vidu-文生视频API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-text-to-video-api-reference.md)
- [Vidu-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-image-to-video-api-reference.md)
- [Vidu-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-keyframe-to-video-api-reference.md)
- [爱诗-参考生视频API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-reference-to-video-api-reference.md)
- [Vidu-参考生视频 API 参考](../../raw/model-api-reference/video-generation-api/vidu-api-reference/vidu-reference-to-video-api-reference.md)
- [MiniMax-视频生成API文档](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference/minimax-video-generation-api-reference.md)
- [MiniMax](../../raw/model-api-reference/video-generation-api/minimax-video-api-reference.md)
- [爱诗-图生视频-基于首尾帧API参考](../../raw/model-api-reference/video-generation-api/pixverse-api-reference/pixverse-keyframe-to-video-api-reference.md)


