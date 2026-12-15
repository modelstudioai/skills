# model experience image and video generation

百炼平台提供涵盖图像生成与编辑、视频生成与编辑、3D 模型生成及交互式世界模型的完整视觉能力矩阵。开发者可通过 API 或控制台体验中心调用千问（Qwen）、万相（Wan）、Happy 系列等模型，实现从静态图文创作到动态视频叙事及实时交互世界的多模态内容生产。

## 支持的模型与功能

### 1. 图像生成与编辑
主要支持文生图、图片编辑、多图参考及角色一致性生成。根据场景需求，推荐以下模型组合：

*   **高质量/复杂版面**：`qwen-image-3.0-pro` 和 `wan2.7-image-pro`。前者擅长文本渲染和复杂布局，后者支持品牌色控制及最高 4096x4096 分辨率的文生图。
*   **平衡型**：`qwen-image-3.0` 和 `wan2.7-image`。在保持较高画质的同时提供更快的生成速度。
*   **快速低成本**：`z-image-turbo`。适用于写实人像和产品照片，生成速度比旗舰版快 10 倍，价格约为 1/5，但不支持编辑功能。

详细选型对比可参考 [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md)。

### 2. 视频生成与编辑
支持文生视频、图生视频（首帧/首尾帧）、参考生视频及视频编辑。

*   **全能型推荐**：`happywan` 和 `happywan-prime`。作为 All-in-One 模型，支持最长 45 秒的视频生成，覆盖文生、图生、参考生、编辑及延长所有任务类型，输出最高 1080P。
*   **长视频/高精度**：`wan3.0-video` 和 `wan3.0-video-prime`。支持最长 30 秒视频，具备自适应长宽比、智能时长及多模态参考（含文档/网页链接）能力。
*   **特定场景**：
    *   **动作迁移**：使用 `wan2.2-animate-move` 将参考视频动作迁移至静态人物。
    *   **人物替换**：使用 `wan2.2-animate-mix` 替换视频中的人物。
    *   **特效复刻**：使用 `wan2.7-videoedit` 进行运镜或特效复刻。

更多视频模型能力细节请参见 [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md)。

### 3. 3D 模型生成
通过 Tripo 模型支持文生 3D、单图生 3D 和多图生 3D。
*   **Tripo/Tripo-P1.0**：速度快，最高 2 万面，适合游戏/AR 预览。
*   **Tripo/Tripo-H3.1**：精度高，最高 200 万面，适合影视级渲染。
注意：该功能目前仅支持华北 2（北京）地域。详见 [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md)。

### 4. 世界模型 (HappyOyster)
提供 Adventure（世界探索）、Directing（实时导演）和 Acting（角色演绎）三种模式，支持输入文本或图像实时生成可交互的数字世界视频流。

## 关键参数与使用方式

### 通用调用准备
1.  **API Key 配置**：需获取并配置 `DASHSCOPE_API_KEY` 环境变量。
2.  **SDK 安装**：推荐使用 DashScope SDK（Python/Java）。
    *   Python SDK 版本建议不低于 `1.25.16`（视频类）或 `2.1.0`（部分图像编辑类）。
    *   Java SDK 版本建议不低于 `2.22.14`。
3.  **地域一致性**：**模型、Endpoint URL、API Key 和业务空间 ID 必须属于同一地域**，跨地域调用会失败。示例代码通常默认指向北京地域 (`cn-beijing`)。

### 核心参数说明

| 参数类别 | 关键参数 | 说明 |
| :--- | :--- | :--- |
| **图像生成** | `model` | 指定模型 ID，如 `qwen-image-3.0-pro` |
| | `prompt` | 文本描述，支持智能改写 (`prompt_extend`) |
| | `size` / `resolution` | 输出分辨率，如 `2K`, `4096x4096` |
| | `image_urls` | 编辑模式下传入的参考图片列表（URL 或 Base64） |
| **视频生成** | `reference_task_type` | HappyWan 中用于指定任务类型（auto/reference/edit/extend） |
| | `media` | 包含 `type` (first_frame, reference_image 等) 和 `url` 的素材列表 |
| | `duration` | 视频时长（秒），不同模型上限不同（如 HappyWan 最长 45s） |
| | `ratio` | 宽高比，支持 `adaptive` 自动匹配输入素材比例 |
| | `resolution` | 视频分辨率，如 `720P`, `1080P` |

### 代码调用示例（图像编辑）
以 `wan2.7-image-pro` 为例，支持同步调用直接返回结果：

```python
import dashscope
import os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

job = client.images.generate(
    model="wan2.7-image-pro",
    prompt="把图2的涂鸦喷绘在图1的汽车上",
    image_urls=["https://...car.webp", "https://...paint.webp"],
    size="2K"
)
print(job.image_urls)
```

具体 API 结构请参考 [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md)。

## 限制与注意事项

> **注意**：
> 1. **模型开通要求**：万相（Wan）系列和 Happy 系列模型（包括 happyhorse, happyoyster, happywan）**需要单独开通**。未开通时无法通过 API 或体验中心调用。开通操作需在对应地域的控制台完成，且关闭服务时会同时关闭所有已开通地域的同系列模型。详见 [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md)。
> 2. **余额预留**：开通上述系列模型期间，系统会从账号余额中预留一部分金额作为运行保障，该部分余额在服务开通期间不可提现。如需提现，需先关闭服务并等待约 48 小时解除占用。
> 3. **资源时效性**：生成的图像和视频结果 URL 有效期通常为 **24 小时**（部分 3D 模型结果为 2 小时），请及时下载保存。
> 4. **地域差异**：
>    - Tripo 3D 模型仅支持北京地域。
>    - `happywan-prime-us` 仅在美国（弗吉尼亚）地域可用。
>    - 各地域支持的模型列表可能随时间更新，请以百炼控制台为准。
> 5. **提示词优化**：对于复杂的视频生成任务（如 HappyWan 或 Wan3.0），建议使用官方提供的 Prompt Skill 进行优化，以提高生成效果的可控性。

## 来源文档

- [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-and-video-generation)
- [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) · [官网](https://help.aliyun.com/zh/model-studio/image-model)
- [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image)
- [图像编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-edit-guide)
- [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-guide)
- [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) · [官网](https://help.aliyun.com/zh/model-studio/video-generate-edit-model)
- [图像编辑-万相2.5至2.7](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/wan-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-edit)
- [HappyWan-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/happywan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-guide)
- [视频编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-video-editing.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing)
- [万相2.7-文生视频](../../raw/_short/text-to-video-guide-99fbc872809463c8.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-guide)
- [万相3.0-视频生成](../../raw/_short/wan3-video-generation-guide-0e56f533d7040652.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-guide)
- [万相2.7-图生视频](../../raw/_short/wan-image-to-video-guide-5ad4d6cc1d9411ab.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-to-video-guide)
- [万相2.7-视频编辑](../../raw/_short/wan-video-editing-guide-a198b97e13602829.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-video-editing-guide)
- [3D](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-model)
- [万相2.7-参考生视频](../../raw/_short/video-to-video-guide-f63917cdae4414ac.md) · [官网](https://help.aliyun.com/zh/model-studio/video-to-video-guide)
- [世界](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model)
- [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-guide)
- [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-guide)
- [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md) · [官网](https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund)
- [万相2.7-视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/wan-2-7-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-2-7-video-generation)


