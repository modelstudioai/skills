# model experience image and video generation

百炼平台的视觉生成能力涵盖图像生成与编辑、视频生成与编辑、3D 模型生成以及交互式世界模型四大方向。开发者可通过 DashScope SDK（Python / Java）或 HTTP API 调用万相（Wan）、千问（Qwen-Image）、z-image、HappyHorse、HappyWan、Tripo 和 HappyOyster 等系列模型，实现从文生图到实时可交互世界生成的完整链路。本文汇总各场景的推荐模型、关键参数、调用方式及注意事项。

---

## 支持的模型与功能概览

### 图像生成与编辑

根据 [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) 文档，当前推荐的图像模型如下：

| 模型 ID | 适用场景 | 文生图 | 编辑 | 最大输出数 | 最大分辨率 |
|---|---|---|---|---|---|
| `qwen-image-3.0-pro` | 复杂版面、小字渲染、多语言字体 | ✅ | ✅ | 6 | 2048×2048 |
| `qwen-image-3.0` | 同上，速度更快 | ✅ | ✅ | 6 | 2048×2048 |
| `wan2.7-image-pro` | 品牌色控制、角色一致性多图、多图编辑 | ✅ | ✅ | 4（连续12） | 4096×4096（文生图）/ 2048×2048（编辑） |
| `wan2.7-image` | 同上，速度更快 | ✅ | ✅ | 4（连续12） | 2048×2048 |
| `z-image-turbo` | 快速低成本、写实人像 | ✅ | ❌ | 1 | 2048×2048 |

**选型建议：**

- **默认首选** `qwen-image-3.0-pro`：支持 agent [prompt](prompt.md) 智能改写，擅长文本渲染与复杂排版，最大 4.5k token 输入。
- **需要品牌色 / 调色盘 / 超高分辨率**时选 `wan2.7-image-pro`（文生图最高 4K）。
- **仅需快速出图、不需编辑**时选 `z-image-turbo`（速度快约 10 倍，价格约 1/5）。

旧版模型（`wan2.6-*`、`wan2.5-*`、`wan2.2-*`、`wan2.1-*`、`wanx2.1-imageedit`）仍可用，但功能和分辨率受限，详见原文档完整列表。

### 视频生成与编辑

根据 [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md)，视频模型按任务类型分为：

| 模型 ID | 任务类型 | 最大分辨率 | 最大时长 |
|---|---|---|---|
| `happywan` / `happywan-prime` | 全能（t2v / i2v / r2v / 编辑 / 延长） | 1080P | 45 秒 |
| `wan3.0-video` / `wan3.0-video-prime` | 全能（t2v / i2v / r2v / 编辑 / 延长） | 1080P | 30 秒 |
| `happyhorse-1.1-t2v` | 文生视频 | 1080P | 15 秒 |
| `happyhorse-1.1-i2v` | 首帧生视频 | 1080P | 15 秒 |
| `happyhorse-1.1-r2v` | 参考生视频 | 1080P | 15 秒 |
| `happyhorse-1.0-video-edit` | 视频编辑 | 1080P | 15 秒 |
| `wan2.7-videoedit` | 视频编辑 / 特效复刻 / 运镜复刻 | 1080P | 10 秒 |
| `wan2.2-animate-move` | 动作迁移到静态人物 | 720P | 30 秒 |
| `wan2.2-animate-mix` | 视频中替换人物 | 720P | 30 秒 |

> **注意**：`wan3.0-video-prime` 在资源紧张时可能以标准速率完成推理，系统会自动识别并按标准速率计费，而非 prime 价格。

### 3D 模型生成

通过 Tripo 系列模型支持文生 3D、单图生 3D、多图生 3D，详见 [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md)。

| 模型 | 最高面数 | 速度 | 适用场景 |
|---|---|---|---|
| `Tripo/Tripo-H3.1` | 200 万面 | 较慢 | 影视级渲染、高精度数字资产 |
| `Tripo/Tripo-P1.0` | 2 万面 | 更快 | 快速预览、游戏/AR、实时应用 |

产物为 GLB 格式（含 PBR 材质），结果 URL 有效期 2 小时。仅支持华北2（北京）地域。

### 世界模型（HappyOyster）

HappyOyster 提供三种实时交互模式：

| 模式 | 说明 | 输入 |
|---|---|---|
| **Adventure** | 第一/第三人称开放世界探索，支持移动、战斗、骑乘 | 文本 + 首帧图 |
| **Directing** | 流式生成最长 3 分钟视频，中途可注入指令改变剧情 | 文本 / 首帧图 / 多图参考 |
| **Acting** | 与生成角色实时对话，角色用表情、动作、语音回应 | 文本 + 首帧图 |

---

## 关键参数

### 图像生成参数

| 参数 | 说明 |
|---|---|
| `model` | 模型 ID，如 `qwen-image-3.0-pro`、`wan2.7-image-pro` |
| `prompt` | 文本描述 |
| `image_urls` | 参考图列表（编辑场景），支持公网 URL、本地文件路径（`file://`）、Base64 编码 |
| `n` | 输出图片数量 |
| `size` | 输出分辨率，如 `"2K"`、`"4K"`（仅 `wan2.7-image-pro` 文生图支持 4K） |
| `watermark` | 是否添加水印（布尔值） |
| `prompt_extend` | 是否开启智能改写（千问系列通过 `parameters` 传入） |

### 视频生成参数

| 参数 | 说明 |
|---|---|
| `model` | 模型 ID |
| `prompt` | 文本描述，支持多镜头分镜写法 |
| `media` | 多模态输入列表，每项包含 `type` 和 `url`。`type` 取值包括 `first_frame`、`last_frame`、`first_clip`、`reference_image`、`reference_video`、`reference_audio`、`file`、`link` 等 |
| `resolution` | `"480P"` / `"720P"` / `"1080P"` |
| `ratio` | 宽高比，如 `"16:9"`；设为 `"adaptive"` 可自动匹配输入素材比例 |
| `duration` | 视频时长（秒），设为 `-1` 表示自动保持原视频时长（编辑/延长场景） |
| `watermark` | 是否添加水印 |
| `prompt_extend` | 是否开启提示词智能改写 |

> **注意**：`wan3.0-video` 系列为 All-in-One 模型，根据 `media` 中的 `type` 字段和提示词意图自动路由任务类型。不同任务类型的 `type` 不可混用——例如首尾帧模式仅支持 `first_frame` + `last_frame`，不可同时传入 `reference_audio`。

### 3D 生成参数

| 参数 | 说明 |
|---|---|
| `model` | `Tripo/Tripo-P1.0` 或 `Tripo/Tripo-H3.1` |
| `input.prompt` | 文生 3D 时的文本描述 |
| `input.image` | 单图生 3D 时的图片 URL |
| `input.images` | 多图生 3D 时的图片 URL 列表 |
| `parameters.texture_quality` | 纹理质量，如 `"standard"` |

`prompt`、`image`、`images` 三个字段互斥，每次请求只能选一种。

---

## 使用方式

### 前置准备

1. **开通模型服务**：万相（Wan）系列和 Happy 系列模型需单独开通，不会随百炼服务默认启用。在[模型广场](https://bailian.console.aliyun.com/cn-beijing/model/market)或[模型开通管理](https://bailian.console.aliyun.com/cn-beijing/settings/model-service-manage)页面操作。开通按地域逐个进行。
2. **获取 API Key**：各地域 API Key 不同，需确保模型、Endpoint URL 和 API Key 属于同一地域。
3. **安装 SDK**：DashScope SDK 支持 Python 和 Java。

### SDK 版本要求

| 场景 | Python SDK 最低版本 | Java SDK 最低版本 |
|---|---|---|
| 万相图像编辑（`wan2.7-image-pro`） | ≥ 2.1.0 | ≥ 2.22.13 |
| 万相视频生成（`wan3.0-video` 等） | ≥ 1.25.16 | ≥ 2.22.14 |
| 千问图像编辑（`qwen-image-3.0-pro`） | 使用 `dashscope.Client` 新接口 | 使用 `MultiModalConversation` |

> **注意**：万相图像编辑要求的 Python SDK ≥ 2.1.0 与视频生成要求的 ≥ 1.25.16 属于不同版本线。请根据实际调用的模型确认 SDK 版本兼容性，必要时升级到最新版本。

### 图像生成调用示例（Python）

**千问系列**使用 `client.multimodal.chat.create` 接口：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

response = client.multimodal.chat.create(
    model="qwen-image-3.0-pro",
    messages=[{
        "role": "user",
        "content": [
            {"image": "https://example.com/input.png"},
            {"text": "将背景改为海边日落"}
        ]
    }],
    parameters={"prompt_extend": True},
)

for part in (response.choices[0].message.content_parts or []):
    if "image" in part:
        print(part["image"])
```

**万相系列**使用 `client.images.generate` 接口：

```python
job = client.images.generate(
    model="wan2.7-image-pro",
    prompt="把图2的涂鸦喷绘在图1的汽车上",
    image_urls=[image_1, image_2],
    watermark=False,
    n=1,
    size="2K",
)
for url in job.image_urls:
    print(url)
```

### 视频生成调用示例（Python）

使用 `VideoSynthesis.call` 同步接口：

```python
from dashscope import VideoSynthesis
import dashscope, os

dashscope.base_http_api_url = 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1'

rsp = VideoSynthesis.call(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    model='wan3.0-video',
    prompt='一只猫在草地上奔跑，阳光明媚',
    resolution="720P",
    ratio="16:9",
    duration=10,
    watermark=True,
)
if rsp.status_code == 200:
    print(rsp.output.video_url)
```

### 3D 生成调用方式

3D 生成采用异步任务模式（HTTP API）：

1. **提交任务**：POST 请求，Header 中设置 `X-DashScope-Async: enable`，返回 `task_id`。
2. **轮询结果**：GET `/api/v1/tasks/{task_id}`，建议间隔 15 秒。状态流转：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`。

### 在线体验

无需编程即可在控制台体验中心试用：
- 图像生成：[北京](https://bailian.console.aliyun.com/model/experience/vision/imageGenerate) ｜ [新加坡](https://bailian.console.aliyun.com/model/experience/vision/imageGenerate)
- 视频生成：[北京](https://bailian.console.aliyun.com/cn-beijing/model/experience/vision) ｜ [新加坡](https://bailian.console.aliyun.com/ap-southeast-1/model/experience/vision) ｜ [弗吉尼亚](https://bailian.console.aliyun.com/us-east-1/model/experience/vision)

---

## 限制与注意事项

### 地域与开通

- 各地域支持的模型有差异，资源相互独立。跨地域调用会失败。
- 万相和 Happy 系列需逐地域单独开通；关闭服务时所有已开通地域同时关闭。
- 开通期间系统会预留部分账号余额，该部分不可提现。如需提现，须先关闭所有地域的对应系列服务。
- Tripo 3D 模型仅支持华北2（北京）地域。

### 输出与有效期

- 图像结果 URL 有效期 **24 小时**，请及时下载。
- 3D 模型结果 URL 有效期 **2 小时**。
- 视频结果 URL 同样有时效限制，请及时保存。

### 素材输入限制（wan3.0-video）

| 素材类型 | 限制 |
|---|---|
| 参考图片 | 最多 10 张，单张 ≤ 20MB |
| 参考视频 | 最多 5 段，总时长 ≤ 15 秒，单文件 ≤ 100MB |
| 参考音频 | 最多 5 段，总时长 ≤ 15 秒，单文件 ≤ 15MB |
| 文件/网页 | 各限 1 个，仅支持无需登录的公开页面 |
| 多模态素材总计 | 单次最多 20 个 |

### 图像编辑分辨率

> **注意**：`wan2.7-image-pro` 的 4096×4096 分辨率仅限文生图场景。图像编辑和组图生成最高支持 2048×2048（2K）。调用时 `size` 参数设为 `"4K"` 仅在无参考图输入时生效。

### 其他

- 旧版模型 `wanx2.1-imageedit` 仅支持北京地域，最大分辨率 1024×1024，建议迁移到新版模型。
- 视频编辑场景中，`wan2.7-videoedit` 擅长特效复刻和运镜复刻；如需视频续写能力，应使用图生视频模型（如 `wan3.0-video` 的首尾帧模式）。
- HappyOyster 世界模型的提示词编写有特殊结构要求：Adventure 模式需明确视角、角色、武器、对手反应和可交互物件；Directing 模式推荐六段式剧本结构（世界观→人物→风格→场景→完整脚本→负面清单）。

## 来源文档

- [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-and-video-generation)
- [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) · [官网](https://help.aliyun.com/zh/model-studio/image-model)
- [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image)
- [图像编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-edit-guide)
- [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-guide)
- [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-edit)
- [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generate-edit-model)
- [视频编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-video-editing.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing)
- [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-guide)
- [万相2.7-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-2-7-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-2-7-video-generation)
- [万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-guide)
- [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-to-video-guide)
- [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md) · [官网](https://help.aliyun.com/zh/model-studio/video-to-video-guide)
- [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-guide)
- [3D](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-model)
- [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-guide)
- [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-guide)
- [世界](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model)
- [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md) · [官网](https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund)


