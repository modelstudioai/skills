# model experience image and video generation

百炼体验中心的「视觉」板块覆盖图像生成与编辑、视频生成与编辑、3D 模型生成和世界模型四类能力，既可在控制台网页端无代码体验，也可通过 DashScope SDK / HTTP API 集成到自有应用。本页汇总各场景的推荐模型、关键参数、调用方式与限制，便于开发者快速选型和落地。

## 能力总览

| 方向 | 主要模型系列 | 典型任务 | 入口文档 |
| --- | --- | --- | --- |
| 图像 | Qwen-Image、Wan、z-image | 文生图、图像编辑、多图融合 | [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) |
| 视频 | HappyWan、HappyHorse、Wan 2.7/3.0 | 文生视频、图生视频、参考生视频、视频编辑/延长、角色动画 | [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) |
| 3D | Tripo | 文生 3D、单图/多图生 3D | [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) |
| 世界模型 | HappyOyster | 实时可交互世界、实时导演、角色演绎 | [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) |

## 图像生成与编辑

### 模型选型

| 模型 ID | 文生图 | 编辑 | 最大输出数 | 最大分辨率 | 适用场景 |
| --- | --- | --- | --- | --- | --- |
| `qwen-image-3.0-pro` | 支持 | 支持 | 6 | 2048x2048 | 复杂版面、小字渲染、多语言字体（默认首选） |
| `qwen-image-3.0` | 支持 | 支持 | 6 | 2048x2048 | 同上，速度更快 |
| `wan2.7-image-pro` | 支持 | 支持 | 4（连续 12） | 4096x4096（文生图）/ 2048x2048（编辑） | 品牌色调色盘、多图参考（最多 9 张）、边界框交互编辑、角色一致性 |
| `wan2.7-image` | 支持 | 支持 | 4（连续 12） | 2048x2048 | 同上，速度更快 |
| `z-image-turbo` | 支持 | 不支持 | 1 | 2048x2048 | 写实人像/产品图，速度约快 10 倍、价格约 1/5 |
| `wan2.6-t2i` / `wan2.6-image` | 支持 | 支持 | 4 | 1440x1440 | 存量业务 |
| `wanx2.1-imageedit`（Legacy） | 不支持 | 支持 | 1 | 1024x1024 | 仅北京地域 |

从闭源模型迁移的对照：Nano Banana Pro / GPT Image / Seedream 4.0 → `qwen-image-3.0-pro`、`wan2.7-image-pro`；Midjourney v7 / Imagen 4 Ultra → `qwen-image-3.0`、`wan2.7-image`；FLUX.2 → `z-image-turbo`。

### 关键参数

- `prompt`：文本描述；`prompt_extend`（智能改写）可让模型自动扩写提示词，长版面/密集文字场景建议开启。
- `size`：`1K` / `2K` / `4K` 或具体像素；`n`：输出图片数量。
- `image_urls`：编辑场景的参考图列表，支持公网 URL、`file:///本地路径`、`data:{MIME};base64,{data}` 三种输入方式。
- `watermark`：是否添加水印。

详见 [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) 与 [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md)。

> **注意**：`wan2.7-image-pro` 的 4K（4096x4096）仅在**纯文生图**场景可用；图像编辑与组图生成最高 2K。文档推荐表中的「最大分辨率」需按场景区分，不要直接按 4K 配置编辑任务。

> **注意**：千问图像编辑与万相图像编辑走**不同接口**——千问使用多模态对话接口（`client.multimodal.chat.create`，结果从 `message.content_parts` 读取），万相使用图像生成接口（`client.images.generate`，结果从 `job.image_urls` 读取）。参见 [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md)，两者代码不可直接互换。

## 视频生成与编辑

### 模型选型

| 模型 ID | 覆盖任务 | 分辨率 | 时长 |
| --- | --- | --- | --- |
| `happywan` / `happywan-prime` | 文生视频、首帧/尾帧/首尾帧、参考生视频、视频编辑、视频延长（All-in-One） | 480P/720P/1080P | 最长 45 秒 |
| `wan3.0-video` / `wan3.0-video-prime` | 文生视频、首帧/首尾帧、全能参考、视频编辑与延长 | 480P/720P/1080P | 2–30 秒，30 fps |
| `happyhorse-1.1-t2v` / `-i2v` / `-r2v` | 分别为文生、首帧生、参考生视频（有声） | 480P/720P/1080P | 3–15 秒，24 fps，MP4 |
| `happyhorse-1.0-video-edit` | 视频编辑 | 720P/1080P | 3–15 秒 |
| `wan2.7-videoedit` | 视频编辑、特效/运镜复刻 | 720P/1080P | 2–10 秒 |
| `wan2.7-i2v-2026-04-25` | 首帧/首尾帧、视频续写（`first_clip`） | 720P/1080P | 2–15 秒 |
| `wan2.7-r2v-2026-06-12` | 多模态参考生视频（可带 `reference_voice`） | 720P/1080P | 按参数设置 |
| `wan2.2-animate-move` / `-mix` | 动作迁移到静态人物 / 视频中替换人物 | 720P | 2–30 秒 |

`*-prime` 为优速版，能力与标准版对齐；资源紧张时任务可能以标准速率完成推理，系统会自动识别并按标准速率计费。`wan2.2-animate-*` 提供 `wan-pro`（更真实）与 `wan-std`（更快更省）两种模式。

### wan3.0 All-in-One 的任务路由

`wan3.0-video` 无需切换模型名，由 `input.media` 中的 `type` 与提示词意图自动路由（详见 [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md)）：

| 任务 | 触发方式 | 约束 |
| --- | --- | --- |
| 文生视频 | 仅 `prompt`，不传 `media` | 自由设置分辨率、宽高比、时长 |
| 首帧 / 首尾帧 | `type=first_frame`（+ `last_frame`） | `ratio` 建议 `adaptive` |
| 图片参考 | `type=reference_image` | 最多 10 张，单张 ≤20MB |
| 视频参考 | `type=reference_video` | 最多 5 段，总时长 ≤15 秒，单文件 ≤100MB |
| 音频参考 | `type=reference_audio` | 最多 5 段，总时长 ≤15 秒，单文件 ≤15MB |
| 文档/网页参考 | `type=file` 或 `link`（二选一，各限 1 个） | 仅支持无需登录的公开页面/文档 |
| 视频编辑 | `reference_video` + 编辑意图提示词（"去掉""替换""改成"） | `ratio=adaptive`、`duration=-1` 保持原比例与时长 |
| 视频延长 | `reference_video` + 延长意图提示词（"续写""向前/向后延长"） | `ratio=adaptive` |

> **注意**：不同任务类型的 `type` **不可混用**（如首尾帧模式不能同时传 `reference_audio`）；且各代模型的字段命名不一致——`wan2.7-videoedit` 用 `type=video`，`wan2.7-i2v` 用 `type=first_clip`，而 wan3.0 统一为 `reference_video` / `first_frame`。跨版本迁移代码时必须同步修改 `media` 结构。

> **注意**：[万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) 的标题为 2.7，但正文与示例实际使用 `wan3.0-video`（最长 30 秒）。文档目录存在版本滞后，选型时以「模型能力」表和示例中的 `model` 值为准。

> **注意**：视频编辑的推荐模型在不同文档中不一致：[视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) 首推 `happyhorse-1.0-video-edit`，而 [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md) 推荐 2.7（尤其特效/运镜复刻）。若需长视频编辑+延长一体化，可优先评估 `happywan` 或 `wan3.0-video`。

### 关键参数

- `resolution`：`480P` / `720P` / `1080P`；`ratio`：`16:9` 等固定比例或 `adaptive`（自适应输入素材）。
- `duration`：整数秒；`-1` 表示智能时长（编辑场景保持原视频时长）。
- `prompt_extend`：提示词智能改写；`watermark`：水印开关。
- `media`：多模态素材列表，元素含 `type`、`url`，参考人物可附 `reference_voice` 指定音色。
- 音频：支持原生台词/BGM/音效输出或音频开关，也可上传参考音频实现声画同步。

## 3D 模型生成（Tripo）

| 模型 | 能力 | 最高面数 | 适用场景 |
| --- | --- | --- | --- |
| `Tripo/Tripo-H3.1` | 文生/单图生/多图生 3D | 200 万面 | 影视级渲染、高精度资产 |
| `Tripo/Tripo-P1.0` | 文生/单图生/多图生 3D | 2 万面 | 快速预览、游戏/AR、实时应用 |

- `input.prompt`、`input.image`、`input.images` **三者互斥**，每次请求只能选一种模式。
- `parameters.texture_quality`：贴图质量（如 `standard`）。
- 异步任务：创建任务返回 `task_id`，再轮询 `GET /api/v1/tasks/{task_id}`；状态流转 `PENDING → RUNNING → SUCCEEDED/FAILED`，建议轮询间隔 15 秒。
- 产物：`pbr_model_url`（GLB，PBR 材质）与 `rendered_image_url`（预览图），**有效期 2 小时**；`task_id` 查询有效期 24 小时。
- 仅支持华北2（北京）地域，且必须使用该地域的 API Key，调用前需在模型广场开通 Tripo 服务。

## 世界模型（HappyOyster）

| 模式 | 模型 ID | 输入 | 输出 |
| --- | --- | --- | --- |
| Adventure 世界探索 | `happyoyster-1.0-adventure` | 文本 + 首帧图 | 实时可交互视频流（第一/第三人称移动、战斗、骑乘） |
| Directing 实时导演 | `happyoyster-1.0-directing` | 文本 / 首帧图 / 多图参考 | 流式生成最长 3 分钟视频，支持指令注入、暂停、回溯、分支 |
| Acting 角色演绎 | `happyoyster-1.0-acting` | 文本 + 首帧图 | 与角色实时对话的视频流 |

提示词要点：Adventure 需写明视角、角色身份外形、武器装备、对手及**命中后的反应与特效**、可交互物件（未出现在画面中的物件无法交互）；Directing 推荐六段式结构（世界观 / 人物 / 风格 / 场景 / 完整脚本 / 负面清单），指令注入用短句 + 明确动作或电影术语最稳定。

## 使用方式

### 1. 前置准备

1. **开通模型**：Wan 系列与 Happy 系列（happyhorse / happywan / happyoyster）**不会随百炼服务默认开通**，需在模型广场详情页或「模型开通管理」页单独开通；未开通时 API 与体验中心均不可调用。规则见 [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md)。
2. **获取 API Key** 并配置到环境变量 `DASHSCOPE_API_KEY`。
3. **地域一致性**：模型、Endpoint URL、API Key 必须属于同一地域，跨地域调用会失败。Endpoint 形如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`，`{WorkspaceId}` 替换为真实业务空间 ID。
4. **安装/升级 DashScope SDK**（Python / Java）。

### 2. 图像编辑（万相，一步式同步调用）

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

job = client.images.generate(
    model="wan2.7-image-pro",
    prompt="把图2的涂鸦喷绘在图1的汽车上",
    image_urls=[image_1, image_2],   # 公网URL / file:///本地路径 / base64
    watermark=False,
    n=1,
    size="2K",                      # 编辑场景最高2K
)
for url in job.image_urls:          # URL 有效期 24 小时，及时下载
    ...
```

### 3. 视频生成（VideoSynthesis）

```python
from dashscope import VideoSynthesis
import dashscope, os

dashscope.base_http_api_url = 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1'

rsp = VideoSynthesis.call(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    model='wan3.0-video',
    prompt='第1个镜头 …第2个镜头 …',   # 多镜头叙事直接写在提示词中
    resolution="720P",
    ratio="16:9",
    duration=15,
    watermark=True,
)
print(rsp.output.video_url)
```

图生视频 / 参考生视频 / 视频编辑在此基础上追加 `media=[{"type": ..., "url": ...}]`。

### 4. 3D 生成（HTTP 异步）

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"Tripo/Tripo-P1.0","input":{"prompt":"一只可爱的猫"},"parameters":{"texture_quality":"standard"}}'
```

### 5. 无代码体验

控制台体验中心（北京 / 新加坡 / 弗吉尼亚，各地域可用模型不同）可选择模型、设置分辨率、开启智能改写后直接生成；通义万相独立站与 HappyOyster 官网也提供网页体验。体验中心同样受模型开通状态约束。

## 限制与注意事项

- **SDK 版本门槛**：万相图像编辑要求 Python SDK ≥ `2.1.0`、Java SDK ≥ `2.22.13`；视频类接口要求 Python SDK ≥ `1.25.16`、Java SDK ≥ `2.22.14`。版本过低会报 `url error, please check url!`。

> **注意**：不同文档给出的 SDK 最低版本分属不同代际（图像 2.x、视频 1.25.x），并非笔误。集成多类能力时按各自文档要求取**较高版本**，并留意 2.0 SDK 的客户端与响应结构变化（如 `content_parts`）。

- **结果 URL 时效**：图像/视频结果 URL 有效期 24 小时，Tripo 3D 产物 URL 有效期 2 小时，`task_id` 查询有效期 24 小时；务必及时下载转存。
- **地域限制**：`wanx2.1-imageedit`（Legacy）与 Tripo 3D 仅支持北京地域；`happywan-prime-us` 部署于美国（弗吉尼亚）。各地域资源相互独立，可用模型以控制台模型广场为准。
- **素材约束**：wan3.0 单次最多 20 个多模态参考素材，且图片/视频/音频各有数量、时长与体积上限；文档与网页链接仅支持无需登录的公开内容。
- **计费与余额**：调用前保证账号余额充足；开通 Wan / Happy 系列期间系统会预留部分余额作为运行保障，该部分在开通期间不可提现。关闭服务会导致**该账号下所有已开通地域的同系列模型同时停服**（API 与体验中心均不可用），需提现时先关闭全部地域再前往费用中心操作。
- **长视频构建**：单片段时长有上限（如 happyhorse 1.1 为 3–15 秒），需要更长内容时用首尾帧串联（上一片段末帧作为下一片段首帧）或使用视频延长能力。
- **提示词优化**：wan3.0 提供提示词优化 Skill（`/wan3-pe` + 提示词）；图像侧可依赖 `prompt_extend` 智能改写，但精确文字/版面控制场景建议自行撰写结构化长提示词。

## 来源文档

- [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-and-video-generation)
- [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) · [官网](https://help.aliyun.com/zh/model-studio/image-model)
- [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image)
- [图像编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-edit-guide)
- [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-guide)
- [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generate-edit-model)
- [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-edit)
- [视频编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-video-editing.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing)
- [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-guide)
- [万相2.7-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-2-7-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-2-7-video-generation)
- [万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-guide)
- [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-to-video-guide)
- [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md) · [官网](https://help.aliyun.com/zh/model-studio/video-to-video-guide)
- [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-guide)
- [3D](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-model)
- [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-guide)
- [世界](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model)
- [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-guide)
- [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md) · [官网](https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund)


