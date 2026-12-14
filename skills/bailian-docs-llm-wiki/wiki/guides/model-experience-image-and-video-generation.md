# model experience image and video generation

百炼平台提供涵盖图像生成与编辑、视频生成与编辑、3D 模型生成及交互式世界模型的完整视觉能力矩阵。开发者可通过统一的 API 接口调用千问（Qwen）、万相（Wan）、Happy 系列等主流模型，实现从静态素材创作到动态视频合成及实时交互场景的构建。本文档旨在梳理各核心模型的能力边界、关键参数配置及最佳实践路径。

## 支持的模型与功能概览

### 图像生成与编辑
图像领域主要推荐 **Qwen-Image** 和 **Wan (万相)** 系列模型。根据 [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) 文档，不同场景下的选型建议如下：

*   **复杂版面与小字渲染**：首选 `qwen-image-3.0-pro`，支持 Agent Prompt 智能改写，擅长处理密集信息排版和多语言字体。
*   **品牌色控制与高分辨率**：若需调色盘功能或最高 4096x4096 分辨率的文生图，推荐使用 `wan2.7-image-pro`。该模型还支持多图参考（最多 9 张）和角色一致性生成。
*   **快速低成本场景**：对于写实人像或仅需生成无需编辑的场景，`z-image-turbo` 是更优选择，其生成速度提升约 10 倍，成本约为其他旗舰模型的 1/5。

> **注意**：部分旧版模型如 `wanx2.1-imageedit` 仅支持北京地域且已标记为 Legacy，新项目建议直接采用 Wan 2.7 或 Qwen 3.0 系列以获得更好的兼容性和性能。

### 视频生成与编辑
视频领域由 **HappyWan**、**HappyHorse** 和 **Wan 3.0** 系列主导。依据 [视频生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md) 指南：

*   **全能型推荐**：`happywan` 及其优速版 `happywan-prime` 支持文生视频、首尾帧控制、多模态参考（图/视/音）以及视频编辑与延长，单次最长可生成 45 秒视频，支持 1080P 分辨率。
*   **长视频与自适应**：`wan3.0-video` 系列支持最长 30 秒的视频生成，具备自适应长宽比和智能时长功能，并原生输出台词、BGM 和音效。
*   **特定任务优化**：若需进行特效复刻或运镜复刻，可使用 `wan2.7-videoedit`；若需将动作迁移至静态人物，则推荐 `wan2.2-animate-move`。

### 3D 与 世界模型
*   **3D 生成**：通过 Tripo 模型支持文生 3D、单图/多图生 3D。高精度场景推荐 `Tripo/Tripo-H3.1`（最高 200 万面），快速预览推荐 `Tripo/Tripo-P1.0`。详见 [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md)。
*   **世界模型**：HappyOyster 提供 Adventure（探索）、Directing（导演）和 Acting（演绎）三种模式，支持实时交互视频流生成。

## 关键参数与使用方式

### 通用调用准备
所有视觉模型调用前需完成以下配置：
1.  **API Key 获取**：在百炼控制台获取对应地域的 API Key，并配置为环境变量 `DASHSCOPE_API_KEY`。
2.  **SDK 安装**：确保 DashScope Python SDK 版本不低于 `1.25.16`（视频类）或 `2.1.0`（部分图像编辑类），Java SDK 版本不低于 `2.22.13`。
3.  **地域一致性**：**模型 ID、Endpoint URL、API Key 和业务空间必须属于同一地域**，跨地域调用将失败。示例代码通常默认指向北京地域 (`cn-beijing`)。

### 图像模型关键参数
以 `wan2.7-image-pro` 为例，调用时需关注：
*   `prompt`: 文本描述，支持自然语言指令。
*   `image_urls`: 输入图片列表，支持公网 URL、本地文件路径或 Base64 编码。
*   `size`: 输出分辨率，文生图最高支持 4K，编辑场景最高支持 2K。
*   `n`: 生成数量，部分模型支持连续生成（如 `wan2.7-image-pro` 支持 n=4 但实际可连续生成 12 张）。

### 视频模型关键参数
以 `happywan` 为例，通过 `parameters.reference_task_type` 指定任务类型：
*   **文生视频**: `reference_task_type=auto`，仅传入 `prompt`。
*   **图生视频**: `type` 设为 `first_frame` 或 `last_frame`。
*   **参考生视频**: `reference_task_type=reference`，`type` 设为 `reference_image`/`video`/`audio`。注意首帧/尾帧模式不能与参考素材混用。
*   **视频编辑**: `reference_task_type=edit`，至少传入一个 `reference_video`，提示词需包含编辑意图。

## 限制与注意事项

### 模型开通与计费
万相（Wan）和 Happy 系列模型需要**单独开通**。根据 [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md)：
*   未开通时无法通过 API 或体验中心调用。
*   开通按地域逐个进行，关闭服务时所有已开通地域会同时停止。
*   开通期间，系统会从账号余额中预留一部分金额作为运行保障，该部分余额不可提现。

### 资源与时效限制
*   **结果有效期**：生成的图片或视频 URL 通常有效期为 **24 小时**（部分 3D 模型产物为 2 小时），请及时下载保存。
*   **输入限制**：
    *   图像编辑：`wan2.7-image-pro` 最多支持 9 张输入图片。
    *   视频参考：`happywan` 图片参考最多 50 张（单张≤30MB），视频参考最多 10 段（总时长≤45s，单文件≤200MB）。
*   **异步任务**：3D 生成和视频生成通常为异步任务，建议轮询间隔设置为 15 秒以上，或使用回调通知机制。

### 提示词优化
针对复杂的视频生成场景，平台提供了专门的 Prompt 优化 Skill。例如，使用 `happywan-pe` 或 `wan3-pe` 工具可以帮助开发者结构化编写包含镜头运动、光影变化和音效描述的提示词，从而显著提升生成效果的可控性。

## 来源文档

- [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-and-video-generation)
- [图片生成与编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model.md) · [官网](https://help.aliyun.com/zh/model-studio/image-model)
- [文本生成图像](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/text-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image)
- [千问-图像编辑Qwen-Image-Edit](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-guide)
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
- [Tripo 3D模型生成](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model/tripo-3d-generation-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/tripo-3d-generation-guide)
- [世界](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model)
- [3D](../../raw/model-user-guide/model-experience/image-and-video-generation/3d-model.md) · [官网](https://help.aliyun.com/zh/model-studio/3d-model)
- [万相和 Happy 系列模型开通与退订说明](../../raw/model-user-guide/model-experience/image-and-video-generation/model-activation-usage-and-refund.md) · [官网](https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund)
- [HappyOyster使用指南](../../raw/model-user-guide/model-experience/image-and-video-generation/world-model/happyoyster-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-guide)
- [图像编辑](../../raw/model-user-guide/model-experience/image-and-video-generation/image-model/image-edit-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-edit-guide)


