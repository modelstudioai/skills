# get started with models model list image generation

百炼平台的图像生成类目下汇集了通义千问 Qwen-Image 系列、万相 Wan/WanX 系列、图像翻译模型、若干垂类图像处理模型，以及可灵（Kling）、Vidu 等第三方模型。它们统一通过百炼 API Key 调用，但在能力（文生图 / 图像编辑 / 多图参考）、部署地域、计费方式和限流上差异较大。本页汇总选型所需的关键信息，具体请求参数请以各模型的 API 参考为准。

## 一、模型分类与选型

完整清单见 [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md)。按用途可分为五类。

### 1. Qwen-Image 系列（生成 + 编辑一体化）

| 模型 | 定位 | 关键特性 |
| --- | --- | --- |
| `qwen-image-3.0-pro` | 旗舰 | 最大 4.5k token 输入；图中图密集排版（报纸、分镜、菜单、试卷）；10px 小字渲染；12 国语言原生渲染 |
| `qwen-image-3.0` | 主力/批量 | 同为 4.5k token 输入与 10px 小字渲染，成本更优，适合海报、网页、界面批量产出 |
| `qwen-image-2.1-pro` | 生成+编辑统一 | 7B 参数（32 层单流 DiT）；原生 RGBA 透明图生成与编辑、主体提取；最多 10 张参考图；圆形/手绘标注/独立蒙版局部编辑 |
| `qwen-image-2.1-turbo` | 性价比 | 能力与 2.1-pro 同源，轻量高速 |
| `qwen-image-2.0-pro` / `qwen-image-2.0` | 上一代 | 1k token 指令；文字渲染与写实质感；pro 为满血版，无后缀为加速版 |

`qwen-image-3.0-pro` 与 `qwen-image-3.0` 在华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚）六地域均支持 Image+Text 输入、负向提示词与提示词改写，详见 [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md)。

### 2. 万相 Wan / WanX 系列

| 模型 | 能力 |
| --- | --- |
| `wan2.7-image-pro` / `wan2.7-image` | 文生图、文生组图、图生组图、图像编辑、多图参考、交互式编辑 |
| `wan2.6-image` | 图文一体化推理生成、多图创意融合、美学迁移、镜头光影控制 |
| `wan2.6-t2i` | 纯文生图，长文本生图、艺术风格控制、历史文化 IP |
| `wan2.5-t2i-preview` / `wan2.5-i2i-preview` | 分别为文生图与图像编辑；擅长中英文及小语种文字、结构化长文本与图表 |
| `wan2.2-t2i-plus` / `wan2.2-t2i-flash` | 最大 200 万像素，plus 重细节、flash 重速度 |
| `wanx2.1-t2i-plus` / `wanx2.1-t2i-turbo`、`wan2.1-t2i-plus` / `wan2.1-t2i-turbo` | 2.1 代文生图，最大 200 万像素，支持智能提示词改写 |
| `wanx2.1-imageedit` | 预设编辑任务 + 指令式编辑：风格化、线稿生图、局部重绘、参考图生成、外扩、超分 |
| `wanx2.0-t2i-turbo`、`wanx-v1` | 早期文生图，多种绘画风格 |

> **注意**：`wan2.1-t2i-plus/turbo` 与 `wanx2.1-t2i-plus/turbo` 是两组不同的模型 ID。前者文档为英文且仅列出新加坡（国际）地域，后者仅列出华北2（北京）。调用前需确认目标地域实际可用的模型 ID，不要混用。

### 3. 图像翻译

`qwen-mt-image` 与 `qwen-mt-image-2.0`：支持中、英、日等 11 种语言的图片翻译，保留原排版，支持术语定义、敏感词过滤、商品主体检测。仅部署于华北2（北京），可先在控制台 Playground 体验。参见 [qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md)。

### 4. 垂类与工具型模型（均仅华北2-北京）

- 电商/设计：`wanx-poster-generation-v1`（创意海报）、`virtualmodel-v2` 与 `wanx-virtualmodel`（虚拟模特）、`shoemodel-v1`（鞋靴 AI 试穿）
- 编辑工具：`image-erase-completion`（按 mask 擦除补全，**不支持 [prompt](prompt.md) 指定消除对象**）、`wanx-x-painting`（局部重绘）、`wanx-sketch-to-image-lite`（涂鸦作画，5 种风格）、`wanx-style-repaint-v1`（人像风格重绘）
- 视觉辅助：`image-instance-segmentation`（人物实例分割，输出像素级 mask）、`facechain-facedetect`（FaceChain 微调前的人脸合规检测）
- 高效开源：`z-image-turbo`（6B 参数、8 步推理，区分"标准"与"思考"两档计费）

### 5. 第三方模型

| 模型 | 供应商 | 说明 |
| --- | --- | --- |
| `kling/kling-v4-image-generation` | 可灵 AI | 文生图、参考图生图、组图、官方多图主体参考；按积分计费 |
| `kling/kling-v4-long-image-generation` | 可灵 AI | 电商详情页/网页设计长图；按积分计费 |
| `kling/kling-v3-image-generation` | 可灵 AI | 最多 10 张参考图，锁定主体/元素/色调；1K、2K 同价 |
| `kling/kling-v3-omni-image-generation` | 可灵 AI | 系列组图、2K/4K 直出，适合分镜与概念图 |
| `vidu/vidu-image-pro_reference2image`、`vidu-image-lite_...`、`vidu-image_...` | Vidu | 0–14 张参考图，文字与 UI/图表像素级还原 |
| `vidu/viduq2-pro/fast`、`viduq3-fast`、`viduq3.1-fast_reference2image` | Vidu | 同系列不同质量/成本档位 |
| `vidu/vidu-i2.5-fos/solis_reference2image` | Vidu | 自定义尺寸、一次多图、多输出格式与透明背景；按 Token 换算积分计费 |

## 二、关键参数与能力维度

- **输入/输出模态**：Qwen-Image 系列明确标注输入 `Text + Image`、输出 `Image`；多数万相与第三方模型文档未列出模态表，需查对应 API 参考。
- **负向提示词（negative [prompt](prompt.md)）**：`qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.0-pro`、`qwen-image-2.0` 支持；`qwen-image-2.1-pro`、`qwen-image-2.1-turbo` **不支持**。
- **提示词改写（智能扩写）**：Qwen-Image 全系与万相 2.x 文生图均支持。
- **参考图数量上限**：Qwen-Image 2.1 系列最多 10 张；`kling-v3-image-generation` 最多 10 张；Vidu 参考生图系列 0–14 张。
- **分辨率**：万相 2.0/2.1/2.2 文生图最大 200 万像素；Kling/Vidu 按 1K/2K/4K（部分为 1080P）分档计费。
- **上下文长度**：图像生成模型的"最大输入/输出长度、上下文长度"在文档中普遍为 `—`，实际约束以提示词 token 上限（如 3.0 系列 4.5k、2.0 系列 1k）表述。

> **注意**：`qwen-image-2.1-pro` 与 `qwen-image-2.1-turbo` 仅在华北2（北京）的能力表中显式写明"负向提示词：不支持"，其他地域表格未列该项。跨地域调用时不要假设行为一致，建议以北京地域的声明为准并在目标地域实测。

## 三、计费与限流（华北2-北京，原价）

| 模型 | 单价 | RPM |
| --- | --- | --- |
| `qwen-image-2.0-pro` | 0.5 元/张 | 2 |
| `qwen-image-2.0` | 0.2 元/张 | 120 |
| `qwen-image-2.1-turbo` | 0.1 元/张 | — |
| `wan2.7-image-pro` | 0.5 元/张 | 300 |
| `wan2.7-image` | 0.2 元/张 | 300 |
| `wan2.6-image` / `wan2.6-t2i` | 0.2 元/张 | 300 / 60 |
| `wan2.5-t2i-preview` / `wan2.5-i2i-preview` | 0.2 元/张 | 300 |
| `wan2.2-t2i-plus` / `wan2.2-t2i-flash` | 0.2 / 0.14 元/张 | 120 |
| `wanx2.1-t2i-plus` / `-turbo` / `wanx2.1-imageedit` | 0.2 / 0.14 / 0.14 元/张 | 120 |
| `wanx2.0-t2i-turbo` | 0.04 元/张 | 120 |
| `wanx-v1` | 0.16 元/张 | 120（TPM 3,000） |
| `z-image-turbo` | 标准 0.1 / 思考 0.2 元/张 | 120 |
| `qwen-mt-image` / `qwen-mt-image-2.0` | 0.003 / 0.004 元/张 | 60 |
| `kling-v3-image-generation` | 1K/2K 均 0.2 元/张 | 300 |
| `kling-v3-omni-image-generation` | 1K/2K 0.2、4K 0.4 元/张 | 300 |
| `kling-v4-image-generation` / `-long-image` | 0.025 元/积分 | 300，并发 10（共享） |
| `vidu/viduq3.1-fast_reference2image` | 1K 0.25 / 2K 0.34375 / 4K 0.71875 元/张 | 300，并发 5（共享） |
| `vidu/vidu-i2.5-fos/solis_reference2image` | 0.03125 元/积分 | 300，并发 5（共享） |

国际地域价格普遍高于北京（例如 `wan2.7-image-pro` 新加坡 0.562065 元/张）。`wanx-poster-generation-v1`、`wanx-x-painting`、`virtualmodel-v2`、`wanx-virtualmodel`、`shoemodel-v1`、`image-erase-completion`、`image-instance-segmentation`、`facechain-facedetect` 标注"暂无公开定价信息"，需通过控制台确认。

> **注意**：同一模型在不同地域的 RPM 可能不同。例如 `wan2.6-t2i` 北京/法兰克福为 60，新加坡为 300，美国（弗吉尼亚）为 6000（TPM 60,000,000）；`wan2.6-image` 美国（弗吉尼亚）同为 6000。做容量规划时必须按实际调用地域取值。

## 四、使用方式

1. 开通百炼并获取 API Key，在控制台模型广场确认目标模型在所选地域已上线。
2. 图像生成多为**异步任务**：提交任务获取 task_id，再轮询任务结果；第三方模型还需关注"同时处理中任务数量（并发数）"限制。
3. 按模型选择对应 API 参考。例如可灵系列分别参见其图像生成与长图生成 API 参考（见 [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md) 的"调用方式"章节）。
4. 图像翻译可先用控制台 Playground 验证效果再写代码。
5. 需要固定行为时锁定快照版本，例如 `qwen-image-2.0-2026-03-03`；不带日期的模型名会随版本更新而变化。

## 五、限制与注意事项

- **并发共享**：Vidu 参考生图系列（`vidu-image-pro`、`vidu-image-lite`、`vidu-image`、`viduq3-fast`、`viduq2-pro`、`viduq2-fast`、`viduq3.1-fast`）在同一 API Key 下**共享 5 个并发**，运行中任务总数不得超过 5；可灵 v4 图像/长图共享 10 个并发。批量调度时需做全局限流而非按模型独立计数。
- **极低 RPM 模型**：`qwen-image-2.0-pro` 的 RPM 仅为 2，不适合线上高并发场景，批量任务请改用 turbo/加速版或申请提额。
- **RGBA 分层**：`qwen-image-2.1-pro` 支持透明图生成与主体提取，但**不支持一次请求拆出多个独立可叠加的 RGBA 图层**，需按对象逐次提取。
- **擦除能力边界**：`image-erase-completion` 只接受 mask 指定区域，不接受 [prompt](prompt.md) 描述要擦除的对象。
- **地域覆盖不齐**：多数垂类模型与 `qwen-mt-image` 系列仅在华北2（北京）提供；Qwen-Image 3.0 系列覆盖六地域，万相各版本覆盖地域互不相同。
- **价格为原价**：文档价格不含限时优惠，实际以控制台与账单为准；积分类模型（Kling v4、Vidu i2.5）需先按计费规则换算积分再估价。

> **注意**：`qwen-image-2.0-pro` 正文称"功能等同于快照模型 qwen-image-2.0-pro-2026-04-22"，但同页"快照版本"章节列出的是 `qwen-image-2.0-pro-2026-06-22`，两者不一致，疑为文档未同步更新。需要版本确定性时，请显式指定控制台实际可用的快照 ID。

> **注意**：模型总览页 [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) 的列表在 `wanx-virtualmodel` 处截断，未包含 `z-image-turbo`、Kling、Vidu 等已有独立文档的模型。选型时应以各模型独立文档和控制台模型广场为准。

## 来源文档

- [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-image-generation)
- [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0-pro)
- [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-pro)
- [qwen-image-2.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0-pro)
- [qwen-image-3.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0)
- [qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image)
- [qwen-mt-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-2-0)
- [wan2.7-image-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-7-image-pro)
- [wan2.7-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-7-image)
- [wan2.6-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-image.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-6-image)
- [qwen-image-2.1-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-turbo)
- [wan2.5-i2i-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-5-i2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-i2i)
- [wan2.5-t2i-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-5-t2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-t2i)
- [wan2.2-t2i-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-flash)
- [wan2.2-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-plus)
- [wanx2.1-imageedit](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-imageedit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-imageedit)
- [wan2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-plus)
- [wanx2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-plus)
- [wan2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-turbo)
- [wanx2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-turbo)
- [wanx2.0-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-0-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-0-t2i-turbo)
- [wanx-poster-generation-v1](../../raw/_short/wanx-poster-generation-v1-4789907bb9ad7880.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-poster-generation-v1)
- [qwen-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0)
- [wanx-style-repaint-v1](../../raw/_short/wanx-style-repaint-v1-263f38ea208f7a8e.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-style-repaint-v1)
- [wanx-sketch-to-image-lite](../../raw/_short/wanx-sketch-to-image-lite-8dac3bc2d1179eef.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-lite)
- [wanx-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-v1)
- [wanx-x-painting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-x-painting.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-x-painting)
- [z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-turbo)
- [virtualmodel-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/virtualmodel-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/virtualmodel-v2)
- [shoemodel-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/shoemodel-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/shoemodel-v1)
- [facechain-facedetect](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/facechain-facedetect.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-facedetect)
- [image-erase-completion](../../raw/_short/image-erase-completion-a4406c94956ddf76.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion)
- [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-image-generation)
- [kling/kling-v4-long-image-generation](../../raw/_short/kling-v4-long-image-generation-7fafc13d4241e14f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-long-image-generation)
- [kling/kling-v3-image-generation](../../raw/_short/kling-v3-image-generation-bb95fc4435bd7d49.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-image-generation)
- [wanx-virtualmodel](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-virtualmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-virtualmodel)
- [vidu/vidu-image_reference2image](../../raw/_short/vidu-image-reference2image-7e821c1528310c26.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-reference2image)
- [kling/kling-v3-omni-image-generation](../../raw/_short/kling-v3-omni-image-generation-00a050d6e1dca59f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-omni-image-generation)
- [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-pro-reference2image)
- [vidu/viduq2-fast_reference2image](../../raw/_short/viduq2-fast-reference2image-8e4ef3717e4b44fa.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-fast-reference2image)
- [vidu/viduq2-pro_reference2image](../../raw/_short/viduq2-pro-reference2image-e1754bee1be8c0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-pro-reference2image)
- [vidu/viduq3-fast_reference2image](../../raw/_short/viduq3-fast-reference2image-4c390633bdbaac3f.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-fast-reference2image)
- [vidu/viduq3.1-fast_reference2image](../../raw/_short/viduq3-1-fast-reference2image-09b0b9c98dde0e9a.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-1-fast-reference2image)
- [vidu/vidu-i2.5-fos_reference2image](../../raw/_short/vidu-i2-5-fos-reference2image-f1c78315657fe477.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-fos-reference2image)
- [image-instance-segmentation](../../raw/_short/model-image-instance-segmentation-5f046ae59c681103.md) · [官网](https://help.aliyun.com/zh/model-studio/model-image-instance-segmentation)
- [vidu/vidu-image-lite_reference2image](../../raw/_short/vidu-image-lite-reference2image-99d749cca4ba6359.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-lite-reference2image)
- [vidu/vidu-i2.5-solis_reference2image](../../raw/_short/vidu-i2-5-solis-reference2image-39e09043e76a3b0b.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-solis-reference2image)
- [wan2.6-t2i](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-t2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-6-t2i)


