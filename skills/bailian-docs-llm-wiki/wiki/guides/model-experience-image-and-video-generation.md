# model experience image and video generation

百炼平台的视觉生成能力涵盖图像生成与编辑、视频生成与编辑、3D 模型生成以及交互式世界模型四大类。开发者可通过 DashScope SDK（Python / Java）或 HTTP API 调用万相（Wan）、千问（Qwen-Image）、HappyHorse、HappyWan、Tripo 等模型系列，实现从文生图到多模态参考生视频的全链路视觉内容生产。本文汇总各场景的推荐模型、关键参数、调用方式及注意事项。

---

## 支持的模型与功能概览

### 图像生成与编辑

根据 [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) 文档，当前推荐的图像模型如下：

| 模型 ID | 适用场景 | 文生图 | 编辑 | 最大输出数 | 最大分辨率 |
|---|---|---|---|---|---|
| `qwen-image-3.0-pro` | 复杂版面、小字渲染、多语言字体 | ✅ | ✅ | 6 | 2048×2048 |
| `qwen-image-3.0` | 同上，速度更快 | ✅ | ✅ | 6 | 2048×2048 |
| `wan2.7-image-pro` | 品牌色控制、角色一致性多图、多图编辑 | ✅ | ✅ | 4（连续12） | 4096×4096（文生图）/ 2048×2048（编辑） |
| `wan2.7-image` | 同上，最高 2K | ✅ | ✅ | 4（连续12） | 2048×2048 |
| `z-image-turbo` | 快速低成本、写实人像 | ✅ | ❌ | 1 | 2048×2048 |

**选型建议：**
- **文本渲染 / 复杂排版** → `qwen-image-3.0-pro`，支持 agent [prompt](prompt.md) 智能改写，最大 4.5k token 输入。
- **品牌色 / 高分辨率 / 多图参考编辑** → `wan2.7-image-pro`，支持最多 9 张输入图片、边界框交互编辑。
- **速度优先 / 成本敏感** → `z-image-turbo`，速度快约 10 倍，价格约为旗舰版的 1/5，但不支持编辑。

### 视频生成与编辑

根据 [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) 文档，视频模型按任务类型推荐如下：

| 模型 ID | 任务类型 | 最大分辨率 | 最大时长 |
|---|---|---|---|
| `happywan` / `happywan-prime` | 全能型（t2v/i2v/r2v/编辑/延长） | 1080P | 45 秒 |
| `wan3.0-video` / `wan3.0-video-prime` | 全能型（t2v/i2v/r2v/编辑/延长） | 1080P | 30 秒 |
| `happyhorse-1.1-t2v` | 文生视频 | 1080P | 15 秒 |
| `happyhorse-1.1-i2v` | 首帧生视频 | 1080P | 15 秒 |
| `happyhorse-1.1-r2v` | 参考生视频 | 1080P | 15 秒 |
| `happyhorse-1.0-video-edit` | 视频编辑 | 1080P | 15 秒 |
| `wan2.7-videoedit` | 特效/运镜复刻 | 1080P | 10 秒 |
| `wan2.2-animate-move` | 动作迁移到静态人物 | 720P | 30 秒 |
| `wan2.2-animate-mix` | 视频中替换人物 | 720P | 30 秒 |

> **注意**：`wan3.0-video-prime` 在资源紧张时可能以标准速率完成推理，系统会自动识别并按标准速率计费，而非 prime 费率。

### 3D 模型生成

通过 Tripo 模型支持文生 3D、单图生 3D、多图生 3D 三种模式，详见 [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md)。

| 模型 | 最高面数 | 速度 | 适用场景 |
|---|---|---|---|
| `Tripo/Tripo-H3.1` | 200 万面 | 较慢 | 影视级渲染、高精度数字资产 |
| `Tripo/Tripo-P1.0` | 2 万面 | 更快 | 快速预览、游戏/AR、实时应用 |

> **注意**：Tripo 模型仅适用于华北2（北京）地域，必须使用该地域的 API Key。

### 世界模型（HappyOyster）

HappyOyster 提供三种实时交互模式：

| 模式 | 功能 | 输入 |
|---|---|---|
| Adventure（世界探索） | 第一/第三人称自由移动、战斗、骑乘 | 文本 + 首帧图 |
| Directing（实时导演） | 流式生成最长 3 分钟视频，中途注入指令改变剧情 | 文本 / 首帧图 / 多图参考 |
| Acting（角色演绎） | 与生成角色实时对话，表情/动作/语音回应 | 文本 + 首帧图 |

---

## 关键参数

### 图像生成参数

| 参数 | 说明 |
|---|---|
| `model` | 模型 ID，如 `qwen-image-3.0-pro`、`wan2.7-image-pro` |
| `prompt` | 文本描述 |
| `image_urls` | 参考图列表（编辑场景），支持公网 URL、本地文件路径（`file://`）、Base64 编码 |
| `n` | 输出图片数量 |
| `size` | 输出分辨率，如 `"2K"`、`"4K"`（仅 wan2.7-image-pro 文生图支持 4K） |
| `watermark` | 是否添加水印，布尔值 |
| `prompt_extend` | 是否开启智能改写（千问系列支持） |

### 视频生成参数

| 参数 | 说明 |
|---|---|
| `model` | 模型 ID |
| `prompt` | 文本提示词，支持多镜头分镜描述 |
| `media` | 多模态输入列表，每项包含 `type` 和 `url`。type 取值包括 `first_frame`、`last_frame`、`first_clip`、`reference_image`、`reference_video`、`reference_audio`、`file`、`link` |
| `resolution` | 输出分辨率：`"480P"` / `"720P"` / `"1080P"` |
| `ratio` | 宽高比，如 `"16:9"`；设为 `"adaptive"` 可自动匹配输入素材比例 |
| `duration` | 视频时长（秒）；设为 `-1` 表示自动保持原视频时长（编辑/延长场景） |
| `watermark` | 是否添加水印 |
| `prompt_extend` | 是否开启提示词智能改写 |

**wan3.0 系列 media type 组合规则：**
- 不同任务类型的 type 不可混用（如首尾帧模式不可同时传入 `reference_audio`）。
- 全模态参考支持图片（最多 10 张，单张 ≤20MB）、视频（最多 5 段，总时长 ≤15s，单文件 ≤100MB）、音频（最多 5 段，总时长 ≤15s，单文件 ≤15MB）任意组合。
- `file` 和 `link` 各限 1 个，可与图片/视频/音频参考组合使用。

### 3D 生成参数

| 参数 | 说明 |
|---|---|
| `model` | `Tripo/Tripo-P1.0` 或 `Tripo/Tripo-H3.1` |
| `input.prompt` | 文本描述（文生 3D） |
| `input.image` | 单张图片 URL（单图生 3D） |
| `input.images` | 多张图片 URL 列表（多图生 3D） |
| `parameters.texture_quality` | 纹理质量，如 `"standard"` |

> `prompt`、`image`、`images` 三个字段互斥，每次请求只能选一种。

---

## 使用方式

### 前置准备

1. **开通模型服务**：万相（Wan）系列和 Happy 系列模型需要单独开通，详见 [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md)。未开通时 API 和体验中心均无法调用。
2. **获取 API Key**：在百炼控制台获取对应地域的 API Key，配置到环境变量 `DASHSCOPE_API_KEY`。
3. **安装 SDK**：DashScope Python SDK ≥ 2.1.0（图像编辑）/ ≥ 1.25.16（视频生成），Java SDK ≥ 2.22.13（图像编辑）/ ≥ 2.22.14（视频生成）。
4. **地域一致性**：模型、Endpoint URL 和 API Key 必须属于同一地域，跨地域调用会失败。

### 图像生成调用示例（Python）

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
    image_urls=[image_1_url, image_2_url],
    watermark=False,
    n=1,
    size="2K",
)

for url in job.image_urls:
    # URL 有效期 24 小时，请及时下载
    print(url)
```

### 图像编辑调用示例（千问系列，Python）

千问图像编辑使用 multimodal chat 接口，详见 [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md)：

```python
response = client.multimodal.chat.create(
    model="qwen-image-3.0-pro",
    messages=[{
        "role": "user",
        "content": [
            {"image": image_url},
            {"text": "将背景替换为海边日落场景"}
        ]
    }],
    parameters={"prompt_extend": True},
)
```

### 视频生成调用示例（Python）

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
print(rsp.output.video_url)
```

### 3D 生成调用示例（HTTP）

3D 生成采用异步任务模式：先提交任务获取 `task_id`，再轮询结果（建议间隔 15 秒）。

```bash
# 步骤1：提交任务
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"Tripo/Tripo-P1.0","input":{"prompt":"一只可爱的猫"},"parameters":{"texture_quality":"standard"}}'

# 步骤2：查询结果
curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

任务状态流转：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`。

### 在线体验入口

无需编程即可在控制台体验中心试用：
- 图像生成：[北京](https://bailian.console.aliyun.com/model/experience/vision/imageGenerate) ｜ [新加坡](https://bailian.console.aliyun.com/model/experience/vision/imageGenerate)
- 视频生成：[北京](https://bailian.console.aliyun.com/cn-beijing/model/experience/vision) ｜ [新加坡](https://bailian.console.aliyun.com/ap-southeast-1/model/experience/vision) ｜ [弗吉尼亚](https://bailian.console.aliyun.com/us-east-1/model/experience/vision)

---

## 限制和注意事项

### 模型开通与计费

- 万相和 Happy 系列模型**不随百炼服务默认开通**，需在模型广场或模型开通管理页面逐地域手动开通。
- 开通期间系统会从账号余额中预留一部分金额，该部分不可提现。关闭所有地域的对应系列服务后，预留金额解除锁定。
- 关闭服务时，**所有已开通地域的同系列模型同时停止**，API 和体验中心均不可用。

### 地域限制

- 各地域支持的模型有差异，资源相互独立。具体可用模型请查阅百炼控制台模型广场。
- `wanx2.1-imageedit`（Legacy）仅支持北京地域。
- Tripo 3D 模型仅支持北京地域。
- HappyWan 在美国（弗吉尼亚）地域提供 `happywan-prime-us` 版本。

### 输出与素材限制

| 约束项 | 说明 |
|---|---|
| 图像结果 URL 有效期 | 24 小时，请及时下载保存 |
| 3D 结果 URL 有效期 | 2 小时（GLB 文件和预览图） |
| wan3.0 参考图片 | 最多 10 张，单张 ≤ 20MB |
| wan3.0 参考视频 | 最多 5 段，总时长 ≤ 15s，单文件 ≤ 100MB |
| wan3.0 参考音频 | 最多 5 段，总时长 ≤ 15s，单文件 ≤ 15MB |
| wan3.0 文件/网页参考 | 各限 1 个，仅支持无需登录的公开页面 |
| wan2.7-image-pro 编辑输入 | 最多 9 张参考图 |
| 视频输出格式 | MP4，24fps（HappyHorse）/ 30fps（wan3.0） |

### SDK 版本要求

> **注意**：不同文档中对 SDK 最低版本的要求存在差异——图像编辑（万相系列）要求 Python SDK ≥ 2.1.0、Java SDK ≥ 2.22.13；视频生成系列要求 Python SDK ≥ 1.25.16、Java SDK ≥ 2.22.14。建议统一升级到最新版本以避免兼容性问题。版本过低可能触发 `"url error, please check url!"` 错误。

### 其他注意事项

- `z-image-turbo` 不支持图像编辑，仅用于文生图。
- `wan2.7-image-pro` 的 4K（4096×4096）分辨率仅限文生图场景，编辑和组图生成最高 2K。
- 视频编辑场景中，`ratio` 建议设为 `adaptive`、`duration` 建议设为 `-1`，以自动保持原视频的宽高比和时长。
- 首尾帧生视频可通过串联片段构建长视频：将上一片段末帧作为下一片段首帧，实现无缝过渡。
- 万相 3.0 提供提示词优化 Skill（`/wan3-pe`），可在 AI 对话框中使用以调优视频生成提示词。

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
- [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md) · [官网](https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund)
- [世界](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model)


