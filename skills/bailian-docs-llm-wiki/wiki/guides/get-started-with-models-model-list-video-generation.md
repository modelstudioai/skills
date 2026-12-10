# get started with models model list video generation

本页整理百炼（Model Studio）「模型列表 > 视频生成」目录下收录的全部视频生成模型，按能力类型（文生视频、图生视频、参考生视频、首尾帧、视频编辑等）与供应商归类，帮助开发者快速定位可用的 `model` 取值。原始索引页仅列出模型名称与子页链接，不含参数、计费与限流细节，具体规格需进入对应模型子页确认，参见 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md)。

## 一、模型命名与能力标识

视频生成模型 ID 中的任务后缀是选型的第一依据。以下含义为基于模型 ID 命名规律的归纳，**最终以各模型子页为准**：

| 标识 | 能力 | 典型输入 |
| --- | --- | --- |
| `t2v` / `text2video` | 文生视频 | 文本 [prompt](prompt.md) |
| `i2v` / `it2v` / `img2video` | 图生视频 | 图片（+ 文本） |
| `r2v` / `reference2video` | 参考生视频 | 参考图/主体图（+ 文本） |
| `kf2v` / `start-end2video` | 首尾帧生视频 | 首帧 + 尾帧 |
| `s2v` | 语音/音频驱动生视频 | 音频 + 图片 |
| `videoedit` / `video-edit` / `vace` | 视频编辑与重绘 | 视频 + 指令/掩码 |
| `animate-move` / `animate-mix` | 动作驱动、人物替换 | 视频 + 人物图 |
| `lipsync` / `videoretalk` | 口型对齐 | 视频 + 音频 |
| `upscale` / `motioncontrol` / `style-transform` | 超分、运动控制、风格化 | 视频/图片 |

档位后缀常见有 `turbo`、`flash`、`plus`、`pro`、`max`、`prime`，一般对应速度/质量/成本的不同权衡；`preview` 表示预览版本。

> **注意**：上述后缀语义为命名约定推断，[视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 索引页本身未给出任何能力说明或档位定义，不要据此假设分辨率、时长或价格。

## 二、通义万相（wan / wanx）系列

### 通用视频生成
- `wan3.0-video-prime`、`wan3.0-video`

### 文生视频（t2v）
`wan2.7-t2v`、`wan2.6-t2v`、`wan2.5-t2v-preview`、`wan2.2-t2v-plus`、`wan2.1-t2v-plus`、`wanx2.1-t2v-plus`、`wan2.1-t2v-turbo`、`wanx2.1-t2v-turbo`

### 图生视频（i2v）
`wan2.7-i2v`、`wan2.6-i2v`、`wan2.6-i2v-flash`、`wan2.5-i2v-preview`、`wan2.2-i2v-plus`、`wan2.2-i2v-flash`、`wan2.1-i2v-plus`、`wanx2.1-i2v-plus`、`wan2.1-i2v-turbo`、`wanx2.1-i2v-turbo`

### 参考生视频（r2v）
`wan2.7-r2v`、`wan2.6-r2v`、`wan2.6-r2v-flash`

### 首尾帧（kf2v）
`wan2.2-kf2v-flash`、`wan2.1-kf2v-plus`、`wanx2.1-kf2v-plus`

### 音频驱动（s2v）
`wan2.2-s2v`、`wan2.2-s2v-detect`（`-detect` 通常用于输入素材的前置校验，需与主模型配合使用，具体调用关系见子页）

### 编辑与驱动
`wan2.7-videoedit`、`wan2.1-vace-plus`、`wanx2.1-vace-plus`、`wan2.2-animate-move`、`wan2.2-animate-mix`

> **注意**：`wanx2.1-*` 与 `wan2.1-*` 在索引中成对出现（t2v-plus/turbo、i2v-plus/turbo、kf2v-plus、vace-plus）。索引未说明二者是别名、不同地域部署还是新旧版本，也未标注下线时间。新项目建议优先选用不带 `x` 的 `wan2.x`/`wan3.0` 系列，并在子页确认 `wanx` 版本的可用状态。

## 三、happy 系列

- 通用：`happywan`、`happywan-prime`、`happywan-prime-us`
- 文生视频：`happyhorse-1.1-t2v`、`happyhorse-1.0-t2v`
- 图生视频：`happyhorse-1.1-i2v`、`happyhorse-1.0-i2v`
- 参考生视频：`happyhorse-1.1-r2v`、`happyhorse-1.0-r2v`
- 视频编辑：`happyhorse-1.0-video-edit`

> **注意**：`happywan-prime-us` 的 `-us` 后缀提示可能存在地域/接入点差异（如海外站点），调用前需确认 endpoint 与 API Key 所属地域是否匹配，避免跨地域调用失败。

## 四、第三方模型

第三方模型 ID 带供应商命名空间前缀，调用时须完整传入（含 `/`）。

### kling（可灵）
`kling/kling-v4-video-generation`、`kling/kling-v4-omni-reference-video-generation`、`kling/kling-v3-video-generation`、`kling/kling-v3-turbo-video-generation`、`kling/kling-v3-omni-video-generation`

### pixverse
- v6：`pixverse/pixverse-v6-t2v`、`pixverse/pixverse-v6-it2v`、`pixverse/pixverse-v6-kf2v`、`pixverse/pixverse-v6-r2v`、`pixverse/pixverse-v6-r2v-omni`、`pixverse/pixverse-v6-max-t2v`、`pixverse/pixverse-v6-max-it2v`
- v5.6：`pixverse/pixverse-v5.6-t2v`、`pixverse/pixverse-v5.6-it2v`、`pixverse/pixverse-v5.6-kf2v`、`pixverse/pixverse-v5.6-r2v`
- c1：`pixverse/pixverse-c1-t2v`、`pixverse/pixverse-c1-it2v`、`pixverse/pixverse-c1-kf2v`、`pixverse/pixverse-c1-r2v`
- 工具类：`pixverse/pixverse-lipsync`、`pixverse/pixverse-motioncontrol`、`pixverse/pixverse-upscale`

### vidu
命名格式为 `vidu/<版本档位>_<任务>`，注意分隔符是下划线：

| 版本/档位 | 支持任务 |
| --- | --- |
| `viduq4-preview` | `img2video`、`reference2video` |
| `viduq3-pro` | `text2video`、`img2video`、`reference2video`、`start-end2video` |
| `viduq3-pro-fast` | `img2video` |
| `viduq3-turbo` | `text2video`、`img2video`、`reference2video`、`start-end2video` |
| `viduq3` | `reference2video` |
| `viduq3-ad` / `viduq3-drama` / `viduq3-mix` | `reference2video`（场景化模板） |
| `viduq2-pro` | `img2video`、`reference2video`、`start-end2video` |
| `viduq2-pro-fast` | `img2video` |
| `viduq2-turbo` | `img2video`、`start-end2video` |
| `viduq2` | `text2video`、`reference2video` |

### 其他
- `MiniMax/MiniMax-H3`
- `video-style-transform`（视频风格转换）
- `videoretalk`（口型/数字人重演，子页文件名为 `acoustic-portraits-videoretalk`）

完整清单以 [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) 为准。

## 五、使用方式

1. **按输入形态选任务类型**：只有文本 → `t2v`/`text2video`；有单图 → `i2v`；有多张主体参考图 → `r2v`；需要指定起止画面 → `kf2v`/`start-end2video`；已有视频要改 → `videoedit`/`vace`/`lipsync`/`upscale`。
2. **按档位选性价比**：同一代模型内先试 `flash`/`turbo` 验证 [prompt](prompt.md) 与构图，再切换 `plus`/`pro`/`max`/`prime` 出片。
3. **进入模型子页取参数**：`model` 字符串、请求体字段（如 `prompt`、`img_url`、`ref_images_url`、`first_frame_url`/`last_frame_url`、`audio_url`）、分辨率与时长枚举、是否支持音频输出、计费单价与并发限制，均只在子页给出。
4. **异步任务模式**：视频生成一般为「提交任务 → 获取 `task_id` → 轮询任务状态 → 下载结果 URL」的异步流程；结果 URL 通常有有效期，需及时转存。具体接口路径、请求头（如异步开关）与轮询字段以所选模型子页为准。

> **注意**：本页依据的索引文档不包含任何 API 示例、参数表或限流说明，上述第 4 步为通用调用模式描述，不能替代具体模型的接口文档。

## 六、限制与注意事项

- **索引非规格说明**：模型出现在列表中不代表在所有地域/账号下均已开放，实际可用性以控制台模型广场与子页说明为准。
- **预览版风险**：`wan2.5-t2v-preview`、`wan2.5-i2v-preview`、`vidu/viduq4-preview_*` 为预览版本，参数与效果可能变更或下线，不建议用于生产链路。
- **多版本并存**：同一能力存在 1.0/1.1、2.1/2.2/2.5/2.6/2.7/3.0 多代模型，参数并不通用；升级版本号时必须重新核对请求体字段与分辨率/时长枚举。
- **第三方模型差异**：`kling/`、`pixverse/`、`vidu/`、`MiniMax/` 前缀模型的参数命名、计费与配额独立于通义系列，不能直接复用万相的请求体。
- **配套模型依赖**：`wan2.2-s2v-detect` 一类的校验模型通常不能单独产出视频，需与主模型串联调用。
- **素材合规与格式**：图片/音频/视频输入的尺寸、时长、格式与内容安全校验要求由各模型子页规定，超限会直接返回参数错误。

## 来源文档

- [视频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-video-generation)


