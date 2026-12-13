# get started with models model list video generation

本页汇总百炼（Model Studio）视频生成类目下可调用的模型清单，按能力类型（文生视频、图生视频、参考生视频、首尾帧、视频编辑等）与厂商系列进行归类，便于开发者在选型阶段快速定位候选模型。原始清单见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md)，其中每个模型名均链接到独立的模型详情页，具体的分辨率、时长、计费与请求参数以详情页为准。

## 一、能力类型与命名后缀

清单中的模型 ID 普遍带有能力后缀，可据此初步判断输入形态：

| 后缀 / 关键词 | 能力 | 典型输入 |
| --- | --- | --- |
| `t2v` / `text2video` | 文生视频 | 文本 prompt |
| `i2v` / `it2v` / `img2video` | 图生视频 | 单张图片 + prompt |
| `r2v` / `reference2video` | 参考生视频 | 参考图（主体/角色）+ prompt |
| `kf2v` / `start-end2video` | 首尾帧生视频 | 首帧图 + 尾帧图 |
| `s2v` | 音频驱动（语音/口型）生视频 | 音频 + 图片 |
| `animate-move` / `animate-mix` | 动作迁移 / 角色替换 | 参考视频 + 图片 |
| `videoedit` / `video-edit` / `vace` | 视频编辑与重绘 | 视频 + 指令/掩码 |
| `lipsync` / `videoretalk` | 口型对齐 | 视频 + 音频 |
| `upscale` / `motioncontrol` / `style-transform` | 超分、运动控制、风格化 | 视频 |

> **注意**：后缀命名在不同厂商间并不统一（如 `i2v` / `it2v` / `img2video` 表达同一能力，`videoedit` 与 `video-edit` 并存）。不要用字符串拼接或规则推导 model ID，必须使用 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中列出的完整名称。

## 二、支持的模型

### 2.1 通义万相（wan / wanx）

| 能力 | 模型 ID |
| --- | --- |
| 通用视频生成 | `wan3.0-video-prime`、`wan3.0-video` |
| 文生视频 | `wan2.7-t2v`、`wan2.6-t2v`、`wan2.5-t2v-preview`、`wan2.2-t2v-plus`、`wan2.1-t2v-plus`、`wanx2.1-t2v-plus`、`wan2.1-t2v-turbo`、`wanx2.1-t2v-turbo` |
| 图生视频 | `wan2.7-i2v`、`wan2.6-i2v`、`wan2.6-i2v-flash`、`wan2.5-i2v-preview`、`wan2.2-i2v-plus`、`wan2.2-i2v-flash`、`wan2.1-i2v-plus`、`wanx2.1-i2v-plus`、`wan2.1-i2v-turbo`、`wanx2.1-i2v-turbo` |
| 参考生视频 | `wan2.7-r2v`、`wan2.6-r2v`、`wan2.6-r2v-flash` |
| 音频驱动 | `wan2.2-s2v`、`wan2.2-s2v-detect`（检测/校验环节） |
| 首尾帧 | `wan2.2-kf2v-flash`、`wan2.1-kf2v-plus`、`wanx2.1-kf2v-plus` |
| 动作/角色动画 | `wan2.2-animate-move`、`wan2.2-animate-mix` |
| 视频编辑 | `wan2.7-videoedit`、`wan2.1-vace-plus`、`wanx2.1-vace-plus` |
| 风格化 / 口型 | `video-style-transform`、`videoretalk` |

档位含义：`prime` / `plus` 偏质量，`turbo` / `flash` 偏速度与成本，版本号越大通常能力越新。

> **注意**：`wanx2.1-*` 与 `wan2.1-*` 在清单中成对出现（t2v-plus / t2v-turbo / i2v-plus / i2v-turbo / kf2v-plus / vace-plus）。二者可能为历史别名或不同接入形态，能力与计费不一定完全一致；迁移或替换前请逐一核对对应详情页，不要默认等价。

### 2.2 happy 系列

- 通用：`happywan`、`happywan-prime`、`happywan-prime-us`
- 文生视频：`happyhorse-1.1-t2v`、`happyhorse-1.0-t2v`
- 图生视频：`happyhorse-1.1-i2v`、`happyhorse-1.0-i2v`
- 参考生视频：`happyhorse-1.1-r2v`、`happyhorse-1.0-r2v`
- 视频编辑：`happyhorse-1.0-video-edit`

> **注意**：`happywan-prime-us` 带 `-us` 后缀，通常意味着服务地域与其他版本不同。跨地域调用时 Base URL、API Key 归属地域和数据合规要求都可能不同，需确认后再上线。

### 2.3 第三方模型（需带厂商前缀）

| 厂商前缀 | 模型 |
| --- | --- |
| `kling/` | `kling-v4-video-generation`、`kling-v4-omni-reference-video-generation`、`kling-v3-video-generation`、`kling-v3-turbo-video-generation`、`kling-v3-omni-video-generation` |
| `pixverse/` | `pixverse-v6-max-t2v`、`pixverse-v6-max-it2v`、`pixverse-v6-t2v`、`pixverse-v6-it2v`、`pixverse-v6-kf2v`、`pixverse-v6-r2v`、`pixverse-v6-r2v-omni`、`pixverse-v5.6-{t2v,it2v,kf2v,r2v}`、`pixverse-c1-{t2v,it2v,kf2v,r2v}`、`pixverse-lipsync`、`pixverse-motioncontrol`、`pixverse-upscale` |
| `vidu/` | `viduq4-preview_img2video`、`viduq4-preview_reference2video`；`viduq3-pro_{text2video,img2video,start-end2video,reference2video}`、`viduq3-turbo_*`、`viduq3-pro-fast_img2video`、`viduq3_reference2video`、`viduq3-ad_reference2video`、`viduq3-drama_reference2video`、`viduq3-mix_reference2video`；`viduq2-pro_*`、`viduq2-pro-fast_img2video`、`viduq2-turbo_*`、`viduq2_text2video`、`viduq2_reference2video` |
| `MiniMax/` | `MiniMax-H3` |

调用时 `model` 字段必须包含厂商前缀（如 `kling/kling-v4-video-generation`），且大小写敏感（`MiniMax/MiniMax-H3`）。

> **注意**：原始清单中 vidu 系列显示为 `viduq4-preview\_img2video` 等带反斜杠的形式，这是 Markdown 对下划线的转义，实际 model ID 使用普通下划线 `_`，请勿把 `\` 带入请求。

## 三、关键参数与使用方式

清单页本身只给出模型索引，不包含参数表。集成时按以下顺序获取信息：

1. 在 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 中确定能力类型与候选模型。
2. 打开对应模型详情页，确认：支持的分辨率/宽高比、时长档位、帧率、输入图片/音频/视频的格式与大小限制、是否支持音频输出、prompt 长度上限、并发与限流、计费单价与免费额度。
3. 按详情页给出的请求示例构造调用。

通用集成要点（以各模型详情页为准）：

- 视频生成耗时较长，一般采用**异步任务**模式：提交任务获取 `task_id`，再轮询任务接口获取状态与结果视频 URL。
- 输入素材通常需为可公网访问的 URL；生成结果 URL 有有效期，需及时转存到自有存储。
- 同一能力下不同档位（`plus` / `flash` / `turbo` / `max`）的参数集合可能不同，切换档位时需重新校验参数合法性，不要复用旧请求体。
- 建议将 model ID 做成配置项，便于在版本升级（如 2.6 → 2.7）时灰度切换。

## 四、限制与注意事项

- **预览版模型**：`wan2.5-t2v-preview`、`wan2.5-i2v-preview`、`viduq4-preview_*` 属预览版本，接口与效果可能变更或下线，不建议用于生产链路。
- **能力未标注的模型**：`wan3.0-video`、`wan3.0-video-prime`、`happywan*`、`MiniMax/MiniMax-H3` 未带能力后缀，可能支持多种输入形态，必须查阅详情页确认，不能按后缀规则推断。
- **辅助类模型不可独立产出视频**：`wan2.2-s2v-detect` 为检测环节，`pixverse-upscale`、`pixverse-lipsync`、`pixverse-motioncontrol`、`video-style-transform`、`videoretalk` 属于后处理能力，需与生成模型串联使用。
- **第三方模型差异**：`kling/`、`pixverse/`、`vidu/`、`MiniMax/` 系列的参数命名、地域可用性、计费与 SLA 与通义自研模型不同，不能直接套用万相的请求结构。
- **清单时效性**：模型上下线频繁，本页为快照整理，实际可用集合请以 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 及控制台模型广场为准。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


