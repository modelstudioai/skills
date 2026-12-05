# get started with models model list video generation

百炼平台提供丰富的视频生成模型，涵盖文本生成视频（T2V）、图片生成视频（I2V）、参考图生成视频（R2V）、关键帧生成视频（KF2V）以及视频编辑等多种能力。开发者可根据业务场景选择合适的模型系列和版本，通过 API 快速集成视频生成功能。本文汇总了平台当前支持的所有视频生成模型及其分类。

## 支持的模型系列

根据 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 文档，平台目前支持以下主要模型系列：

### HappyHorse 系列

HappyHorse 提供 T2V、I2V、R2V 及视频编辑能力，包含 1.0 和 1.1 两个版本：

| 模型名称 | 能力类型 |
|---------|---------|
| happyhorse-1.1-t2v / happyhorse-1.0-t2v | 文本生成视频 |
| happyhorse-1.1-i2v / happyhorse-1.0-i2v | 图片生成视频 |
| happyhorse-1.1-r2v / happyhorse-1.0-r2v | 参考图生成视频 |
| happyhorse-1.0-video-edit | 视频编辑 |

### Wan / Wanx 系列

Wan 系列是平台核心视频生成模型，覆盖从 2.1 到 3.0 多个版本，支持多种生成模式：

- **T2V（文本生成视频）**：wan3.0-video-prime、wan3.0-video、wan2.7-t2v、wan2.6-t2v、wan2.5-t2v-preview、wan2.2-t2v-plus、wan2.1-t2v-plus/turbo 等
- **I2V（图片生成视频）**：wan2.7-i2v、wan2.6-i2v/i2v-flash、wan2.5-i2v-preview、wan2.2-i2v-flash/plus、wan2.1-i2v-plus/turbo 等
- **R2V（参考图生成视频）**：wan2.7-r2v、wan2.6-r2v/r2v-flash
- **S2V（主体驱动视频）**：wan2.2-s2v、wan2.2-s2v-detect
- **KF2V（关键帧生成视频）**：wan2.2-kf2v-flash、wan2.1-kf2v-plus
- **动画与编辑**：wan2.2-animate-mix/move、wan2.7-videoedit、wan2.1-vace-plus
- **风格转换**：video-style-transform
- **口型同步**：videoretalk

> **注意**：部分模型同时存在 `wanx` 和 `wan` 前缀的版本（如 wanx2.1-t2v-plus 与 wan2.1-t2v-plus），请根据 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中各模型的详情页确认具体差异和推荐用法。

### Kling 系列

Kling 提供多版本视频生成能力：

- kling-v4-video-generation
- kling-v4-omni-reference-video-generation
- kling-v3-turbo-video-generation
- kling-v3-omni-video-generation
- kling-v3-video-generation

### PixVerse 系列

PixVerse 覆盖 v5.6、v6、c1 多个版本，支持 T2V、IT2V、KF2V、R2V 等模式，并提供 lipsync（口型同步）、motioncontrol（运动控制）、upscale（超分辨率）等辅助能力。v6-max 为高质量版本。

### Vidu 系列

Vidu 提供 q2、q3、q4 多代模型，支持 img2video、text2video、reference2video、start-end2video 等模式，并按 pro/turbo/fast 区分性能等级。q3 还提供 ad（广告）和 drama（短剧）等场景化 reference2video 变体。

### MiniMax 系列

- MiniMax-H3：MiniMax 提供的视频生成模型。

## 关键参数与能力分类

各模型的核心能力可通过后缀标识快速识别：

| 后缀/关键词 | 含义 | 输入要求 |
|------------|------|---------|
| t2v / text2video | 文本生成视频 | 文本 prompt |
| i2v / img2video / it2v | 图片生成视频 | 图片 + 可选文本 |
| r2v / reference2video | 参考图生成视频 | 参考图片 + 文本 |
| kf2v / start-end2video | 关键帧生成视频 | 首尾帧图片 |
| s2v | 主体驱动视频 | 主体图片/视频 |
| video-edit / videoedit | 视频编辑 | 原始视频 + 编辑指令 |
| animate-mix / animate-move | 动画混合/运动迁移 | 图片/视频素材 |
| lipsync / videoretalk | 口型同步 | 视频 + 音频 |
| upscale | 视频超分 | 低分辨率视频 |

版本后缀含义：
- **plus**：增强质量版本
- **turbo / flash / fast**：加速推理版本，牺牲部分质量换取速度
- **max**：最高质量版本
- **preview**：预览版，功能可能不稳定

## 使用方式

1. 在百炼控制台开通对应模型的访问权限。
2. 通过 API 调用时，使用完整的模型名称（含命名空间前缀，如 `kling/kling-v4-video-generation`、`pixverse/pixverse-v6-t2v`）。
3. 各模型的具体请求参数、输入格式和输出规格，请参阅 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中对应模型的详情页面。

## 限制和注意事项

- **模型命名规范**：第三方模型（Kling、PixVerse、Vidu、MiniMax）使用 `厂商/模型名` 格式，自研模型直接使用模型名。调用时务必使用完整名称。
- **版本选择**：同一能力的多个版本在质量、速度、价格上存在差异。生产环境建议使用稳定版本，避免使用 preview 标记的模型。
- **异步调用**：视频生成通常为异步任务，需提交任务后轮询或回调获取结果，具体机制因模型而异。
- **输入约束**：不同模型对输入图片分辨率、视频时长、文本长度等有各自限制，请在集成前查阅对应模型文档。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


