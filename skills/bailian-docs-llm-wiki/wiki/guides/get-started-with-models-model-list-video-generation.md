# get started with models model list video generation

百炼平台提供丰富的视频生成模型，覆盖文本生成视频（T2V）、图片生成视频（I2V）、参考图生成视频（R2V）、关键帧插值（KF2V）、视频编辑等多种任务类型。本文档汇总了平台当前支持的所有视频生成模型，帮助开发者快速了解可用能力并选择合适的模型进行集成。完整的模型列表及子页面详见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md)。

## 支持的模型系列与功能分类

### Wan 系列（通义万相）

Wan 系列是百炼平台的核心自研视频生成模型族，按版本号从 wan2.1 到 wan3.0 持续迭代，同时包含早期 wanx2.1 命名版本。根据任务类型可细分为：

| 任务类型 | 后缀标识 | 说明 | 代表模型 |
|---------|---------|------|---------|
| 文本生成视频 | `t2v` | 输入文本提示词生成视频 | wan3.0-video、wan2.7-t2v、wan2.6-t2v |
| 图片生成视频 | `i2v` | 以图片为起始帧生成视频 | wan2.7-i2v、wan2.6-i2v、wan2.6-i2v-flash |
| 参考图生成视频 | `r2v` | 基于参考图像风格/内容生成视频 | wan2.7-r2v、wan2.6-r2v、wan2.6-r2v-flash |
| 语音驱动视频 | `s2v` | 音频驱动人物口型/动作 | wan2.2-s2v、wan2.2-s2v-detect |
| 关键帧生成视频 | `kf2v` | 首尾帧插值生成中间视频 | wan2.2-kf2v-flash、wan2.1-kf2v-plus |
| 动画混合/运动 | `animate-*` | 角色动画混合与运动控制 | wan2.2-animate-mix、wan2.2-animate-move |
| 视频编辑 | `videoedit` / `vace` | 对已有视频进行编辑修改 | wan2.7-videoedit、wan2.1-vace-plus |

**性能分级**：同一版本通常提供 `plus`（高质量）和 `turbo`/`flash`（快速推理）两种规格，开发者可根据延迟和质量需求选择。wan3.0-video-prime 为最新旗舰版本。

> **注意**：部分模型同时存在 `wanx2.1-*` 和 `wan2.1-*` 两种命名（如 wanx2.1-t2v-plus 与 wan2.1-t2v-plus），两者可能指向相同或不同版本的模型端点，调用时请以 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中各子页面的具体说明为准。

### HappyHorse / HappyWan 系列

该系列提供独立的视频生成能力，包括：

- **happywan** / **happywan-prime** / **happywan-prime-us**：通用视频生成，prime-us 为海外区域部署版本
- **happyhorse-1.1-t2v** / **happyhorse-1.0-t2v**：文本生成视频
- **happyhorse-1.1-i2v** / **happyhorse-1.0-i2v**：图片生成视频
- **happyhorse-1.1-r2v** / **happyhorse-1.0-r2v**：参考图生成视频
- **happyhorse-1.0-video-edit**：视频编辑

### Kling 系列（快手可灵）

第三方接入模型，通过 `kling/` 前缀标识：

- **kling-v4-video-generation**：第四代标准视频生成
- **kling-v4-omni-reference-video-generation**：第四代多模态参考视频生成
- **kling-v3-turbo-video-generation**：第三代快速版
- **kling-v3-omni-video-generation**：第三代多模态版
- **kling-v3-video-generation**：第三代标准版

### PixVerse 系列

第三方接入模型，通过 `pixverse/` 前缀标识，版本覆盖 v5.6、v6、c1：

- **T2V / IT2V / KF2V / R2V**：各版本均支持文本、图片、关键帧、参考图四种生成模式
- **pixverse-lipsync**：口型同步
- **pixverse-motioncontrol**：运动控制
- **pixverse-upscale**：视频超分辨率
- **pixverse-v6-max-it2v** / **pixverse-v6-max-t2v**：v6 最高质量版本
- **pixverse-v6-r2v-omni**：v6 多模态参考生成

### Vidu 系列

第三方接入模型，通过 `vidu/` 前缀标识，版本覆盖 q2、q3、q4-preview：

- **text2video**：文本生成视频（q2、q3-pro、q3-turbo）
- **img2video**：图片生成视频（q2-pro/turbo、q3-pro/turbo、q4-preview）
- **reference2video**：参考图生成视频（多个版本，含 ad/drama/mix 等场景专用变体）
- **start-end2video**：首尾帧生成视频（q2-pro/turbo、q3-pro/turbo）

### 其他模型

- **video-style-transform**：视频风格迁移
- **videoretalk**：视频口型重驱动
- **MiniMax/MiniMax-H3**：MiniMax 第三方视频生成模型

## 使用方式

所有视频生成模型均通过百炼平台统一 API 调用。基本流程：

1. **选择模型**：根据任务类型（T2V/I2V/R2V 等）和质量/速度需求选定模型 ID
2. **构造请求**：按照对应模型子页面的参数规范组装输入（文本 prompt、图片 URL、音频等）
3. **异步调用**：视频生成为异步任务，提交后获取 task_id，轮询或回调获取结果
4. **获取输出**：任务完成后返回生成视频的下载 URL

各模型的具体参数、输入格式和输出规格，请查阅 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 下对应模型的子文档页面。

## 限制和注意事项

- **异步任务**：视频生成耗时较长（通常数十秒至数分钟），必须使用异步接口，不支持同步等待返回。
- **模型命名差异**：`wanx` 与 `wan` 前缀、`plus`/`turbo`/`flash`/`prime` 后缀代表不同的模型版本或性能等级，调用时需使用完整准确的模型 ID。
- **第三方模型前缀**：Kling、PixVerse、Vidu、MiniMax 等第三方模型的 model ID 带有厂商前缀（如 `kling/`、`pixverse/`），不可省略。
- **区域部署**：部分模型存在区域特定版本（如 happywan-prime-us），需确认部署区域与调用端点匹配。
- **Preview 版本**：标记为 preview 的模型（如 wan2.5-t2v-preview、viduq4-preview）可能存在功能限制或后续变更，生产环境建议优先使用稳定版本。
- **计费差异**：不同模型、不同性能等级的计费标准不同，请在调用前确认对应模型的定价信息。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


