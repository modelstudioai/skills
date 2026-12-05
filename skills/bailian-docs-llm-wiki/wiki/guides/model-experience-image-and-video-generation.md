# model experience image and video generation

百炼平台的视觉生成能力覆盖图像生成与编辑、视频生成与编辑、3D 模型生成以及可交互世界模型四大类，主要由万相（Wan）、千问图像（Qwen-Image）、z-image、HappyHorse、Tripo 和 HappyOyster 系列模型提供。所有能力均可通过 DashScope SDK / HTTP API 集成到自有应用，部分模型同时提供控制台体验中心的免编程网页版入口。本页汇总各系列的选型建议、关键参数、调用方式与限制。

## 能力总览

| 类别 | 主要模型系列 | 典型任务 |
| --- | --- | --- |
| 图像 | Qwen-Image、Wan、z-image | 文生图、图片编辑、多图融合、角色一致性组图 |
| 视频 | Wan 3.0 / 2.7、HappyHorse 1.1 / 1.0 | 文生视频、首帧/首尾帧生视频、参考生视频、视频编辑、角色动画 |
| 3D | Tripo-H3.1、Tripo-P1.0 | 文生 3D、单图生 3D、多图生 3D |
| 世界模型 | HappyOyster 1.0 | Adventure 世界探索、Directing 实时导演、Acting 角色演绎 |

完整分类目录见 [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md)。

## 图像生成与编辑

### 模型选型

根据 [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) 的推荐：

| 模型 ID | 适用场景 | 文生图 | 编辑 | 最大输出数 | 最大分辨率 |
| --- | --- | --- | --- | --- | --- |
| `qwen-image-3.0-pro` | 复杂版面、小字渲染、多语言字体 | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-3.0` | 同上，速度更快 | 支持 | 支持 | 6 | 2048x2048 |
| `wan2.7-image-pro` | 品牌色控制、角色一致性多图、多图编辑 | 支持 | 支持 | 4（连续 12） | 4096x4096（文生图）/ 2048x2048（编辑） |
| `wan2.7-image` | 同上，最高 2K | 支持 | 支持 | 4（连续 12） | 2048x2048 |
| `z-image-turbo` | 快速低成本、写实人像 | 支持 | **不支持** | 1 | 2048x2048 |

选型要点：

- **默认首选 `qwen-image-3.0-pro`**：支持 agent prompt 智能改写，擅长中英文文本渲染，最大 4.5k token 输入，适合复杂版面与图中图排版。
- **需要 4K 分辨率或调色盘（品牌色）时用 `wan2.7-image-pro`**；其编辑模式支持最多 9 张输入图、边界框交互式编辑。
- **只生成不编辑、追求速度与成本时用 `z-image-turbo`**：速度快约 10 倍，价格约为旗舰模型的 1/5。
- 旧版 `wan2.6-*`、`wan2.5-*-preview`、`wan2.2-t2i-*`、`wan2.1-t2i-*` 仍可用，最大分辨率多为 1440x1440；`wanx2.1-imageedit` 为 Legacy 模型，仅支持北京地域。

从闭源模型迁移的对应关系：Nano Banana Pro / GPT Image / Seedream 4.0 → `qwen-image-3.0-pro`、`wan2.7-image-pro`；Midjourney v7 → `qwen-image-3.0`、`wan2.7-image`；FLUX.2 → `z-image-turbo`。

### 调用方式

两个系列的接口形态不同，不要混用：

**Wan 系列**走图像生成接口 `client.images.generate`，参考图通过 `image_urls` 传入。参见 [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md)：

```python
job = client.images.generate(
    model="wan2.7-image-pro",
    prompt="把图2的涂鸦喷绘在图1的汽车上",
    image_urls=[image_1, image_2],   # 支持公网 URL / file:// 本地路径 / Base64
    watermark=False,
    n=1,
    size="2K",
)
for url in job.image_urls:
    ...  # 结果 URL 有效期 24 小时，需及时下载
```

**Qwen-Image 系列**走多模态对话接口 `client.multimodal.chat.create`，图片放在 `messages[].content` 中，生成结果从 `message.content_parts` 读取。参见 [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md)：

```python
response = client.multimodal.chat.create(
    model="qwen-image-3.0-pro",
    messages=[{"role": "user", "content": [
        {"image": image_url},
        {"text": "保留人物面部特征，换成都市职场穿搭，场景改为高端咖啡店"}
    ]}],
    parameters={"prompt_extend": True},
)
```

图像输入三种方式任选其一：公网 URL、`file:///path/to/img.png` 本地文件、`data:{MIME};base64,{data}` 编码。

> **注意**：`size="4K"` 仅在 `wan2.7-image-pro` 的**纯文生图**场景生效；一旦传入参考图（图像编辑或组图生成），最高只能到 2K。文档中"最高支持 4096x4096"的表述需结合此限制理解。

> **注意**：SDK 版本要求在不同文档中不一致——万相图像编辑要求 Python SDK ≥ `2.1.0`、Java SDK ≥ `2.22.13`，而视频类文档要求 Python SDK ≥ `1.25.16`、Java SDK ≥ `2.22.14`。建议统一升级到最新版本以避免 `url error, please check url!` 类报错。

## 视频生成与编辑

### 模型选型

[视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) 给出的推荐组合：

| 模型 ID | 适用场景 | 分辨率 | 时长 | 帧率 |
| --- | --- | --- | --- | --- |
| `wan3.0-video` / `wan3.0-video-prime` | All-in-One：文生、首帧/首尾帧、全能参考、编辑、延长 | 480P/720P/1080P | 2–30 秒 | 30 fps |
| `happyhorse-1.1-t2v` | 文生视频（有声） | 480P/720P/1080P | 3–15 秒 | 24 fps |
| `happyhorse-1.1-i2v` | 首帧生视频（有声） | 480P/720P/1080P | 3–15 秒 | 24 fps |
| `happyhorse-1.1-r2v` | 参考图像生视频 | 480P/720P/1080P | 3–15 秒 | 24 fps |
| `happyhorse-1.0-video-edit` | 通用视频编辑 | 720P/1080P | 3–15 秒 | 24 fps |
| `wan2.7-videoedit` | 特效复刻、运镜复刻 | 720P/1080P | 2–10 秒 | — |
| `wan2.2-animate-move` | 动作迁移到静态人物 | 720P | 2–30 秒 | — |
| `wan2.2-animate-mix` | 视频中替换人物 | 720P | 2–30 秒 | — |

- 需要长视频（>15 秒）、自适应宽高比、声音开关、参考音频/文档/网页时选 Wan 3.0。
- 构建长叙事可用首尾帧串联：将上一片段末帧作为下一片段首帧，实现无缝过渡。
- 角色动画有 `wan-pro`（更接近真实拍摄）与 `wan-std`（更快更便宜）两种模式。
- `wan3.0-video-prime` 能力与 `wan3.0-video` 相同；资源紧张时个别任务会以标准速率完成推理，系统自动识别并按标准速率计费。

### Wan 3.0 的任务路由与素材约束

[万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md) 说明：All-in-One 模型无需切换模型名，由 `input.media` 中的 `type` 字段与提示词意图自动路由。

| 任务 | 触发方式 | 关键约束 |
| --- | --- | --- |
| 文生视频 | 仅传 `prompt`，不传 `media` | 自由设置分辨率、宽高比、时长 |
| 首帧生视频 | `type=first_frame` | `ratio` 建议 `adaptive` |
| 首尾帧生视频 | `type=first_frame` + `last_frame` | 不可混入其他 type |
| 图片参考 | `type=reference_image` | 最多 10 张，单张 ≤ 20MB |
| 视频参考 | `type=reference_video` | 最多 5 段，总时长 ≤ 15 秒，单文件 ≤ 100MB |
| 音频参考 | `type=reference_audio` | 最多 5 段，总时长 ≤ 15 秒，单文件 ≤ 15MB |
| 文件/网页参考 | `type=file` 或 `link`（二选一，各限 1 个） | 仅支持无需登录的公开页面 |
| 视频编辑 | `reference_video` + 编辑意图提示词 | `ratio=adaptive`、`duration=-1` 保持原比例与时长 |
| 视频延长 | `reference_video` + 延长意图提示词 | 支持向前/向后/双向延长 |

单次最多 20 个多模态素材参考。**不同任务类型的 `type` 不可混用**（例如首尾帧模式不能同时传 `reference_audio`）。

### 调用示例

视频类统一使用 `VideoSynthesis.call`（同步一步式，内部完成提交与等待）：

```python
from dashscope import VideoSynthesis
import dashscope

dashscope.base_http_api_url = 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1'

rsp = VideoSynthesis.call(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    model='wan3.0-video',
    prompt='第1个镜头 大远景开篇……第2个镜头 ……',
    resolution="720P",
    ratio="16:9",
    duration=15,
    watermark=True,
)
print(rsp.output.video_url)
```

参考生视频与视频编辑通过 `media` 列表传入素材，每项含 `type` 与 `url`；参考人物/视频还可附带 `reference_voice` 指定音色，详见 [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md)。视频编辑的输入视频 `type` 为 `video`（而非 `reference_video`），参考图为 `reference_image`，见 [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md)。

> **注意**：文档标题与实际示例模型存在错位。[万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) 的正文与代码示例实际使用的是 `wan3.0-video`（30 秒、480P 起）。若确需 2.7 版本能力，应显式指定 `wan2.7-t2v` 或带日期后缀的版本号（如 `wan2.7-t2v-2026-06-12`），不要直接照抄该页示例的模型名。

> **注意**：`media` 中视频素材的 `type` 命名在 2.7 与 3.0 之间不统一：2.7 视频编辑用 `video`，3.0 用 `reference_video`；2.7 图生视频续写用 `first_clip`。跨版本迁移代码时需逐项核对。

### 提示词

- 多镜头叙事按"第 N 个镜头 + 机位运动 + 主体位置 + 声音节奏"分句描述，效果更稳定。
- Wan 3.0 提供提示词优化 Skill（`wan3-pe.zip`），在 AI 对话框输入 `/wan3-pe` + 提示词即可调优。
- `prompt_extend` / 智能改写开关在图像与视频接口中均可用；需要精确控制画面时建议关闭。

## 3D 模型生成

[Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) 支持文生 3D、单图生 3D、多图生 3D，三者通过 `input` 中的 `prompt` / `image` / `images` 区分，**三个字段互斥**。

| 模型 | 最高面数 | 速度 | 场景 |
| --- | --- | --- | --- |
| `Tripo/Tripo-H3.1` | 200 万面 | 较慢 | 影视级渲染、高精度数字资产 |
| `Tripo/Tripo-P1.0` | 2 万面 | 更快 | 快速预览、游戏/AR、实时应用 |

调用为**异步两步式**，与图像/视频的同步接口不同：

1. POST `/api/v1/services/aigc/video-generation/3d-generation`，带 `X-DashScope-Async: enable` 头，返回 `task_id`。
2. GET `/api/v1/tasks/{task_id}` 轮询，状态流转 `PENDING → RUNNING → SUCCEEDED / FAILED`。

产物为 GLB 格式 PBR 模型（`pbr_model_url`）与渲染预览图（`rendered_image_url`），**有效期 2 小时**；`task_id` 查询有效期 24 小时。生成通常耗时数分钟，建议轮询间隔 15 秒，或改用异步任务回调。

> **注意**：Tripo 目前**仅适用于华北2（北京）地域**，且必须使用该地域的 API Key；同时需要在模型广场单独开通 Tripo 服务。

## 世界模型 HappyOyster

[HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) 描述了三种实时可交互模式：

| 模式 | 模型 ID | 输入 | 输出 |
| --- | --- | --- | --- |
| Adventure 世界探索 | `happyoyster-1.0-adventure` | 文本 + 首帧图 | 实时可交互视频流，支持第一/第三人称移动、战斗、骑乘 |
| Directing 实时导演 | `happyoyster-1.0-directing` | 文本 / 首帧图 / 多图参考 | 最长 3 分钟流式视频，支持指令注入、暂停、回溯、分支 |
| Acting 角色演绎 | `happyoyster-1.0-acting` | 文本 + 首帧图 | 与角色实时对话，表情/动作/语音回应 |

提示词要点：

- **Adventure**：场景里写了什么才能玩什么，反应写了才会演。按"视角 → 角色身份外形 → 武器装备 → 对手与命中反应 → 可交互物件"五点组织。
- **Directing**：3 分钟内容建议六段式结构（世界观 / 人物 7 要素 / 风格三锚点 / 场景四维度 / 完整脚本含 LOCK 设定与五幕分镜 / 负面清单）。生成中注入指令时，短句 + 明确动作最稳定，镜头调度用电影术语更精准。

## 通用接入前提与限制

### 地域与 Endpoint

- 各地域支持的模型不同、资源相互独立，以百炼控制台模型广场为准。
- **模型、Endpoint URL、API Key 必须属于同一地域**，跨地域调用会失败。
- Endpoint 形如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`，`{WorkspaceId}` 需替换为真实业务空间 ID；各地域 API Key 不通用。
- 建议将 API Key 配置到 `DASHSCOPE_API_KEY` 环境变量，不要硬编码。

### 模型开通

万相（Wan）系列与 Happy 系列（happyhorse、happyoyster）**不会随百炼服务默认开通**，需在模型详情页或模型开通管理页单独开通，否则 API 与体验中心均无法调用。规则详见 [万相和 Happy 系列模型开通与退订说明](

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


