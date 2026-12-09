# get started with models model list video generation

百炼平台提供丰富的视频生成模型，涵盖文本生成视频（T2V）、图片生成视频（I2V）、参考视频生成（R2V）、关键帧生成视频（KF2V）、视频编辑等多种能力。本文汇总平台当前支持的所有视频生成模型及其分类，帮助开发者快速定位适合业务场景的模型。完整模型列表详见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md)。

## 支持的模型系列

### HappyWan / HappyHorse 系列

| 模型名称 | 能力类型 |
|---------|---------|
| happywan | 通用视频生成 |
| happywan-prime | 高质量视频生成 |
| happywan-prime-us | 高质量视频生成（US 区域） |
| happyhorse-1.1-t2v / 1.0-t2v | 文本生成视频 |
| happyhorse-1.1-i2v / 1.0-i2v | 图片生成视频 |
| happyhorse-1.1-r2v / 1.0-r2v | 参考视频生成 |
| happyhorse-1.0-video-edit | 视频编辑 |

### Wan 系列（通义万相）

**文本生成视频（T2V）：**
- wan3.0-video-prime、wan3.0-video
- wan2.7-t2v、wan2.6-t2v、wan2.5-t2v-preview
- wan2.2-t2v-plus、wanx2.1-t2v-plus、wan2.1-t2v-plus
- wanx2.1-t2v-turbo、wan2.1-t2v-turbo

**图片生成视频（I2V）：**
- wan2.7-i2v、wan2.6-i2v、wan2.6-i2v-flash
- wan2.5-i2v-preview、wan2.2-i2v-flash、wan2.2-i2v-plus
- wanx2.1-i2v-plus、wan2.1-i2v-plus
- wanx2.1-i2v-turbo、wan2.1-i2v-turbo

**参考视频生成（R2V）：**
- wan2.7-r2v、wan2.6-r2v、wan2.6-r2v-flash

**其他能力：**
- wan2.2-s2v / wan2.2-s2v-detect — 主体驱动视频生成
- wan2.2-kf2v-flash / wanx2.1-kf2v-plus / wan2.1-kf2v-plus — 关键帧生成视频
- wan2.2-animate-mix / wan2.2-animate-move — 动画混合与运动控制
- wan2.7-videoedit — 视频编辑
- wanx2.1-vace-plus / wan2.1-vace-plus — 视频条件编辑
- video-style-transform — 视频风格转换
- videoretalk — 口型同步

> **注意**：部分模型同时存在 `wanx` 和 `wan` 前缀版本（如 `wanx2.1-t2v-plus` 与 `wan2.1-t2v-plus`），请以各模型详情页说明为准，确认是否为同一模型的不同调用入口或已废弃版本。参见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中各子页面。

### Kling 系列（可灵）

| 模型名称 | 说明 |
|---------|------|
| kling/kling-v4-video-generation | V4 视频生成 |
| kling/kling-v4-omni-reference-video-generation | V4 全能参考视频生成 |
| kling/kling-v3-turbo-video-generation | V3 Turbo 加速版 |
| kling/kling-v3-omni-video-generation | V3 全能视频生成 |
| kling/kling-v3-video-generation | V3 标准版 |

### PixVerse 系列

覆盖多个版本（v6-max、v6、v5.6、c1），每个版本支持不同能力组合：

- **t2v** — 文本生成视频
- **it2v** — 图片+文本生成视频
- **kf2v** — 关键帧生成视频
- **r2v** — 参考视频生成
- **lipsync** — 口型同步
- **motioncontrol** — 运动控制
- **upscale** — 视频超分辨率
- **r2v-omni**（v6）— 全能参考视频生成

### Vidu 系列

按版本划分为 viduq4-preview、viduq3、viduq2 等，支持的能力包括：

- text2video — 文本生成视频
- img2video — 图片生成视频
- reference2video — 参考视频生成
- start-end2video — 首尾帧生成视频

部分模型带有 `pro`、`turbo`、`fast` 后缀，分别对应高质量、加速、快速推理等不同性能档位。

### MiniMax 系列

- MiniMax/MiniMax-H3 — MiniMax 视频生成模型

## 能力分类速查

| 能力缩写 | 含义 | 典型输入 |
|---------|------|---------|
| T2V | Text-to-Video | 文本 [prompt](prompt.md) |
| I2V | Image-to-Video | 图片 + 可选文本 |
| R2V | Reference-to-Video | 参考视频/图片 + [prompt](prompt.md) |
| KF2V | Keyframe-to-Video | 首帧/尾帧图片 |
| S2V | Subject-to-Video | 主体图片 + 驱动信号 |
| Video Edit | 视频编辑 | 原始视频 + 编辑指令 |

## 使用方式

1. 在百炼控制台开通对应模型的访问权限。
2. 通过 API 调用时，将 `model` 参数设置为上表中的模型名称（如 `wan2.7-t2v`、`kling/kling-v4-video-generation`）。
3. 根据模型能力类型传入对应的输入参数（[prompt](prompt.md)、image_url、video_url 等）。
4. 视频生成为异步任务，提交后通过任务 ID 轮询获取结果。

具体的请求参数、响应格式和计费信息，请查阅各模型的详情页面。完整索引见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md)。

## 限制和注意事项

- 不同模型支持的分辨率、时长、帧率各不相同，调用前务必确认目标模型的参数约束。
- 带 `preview` 后缀的模型为预览版本，可能存在功能变更或不稳定情况。
- 带 `flash` / `turbo` 后缀的模型侧重推理速度，画质可能低于同版本的 `plus` / `prime` 模型。
- 第三方模型（Kling、PixVerse、Vidu、MiniMax）的调用方式和计费规则可能与自研模型不同，需单独确认。
- 模型名称中带区域标识（如 `happywan-prime-us`）的模型仅在特定区域可用。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


