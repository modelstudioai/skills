# model experience image and video generation

百炼体验中心的「视觉」类目覆盖图像生成与编辑、视频生成与编辑、3D 模型生成和世界模型四类能力，既可在控制台在线体验，也可通过 DashScope SDK / HTTP API 集成到自有应用。本文汇总各系列的模型选型、关键参数、调用方式与限制，便于开发者快速定位所需接口。入口目录见 [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md)。

## 能力地图

| 方向 | 主要模型系列 | 典型任务 |
| --- | --- | --- |
| 图像 | Qwen-Image、Wan（万相）、z-image | 文生图、图像编辑、多图融合、文字渲染 |
| 视频 | HappyWan、HappyHorse、Wan 3.0 / 2.7 / 2.2 | 文生视频、首帧/首尾帧生视频、参考生视频、视频编辑与延长、角色动画 |
| 3D | Tripo | 文生 3D、单图/多图生 3D |
| 世界模型 | HappyOyster | 实时可交互世界（探索 / 导演 / 演绎） |

## 图像生成与编辑

选型总表见 [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md)。

| 模型 ID | 文生图 | 编辑 | 最大输出数 | 最大分辨率 | 适用场景 |
| --- | --- | --- | --- | --- | --- |
| `qwen-image-3.0-pro` | 支持 | 支持 | 6 | 2048x2048 | 复杂版面、小字渲染、多语言字体 |
| `qwen-image-3.0` | 支持 | 支持 | 6 | 2048x2048 | 同上，速度更快 |
| `wan2.7-image-pro` | 支持 | 支持 | 4（连续 12） | 4096x4096（文生图）/ 2048x2048（编辑） | 品牌色调色盘、角色一致性、多图编辑（最多 9 张输入）、边界框交互编辑 |
| `wan2.7-image` | 支持 | 支持 | 4（连续 12） | 2048x2048 | 同上，速度更快 |
| `z-image-turbo` | 支持 | 不支持 | 1 | 2048x2048 | 写实人像/产品图，速度约快 10 倍、价格约 1/5 |

历史模型（`wan2.6-t2i`、`wan2.6-image`、`wan2.5-t2i-preview`、`wan2.5-i2i-preview`、`wan2.2-t2i-plus/flash`、`wan2.1-*`）多为 1440x1440、最多 4 张输出；Legacy 的 `wanx2.1-imageedit` 仅支持北京地域、1024x1024、单图输出。

选型建议：
- 默认选 `qwen-image-3.0-pro`（文生图与编辑同一模型，支持 agent prompt 智能改写、最大 4.5k token 输入）。
- 需要 4K 输出、品牌色控制或多图参考编辑时选 `wan2.7-image-pro`。
- 只做纯生成且对延迟/成本敏感时选 `z-image-turbo`（无编辑能力）。

### 两条不同的调用链路

图像编辑的两套模型使用**不同的 SDK 接口**，不能互换：

- Qwen-Image 走多模态对话接口 `client.multimodal.chat.create(...)`，输入为 `messages[].content` 中的 `{"image": ...}` + `{"text": ...}`，结果从 `response.choices[0].message.content_parts` 中取 `image` 字段。参见 [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md)。
- Wan 图像编辑走 `client.images.generate(...)`，一步式提交并等待，结果在 `job.image_urls` / `results[].url`。参见 [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md)。

```python
job = client.images.generate(
    model="wan2.7-image-pro",
    prompt="把图2的涂鸦喷绘在图1的汽车上",
    image_urls=[image_1, image_2],   # 公网 URL / file:// 本地路径 / data:{mime};base64,...
    watermark=False,
    n=1,
    size="2K",                        # 编辑与组图最高 2K，4K 仅文生图
)
```

图像输入统一支持三种方式：公网 URL、本地文件（`file:///path/to/x.png`）、Base64（`data:{MIME_type};base64,{data}`）。

## 视频生成与编辑

选型总表见 [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md)。

| 模型 ID | 任务 | 分辨率 | 时长 |
| --- | --- | --- | --- |
| `happywan` / `happywan-prime` | t2v、首帧/尾帧/首尾帧、参考生视频、视频编辑与延长 | 480P/720P/1080P | 最长 45 秒，24 fps |
| `wan3.0-video` / `wan3.0-video-prime` | t2v、首帧/首尾帧、全能参考（含文档/网页） | 480P/720P/1080P | 2–30 秒，30 fps |
| `happyhorse-1.1-t2v` / `-i2v` / `-r2v` | 分别为文生 / 首帧 / 参考生视频 | 480P/720P/1080P | 3–15 秒，24 fps，MP4 |
| `happyhorse-1.0-video-edit` | 视频编辑 | 720P/1080P | 3–15 秒 |
| `wan2.7-videoedit` | 视频编辑、特效/运镜复刻 | 720P/1080P | 2–10 秒 |
| `wan2.2-animate-move` / `-mix` | 动作迁移到静态人物 / 视频中替换人物 | 720P | 2–30 秒 |

`-prime` 为优速版，能力与标准版对齐；资源紧张时任务可能以标准速率完成推理，系统会自动识别并按标准速率计费。`wan2.2-animate-*` 提供 `wan-pro`（更贴近实拍）与 `wan-std`（更快更便宜）两种模式。

### All-in-One 模型的任务路由

HappyWan 与 Wan 3.0 都是 All-in-One 模型，**不需要切换模型名**，由 `input.media[].type`（HappyWan 还需 `parameters.reference_task_type`）与提示词意图决定任务类型：

| 任务 | HappyWan 触发方式 | Wan 3.0 触发方式 |
| --- | --- | --- |
| 文生视频 | `reference_task_type=auto`，只传 `prompt` | 只传 `prompt`，不传 `media` |
| 首帧 / 尾帧 / 首尾帧 | `auto` + `first_frame` / `last_frame` | `first_frame` / `last_frame` |
| 参考生视频 | `reference` + `reference_image/video/audio` | `reference_image/video/audio` |
| 文档/网页参考 | — | `file` 或 `link`（二选一，各限 1 个） |
| 视频编辑 | `edit` + 至少 1 个 `reference_video` | `reference_video` + 提示词含编辑意图 |
| 视频延长 | `extend` + `reference_video` | `reference_video` + 提示词含延长意图 |

素材上限差异明显，跨模型迁移时需重新裁剪输入：

| 参考类型 | HappyWan | Wan 3.0 |
| --- | --- | --- |
| 图片 | ≤50 张，单张 ≤30 MB | ≤10 张，单张 ≤20 MB |
| 视频 | ≤10 段，总时长 ≤45 秒，单文件 ≤200 MB | ≤5 段，总时长 ≤15 秒，单文件 ≤100 MB |
| 音频 | ≤10 段，总时长 ≤45 秒，单文件 ≤15 MB | ≤5 段，总时长 ≤15 秒，单文件 ≤15 MB |
| 合计 | 图片+视频+音频 ≤70 份 | ≤20 份 |

详见 [HappyWan-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/happywan-guide.md) 与 [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md)。

### 关键参数

| 参数 | 说明 |
| --- | --- |
| `resolution` | `480P` / `720P` / `1080P`（部分模型仅 720P/1080P） |
| `ratio` | 宽高比，如 `16:9`；图生视频/编辑/延长建议 `adaptive`，自动匹配输入图或原视频宽高比 |
| `duration` | 整数秒；`-1` 表示自动（视频编辑保持原时长） |
| `watermark` | 是否添加水印 |
| `prompt_extend` | 智能改写提示词（Wan 视频编辑、Qwen 图像编辑等支持） |
| `media[].type` | `first_frame` / `last_frame` / `first_clip` / `reference_image` / `reference_video` / `reference_audio` / `file` / `link` / `video` |
| `media[].reference_voice` | 为参考人物/视频绑定音色音频 URL |
| `size` / `n` | 图像专用：输出分辨率（如 `2K`/`4K`）与张数 |

> **注意**：首帧/尾帧/首尾帧模式**不能**与 `reference_image`、`reference_video`、`reference_audio` 混用；不同任务类型的 `type` 不可跨类混传。提示词中引用素材时需按类型分别编号（如"图2""视频1"）。

### 调用示例（Wan 视频，同步）

```python
from dashscope import VideoSynthesis
dashscope.base_http_api_url = 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1'

rsp = VideoSynthesis.call(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    model='wan3.0-video',
    prompt='第1个镜头 ...',
    resolution="720P", ratio="16:9", duration=15, watermark=True)
print(rsp.output.video_url)
```

Wan 2.7 的细分任务（`wan2.7-i2v-2026-04-25`、`wan2.7-r2v-2026-06-12`、`wan2.7-videoedit`）仍按任务分别指定模型名，示例见 [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md) 和 [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md)。其中图生视频支持 `first_clip`（首视频片段续写）+ `last_frame` 组合，时长 2–15 秒、720P/1080P。

> **注意**：文档 [万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) 标题为 2.7，但正文与示例代码实际描述的是 `wan3.0-video`（最长 30 秒）。以模型 ID 而非文档标题为准；2.7 与 3.0 的时长、帧率上限不同。

> **注意**：SDK 版本要求在不同文档中不一致——Wan 图像编辑要求 Python SDK ≥ `2.1.0`、Java SDK ≥ `2.22.13`；视频类文档要求 Python SDK ≥ `1.25.16`、Java SDK ≥ `2.22.14`。同时使用图像与视频能力时，建议按各自文档的最低版本分别核对，版本过低会报 `url error, please check url!`。

## 3D 与世界模型

**Tripo 3D**（仅华北2·北京）：`Tripo/Tripo-P1.0`（≤2 万面，快，适合游戏/AR/实时）与 `Tripo/Tripo-H3.1`（≤200 万面，慢，适合影视级资产）。`input` 中 `prompt` / `image` / `images` 三字段互斥，分别对应文生、单图生、多图生 3D。采用异步两步调用：

1. `POST /api/v1/services/aigc/video-generation/3d-generation`，带 `X-DashScope-Async: enable`，返回 `task_id`；
2. `GET /api/v1/tasks/{task_id}` 轮询，状态 `PENDING → RUNNING → SUCCEEDED/FAILED`，建议间隔 15 秒。

产物 `pbr_model_url`（GLB）与 `rendered_image_url` **有效期 2 小时**，`task_id` 查询有效期 24 小时。详见 [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md)。

**HappyOyster** 世界模型输出实时可交互视频流，三种模式：Adventure（文本+首帧图，第一/第三人称自由移动、战斗、骑乘）、Directing（流式生成最长 3 分钟，支持中途指令注入、暂停、回溯、分支）、Acting（与生成角色实时对话）。提示词核心原则：场景里没写的对象无法交互，没写的反应不会发生。详见 [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md)。

## 使用方式与前置条件

1. **开通模型**：Wan 系列与 Happy 系列（happyhorse / happyoyster / happywan）需在模型广场或模型开通管理页**单独开通**，未开通时 API 与体验中心均不可调用。开通按地域逐个进行。
2. **地域一致性**：模型、Endpoint URL、API Key、业务空间必须属于同一地域，跨地域调用必然失败。Endpoint 形如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`，`{WorkspaceId}` 需替换为真实业务空间 ID。
3. **鉴权**：API Key 配置为环境变量 `DASHSCOPE_API_KEY`；HTTP 调用使用 `Authorization: Bearer $DASHSCOPE_API_KEY`。
4. **在线体验**：文生图体验中心可直接选择模型、设置分辨率、开启智能改写后提交，无需编程，见 [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md)。
5. **提示词优化 Skill**：HappyWan 提供 `npx --yes skills@latest add "https://www.happywan.cn/" --skill happywan-pe --yes`，安装后用 `/happywan-pe` 调优；Wan 3.0 提供 `wan3-pe.zip`，用 `/wan3-pe` 调优。

## 限制与注意事项

- **结果 URL 时效**：图像/视频结果 URL 有效期 24 小时，3D 产物 2 小时，务必及时下载转存。
- **分辨率区分场景**：`wan2.7-image-pro` 的 4K 仅限文生图，图像编辑与组图生成最高 2K。
- **能力缺口**：`z-image-turbo`、`wan2.5-t2i-preview`、`wan2.2-t2i-*`、`wan2.1-t2i-*` 不支持编辑；`wan2.5-i2i-preview`、`wanx2.1-imageedit` 不支持文生图。
- **文档/网页参考**：仅支持无需登录的公开页面。
- **余额与提现**：开通 Wan / Happy 系列期间，系统会从账号余额预留一部分作为运行保障，该部分不可提现；需先关闭**所有地域**的对应系列服务才能解锁。关闭服务会导致该账号下所有已开通地域的同系列模型同时停服。规则见 [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md)。

> **注意**：上述开通说明的受影响模型清单未列出 `qwen-image-*`、`z-image-turbo` 及 `wan2.6` 及更早的图像模型，也未列出海外部署的 `happywan-prime-us`。清单可能滞后于模型上线节奏，实际以控制台模型详情页的开通状态为准。

> **注意**：文生图文档中「北京」与「新加坡」的在线体验链接指向同一 URL，实际使用时需在控制台手动切换地域，并确认该地域已上线目标模型。

## 来源文档

- [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-and-video-generation)
- [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) · [官网](https://help.aliyun.com/zh/model-studio/image-model)
- [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image)
- [图像编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-edit-guide)
- [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-edit)
- [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generate-edit-model)
- [视频编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-video-editing.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing)
- [HappyWan-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/happywan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-guide)
- [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-guide)
- [万相2.7-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-2-7-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-2-7-video-generation)
- [万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-guide)
- [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-to-video-guide)
- [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md) · [官网](https://help.aliyun.com/zh/model-studio/video-to-video-guide)
- [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-guide)
- [3D](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-model)
- [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-guide)
- [世界](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model)
- [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md) · [官网](https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund)
- [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-guide)
- [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-guide)


