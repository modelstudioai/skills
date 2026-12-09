# get started with models model list video generation

百炼平台提供丰富的视频生成模型，涵盖文本生成视频（T2V）、图片生成视频（I2V）、参考视频生成（R2V）、关键帧生成视频（KF2V）以及视频编辑等多种能力。本文汇总了平台当前支持的所有视频生成模型及其分类，帮助开发者快速定位适合业务场景的模型。完整的模型列表及详细参数说明请参考 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md)。

## 支持的模型与功能分类

### 按生成方式分类

| 生成方式 | 缩写 | 说明 |
|---------|------|------|
| 文本生成视频 | T2V (Text-to-Video) | 根据文本描述生成视频 |
| 图片生成视频 | I2V (Image-to-Video) | 以图片为起始帧生成视频 |
| 参考视频生成 | R2V (Reference-to-Video) | 基于参考素材生成风格/内容一致的视频 |
| 关键帧生成视频 | KF2V (Keyframe-to-Video) | 指定首尾关键帧，自动生成中间过渡视频 |
| 主体驱动视频 | S2V (Subject-to-Video) | 基于主体对象生成视频 |
| 视频编辑 | Video Edit | 对已有视频进行编辑、风格转换等处理 |
| 动画混合/运动 | Animate Mix/Move | 动画角色的混合与运动控制 |

### 按模型系列分类

#### HappyWan / HappyHorse 系列

自研视频生成模型，支持多种生成模式：

- **happywan** / **happywan-prime** / **happywan-prime-us**：通用视频生成
- **happyhorse-1.1-t2v** / **happyhorse-1.0-t2v**：文本生成视频
- **happyhorse-1.1-i2v** / **happyhorse-1.0-i2v**：图片生成视频
- **happyhorse-1.1-r2v** / **happyhorse-1.0-r2v**：参考视频生成
- **happyhorse-1.0-video-edit**：视频编辑

#### Wan 系列（万象）

平台主力视频生成模型族，版本从 2.1 到 3.0，覆盖全部生成方式：

| 版本 | T2V | I2V | R2V | KF2V | 其他 |
|------|-----|-----|-----|------|------|
| wan3.0 | ✅ video / video-prime | — | — | — | — |
| wan2.7 | ✅ t2v | ✅ i2v | ✅ r2v | — | videoedit |
| wan2.6 | ✅ t2v | ✅ i2v / i2v-flash | ✅ r2v / r2v-flash | — | — |
| wan2.5 | ✅ t2v-preview | ✅ i2v-preview | — | — | — |
| wan2.2 | ✅ t2v-plus | ✅ i2v-flash / i2v-plus | — | ✅ kf2v-flash | s2v, animate-mix/move |
| wan2.1 | ✅ t2v-plus / t2v-turbo | ✅ i2v-plus / i2v-turbo | — | ✅ kf2v-plus | vace-plus |

> **注意**：部分模型同时存在 `wanx2.1-*` 和 `wan2.1-*` 两种命名（如 `wanx2.1-t2v-plus` 与 `wan2.1-t2v-plus`），两者为同一模型的不同调用标识，建议优先使用不带 `x` 的新版命名。详见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中各模型的独立文档页。

#### Kling（可灵）系列

第三方高质量视频生成模型：

- **kling-v4-video-generation**：第四代视频生成
- **kling-v4-omni-reference-video-generation**：第四代全能参考视频生成
- **kling-v3-turbo-video-generation**：第三代快速版
- **kling-v3-omni-video-generation**：第三代全能版
- **kling-v3-video-generation**：第三代标准版

#### PixVerse 系列

支持多版本（v6-max、v6、v5.6、c1）和多模式的视频生成：

- **T2V / IT2V / KF2V / R2V**：各版本均支持文本、图片、关键帧、参考生成
- **pixverse-lipsync**：口型同步
- **pixverse-motioncontrol**：运动控制
- **pixverse-upscale**：视频超分辨率
- **pixverse-v6-r2v-omni**：全能参考视频生成

#### Vidu 系列

支持多版本（q4-preview、q3、q2）和多档位（pro、turbo、标准）：

- **img2video**：图片生成视频
- **text2video**：文本生成视频
- **reference2video**：参考视频生成
- **start-end2video**：首尾帧生成视频
- 特殊场景：**viduq3-ad_reference2video**（广告）、**viduq3-drama_reference2video**（短剧）

#### MiniMax 系列

- **MiniMax-H3**：视频生成模型

#### 其他工具模型

- **video-style-transform**：视频风格转换
- **videoretalk**：视频口型重塑

## 关键参数说明

各模型的具体参数因系列和版本而异，通用关键参数包括：

| 参数 | 说明 |
|------|------|
| `model` | 模型标识，如 `wan2.7-t2v`、`kling/kling-v4-video-generation` |
| `prompt` | 文本描述（T2V 必填） |
| `image_url` | 输入图片 URL（I2V 必填） |
| `resolution` / `size` | 输出视频分辨率 |
| `duration` | 视频时长 |
| `seed` | 随机种子，用于结果复现 |

各模型的完整参数定义、取值范围及默认值，请查阅对应模型的独立文档页。模型列表入口见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md)。

## 使用方式

1. **选择模型**：根据业务需求（T2V/I2V/R2V/KF2V/编辑）和质量-速度偏好（plus/turbo/flash）选定模型。
2. **构造请求**：通过百炼 API 提交异步任务，传入 `model` 及对应输入参数。
3. **轮询结果**：视频生成为异步任务，需通过任务 ID 查询生成状态和结果 URL。
4. **下载视频**：任务完成后获取视频文件下载地址。

### 模型选型建议

| 场景 | 推荐模型 |
|------|---------|
| 高质量文本生成视频 | wan3.0-video-prime、kling-v4 |
| 快速文本生成视频 | wan2.1-t2v-turbo、wan2.6-i2v-flash |
| 图片驱动视频 | wan2.7-i2v、pixverse-v6-max-it2v |
| 首尾帧插值 | wan2.2-kf2v-flash、viduq3-pro_start-end2video |
| 视频编辑/风格转换 | wan2.7-videoedit、video-style-transform |
| 口型同步 | pixverse-lipsync、videoretalk |

## 限制和注意事项

- **异步调用**：所有视频生成模型均为异步接口，不支持同步返回结果。
- **preview 版本**：带 `preview` 后缀的模型（如 `wan2.5-t2v-preview`）为预览版，可能存在功能变更或不稳定情况，生产环境建议使用正式版本。
- **命名规范**：第三方模型使用 `厂商/模型名` 格式（如 `kling/kling-v4-video-generation`、`pixverse/pixverse-v6-t2v`），调用时需注意包含前缀。
- **版本迭代**：同一系列的高版本通常包含质量提升，但旧版本不会立即下线；建议关注官方公告及时迁移。
- **区域限制**：部分模型带有区域后缀（如 `happywan-prime-us`），仅在特定区域可用。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


