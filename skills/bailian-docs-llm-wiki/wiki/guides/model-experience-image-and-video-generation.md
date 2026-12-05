# model experience image and video generation

百炼平台的视觉生成能力涵盖图像生成与编辑、视频生成与编辑、3D 模型生成以及世界模型四大类，主要通过万相（Wan）、千问图像（Qwen-Image）、z-image、HappyHorse、Tripo 和 HappyOyster 等模型系列提供。开发者既可以在控制台体验中心免代码试用，也可以通过 DashScope SDK / HTTP API 集成到自有应用中。本文汇总各类模型的选型建议、关键参数、调用方式和使用限制。

## 能力总览

| 类别 | 主要模型系列 | 典型任务 |
| --- | --- | --- |
| 图像 | Qwen-Image、Wan、z-image | 文生图、图片编辑、多图融合 |
| 视频 | Wan 3.0/2.7、HappyHorse | 文生视频、首帧/首尾帧生视频、参考生视频、视频编辑、角色动画 |
| 3D | Tripo | 文生 3D、单图/多图生 3D |
| 世界模型 | HappyOyster | 可交互世界探索、实时导演、角色演绎 |

各分类的入口与子文档见 [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md)。

## 图像生成与编辑

### 模型选型

根据 [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) 的推荐：

| 模型 ID | 适用场景 | 文生图 | 编辑 | 最大输出数 | 最大分辨率 |
| --- | --- | --- | --- | --- | --- |
| `qwen-image-3.0-pro` | 复杂版面、小字渲染、多语言字体 | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-3.0` | 同上，速度更快 | 支持 | 支持 | 6 | 2048x2048 |
| `wan2.7-image-pro` | 品牌色控制、角色一致性多图、多图编辑 | 支持 | 支持 | 4（连续 12） | 4096x4096（文生图）/ 2048x2048（编辑） |
| `wan2.7-image` | 同上，最高 2K | 支持 | 支持 | 4（连续 12） | 2048x2048 |
| `z-image-turbo` | 快速低成本、写实人像 | 支持 | 不支持 | 1 | 2048x2048 |

选型要点：

- **默认推荐** `qwen-image-3.0-pro`：支持 agent prompt 智能改写，擅长文本渲染，最大 4.5k token 输入，适合复杂版面与图中图排版。
- **需要 4K 分辨率或调色盘（品牌色）功能**时选 `wan2.7-image-pro`；其编辑模式支持最多 9 张参考图、边界框交互式编辑。
- **只生成不编辑、追求速度和成本**时选 `z-image-turbo`（速度快约 10 倍，价格约为 1/5）。
- 旧版 `wan2.6-*`、`wan2.5-*-preview`、`wan2.2-*`、`wan2.1-*` 仍可用，最大分辨率多为 1440x1440；`wanx2.1-imageedit` 为 Legacy 模型，仅支持北京地域。

### 调用方式差异

两类模型的 API 形态不同，注意区分：

- **Qwen-Image 编辑**走多模态对话接口 `client.multimodal.chat.create`，输入图为 message content 中的 `{"image": url}`，结果从 `message.content_parts` 读取。参见 [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md)。
- **Wan 图像编辑**走 `client.images.generate`，通过 `image_urls` 传参考图列表，`size` 指定分辨率档位（如 `"2K"`），`n` 指定输出数量。参见 [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md)。

```python
job = client.images.generate(
    model="wan2.7-image-pro",
    prompt="把图2的涂鸦喷绘在图1的汽车上",
    image_urls=[image_1, image_2],   # 支持公网 URL / file:// 本地路径 / Base64
    watermark=False,
    n=1,
    size="2K",
)
```

图像输入统一支持三种方式：公网 URL、本地文件（`file:///path/...`）、Base64（格式 `data:{MIME_type};base64,{data}`）。

> **注意**：`wan2.7-image-pro` 的 4K（4096x4096）分辨率仅限文生图场景，图像编辑与组图生成最高 2K。生成的结果 URL 有效期为 24 小时，请及时下载保存。

## 视频生成与编辑

### 模型选型

根据 [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md)：

| 模型 ID | 适用场景 | 分辨率 | 时长 |
| --- | --- | --- | --- |
| `wan3.0-video` / `wan3.0-video-prime` | All-in-One：文生/首帧/首尾帧/全能参考/编辑/延长 | 480P–1080P | 2–30 秒，30 fps |
| `happyhorse-1.1-t2v` | 文生视频（有声） | 480P–1080P | 3–15 秒，24 fps |
| `happyhorse-1.1-i2v` | 首帧生视频（有声） | 480P–1080P | 3–15 秒 |
| `happyhorse-1.1-r2v` | 参考图像生视频（角色一致性） | 480P–1080P | 3–15 秒 |
| `happyhorse-1.0-video-edit` | 视频编辑 | 720P/1080P | 3–15 秒 |
| `wan2.7-videoedit` | 特效复刻、运镜复刻 | 720P/1080P | 2–10 秒 |
| `wan2.2-animate-move` / `animate-mix` | 动作迁移 / 视频中替换人物 | 720P | 2–30 秒 |

构建长视频的技巧：使用首尾帧模型（推荐 `wan3.0-video`），将上一片段的末帧作为下一片段的首帧串联，实现无缝过渡。

### wan3.0 All-in-One 路由机制

`wan3.0-video` 无需切换模型名，根据 `input.media` 中的 `type` 字段和提示词意图自动路由任务，详见 [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md)：

| 任务 | 触发方式 | 关键约束 |
| --- | --- | --- |
| 文生视频 | 仅传 `prompt` | 自由设置分辨率、宽高比、时长 |
| 首帧/首尾帧 | `type=first_frame`（+`last_frame`） | `ratio` 建议 `adaptive` |
| 图片参考 | `type=reference_image` | 最多 10 张，单张 ≤20MB |
| 视频参考 | `type=reference_video` | 最多 5 段，总时长 ≤15 秒，单文件 ≤100MB |
| 音频参考 | `type=reference_audio` | 最多 5 段，总时长 ≤15 秒，单文件 ≤15MB |
| 文件/网页参考 | `type=file` 或 `link`（各限 1 个） | 仅支持无需登录的公开页面 |
| 视频编辑 | `reference_video` + 编辑意图提示词 | `duration=-1` 保持原时长 |
| 视频延长 | `reference_video` + 延长意图提示词 | 支持向前/向后/双向延长 |

单次最多支持 20 个多模态素材参考，原生输出台词、BGM 和音效。**不同任务类型的 `type` 不可混用**（如首尾帧模式不能同时传 `reference_audio`）。

### 调用示例（VideoSynthesis）

Wan 2.7 及 wan3.0 视频任务通过 `VideoSynthesis.call` 同步调用：

```python
from dashscope import VideoSynthesis
import dashscope

dashscope.base_http_api_url = 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1'

rsp = VideoSynthesis.call(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    model='wan3.0-video',
    prompt='...',
    resolution="720P",
    ratio="16:9",
    duration=15,
    watermark=True,
)
print(rsp.output.video_url)
```

参考生视频、图生视频续写、视频编辑分别通过 `media` 列表传入 `reference_image`/`reference_video`（可附 `reference_voice`）、`first_clip`+`last_frame`、`video`+`reference_image` 等组合，示例见 [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md) 与 [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md)。

> **注意**：部分文档标题仍为"万相2.7-文生视频"，但正文与示例代码已使用 `wan3.0-video`（最长 30 秒、480P 起）。以模型 ID 和能力表为准，2.7 系列（`wan2.7-t2v`/`i2v`/`r2v`）时长上限为 15 秒且不含 480P。另外 `wan3.0-video-prime` 在资源紧张时可能按标准速率完成推理并按标准速率计费。

## 3D 模型生成（Tripo）

通过异步 HTTP API 调用，支持文生 3D、单图生 3D、多图生 3D 三种模式（`prompt`、`image`、`images` 三字段互斥）。详见 [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md)。

| 模型 | 最高面数 | 特点 |
| --- | --- | --- |
| `Tripo/Tripo-H3.1` | 200 万面 | 影视级渲染、高精度资产，较慢 |
| `Tripo/Tripo-P1.0` | 2 万面 | 快速预览、游戏/AR 实时应用 |

调用流程：提交任务（Header 带 `X-DashScope-Async: enable`）获取 `task_id` → 轮询 `GET /api/v1/tasks/{task_id}`（建议间隔 15 秒）。产物为 GLB 格式 PBR 模型 + 渲染预览图。

> **注意**：Tripo 仅支持华北2（北京）地域，必须使用该地域的 API Key。3D 产物 URL 有效期仅 **2 小时**（短于图像的 24 小时），`task_id` 查询有效期 24 小时。

## 世界模型（HappyOyster）

输入文本或图像实时生成可交互数字世界，三种模式：

- **Adventure 世界探索**：第一/第三人称自由移动、战斗、骑乘，场景感知互动。
- **Directing 实时导演**：流式生成最长 3 分钟视频，中途注入指令改变剧情，支持暂停、回溯、分支。
- **Acting 角色演绎**：与生成角色实时对话，表情/动作/语音回应。

提示词编写核心原则："场景里有什么，就能玩什么；想要什么反应，就把反应写出来"。Directing 模式推荐六段式结构（世界观/人物/风格/场景/完整脚本/负面清单）。详见 [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md)。

## 通用调用前提与限制

1. **模型开通**：万相（Wan）系列和 Happy 系列（happyhorse、happyoyster）**需单独开通**，开通百炼服务不会默认启用。按地域逐个开通；关闭服务时所有已开通地域同时关闭。开通期间系统会预留部分账号余额，该部分不可提现。详见 [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md)。
2. **地域一致性**：模型、Endpoint URL 和 API Key 必须属于同一地域，跨地域调用会失败。各地域支持的模型有差异且资源独立。
3. **SDK 版本要求**：
   - Wan 图像编辑：Python SDK ≥ `2.1.0`，Java SDK ≥ `2.22.13`
   - Wan 视频生成/编辑：Python SDK ≥ `1.25.16`，Java SDK ≥ `2.22.14`（版本过低会报 "url error, please check url!"）
4. **结果时效**：图像/视频结果 URL 有效期 24 小时，3D 产物 2 小时，均需及时下载。
5. **在线体验**：图像与视频可在百炼控制台体验中心（北京/新加坡等地域）免代码试用，体验中心同样需要先开通对应模型。

## 来源文档

- [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-and-video-generation)
- [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) · [官网](https://help.aliyun.com/zh/model-studio/image-model)
- [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image)
- [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-guide)
- [图像编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-edit-guide)
- [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-edit)
- [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generate-edit-model)
- [视频编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-video-editing.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing)
- [万相2.7-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-2-7-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-2-7-video-generation)
- [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-guide)
- [万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-guide)
- [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md) · [官网](https://help.aliyun.com/zh/model-studio/video-to-video-guide)
- [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-to-video-guide)
- [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-guide)
- [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-guide)
- [3D](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-model)
- [世界](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model)
- [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-guide)
- [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md) · [官网](https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund)


