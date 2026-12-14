# get started with models model list video generation

百炼平台提供了丰富的视频生成模型生态，涵盖通义万相（Wan）、HappyHorse、Kling、PixVerse 及 Vidu 等多个系列。这些模型支持文本生成视频（T2V）、图像生成视频（I2V）、参考图生成视频（R2V）以及视频编辑等多种任务类型。开发者可根据对画质、速度、特定功能（如口型同步、风格迁移）的需求选择合适的模型进行集成。

## 支持的模型与功能分类

根据原始文档 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 的列表，目前平台上的视频生成能力主要划分为以下几类：

### 1. 通义万相 (Wan) 系列
这是平台核心的自研模型系列，版本迭代迅速，覆盖了从基础生成到高级编辑的全链路能力：
*   **文本/图像生成视频**：包括 `wan3.0-video`、`wan2.7-t2v/i2v`、`wan2.6-t2v/i2v` 等最新版本，以及早期的 `wanx2.1` 和 `wan2.1` 系列。部分模型提供 `plus`（高质量）和 `turbo`/`flash`（高速度）变体。
*   **参考图生成视频 (R2V)**：如 `wan2.7-r2v`、`wan2.6-r2v`，支持通过多张参考图控制视频内容的一致性。
*   **关键帧生成视频 (KF2V)**：如 `wan2.2-kf2v-flash`、`wan2.1-kf2v-plus`，允许指定首尾帧或中间关键帧来引导视频生成。
*   **视频编辑与特效**：
    *   `wan2.7-videoedit`：通用视频编辑。
    *   `wan2.2-animate-mix/move`：动作混合与移动控制。
    *   `video-style-transform`：视频风格迁移。
    *   `videoretalk`：基于音频的口型同步（Acoustic Portraits）。

### 2. HappyHorse & HappyWan 系列
*   **HappyHorse**：提供 `happyhorse-1.1-t2v/i2v/r2v` 及 `happyhorse-1.0-video-edit`，侧重于特定的生成场景和优化。
*   **HappyWan**：包含 `happywan`、`happywan-prime` 及其美国区版本 `happywan-prime-us`，可能针对特定区域或性能优化进行了调整。

### 3. 第三方合作模型
平台集成了多家业界领先的视频生成厂商模型，为开发者提供更多样化的选择：
*   **Kling (可灵)**：支持 `kling-v4`、`kling-v3` 系列的文生视频、图生视频及 Omni 参考视频生成。
*   **PixVerse**：提供 `pixverse-v6`、`v5.6` 及 `c1` 系列，涵盖 T2V、I2V、R2V、KF2V，以及特有的 `lipsync`（口型同步）、`motioncontrol`（运动控制）和 `upscale`（超分）功能。
*   **Vidu**：包括 `viduq4-preview`、`viduq3` 和 `viduq2` 系列，支持文本、图像、参考图及首尾帧生成视频，部分模型标注了 `pro-fast` 或 `turbo` 以区分速度与质量。
*   **MiniMax**：提供 `MiniMax-H3` 模型。

> **注意**：原始文档中列出了大量具体模型名称（如 `wan2.5-t2v-preview` 标记为 preview），开发者在选型时应注意查看各子模型详情页的最新状态，预览版模型可能在稳定性或 API 参数上存在变动。

## 关键参数与使用方式

虽然具体的 API 参数需查阅各模型的详细文档，但基于 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中的模型命名规范，可以推断出以下通用的调用逻辑和关键参数类别：

1.  **输入模态决定接口类型**：
    *   **T2V (Text-to-Video)**：核心参数为 `prompt`（提示词），通常支持负向提示词 `negative_prompt`。
    *   **I2V (Image-to-Video)**：核心参数为 `image_url` 或 `image_base64`，部分模型支持 `motion_bucket_id` 或 `fps` 来控制动态幅度。
    *   **R2V (Reference-to-Video)**：需要传入 `reference_images` 数组，用于保持角色或物体一致性。
    *   **KF2V (Keyframe-to-Video)**：需指定 `first_frame` 和 `last_frame`，部分模型支持中间关键帧。

2.  **输出控制参数**：
    *   **分辨率与时长**：不同模型支持不同的分辨率（如 720P, 1080P）和视频时长（如 5s, 10s）。例如，`wan2.6-i2v-flash` 可能侧重快速生成低延迟视频，而 `wan2.7-t2v` 可能提供更高分辨率选项。
    *   **风格与特效**：对于 `video-style-transform` 或 `videoretalk`，需额外传入风格参考图或音频文件路径。

3.  **异步任务处理**：
    视频生成通常为耗时操作，API 设计普遍采用“提交任务 -> 获取 Task ID -> 轮询查询结果”的模式。开发者需实现合理的重试机制和超时处理。

## 限制与注意事项

在使用上述模型时，请重点关注以下约束：

*   **模型可用性差异**：部分模型带有 `-us` 后缀（如 `happywan-prime-us`），表明其部署区域或合规要求可能与国内版本不同，调用时需确认账号权限和网络连通性。
*   **版本兼容性**：列表中同时存在 `wanx2.1` 和 `wan2.1` 等相似命名，这通常代表旧版兼容接口或特定内部版本。建议新项目优先选用版本号较高的稳定版（如 `wan2.7`、`wan3.0` 或 `kling-v4`），以获得更好的效果和持续的技术支持。
*   **资源配额与计费**：视频生成消耗算力较大，不同模型（特别是 `prime`、`max`、`plus` 后缀的高阶模型）的计费标准差异显著。请在调用前查阅对应模型的定价页面。
*   **内容安全审核**：所有生成的视频均需经过内容安全过滤。若提示词或输入图片涉及敏感内容，任务将失败并返回相应错误码。

为了获取最准确的参数定义和示例代码，请务必点击访问具体的模型详情链接，例如 [wan2.7-t2v](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation/wan2-7-t2v.md) 或 [kling-v4-video-generation](../../raw/_short/kling-v4-video-generation-2c8d4ce0ce4dfaf8.md)。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


