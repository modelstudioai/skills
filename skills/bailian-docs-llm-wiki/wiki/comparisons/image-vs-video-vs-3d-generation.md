# 视觉生成能力对比：图像生成、视频生成与 3D 生成

百炼平台目前提供三条相对独立的视觉生成产品线：**图像生成**（2D 静态画面）、**视频生成**（时序画面与人物驱动）、**3D 生成**（可编辑的三维资产）。三者都能"从一句话生成视觉内容"，但在输入约束、调用协议、地域可用性、任务编排方式和产物形态上差异很大：图像生成部分模型可同步返回，视频与 3D 则几乎全部是异步任务；图像生成模型来源最杂（自研 + 第三方 + 垂直创意工具），3D 生成则只有 Tripo 一家但链路最长。

本页面向需要在业务中做技术选型的开发者，横向对比三类能力的关键维度，给出场景建议与常见踩坑点，帮助你在"该用哪条产品线、选哪个模型、怎么组织调用链"上快速决策。单条产品线的完整模型清单与参数细节，请分别参见 图像生成（api/image-generation.md）、视频生成 API（api/video-generation-api.md）、3D 生成（api/3d-generation.md）。

---

## 一、总览对比

| 维度 | 图像生成 | 视频生成 | 3D 生成 |
| --- | --- | --- | --- |
| 核心产物 | 静态图片（含组图、长图、透明底图） | 视频文件（含数字人、超清视频） | 3D 网格模型 / Gaussian Splat |
| 模型来源 | 通义千问 Qwen-Image、通义万相 Wan、Z-Image、可灵 Kling、Vidu、创意工具 | 万相 Wan、HappyWan、HappyHorse、PixVerse、Kling、Vidu、MiniMax | 仅 Tripo 系列 |
| 能力广度 | T2I、I2I/编辑、多图参考、组图、长图、垂直创意工具 | T2V、I2V（首帧/尾帧/首尾帧）、参考生视频、编辑/延长、数字人、动作迁移、口型替换、风格重绘、超清 | 生成 → 后处理（贴图/分割/补全/重拓扑/格式转换）→ 动画（绑骨/重定向） |
| 调用协议 | **同步 / 异步混合**，按模型区分；千问支持 OpenAI 兼容协议或 DashScope 协议 | **全异步**（仅 `wan2.2-s2v-detect` 为同步检测接口） | **全异步**，无同步选项 |
| 任务编排 | 单次请求为主，组图/多图参考在单任务内完成 | 单任务为主，可通过"视频延长/续写"接续 | **多任务串联**，用 `task_id` 作为下游输入 |
| 地域可用性 | 按模型差异大；`wanx-v1`、Vidu 仅北京 | 已文档化：北京、新加坡、东京、法兰克福、弗吉尼亚、中国香港；第三方模型仅北京 | **全部接口仅华北2（北京）** |
| 第三方模型开通 | Kling、Vidu 需在控制台单独开通 | PixVerse / Kling / Vidu / MiniMax 需单独开通并确认授权 | Tripo 需在模型市场开通并确认授权 |
| 输出格式 | 多为 PNG；Vidu 部分模型支持 PNG/JPEG/WebP 与透明背景；千问 2.1 可自动输出透明通道 | 视频文件（结果以下载 URL 返回） | GLB/GLTF、USDZ、FBX、OBJ、STL、3MF；Splat 为 `.splat` |
| 典型耗时量级 | 秒级～分钟级（Kling 长图约 2–5 分钟） | 分钟级，需轮询 | 分钟级，完整链路需多次任务累加 |
| 主要成本变量 | 出图张数、分辨率档位（1K/2K/4K/8K）、模型档位（pro/turbo/flash） | 视频时长、分辨率、模型档位、超清/延长等附加步骤 | 面数（`geometry_quality`/`face_limit`）、贴图质量（最高 8K）、后处理与动画步骤数 |

> **计费说明**：三条产品线的总览文档均未给出统一价目表，图像生成文档明确提示"各模型计费方式差异较大，调用前需按模型文档确认"。请以控制台模型详情页与对应 API 参考为准。已知的确定性信息：`wanx-x-painting`（局部重绘）**仅免费体验**；第三方模型需先开通授权才可用。上表"主要成本变量"为影响用量的参数维度，不代表具体计价公式。

---

## 二、输入与输出约束对比

| 维度 | 图像生成 | 视频生成 | 3D 生成 |
| --- | --- | --- | --- |
| 文本输入 | 提示词；Kling 长图用 `<<<image_1>>>`、`<<<image_2>>>` 显式引用参考图 | 提示词；部分模型支持多模态参考（图/视频/音频） | `prompt` 最长 **1024 字符**（中英文均按 1 字符计） |
| 图像输入 | 单图编辑、多图融合；千问 2.1 系列 I2I 最多 **10 张**参考图；Kling 长图电商场景需 1–3 张商品图 | 首帧 / 尾帧 / 首尾帧；参考生视频支持多参考图 | `image` 单图，或 `images` **固定长度 4**，顺序为前、左、后、右 |
| 输入互斥关系 | 按接口区分 T2I / I2I 能力 | 按模型能力矩阵区分（并非所有模型都支持尾帧） | `prompt` / `image` / `images` **三者互斥** |
| 非文件型输入 | — | 视频续写以已有视频为输入 | 后处理接受 `original_model_task_id` 或 `model_url`；格式转换**仅**接受 `original_model_task_id` |
| 尺寸约束 | 千问：总像素 `512*512`~`2048*2048`；万相 2.6/2.5 T2I：总像素 [1280×1280, 1440×1440]、宽高比 [1:4, 4:1]；万相 2.2 及以下：宽高均在 [512, 1440]；Z-Image：总像素 [512×512, 2048×2048] | 按模型档位（分辨率/时长），以各 API 参考为准 | 面数上限：H3.1 `standard` ≤150 万面、`ultra` ≤200 万面；P1.0 最高 2 万面 |
| 单次产出数量 | 千问 2.0 系列 1–6 张；Z-Image **固定 1 张**；Kling 单图 `n`=1–9、组图 `series_amount`=2–10 或 `auto`；Vidu i2.5 系列 1–10 张，其余多为固定 1 张 | 单任务产出视频 | 单任务产出模型；动画重定向单次最多 **5 个**预设动画 |
| 素材硬限制 | Kling 长图参考图：JPG/JPEG/PNG、≤30 MB、宽高 ≥300 px、宽高比 2:5–5:2 | 数字人链路需先过 `wan2.2-s2v-detect` 合规检测 | Splat 输入：PNG/JPEG/WebP、≤20 MB、建议 ≥256×256，主体清晰背景干净 |

---

## 三、API 端点与调用方式对比

| 维度 | 图像生成 | 视频生成 | 3D 生成 |
| --- | --- | --- | --- |
| 端点组织方式 | 按模型/能力拆分多个接口，千问另提供 OpenAI 兼容协议入口 | 按能力分 3 条路径 | **全部能力共用 1 条路径**，靠 `model` 字段区分 |
| 主要路径 | 见各模型 API 参考（千问、万相、Z-Image、Kling、Vidu、创意工具分册） | `POST /api/v1/services/aigc/video-generation/video-synthesis`（主流生成）<br>`POST /api/v1/services/aigc/image2video/video-synthesis`（首尾帧 2.2、animate-move/mix、s2v、videoretalk）<br>`POST /api/v1/services/aigc/image2video/face-detect`（同步检测） | `POST /api/v1/services/aigc/video-generation/3d-generation` |
| 域名 | 按模型文档确认 | 业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com`；HappyWan **仅**支持专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 异步请求头 | 异步模型需要 | `X-DashScope-Async: enable`（必需） | `X-DashScope-Async: enable`（必需） |
| 缺失异步头后果 | 视模型而定 | 报 `current user api does not support synchronous calls` | 报 `current user api does not support synchronous calls` |
| SDK 支持 | 千问支持 OpenAI 兼容协议，可直接复用 OpenAI SDK | 部分模型（万相 2.7、Vidu 文生、PixVerse 文生/图生等）支持 DashScope SDK，**多数仅 HTTP** | 文档以 HTTP/curl 为主 |
| 结果获取 | 同步模型直接返回；异步模型轮询 | 创建任务拿 `output.task_id` → 轮询 | 创建任务拿 `output.task_id` → 轮询 |
| 任务状态枚举 | 异步模型同 DashScope 任务体系 | `PENDING`/`RUNNING`/`SUCCEEDED`/`FAILED`/`CANCELED`/`UNKNOWN` | 同左，失败返回 `code`/`message`，`request_id` 用于排查 |

**共性前置条件**：模型、Endpoint URL、API Key **必须属于同一地域**，跨地域调用会鉴权失败或报错；API Key 建议配置到环境变量 `DASHSCOPE_API_KEY`。

```bash
export DASHSCOPE_API_KEY="YOUR_API_KEY"      # macOS/Linux
$env:DASHSCOPE_API_KEY="YOUR_API_KEY"        # Windows PowerShell
```

---

## 四、模型选择速查

### 图像生成

| 需求 | 推荐 | 理由 |
| --- | --- | --- |
| 一个接口同时做 T2I + I2I | `qwen-image-3.0-pro` / `qwen-image-3.0` | 同模型双能力，3.0 可不指定 `size` 由模型推荐分辨率 |
| 多参考图编辑 / 透明底输出 | `qwen-image-2.1-pro` / `qwen-image-2.1-turbo` | 最多 10 张参考图，可自动输出透明通道；turbo 性价比首选 |
| 4K 文生图 | `wan2.7-image-pro`（非组图） | 明确支持 4K |
| 纯文生图（万相体系） | `wan2.6-t2i` / `wan2.5-t2i-preview` | 官方明确：纯文生图**不要**用 `wan2.6-image` |
| 低成本快速出图 | `z-image-turbo`、`wan2.2-t2i-flash` | 轻量、出图快，Z-Image 支持中英文字渲染但固定 1 张 |
| 电商详情页 / 网页长图 | `kling/kling-v4-long-image-generation` | 一次任务返回一张完整长图，`skill=ecommerce`/`webpage` |
| 海报 / 信息图 / 文字渲染 | Vidu `image-pro`、`viduq3-fast` 等 | 擅长中英文字渲染，1K/2K/4K |
| 传统图像加工（扩图、超分、去水印、上色、线稿生图） | 万相通用图像编辑 2.1、`wanx-sketch-to-image-lite` | 垂直能力，无需自己写 prompt 工程 |

### 视频生成

| 需求 | 推荐 |
| --- | --- |
| 一个模型覆盖尽可能多的能力 | HappyWan、万相 3.0（All-in-One） |
| 多模态参考（图 + 视频 + 音频）、指令编辑 / 视频迁移 | 万相 2.7 |
| 数字人 / 口型 / 动作迁移 | `wan2.2-s2v`（+ detect）、`videoretalk`、`wan2.2-animate-move` / `mix` |
| 风格化重绘 | `video-style-transform`（8 种预设风格） |
| 4K 超清、动作模仿 | PixVerse |
| 官方主体库 / 音色库、关键帧控制 | Kling v3/v4 系列 |

### 3D 生成

| 需求 | 推荐 |
| --- | --- |
| 高精度可编辑资产 | `Tripo/Tripo-H3.1`（`geometry_quality=ultra` 最高 200 万面） |
| 快速预览、轻量资产 | `Tripo/Tripo-P1.0`（最高 2 万面，速度更快） |
| 实时渲染 / 真实感重建 | `Tripo/Tripo-ImageToSplat` |
| 游戏 / 引擎导入 | Retopology（减面、可四边面）→ ConvertFormat（GLTF/USDZ/FBX/OBJ/STL/3MF） |
| 可动角色 | RigCheck → AutoRig → AnimationRetarget |

---

## 五、适用场景建议

### 优先选图像生成

- **电商与营销素材**：商品图美化、模特图、海报 banner、详情页长图。图像生成是唯一提供"长图"这类成品形态的产品线（Kling 长图），且有大量垂直创意工具 API。
- **需要透明通道 / 可叠加图层**：千问 2.1 系列、Vidu i2.5 系列支持透明背景，适合做后续合成。
- **强交互、低延迟场景**：图像生成中部分模型支持同步调用，是唯一能做"点击即出图"的产品线；视频与 3D 必须走异步轮询。
- **批量 A/B 素材**：支持单次多张（千问 2.0 最多 6 张、Kling 最多 9 张、Vidu i2.5 最多 10 张）与组图一致性，适合一次生成多套方案。

### 优先选视频生成

- **短视频 / 广告片 / 社媒内容**：文生视频、图生视频，配合首尾帧控制镜头起止。
- **已有静态素材要"动起来"**：把图像生成的产物作为首帧输入，是成本最低的图→视频路径。
- **人物驱动类刚需**：数字人口播、口型替换（多语言配音）、动作迁移、视频换人——这些能力只在视频产品线提供。
- **画质补救与风格统一**：视频超清（PixVerse 4K）、视频风格重绘。
- **不适合**：需要逐帧精确控制、长片剪辑、实时流式输出的场景；异步 + 分钟级耗时决定它更适合离线批处理。

### 优先选 3D 生成

- **资产要进入引擎 / 编辑器**：需要网格、UV、贴图、骨骼的场合，图像和视频都无法替代。
- **多视角一致性刚需**：3D 资产天然可从任意角度渲染，比"生成多张图强行保持一致"更可靠。
- **3D 打印 / 工业展示**：ConvertFormat 支持 STL/3MF；USDZ 适合 AR 预览。
- **实时渲染与场景重建**：Gaussian Splat 路线（`ImageToSplat`）。
- **可动角色批量生产**：绑骨 + 预设动画重定向，单次最多 5 个动画。
- **不适合**：只要一张好看的图或一段视频——用 3D 绕一圈成本更高、链路更长，且仅北京地域可用。

### 跨产品线组合流水线

| 目标 | 推荐链路 |
| --- | --- |
| 商品静态图 → 短视频广告 | 图像生成（商品图/场景图）→ 视频生成（图生视频，首帧）→ 可选超清 |
| 概念图 → 可交互 3D 展示 | 图像生成（多角度概念图）→ 3D 生成（`images` 四视角）→ 贴图 → 格式转换 |
| 单张实物照 → AR 预览 | 3D 生成（`image` 单图）→ Texture → ConvertFormat（USDZ） |
| 角色立绘 → 可动角色 | 图像生成（立绘）→ Tripo 生成 → RigCheck → AutoRig → AnimationRetarget |
| 数字人多语言口播 | 图像生成（人像）→ `wan2.2-s2v-detect` → `wan2.2-s2v` → `videoretalk` |

> 组合时注意：3D 的 `images` 数组顺序固定为**前、左、后、右**，前视角必填、有效图 2–4 张、缺省视角传 `{}`。用图像生成批量出多视角图时，务必按此顺序组装，否则几何会错乱。

---

## 六、面向开发者的选型参考

### 决策路径

1. **产物形态是什么？** 静态图 → 图像生成；时序画面 → 视频生成；可编辑三维资产 → 3D 生成。这一步基本不可跨线替代。
2. **能否接受异步？** 需要请求内同步拿结果 → 只能落在图像生成中支持同步的模型（如千问 OpenAI 兼容协议）。视频/3D 必须设计任务表 + 轮询/回调。
3. **地域是否受限？** 业务在海外或必须非北京地域 → 3D 生成直接排除；视频只能选万相/HappyWan/HappyHorse 等自研模型（第三方仅北京）；图像需逐模型确认（Vidu、`wanx-v1` 仅北京）。
4. **是否愿意开通第三方模型？** 不想走开通授权流程 → 优先自研（千问、万相、Z-Image、HappyWan、HappyHorse）；3D 无自研替代，必须开通 Tripo。
5. **精度 vs 成本 vs 延迟？** 图像看 pro/turbo/flash 档位与分辨率；视频看时长与分辨率；3D 看 H3.1 vs P1.0、`geometry_quality`、`texture_quality`。
6. **是否需要多步链路？** 需要 → 3D 天然支持 `task_id` 串联，务必落库保存每一步 `task_id`；视频用延长/续写；图像用组图/多图参考在单任务内解决。

### 工程实现要点

| 关注点 | 建议 |
| --- | --- |
| 统一抽象层 | 三条线的请求体都是 `model` + `input` + `parameters` 结构，可抽象统一的"提交任务 / 查询任务"接口；图像同步模型单独走一条分支 |
| 任务状态机 | 视频与 3D 共用 `PENDING`/`RUNNING`/`SUCCEEDED`/`FAILED`/`CANCELED`/`UNKNOWN` 枚举，可复用同一套轮询与退避逻辑 |
| 幂等与重试 | 失败返回 `code`/`message`，务必记录 `request_id`；3D 后处理依赖上游 `task_id`，重试时不要重复创建上游生成任务 |
| 域名统一 | 新接入统一使用业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com`，`{WorkspaceId}` 在控制台业务空间详情页查看 |
| 结果持久化 | 产物均为 URL 形式返回，应及时转存到自有存储，不要长期依赖临时链接 |
| 参数校验前置 | 尺寸/张数/面数约束在客户端先校验，避免无效任务消耗额度 |

### 高频踩坑清单

- **地域错配**：模型、Endpoint、API Key 三者地域必须一致，否则鉴权失败。
- **漏传异步头**：视频与 3D 缺 `X-DashScope-Async: enable` 会直接报 `current user api does not support synchronous calls`。
- **域名文档不一致**：HappyWan 明确仅支持专属域名；万相/HappyHorse 称旧域名"仍可正常使用"；而 VideoRetalk、数字人概览、视频风格重绘的示例仍用 `dashscope.aliyuncs.com`。**新接入统一走专属域名**最稳妥。
- **图像模型别名指向不确定快照**：`qwen-image-2.0-pro` 文档标注与 `2026-04-22` 快照能力相同，但列表另有 `2026-06-22` 快照。新项目直接用 3.0 / 2.1 系列，避免依赖别名。
- **纯文生图误用编辑模型**：万相体系纯文生图请用 `wan2.6-t2i`，不要用 `wan2.6-image`。
- **万相版本迁移尺寸不兼容**：2.5 及以上支持长条形（如 768×2700），2.2 及以下单边上限约 1400/1440，迁移必须重新校验尺寸。
- **3D 贴图参数组合**：`pbr=true` 会强制 `texture=true` 并返回 `pbr_model_url`；要无贴图模型必须**同时**置 `texture=false` 且 `pbr=false`，结果才是 `base_model_url`。
- **3D `quad=true` 强制 FBX**：仅 H3.1 生效，未设 `face_limit` 时默认 10,000 面，可能与你期望的 GLB 输出冲突。
- **3D 输入来源限制**：`MeshCompletion` 仅接受分割任务的 `task_id`/`seg_task_id`；`ConvertFormat` 仅接受 `original_model_task_id`，不能用 `model_url`。
- **固定张数模型**：`z-image-turbo` 固定输出 1 张，Vidu 多数模型固定 1 张 PNG，别按"批量出图"设计接口。
- **仅免费体验的能力不要上生产**：`wanx-x-painting` 标注仅免费体验。

---

## 七、一句话总结

- **图像生成**：模型最多、协议最灵活（含同步）、地域覆盖最广，是所有视觉链路的**起点与素材层**。
- **视频生成**：能力矩阵最宽（生成 + 编辑 + 人物驱动），全异步、地域与开通限制最多，适合**离线批量内容生产**。
- **3D 生成**：模型单一但链路最完整（生成→后处理→动画），仅北京、全异步、`task_id` 串联，适合**资产生产而非内容生产**。

## 相关文档

- 图像生成（api/image-generation.md）
- 视频生成 API（api/video-generation-api.md）
- 3D 生成（api/3d-generation.md）

## 被对比主题页

- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)


