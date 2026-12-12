# model experience image and video generation

百炼体验中心（视觉）覆盖图像生成与编辑、视频生成与编辑、3D 模型生成和世界模型四类能力，主力模型为千问图像（Qwen-Image）、万相（Wan）、Z-Image、HappyWan / HappyHorse 与 Tripo、HappyOyster。同一能力既可在控制台体验中心零代码试用，也可通过 DashScope SDK 或 HTTP API 集成到自有应用。本文汇总模型选型、关键参数、调用方式与配额限制，便于开发者快速落地。

## 能力总览

| 类别 | 主要模型系列 | 典型任务 |
| --- | --- | --- |
| 图像 | `qwen-image-3.0-pro` / `qwen-image-3.0`、`wan2.7-image-pro` / `wan2.7-image`、`z-image-turbo` | 文生图、图像编辑、多图融合、组图生成 |
| 视频 | `happywan` / `happywan-prime`、`wan3.0-video` / `wan3.0-video-prime`、`happyhorse-1.1-*`、`wan2.7-*`、`wan2.2-animate-*` | 文生视频、首帧/首尾帧生视频、参考生视频、视频编辑与延长、角色动画 |
| 3D | `Tripo/Tripo-P1.0`、`Tripo/Tripo-H3.1` | 文生 3D、单图生 3D、多图生 3D |
| 世界 | `happyoyster-1.0-adventure` / `-directing` / `-acting` | 可交互世界探索、实时导演、角色演绎 |

入口见 [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md)。

## 图像生成与编辑

选型详见 [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md)。

| 模型 ID | 文生图 | 编辑 | 最大输出数 | 最大分辨率 | 适用场景 |
| --- | --- | --- | --- | --- | --- |
| `qwen-image-3.0-pro` | 支持 | 支持 | 6 | 2048x2048 | 复杂版面、小字渲染、多语言字体 |
| `qwen-image-3.0` | 支持 | 支持 | 6 | 2048x2048 | 同上，速度更快 |
| `wan2.7-image-pro` | 支持 | 支持 | 4（连续 12） | 4096x4096（文生图）/ 2048x2048（编辑） | 品牌色调色盘、角色一致性组图、多图编辑（最多 9 张输入）、边界框交互编辑 |
| `wan2.7-image` | 支持 | 支持 | 4（连续 12） | 2048x2048 | 同上，最高 2K |
| `z-image-turbo` | 支持 | 不支持 | 1 | 2048x2048 | 快速低成本、写实人像与产品图（速度约 10 倍、价格约 1/5） |

历史模型（`wan2.6-t2i`、`wan2.5-t2i-preview`、`wan2.2-t2i-plus/flash`、`wan2.1-t2i-*` 等）多为 1440x1440、最多 4 张，且多数不支持编辑；`wanx2.1-imageedit` 为 Legacy，仅北京地域、1024x1024、单图输出。

- 文生图默认推荐 `qwen-image-3.0-pro`（支持 agent prompt 智能改写、文本渲染强），用法见 [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md)。
- 图像编辑分为千问与万相两条链路：千问走多模态对话接口（`client.multimodal.chat.create`），万相走图像生成接口（`client.images.generate`），参见 [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md) 与 [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md)。

## 视频生成与编辑

选型详见 [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md)。

| 模型 ID | 能力 | 分辨率 | 时长 |
| --- | --- | --- | --- |
| `happywan` / `happywan-prime` | 文生视频、首帧/尾帧/首尾帧、参考生视频、视频编辑与延长 | 480P/720P/1080P | 最长 45 秒，24 fps |
| `wan3.0-video` / `wan3.0-video-prime` | 文生视频、首帧/首尾帧、全能参考（含文档/网页）、编辑与延长 | 480P/720P/1080P | 2–30 秒，30 fps |
| `happyhorse-1.1-t2v` / `-i2v` / `-r2v` | 分别为文生、首帧生、参考图生视频（有声） | 480P/720P/1080P | 3–15 秒，24 fps，MP4 |
| `happyhorse-1.0-video-edit` | 视频编辑 | 720P/1080P | 3–15 秒 |
| `wan2.7-videoedit` | 视频编辑、特效复刻、运镜复刻 | 720P/1080P | 2–10 秒 |
| `wan2.2-animate-move` / `-mix` | 动作迁移到静态人物 / 视频中替换人物（pro、std 两档） | 720P | 2–30 秒 |

任务触发方式（All-in-One 模型无需换模型名）：

- **HappyWan**：由 `parameters.reference_task_type` 显式指定 `auto` / `reference` / `edit` / `extend`，素材用途由 `input.media[].type` 指定（`first_frame`、`last_frame`、`reference_image`、`reference_video`、`reference_audio`）。详见 [HappyWan-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/happywan-guide.md)。
- **wan3.0-video**：无 `reference_task_type`，模型依据 `media[].type` 与提示词意图自动路由；编辑/延长需在提示词中包含“编辑/替换/去掉”“延长/续写”等意图词。支持 `file`、`link` 类型（二选一，各限 1 个，仅公开免登录页面）。详见 [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md)。
- **万相 2.7 快照版**：按任务拆分模型 ID，如 `wan2.7-i2v-2026-04-25`（首帧/首尾帧/首视频片段续写，见 [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md)）、`wan2.7-r2v-2026-06-12`（多模态参考，支持 `reference_voice` 指定音色）、`wan2.7-videoedit`（指令编辑 / 指令+参考图编辑，见 [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md)）。

> **注意**：[万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) 标题为 2.7，但正文描述与示例代码实际使用 `wan3.0-video`（30 秒、自适应宽高比）。以模型 ID 而非文档标题判断能力；2.7 文生视频请使用 `wan2.7-t2v-*` 系列 ID。

> **注意**：各系列时长上限不同（HappyWan 45 秒、wan3.0 30 秒、wan2.7-i2v 15 秒、wan2.7-videoedit 10 秒），不要跨模型套用同一 `duration`。`happywan-prime` / `wan3.0-video-prime` 为优速版，资源紧张时可能按标准速率完成推理，并按标准速率模型计费。

## 3D 与世界模型

- **Tripo 3D**：`prompt`、`image`、`images` 三字段互斥，每次请求只能选一种模式；`Tripo-P1.0` 最高 2 万面、速度快，适合预览与实时应用，`Tripo-H3.1` 最高 200 万面、适合影视级资产。仅支持华北 2（北京）地域。参见 [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md)。
- **HappyOyster**：Adventure（文本+首帧图，第一/第三人称可交互世界）、Directing（流式生成最长 3 分钟视频，支持中途指令注入、暂停、回溯、分支）、Acting（与生成角色实时对话）。提示词需写明视角、角色外形、武器装备、对手命中反应、可交互物件——未写入画面的对象无法交互。参见 [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md)。

## 关键参数

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `prompt` | 图像 / 视频 / 3D | 文本指令；视频多镜头可按“第 N 个镜头”分段描述 |
| `prompt_extend` | 图像、视频 | 智能改写开关，控制台对应“智能改写” |
| `n` | 图像 | 输出张数，受模型上限约束（1 / 4 / 6，组图连续 12） |
| `size` | 万相图像 | 如 `2K`、`4K`；`wan2.7-image-pro` 仅文生图支持 4K，编辑与组图最高 2K |
| `image_urls` | 万相图像编辑 | 参考图列表，支持公网 URL、`file://` 本地路径、Base64 data URL |
| `watermark` | 图像 / 视频 | 是否添加水印 |
| `resolution` | 视频 | `480P` / `720P` / `1080P`（部分模型仅 720P/1080P） |
| `ratio` | 视频 | 宽高比，如 `16:9`；图生视频、编辑、延长建议 `adaptive` 自动匹配输入 |
| `duration` | 视频 | 整数秒；编辑场景建议 `-1` 保持原视频时长 |
| `media[].type` | 视频 | `first_frame` / `last_frame` / `first_clip` / `reference_image` / `reference_video` / `reference_audio` / `file` / `link` / `video`（2.7 编辑） |
| `reference_task_type` | HappyWan | `auto` / `reference` / `edit` / `extend` |
| `texture_quality` | Tripo 3D | 贴图质量，如 `standard` |

## 使用方式

1. **开通模型**：万相系列与 Happy 系列（happywan、happyhorse、happyoyster）需单独开通，未开通时 API 与体验中心均不可调用；开通按地域逐个进行。规则见 [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md)。
2. **配置凭证与地域**：获取所选地域 API Key，配置为环境变量 `DASHSCOPE_API_KEY`，并将代码中的 `{WorkspaceId}` 替换为真实业务空间 ID。**模型、Endpoint URL、API Key、业务空间必须同地域**，跨地域调用会失败。北京地域 Endpoint 形如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`。
3. **安装 SDK**：DashScope 提供 Python 与 Java SDK。
4. **调用**：
   - 图像（万相）：`client.images.generate(...)` 为一步式同步调用，直接返回结果；千问图像编辑走 `client.multimodal.chat.create(...)`，从 `message.content_parts` 中读取 `{"image": URL}`。
   - 视频：`VideoSynthesis.call(model=..., prompt=..., media=[...], resolution=..., duration=..., watermark=...)`，成功后读取 `rsp.output.video_url`。
   - 3D：HTTP 异步两步式——带 `X-DashScope-Async: enable` 提交任务拿 `task_id`，再 `GET /api/v1/tasks/{task_id}` 轮询；状态流转 `PENDING → RUNNING → SUCCEEDED/FAILED`，建议 15 秒轮询一次，也可配置异步回调。

最小示例（万相图像编辑，多图融合）：

```python
job = client.images.generate(
    model="wan2.7-image-pro",
    prompt="把图2的涂鸦喷绘在图1的汽车上",
    image_urls=[image_1, image_2],   # 公网 URL / file:// / Base64 三选一
    watermark=False,
    n=1,
    size="2K",
)
```

> **注意**：SDK 版本要求在不同文档中不一致——万相图像编辑要求 Python SDK ≥ `2.1.0`、Java SDK ≥ `2.22.13`，而视频类文档要求 Python SDK ≥ `1.25.16`、Java SDK ≥ `2.22.14`。两条链路的调用写法也不同（2.x 的 `dashscope.Client` + `images.generate` / `multimodal.chat.create` 与 1.x 的 `VideoSynthesis.call`）。请按目标模型对应文档安装版本，版本过低常见报错为 `url error, please check url!`。

## 限制与注意事项

**参考素材配额（视频）**

| 项 | HappyWan | wan3.0-video |
| --- | --- | --- |
| 参考图片 | 最多 50 张，单张 ≤ 30 MB | 最多 10 张，单张 ≤ 20 MB |
| 参考视频 | 最多 10 段，总时长 ≤ 45 秒，单文件 ≤ 200 MB | 最多 5 段，总时长 ≤ 15 秒，单文件 ≤ 100 MB |
| 参考音频 | 最多 10 段，总时长 ≤ 45 秒，单文件 ≤ 15 MB | 最多 5 段，总时长 ≤ 15 秒，单文件 ≤ 15 MB |
| 合计 | 图/视/音合计最多 70 份 | 多模态素材合计最多 20 个（含文档/网页） |

**其他约束**

- 首帧、尾帧、首尾帧模式**不可**与 `reference_image` / `reference_video` / `reference_audio` 混用；首帧、尾帧各最多 1 张。不同任务类型的 `type` 不可跨类混用。
- 视频编辑与延长建议 `ratio=adaptive`、`duration=-1`，以保持原视频宽高比与时长。
- 结果链接有效期：图像结果 URL 24 小时；Tripo 的 `pbr_model_url`、`rendered_image_url` 仅 2 小时，`task_id` 查询有效期 24 小时。生成后请立即下载转存。
- 地域限制：`wanx2.1-imageedit`（Legacy）与 Tripo 3D 仅支持北京地域；`happywan-prime-us` 部署于美国（弗吉尼亚）。各地域资源相互独立，可用模型以控制台模型广场为准。
- 计费与余额：调用需保证账户余额充足；开通万相/Happy 系列期间系统会预留部分余额，该部分在开通期间不可提现。关闭服务会导致**该账号下所有已开通地域的同系列模型同时停止服务**，需先关闭全部地域才能提现预留金额。
- `z-image-turbo` 不支持图像编辑；`wan2.5-t2i-preview`、`wan2.2-t2i-*`、`wan2.1-t2i-*` 同样仅支持文生图。

> **注意**：[文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) 中“北京”“新加坡”两个在线体验链接指向同一 URL，实际使用时请在控制台切换到目标地域，并使用该地域的 API Key 与业务空间。

## 来源文档

- [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-and-video-generation)
- [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) · [官网](https://help.aliyun.com/zh/model-studio/image-model)
- [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image)
- [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-guide)
- [图像编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-edit-guide)
- [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-edit)
- [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generate-edit-model)
- [视频编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-video-editing.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing)
- [HappyWan-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/happywan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-guide)
- [万相2.7-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-2-7-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-2-7-video-generation)
- [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-guide)
- [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-to-video-guide)
- [万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-guide)
- [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md) · [官网](https://help.aliyun.com/zh/model-studio/video-to-video-guide)
- [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-guide)
- [3D](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-model)
- [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-guide)
- [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-guide)
- [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md) · [官网](https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund)
- [世界](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model)


