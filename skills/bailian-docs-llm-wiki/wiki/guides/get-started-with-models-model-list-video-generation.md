# get started with models model list video generation

百炼平台提供丰富的视频生成模型，涵盖文本生成视频（T2V）、图像生成视频（I2V）、参考视频生成（R2V）、关键帧生成视频（KF2V）以及视频编辑等多种能力。本文汇总了平台当前支持的所有视频生成模型，帮助开发者快速了解可用模型及其分类，以便选择适合业务场景的模型进行集成。

## 支持的模型与功能分类

根据 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 文档，平台视频生成模型可按厂商和功能类型进行如下分类：

### HappyHorse 系列

| 模型名称 | 功能类型 |
|---|---|
| happyhorse-1.1-t2v / happyhorse-1.0-t2v | 文本生成视频 |
| happyhorse-1.1-i2v / happyhorse-1.0-i2v | 图像生成视频 |
| happyhorse-1.1-r2v / happyhorse-1.0-r2v | 参考视频生成 |
| happyhorse-1.0-video-edit | 视频编辑 |

### Wan / Wanx 系列（通义万相）

该系列是平台自研的核心视频生成模型族，版本从 wanx2.1 演进至 wan3.0，覆盖多种生成模式：

- **文本生成视频（T2V）**：wan3.0-video-prime、wan3.0-video、wan2.7-t2v、wan2.6-t2v、wan2.5-t2v-preview、wan2.2-t2v-plus、wan2.1-t2v-plus/turbo 等
- **图像生成视频（I2V）**：wan2.7-i2v、wan2.6-i2v/i2v-flash、wan2.5-i2v-preview、wan2.2-i2v-flash/plus、wan2.1-i2v-plus/turbo 等
- **参考视频生成（R2V）**：wan2.7-r2v、wan2.6-r2v/r2v-flash
- **语音驱动视频（S2V）**：wan2.2-s2v、wan2.2-s2v-detect
- **关键帧生成视频（KF2V）**：wan2.2-kf2v-flash、wan2.1-kf2v-plus
- **动画混合/运动**：wan2.2-animate-mix、wan2.2-animate-move
- **视频编辑**：wan2.7-videoedit、wan2.1-vace-plus
- **风格转换**：video-style-transform
- **口型同步**：videoretalk

> **注意**：部分模型同时存在 `wanx2.1-*` 和 `wan2.1-*` 两个命名版本（如 wanx2.1-t2v-plus 与 wan2.1-t2v-plus），建议开发者优先使用不带 `x` 的新版命名，旧版可能逐步下线。具体差异请参考各模型的独立文档页。

### Kling 系列（可灵）

| 模型名称 | 说明 |
|---|---|
| kling/kling-v4-video-generation | V4 视频生成 |
| kling/kling-v4-omni-reference-video-generation | V4 全能参考视频生成 |
| kling/kling-v3-turbo-video-generation | V3 Turbo 加速版 |
| kling/kling-v3-omni-video-generation | V3 全能视频生成 |
| kling/kling-v3-video-generation | V3 标准视频生成 |

### PixVerse 系列

PixVerse 提供从 v5.6 到 v6 多个版本，支持 T2V、IT2V（图文生视频）、KF2V、R2V 等模式，另有 lipsync（口型同步）、motioncontrol（运动控制）、upscale（超分辨率）等辅助能力。最新 v6-max 系列提供更高画质输出。

### Vidu 系列

Vidu 模型按质量等级分为 q2/q3/q4 三代，每代提供 pro（高质量）、turbo（快速）、fast（极速）等档位，支持 img2video、text2video、reference2video、start-end2video 等生成模式。q3 还额外提供 ad（广告）和 drama（剧情）专用参考视频模型。

### MiniMax 系列

- **MiniMax/MiniMax-H3**：MiniMax 提供的视频生成模型。

## 关键参数与使用方式

各模型的具体参数（如分辨率、时长、帧率、prompt 格式等）因模型而异，请参阅 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中各模型链接对应的独立文档页获取详细 API 参数说明。

一般调用流程：

1. **选择模型**：根据业务需求（文生视频、图生视频、视频编辑等）选择合适的模型 ID。
2. **构造请求**：按照对应模型文档中的参数规范，组装 API 请求体（通常包含 prompt、输入图片/视频 URL、分辨率、时长等字段）。
3. **异步调用**：视频生成通常为异步任务，提交后通过任务 ID 轮询或回调获取结果。
4. **获取结果**：任务完成后返回生成视频的下载 URL。

## 限制和注意事项

- **模型版本迭代快**：平台持续更新模型版本，建议关注最新版本的发布说明，及时迁移以获得更好的生成质量和性能。
- **第三方模型调用前缀**：Kling、PixVerse、Vidu、MiniMax 等第三方模型在调用时需使用带厂商前缀的完整模型 ID（如 `kling/kling-v4-video-generation`），详见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 模型列表。
- **Preview 版本**：标记为 preview 的模型（如 wan2.5-t2v-preview）为预览版，API 接口和参数可能在后续正式版本中发生变化，不建议用于生产环境。
- **计费差异**：不同模型、不同档位的计费标准不同，请在调用前确认对应模型的定价信息。
- **并发与配额**：视频生成任务通常有并发限制和每日配额，高吞吐场景请提前申请配额提升。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


