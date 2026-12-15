# get started with models model list video generation

百炼平台提供了丰富的视频生成模型生态，涵盖文生视频（T2V）、图生视频（I2V）、参考生视频（R2V）及视频编辑等多种能力。开发者可根据业务场景选择通义万相系列、HappyHorse 系列或第三方集成模型（如 Kling、PixVerse、Vidu 等）。本文档旨在梳理可用模型列表及其核心分类，帮助开发者快速定位适合的技术方案。

## 支持的模型与功能分类

根据 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中的模型列表，当前支持的视频生成能力主要分为以下几类：

### 1. 通义万相系列 (Wan Series)
这是平台的核心自研模型系列，版本迭代迅速，覆盖从基础生成到高级编辑的全链路能力。
*   **文生视频 (T2V)**: `wan3.0-video-prime`, `wan2.7-t2v`, `wan2.6-t2v` 等。
*   **图生视频 (I2V)**: `wan2.7-i2v`, `wan2.6-i2v-flash`, `wan2.5-i2v-preview` 等。
*   **参考生视频 (R2V)**: `wan2.7-r2v`, `wan2.6-r2v` 等，支持基于参考图像保持角色一致性。
*   **视频编辑与特效**: 包括 `wan2.7-videoedit`（视频编辑）、`wan2.2-s2v`（语音驱动视频）、`wan2.2-animate-mix/move`（动作迁移）以及 `video-style-transform`（风格转换）。

### 2. HappyHorse & HappyWan 系列
提供特定场景优化的生成能力。
*   **HappyWan**: `happywan`, `happywan-prime` 及其 US 区域版本。
*   **HappyHorse**: 包含 `happyhorse-1.1-t2v/i2v/r2v` 等多模态输入输出组合，以及 `happyhorse-1.0-video-edit` 用于视频后期处理。

### 3. 第三方集成模型
平台集成了多家主流视频生成厂商的 API，方便开发者进行多模型对比和选型。
*   **Kling (可灵)**: 支持 `kling-v4-video-generation`, `kling-v3-turbo` 等，涵盖标准生成及 Omni 参考模式。
*   **PixVerse**: 提供 `pixverse-v6-max-t2v/it2v`, `pixverse-c1-*` 等系列，支持首尾帧控制 (`kf2v`) 和唇形同步 (`lipsync`)。
*   **Vidu**: 包含 `viduq4-preview`, `viduq3-pro` 等，特别支持 `start-end2video`（首尾帧生成）和 `reference2video`（参考生成）。
*   **MiniMax**: 目前列出了 `MiniMax-H3` 模型。

> **注意**：部分模型名称中包含版本号（如 v2.1, v2.2, v2.6, v2.7, v3.0），且存在 `preview` 或 `turbo` 后缀。通常 `turbo` 版本侧重推理速度，`plus` 或 `prime` 侧重质量，`preview` 为预览版可能不稳定。具体参数差异需查阅各子模型文档。

## 关键使用方式

开发者通过百炼平台的 API 接口调用上述模型。虽然不同模型的输入参数略有差异，但通用流程如下：

1.  **确定任务类型**：根据需求选择 T2V、I2V 或 R2V 对应的模型 ID。例如，若需从图片生成视频，应选择带有 `-i2v` 后缀的模型（如 `wan2.7-i2v`）。
2.  **构造请求参数**：
    *   **Prompt**: 文本描述是大多数模型的核心输入。
    *   **Image Input**: I2V 和 R2V 模型需要传入 Base64 编码的图片 URL 或二进制数据。
    *   **Video Input**: 视频编辑类模型（如 `wan2.7-videoedit`）需要传入原始视频文件。
3.  **异步任务处理**：视频生成通常为耗时操作，API 返回任务 ID，开发者需轮询查询任务状态直至完成。

详细参数定义请参考 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中链接至的具体模型文档页面。

## 限制与注意事项

*   **模型可用性**：并非所有列出的模型在所有区域或账户权限下均可用。例如 `happywan-prime-us` 明确标识了 US 区域属性。
*   **版本兼容性**：列表中同时存在 `wanx2.1-*` 和 `wan2.1-*` 等命名相似的模型，这通常代表不同的服务接入点或历史版本。建议优先使用最新稳定版（如 Wan 2.7+ 或 Wan 3.0）。
*   **资源消耗**：高分辨率（如 1080P）和长时长的视频生成会显著增加计算成本和等待时间。对于实时性要求高的场景，建议选用 `flash` 或 `turbo` 后缀的模型。
*   **内容安全**：所有生成的视频均需经过内容安全审核，涉及敏感内容的 Prompt 或输入素材可能导致任务失败。

在正式集成前，请务必阅读目标模型的详细技术规格文档，以确认具体的分辨率支持、时长限制及计费标准。更多细节可在 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 的主索引页找到对应子链接。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


