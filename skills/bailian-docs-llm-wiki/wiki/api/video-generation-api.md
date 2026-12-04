# video generation api

百炼平台的视频生成 API 提供统一的异步调用接口，支持万相（Wan）、HappyHorse、可灵（Kling）、爱诗（PixVerse）、Vidu、MiniMax 等多个模型家族，覆盖文生视频、图生视频、参考生视频、视频编辑、数字人、口型替换、动作迁移等能力。所有模型均采用"创建任务 → 轮询获取结果"的两步式异步流程，单次任务通常耗时 1–5 分钟。开发者通过 HTTP 请求或 DashScope SDK 即可完成调用，无需管理底层推理资源。

---

## 支持的模型与功能

### 万相（Wan）系列

万相是平台自研的核心视频生成模型家族，当前推荐版本为 **3.0** 和 **2.7**。

| 模型版本 | 核心能力 | 说明 |
|---------|---------|------|
| **万相 3.0** | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | All-in-One 统一模型，最长 30 秒，30fps |
| **万相 2.7-文生视频** | 文本提示词生成视频 | 新版协议，仅支持 wan2.7 |
| **万相 2.7-图生视频** | 首帧生视频、首尾帧生视频、视频续写 | 支持多模态输入（文本/图像/音频/视频） |
| **万相 2.7-参考生视频** | 角色一致性视频生成 | 支持图片、视频、音频多模态输入 |
| **万相 2.7-视频编辑** | 指令编辑、视频迁移 | 多模态输入 |
| **万相 2.2-animate-move** | 图生动作（动作迁移） | 标准模式 `wan-std` / 专业模式 `wan-pro` |
| **万相 2.2-animate-mix** | 视频换人 | 保留原视频场景，替换角色 |
| **万相 2.2-s2v** | 数字人（音频驱动说话/唱歌/表演） | 480P / 720P，仅限北京地域 |

> **注意**：万相早期模型（2.1–2.6）使用旧版协议，与 2.7/3.0 的新版协议不兼容。新项目应优先选用 [万相3.0-视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md) 或 [万相2.7-图生视频API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/image-to-video-general-api-reference.md)，旧版文档仅供存量业务参考。

### HappyHorse 系列

HappyHorse 提供文生视频、图生视频（基于首帧）、参考生视频和视频编辑四项能力，支持多地域部署（北京、新加坡、弗吉尼亚、法兰克福、东京）。详见 [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md)。

### 第三方模型

| 模型家族 | 支持能力 | 地域限制 |
|---------|---------|---------|
| **可灵（Kling）** v3/v4 | 文生视频、图生视频（首帧/首尾帧/关键帧）、参考生视频、视频编辑；v4 固定有声 | 仅北京 |
| **爱诗（PixVerse）** | 文生视频、图生视频（首帧/首尾帧）、参考生视频、对口型、动作模仿、视频超清（4K） | 仅北京 |
| **Vidu** | 文生视频、图生视频（首帧/首尾帧）、参考生视频 | 仅北京 |
| **MiniMax** | 文生视频、图生视频（首帧/尾帧/首尾帧）、多模态参考生视频 | 仅北京 |

### 人像驱动类

| 模型 | 功能 | 地域 |
|-----|------|------|
| **VideoRetalk** | 视频口型替换（音频驱动） | 仅北京 |
| **video-style-transform** | 视频风格重绘（8 种预设风格） | 仅北京 |

---

## 关键参数

### 请求头（Headers）

所有视频生成 API 共用以下必选请求头：

| Header | 值 | 说明 |
|--------|---|------|
| `Content-Type` | `application/json` | 固定值 |
| `Authorization` | `Bearer sk-xxxx` | 对应地域的 API Key |
| `X-DashScope-Async` | `enable` | **必须设置**，缺少将报错 `current user api does not support synchronous calls` |

若使用平台临时存储空间的 `oss://` 前缀 URL，还需添加：
```
X-DashScope-OssResourceResolve: enable
```

### 请求体核心字段

```json
{
  "model": "wan3.0-video-generation",
  "input": {
    "prompt": "描述文本",
    "image_url": "首帧图片URL（图生视频时）",
    "audio_url": "音频URL（数字人/对口型时）"
  },
  "parameters": {
    "resolution": "720P",
    "duration": 5,
    "aspect_ratio": "16:9"
  }
}
```

具体参数因模型而异，常用参数包括：

- **model**（必选）：模型标识符，如 `wan3.0-video-generation`、`kling/kling-v3-turbo-video-generation`
- **input.prompt**：文本提示词（文生视频必选，特效模式下忽略）
- **input.image_url**：首帧图片 URL
- **input.last_image_url**：尾帧图片 URL（首尾帧模式）
- **input.video_url**：参考视频 URL
- **input.audio_url**：音频 URL
- **parameters.resolution**：分辨率（如 `480P`、`720P`、`1080P`、`4k`）
- **parameters.duration**：视频时长（秒）
- **parameters.aspect_ratio**：宽高比（`16:9`、`9:16`、`1:1` 等）
- **parameters.style**：数字人场景类型（`speech`/`singing`/`performance`）
- **parameters.template**：视频特效模板名称（仅旧版图生视频特效模式）

### 可灵模型输出规格速查

| 模型 | 分辨率 | 宽高比 | 时长 |
|------|--------|--------|------|
| kling-v3-turbo | std(720P), pro(1080P) | 16:9, 9:16, 1:1 | 3–15s |
| kling-v3 / v3-omni | std, pro, 4k | 16:9, 9:16, 1:1 | 3–15s |
| kling-v4 / v4-omni | std, pro, 4k | 21:9, 16:9, 9:16, 1:1 | 3–30s |

---

## 使用方式

### 异步调用流程

所有视频生成 API 遵循统一的两步流程：

**步骤 1：创建任务**

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -H 'X-DashScope-Async: enable' \
  -d '{
    "model": "wan3.0-video-generation",
    "input": { "prompt": "一只猫在草地上奔跑" },
    "parameters": { "duration": 5 }
  }'
```

返回 `task_id`，有效期 24 小时。**请勿重复创建任务**。

**步骤 2：轮询获取结果**

```bash
curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY'
```

轮询直到状态为 `SUCCEEDED`，从响应中获取视频下载 URL。

### Endpoint URL 格式

推荐使用业务空间专属域名（性能更优、稳定性更高）：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis
```

其中 `{WorkspaceId}` 为业务空间 ID，可在百炼控制台查看。

> **注意**：部分模型（数字人 s2v、图生动作 animate-move、视频换人 animate-mix、VideoRetalk）使用的路径为 `/api/v1/services/aigc/image2video/video-synthesis`，而非通用的 `video-generation` 路径。请根据具体模型文档确认正确的 endpoint。

### 支持地域

| 地域 | region 标识 | 支持模型范围 |
|------|------------|-------------|
| 华北2（北京） | `cn-beijing` | 全部模型 |
| 新加坡 | `ap-southeast-1` | 万相、HappyHorse |
| 美国（弗吉尼亚） | `us-east-1` | 万相 3.0、HappyHorse |
| 德国（法兰克福） | `eu-central-1` | 万相 3.0、HappyHorse |
| 日本（东京） | `ap-northeast-1` | 万相 3.0、HappyHorse |

### SDK 调用

部分模型（万相 2.7 文生/图生视频、Vidu 文生视频、PixVerse 等）同时支持 DashScope SDK 调用，需先安装 SDK。具体用法参见各模型的 API 参考文档。

---

## 限制和注意事项

### 地域隔离

**模型、Endpoint URL 和 API Key 必须属于同一地域**，跨地域调用将鉴权失败。第三方模型（可灵、爱诗、Vidu、MiniMax）及人像驱动类模型目前仅在华北2（北京）地域可用。

### 服务开通

第三方模型需在百炼控制台手动开通：搜索对应模型名称 → 点击"立即开通" → 确认授权。万相系列默认可用。

### 输入文件要求

- 图片/视频/音频文件须通过**公网可访问的 HTTP/HTTPS URL** 传入，不支持本地路径
- 可使用平台提供的临时存储空间上传本地文件获取 URL
- VideoRetalk 视频限制：mp4/avi/mov，≤300MB，2s < 时长 < 120s，帧率 15–60fps，边长 640–2048px
- 数字人图像检测要求：宽高范围 [400, 7000] 像素，支持 jpg/jpeg/png/bmp/webp

### 任务管理

- `task_id` 有效期 **24 小时**，过期后无法查询
- 任务创建后只需轮询，**不要重复提交**
- 典型耗时 1–5 分钟（万相 2.1 视频编辑约 5–10 分钟）

### 计费与限流

不同模型的计费方式和并发限制各异。例如 VideoRetalk 按生成视频时长计费（0.08 元/秒），同时处理中任务数量限制为 1。可灵和爱诗的具体资费请在控制台查看。

### 新旧协议不兼容

> **注意**：万相 2.7/3.0 使用新版协议，万相 2.6 及更早版本使用旧版协议，两者的请求体结构存在差异。旧版文生视频接口明确标注"此接口为旧版协议，支持 wan2.6 及早期系列模型"，不可混用。迁移时请参考 [万相-早期视频模型（2.1-2.6）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models.md) 中的说明。

### 域名迁移

旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但建议迁移至业务空间专属域名以获得更好的性能和稳定性。

## 来源文档

- [HappyHorse](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-api-reference)
- [HappyHorse-文生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-text-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-text-to-video-api-reference)
- [HappyHorse-图生视频-基于首帧API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-image-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-image-to-video-api-reference)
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
- [万相-视频换人API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-mix-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-mix-api)
- [数字人wan2.2-s2v图像检测API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-detect-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-detect-api)
- [数字人wan2.2-s2v视频生成API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview/wan-s2v-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-api)
- [万相-数字人](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-s2v-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-s2v-overview)
- [人像驱动](../../raw/model-api-reference/video-generation-api/portrait-animation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-animation-api-reference)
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
- [HappyHorse-参考生视频API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-reference-to-video-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-reference-to-video-api-reference)
- [HappyHorse-视频编辑API参考](../../raw/model-api-reference/video-generation-api/happyhorse-api-reference/happyhorse-video-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyhorse-video-edit-api-reference)
- [万相-参考生视频API参考（2.6）](../../raw/_short/legacy-wan-reference-to-video-api-reference-e16a85c0479460c3.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wan-reference-to-video-api-reference)
- [万相-首尾帧生视频API参考（2.2）](../../raw/_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-to-video-by-first-and-last-frame-api-reference)
- [万相-视频编辑API参考（2.1）](../../raw/model-api-reference/video-generation-api/wan-api-reference/legacy-video-models/legacy-wanx-vace-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-wanx-vace-api-reference)
- [万相-图生动作API参考](../../raw/model-api-reference/video-generation-api/wan-api-reference/wan-animate-move-api.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-animate-move-api)


