# get started with models model list video generation

本页整理百炼（Model Studio）视频生成类目下的全部模型清单，按生成能力（文生视频、图生视频、参考生视频、首尾帧、视频编辑等）和供应商系列进行归类，便于开发者在选型阶段快速定位候选模型。原始清单见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md)，该页面本身是一个索引页，仅列出模型名与对应详情页链接，不包含参数表与调用示例。

## 一、模型清单（按能力归类）

以下归类依据模型名中的任务后缀（`t2v` / `i2v` / `r2v` / `kf2v` / `s2v` / `videoedit` 等）整理，具体能力边界以各模型详情页为准。

### 1. 文生视频（Text-to-Video, t2v）

| 系列 | 模型名 |
| --- | --- |
| happyhorse | `happyhorse-1.1-t2v`、`happyhorse-1.0-t2v` |
| 通义万相 wan | `wan3.0-video-prime`、`wan3.0-video`、`wan2.7-t2v`、`wan2.6-t2v`、`wan2.5-t2v-preview`、`wan2.2-t2v-plus`、`wan2.1-t2v-plus`、`wanx2.1-t2v-plus`、`wan2.1-t2v-turbo`、`wanx2.1-t2v-turbo` |
| PixVerse | `pixverse/pixverse-v6-max-t2v`、`pixverse/pixverse-v6-t2v`、`pixverse/pixverse-v5.6-t2v`、`pixverse/pixverse-c1-t2v` |
| Vidu | `vidu/viduq3-pro_text2video`、`vidu/viduq3-turbo_text2video`、`vidu/viduq2_text2video` |

### 2. 图生视频（Image-to-Video, i2v / it2v / img2video）

| 系列 | 模型名 |
| --- | --- |
| happyhorse | `happyhorse-1.1-i2v`、`happyhorse-1.0-i2v` |
| 通义万相 wan | `wan2.7-i2v`、`wan2.6-i2v`、`wan2.6-i2v-flash`、`wan2.5-i2v-preview`、`wan2.2-i2v-plus`、`wan2.2-i2v-flash`、`wan2.1-i2v-plus`、`wanx2.1-i2v-plus`、`wan2.1-i2v-turbo`、`wanx2.1-i2v-turbo` |
| PixVerse | `pixverse/pixverse-v6-max-it2v`、`pixverse/pixverse-v6-it2v`、`pixverse/pixverse-v5.6-it2v`、`pixverse/pixverse-c1-it2v` |
| Vidu | `vidu/viduq4-preview_img2video`、`vidu/viduq3-pro_img2video`、`vidu/viduq3-pro-fast_img2video`、`vidu/viduq3-turbo_img2video`、`vidu/viduq2-pro_img2video`、`vidu/viduq2-pro-fast_img2video`、`vidu/viduq2-turbo_img2video` |

### 3. 参考生视频（Reference-to-Video, r2v / reference2video）

| 系列 | 模型名 |
| --- | --- |
| happyhorse | `happyhorse-1.1-r2v`、`happyhorse-1.0-r2v` |
| 通义万相 wan | `wan2.7-r2v`、`wan2.6-r2v`、`wan2.6-r2v-flash` |
| PixVerse | `pixverse/pixverse-v6-r2v`、`pixverse/pixverse-v6-r2v-omni`、`pixverse/pixverse-v5.6-r2v`、`pixverse/pixverse-c1-r2v` |
| Vidu | `vidu/viduq4-preview_reference2video`、`vidu/viduq3_reference2video`、`vidu/viduq3-pro_reference2video`（清单中未单列，见下方注意事项）、`vidu/viduq3-turbo_reference2video`、`vidu/viduq3-mix_reference2video`、`vidu/viduq3-ad_reference2video`、`vidu/viduq3-drama_reference2video`、`vidu/viduq2-pro_reference2video`、`vidu/viduq2_reference2video` |
| 可灵 Kling | `kling/kling-v4-omni-reference-video-generation`、`kling/kling-v3-omni-video-generation` |

### 4. 首尾帧生视频（Keyframe-to-Video, kf2v / start-end2video）

- 通义万相：`wan2.2-kf2v-flash`、`wan2.1-kf2v-plus`、`wanx2.1-kf2v-plus`
- PixVerse：`pixverse/pixverse-v6-kf2v`、`pixverse/pixverse-v5.6-kf2v`、`pixverse/pixverse-c1-kf2v`
- Vidu：`vidu/viduq3-pro_start-end2video`、`vidu/viduq3-turbo_start-end2video`、`vidu/viduq2-pro_start-end2video`、`vidu/viduq2-turbo_start-end2video`

### 5. 视频编辑与风格化

- `wan2.7-videoedit`、`happyhorse-1.0-video-edit`
- `wanx2.1-vace-plus`、`wan2.1-vace-plus`（VACE 视频创作/编辑）
- `video-style-transform`（视频风格转换）
- `pixverse/pixverse-upscale`（视频超分）、`pixverse/pixverse-motioncontrol`（运动控制）

### 6. 数字人 / 口型与音频驱动

- `wan2.2-s2v`、`wan2.2-s2v-detect`（音频驱动，含检测环节）
- `wan2.2-animate-mix`、`wan2.2-animate-move`（角色动画/动作迁移）
- `videoretalk`（视频重配音/口型对齐）
- `pixverse/pixverse-lipsync`（口型同步）

### 7. 通用/多能力入口与其他

- `happywan`、`happywan-prime`、`happywan-prime-us`
- `kling/kling-v4-video-generation`、`kling/kling-v3-video-generation`、`kling/kling-v3-turbo-video-generation`
- `MiniMax/MiniMax-H3`

完整、权威的清单请以 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 索引页为准，新增模型会直接追加到该页。

## 二、命名规则与选型线索

模型名本身携带了选型所需的关键信息，可据此在不打开详情页的情况下做初筛：

| 命名片段 | 含义 |
| --- | --- |
| `t2v` / `text2video` | 文生视频，输入为 prompt |
| `i2v` / `it2v` / `img2video` | 图生视频，输入为首帧图片 + prompt |
| `r2v` / `reference2video` | 参考图/主体参考生视频 |
| `kf2v` / `start-end2video` | 首尾帧生视频，输入起始帧与结束帧 |
| `s2v` | 音频（speech）驱动视频 |
| `videoedit` / `vace` / `style-transform` | 视频编辑类任务 |
| `plus` / `max` / `pro` / `prime` | 同代中的高质量档位 |
| `turbo` / `flash` / `fast` | 同代中的低延迟/低成本档位 |
| `preview` | 预览版本，接口与效果可能变更 |
| `-us` | 地域化部署版本（如 `happywan-prime-us`） |
| `omni` | 多模态/多能力融合入口 |
| `wanx2.1-*` 与 `wan2.1-*` | 同一代模型的两套命名，见注意事项 |

> **注意**：`wanx2.1-t2v-plus` 与 `wan2.1-t2v-plus`、`wanx2.1-i2v-turbo` 与 `wan2.1-i2v-turbo`、`wanx2.1-kf2v-plus` 与 `wan2.1-kf2v-plus`、`wanx2.1-vace-plus` 与 `wan2.1-vace-plus` 在清单中成对出现。这属于历史命名（`wanx` 前缀）与新命名并存，集成时应固定使用其中一个模型 ID，不要假设两者参数完全等价，需分别核对详情页。

## 三、关键参数

索引页 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) **不提供**分辨率、时长、帧率、计费单价、限流等具体数值，这些字段分散在各模型的子页面中。选型时需要逐个确认的参数维度包括：

- **输入约束**：prompt 长度上限；输入图片/视频的格式、分辨率范围、文件大小、宽高比限制；参考图数量上限。
- **输出规格**：可选分辨率档位（如 480P/720P/1080P）、可选时长、帧率、是否带音轨。
- **生成控制**：`seed`、`prompt_extend`（提示词改写）、`negative_prompt`、镜头/运动控制类参数（不同模型差异较大）。
- **计费与配额**：按秒/按次计费、免费额度、QPS 与并发任务数上限。
- **地域与可用性**：模型是否仅在特定地域（如 `-us` 后缀）提供，是否需要开通/申请。

由于第三方模型（Kling、PixVerse、Vidu、MiniMax）与通义万相自研模型分属不同接入体系，**参数字段名和请求体结构不能跨系列复用**。

## 四、使用方式

1. **确定任务类型**：先按第一节的分类确定是 t2v / i2v / r2v / kf2v / 编辑类任务，再在该类型内挑选档位（`plus`/`pro` 优先质量，`turbo`/`flash` 优先速度与成本）。
2. **查阅模型详情页**：从索引页跳转到目标模型子页，获取该模型的 `model` 取值、请求 endpoint、请求体字段与响应结构。
3. **按异步任务模式集成**：视频生成耗时较长，通常采用「提交任务获取 `task_id` → 轮询任务状态 → 取回视频 URL」的异步流程；生成结果 URL 一般有有效期，需及时转存到自有存储。
4. **准备输入素材**：图生/参考生视频需保证图片可公网访问或按文档要求上传，并满足详情页给出的尺寸与大小约束。
5. **灰度与回退**：对 `preview` 版本和第三方模型建议做超时、失败重试与降级到同系列稳定版本的兜底逻辑。

> **注意**：上述异步调用流程为视频生成类任务的通用模式，索引页并未给出统一的 API 契约。不同供应商系列（wan / happyhorse / kling / pixverse / vidu / MiniMax）的提交与查询接口可能不同，务必以各模型详情页为准，不要按单一模板硬编码。

## 五、限制与注意事项

- **索引页不含参数**：本页所有分类为便于检索的整理结果，任何数值型约束（时长、分辨率、价格、限流）都必须回到子页面核对。
- **预览版风险**：`wan2.5-t2v-preview`、`wan2.5-i2v-preview`、`vidu/viduq4-preview_*` 为预览版本，接口和效果可能变更，不建议直接用于生产关键链路。
- **链接与展示名不一致**：清单中 `wan2.5-t2v-preview` 指向 `wan2-5-t2v.md`、`wan2.5-i2v-preview` 指向 `wan2-5-i2v.md`、`videoretalk` 指向 `acoustic-portraits-videoretalk.md`。按展示名搜索文档可能找不到页面，建议从索引页直接跳转。
- **Vidu 命名含下划线**：Vidu 系列模型 ID 形如 `vidu/viduq3-pro_img2video`，前缀与型号之间用 `/`、型号与任务之间用 `_`，与其他系列的连字符风格不同，拼写错误会直接导致模型不存在类错误。
- **第三方模型前缀**：`kling/`、`pixverse/`、`vidu/`、`MiniMax/` 前缀是模型 ID 的组成部分，调用时不可省略；注意 `MiniMax` 的大小写。
- **能力覆盖不均**：并非每个系列都提供全部任务类型（例如 Vidu 清单中未见独立的 `viduq3-pro_reference2video` 条目，而 `viduq3_reference2video`、`viduq3-turbo_reference2video` 存在），跨系列做能力对齐时需逐项确认。
- **版本迭代快**：wan 系列已覆盖 2.1 → 3.0 多个代次，旧版本可能进入下线周期，长期项目应关注模型生命周期公告并预留迁移窗口。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


