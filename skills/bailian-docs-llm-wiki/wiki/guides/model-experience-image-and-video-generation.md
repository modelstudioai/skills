# model experience image and video generation

百炼平台的视觉生成能力涵盖图像生成与编辑、视频生成与编辑、3D 模型生成以及交互式世界模型四大类。开发者可通过控制台体验中心在线试用，也可通过 DashScope SDK / HTTP API 集成到自有应用。本页汇总各场景的推荐模型、关键参数、调用方式与限制，便于快速选型和接入。

## 能力总览

| 类别 | 主要任务 | 代表模型系列 |
| --- | --- | --- |
| 图像 | 文生图、图像编辑（多图输入/输出） | Qwen-Image、Wan（万相）、z-image |
| 视频 | 文生视频、首帧/首尾帧生视频、参考生视频、视频编辑与延长、角色动画 | HappyWan、HappyHorse、Wan 3.0 / 2.7 / 2.2 |
| 3D | 文生 3D、单图/多图生 3D | Tripo-H3.1、Tripo-P1.0 |
| 世界模型 | 实时可交互世界（探索 / 导演 / 演绎） | HappyOyster |

分类入口见 [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md)。

## 图像生成与编辑

### 模型选型

按能力档位选择（详见 [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md)）：

| 模型 ID | 文生图 | 编辑 | 最大输出数 | 最大分辨率 | 适用场景 |
| --- | --- | --- | --- | --- | --- |
| `qwen-image-3.0-pro` | 支持 | 支持 | 6 | 2048x2048 | 复杂版面、小字渲染、多语言字体，默认首选 |
| `qwen-image-3.0` | 支持 | 支持 | 6 | 2048x2048 | 同上，速度更快 |
| `wan2.7-image-pro` | 支持 | 支持 | 4（连续 12） | 4096x4096（文生图）/ 2048x2048（编辑） | 品牌色调色盘、多图参考（最多 9 张）、边界框交互编辑、角色一致性组图 |
| `wan2.7-image` | 支持 | 支持 | 4（连续 12） | 2048x2048 | 同上，最高 2K |
| `z-image-turbo` | 支持 | 不支持 | 1 | 2048x2048 | 写实人像/产品图，速度快约 10 倍、价格约 1/5 |

旧版 `wan2.6-*`、`wan2.5-*-preview`、`wan2.2-t2i-*`、`wan2.1-t2i-*` 仍可用；`wanx2.1-imageedit` 为 Legacy，仅北京地域。

### 调用方式差异

两类模型的接口不同，不要混用：

- **Qwen-Image 编辑**走多模态对话接口 `client.multimodal.chat.create`，消息体中传 `{"image": url}` + `{"text": 指令}`，结果从 `message.content_parts` 读取。参见 [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md)。
- **Wan 图像编辑**走 `client.images.generate`，通过 `image_urls` 列表传参考图，`prompt` 描述编辑意图。参见 [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md)。

```python
job = client.images.generate(
    model="wan2.7-image-pro",
    prompt="把图2的涂鸦喷绘在图1的汽车上",
    image_urls=[image_1, image_2],   # 支持公网 URL / file:// 本地路径 / data:image/...;base64
    watermark=False, n=1, size="2K",
)
```

图像输入三种方式任选其一：公网 URL、`file:///path/to/img.png`、Base64（格式必须为 `data:{MIME};base64,{data}`）。

> **注意**：`wan2.7-image-pro` 的 4K（4096x4096）仅在**纯文生图**场景可用；图像编辑与组图生成最高 2K。示例代码中的 `size="2K"` 即为此约束。

## 视频生成与编辑

### 场景与推荐模型

完整对照见 [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md)。

| 模型 ID | 适用场景 | 分辨率 | 时长 |
| --- | --- | --- | --- |
| `happywan` / `happywan-prime` | All-in-One：t2v、首帧/尾帧/首尾帧、参考生视频、编辑、延长 | 480P/720P/1080P | 最长 45 秒 |
| `wan3.0-video` / `wan3.0-video-prime` | All-in-One：t2v、首帧/首尾帧、全模态参考 | 480P/720P/1080P | 2–30 秒 |
| `happyhorse-1.1-t2v` / `-i2v` / `-r2v` | 分别为文生 / 首帧生 / 参考生视频，有声 | 480P/720P/1080P | 3–15 秒，24 fps MP4 |
| `happyhorse-1.0-video-edit` | 视频编辑 | 720P/1080P | 3–15 秒 |
| `wan2.7-videoedit` | 视频编辑、特效/运镜复刻 | 720P/1080P | 2–10 秒 |
| `wan2.2-animate-move` / `-mix` | 动作迁移到静态人物 / 视频中替换人物 | 720P | 2–30 秒 |

`*-prime` 为优速版，能力与标准版对齐；资源紧张时个别任务可能以标准速率完成推理，系统会自动识别并按标准速率计费。美国（弗吉尼亚）地域提供 `happywan-prime-us`。

### wan3.0 的任务路由

`wan3.0-video` 无需切换模型名，由 `input.media[].type` 与提示词意图自动路由（详见 [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md)）：

| 任务 | 触发方式 |
| --- | --- |
| 文生视频 | 只传 `prompt`，不传 `media` |
| 首帧 / 首尾帧 | `type=first_frame`（+ `last_frame`），`ratio` 建议 `adaptive` |
| 图片参考 | `reference_image`，最多 10 张，单张 ≤20MB |
| 视频参考 | `reference_video`，最多 5 段，总时长 ≤15 秒，单文件 ≤100MB |
| 音频参考 | `reference_audio`，最多 5 段，总时长 ≤15 秒，单文件 ≤15MB |
| 文档/网页参考 | `file` 或 `link`（二选一，各限 1 个），仅支持免登录公开页面 |
| 视频编辑 | `reference_video` + 含编辑意图的提示词，`duration=-1` 保持原时长 |
| 视频延长 | `reference_video` + 含"延长/续写"意图的提示词 |

单次最多 20 个多模态素材参考，输出 30 fps，原生生成台词、BGM 与音效。**不同任务类型的 `type` 不可混用**（如首尾帧模式不能同时传 `reference_audio`）。

### 调用示例

视频类统一使用 `VideoSynthesis`：

```python
from dashscope import VideoSynthesis
rsp = VideoSynthesis.call(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    model="wan3.0-video",
    prompt="第1个镜头 ... 第2个镜头 ...",
    resolution="720P", ratio="16:9", duration=15, watermark=True,
)
print(rsp.output.video_url)
```

参考生视频通过 `media` 传入角色/物体/背景，并可为每个参考项附带 `reference_voice` 指定音色，参见 [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md)。视频编辑支持"指令"与"指令+参考图"两种方式，参见 [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md)。

> **注意**：文档目录中的"万相2.7-文生视频/图生视频"标题与实际内容存在版本错位——[万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) 正文与示例已使用 `wan3.0-video`（最长 30 秒），而 [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md) 仍为 `wan2.7-i2v-2026-04-25`（2–15 秒、720P/1080P）。选型时以模型 ID 和能力表为准，不要依据页面标题判断版本。

### 长视频拼接

使用首尾帧模型串联片段：将上一片段的末帧作为下一片段的首帧，实现无缝过渡，适用于叙事、产品演示、教程。若需视频续写，也可用图生视频的 `first_clip`（+ `last_frame`）模式。

## 3D 模型生成

Tripo 支持文生 3D、单图生 3D、多图生 3D，`input` 中的 `prompt` / `image` / `images` **三字段互斥**。

| 模型 | 最高面数 | 速度 | 场景 |
| --- | --- | --- | --- |
| `Tripo/Tripo-H3.1` | 200 万面 | 较慢 | 影视级渲染、高精度资产 |
| `Tripo/Tripo-P1.0` | 2 万面 | 更快 | 快速预览、游戏/AR、实时应用 |

采用异步两步调用：POST `/api/v1/services/aigc/video-generation/3d-generation`（带 `X-DashScope-Async: enable`）获取 `task_id`，再 GET `/api/v1/tasks/{task_id}` 轮询。状态流转 `PENDING → RUNNING → SUCCEEDED/FAILED`，建议轮询间隔 15 秒。产物为 GLB（PBR 材质）+ 渲染预览图。详见 [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md)。

> **注意**：Tripo 仅支持华北2（北京）地域，且必须使用该地域的 API Key；调用前需在模型广场单独开通 Tripo 服务。

## 世界模型 HappyOyster

输入文本或图像实时生成可交互数字世界，三种模式：

- **Adventure（世界探索）**：文本 + 首帧图，第一/第三人称自由移动、战斗、骑乘、载具交互。
- **Directing（实时导演）**：流式生成最长 3 分钟视频，中途注入指令改变剧情，支持暂停、回溯、分支；参考图锁定角色/道具外观。
- **Acting（角色演绎）**：与生成角色实时对话，角色以表情、动作、语音回应。

提示词要点：场景中未写出的对象无法交互，未写出的反应不会呈现。Adventure 需明确视角、角色身份外形、武器装备、对手及命中反应、可交互物件；Directing 推荐六段式结构（世界观 / 人物 / 风格 / 场景 / 完整脚本 / 负面清单）。详见 [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md)。

## 关键参数速查

| 参数 | 说明 |
| --- | --- |
| `prompt` | 文本描述或编辑指令；视频支持分镜式多镜头写法 |
| `prompt_extend` / 智能改写 | 布尔值，开启后自动扩写提示词 |
| `size` / `resolution` | 图像用 `size`（如 `2K`）；视频用 `resolution`（`480P`/`720P`/`1080P`） |
| `ratio` | 视频宽高比，图生视频/编辑建议 `adaptive` 自动匹配输入 |
| `duration` | 视频秒数；`-1` 表示自动（编辑场景保持原时长） |
| `n` | 图像输出数量，受模型上限约束 |
| `watermark` | 是否添加水印 |
| `media` / `image_urls` | 多模态输入列表，`type` 决定任务路由 |

## 使用方式

1. **在线体验**：控制台体验中心（北京 / 新加坡 / 弗吉尼亚，各地域入口不同），无需编程即可选模型、设分辨率、开启智能改写后提交。
2. **API/SDK**：获取 API Key → 配置到环境变量 `DASHSCOPE_API_KEY` → 安装 DashScope SDK（Python / Java）→ 调用。
3. **Endpoint**：`https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1`，`{WorkspaceId}` 替换为真实业务空间 ID。

SDK 最低版本要求（版本过低会报 `url error, please check url!`）：

| 用途 | Python | Java |
| --- | --- | --- |
| 视频生成/编辑（VideoSynthesis） | ≥ 1.25.16 | ≥ 2.22.14 |
| 万相图像编辑（images.generate 同步调用） | ≥ 2.1.0 | ≥ 2.22.13 |

## 限制与注意事项

- **地域一致性**：模型、Endpoint URL、API Key 必须属于同一地域，跨地域调用会失败。各地域支持的模型不同且资源独立。
- **模型需单独开通**：Wan 系列与 Happy 系列（happyhorse / happywan / happyoyster）不会随百炼服务默认开通，未开通时 API 与体验中心均不可调用。开通按地域逐个进行；**关闭服务会导致该账号下所有已开通地域的同系列模型同时停服**。开通期间部分余额被预留、不可提现，需先关闭全部地域服务才能提现。详见 [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md)。
- **结果 URL 有效期**：图像/视频结果 URL 有效期 24 小时，`task_id` 查询有效期 24 小时；Tripo 的 GLB 与预览图有效期仅 2 小时。请及时下载落盘。
- **素材规格**：wan3.0 图片参考单张 ≤20MB、视频参考单文件 ≤100MB、音频参考单文件 ≤15MB；文档与网页链接仅支持无需登录的公开页面。
- **能力边界**：`z-image-turbo` 不支持编辑；`wan2.5-t2i-preview`、`wan2.2-t2i-*`、`wan2.1-t2i-*` 仅文生图；`wan2.5-i2i-preview` 仅编辑。
- **提示词辅助**：wan3.0 提供提示词优化 Skill（`wan3-pe.zip`），解压后在 AI 对话框输入 `/wan3-pe` + 提示词进行调优。

## 来源文档

- [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-and-video-generation)
- [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image)
- [图像编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-edit-guide)
- [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-guide)
- [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-edit)
- [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generate-edit-model)
- [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) · [官网](https://help.aliyun.com/zh/model-studio/image-model)
- [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-guide)
- [万相2.7-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-2-7-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-2-7-video-generation)
- [万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-guide)
- [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-to-video-guide)
- [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md) · [官网](https://help.aliyun.com/zh/model-studio/video-to-video-guide)
- [3D](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-model)
- [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-guide)
- [世界](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model)
- [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-guide)
- [视频编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-video-editing.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing)
- [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-guide)
- [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md) · [官网](https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund)


