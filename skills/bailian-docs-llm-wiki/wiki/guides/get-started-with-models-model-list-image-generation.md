# get started with models model list image generation

百炼平台的图像生成类目汇总了通义千问（Qwen-Image）、万相（Wan/WanX）、Z-Image 等自研模型，以及可灵（Kling）、Vidu 等第三方模型，覆盖文生图、图像编辑、多图参考生成、组图/长图、图像翻译、局部重绘与分割等能力。本页按系列梳理可用模型、计费与限流差异、地域部署范围和调用注意事项，便于选型与集成。完整模型清单见 [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md)。

## 一、模型总览

### 1. Qwen-Image 系列（生成 + 编辑一体化）

| 模型 | 定位 | 输入/输出模态 | 北京单价（元/张） | RPM（北京） |
| --- | --- | --- | --- | --- |
| qwen-image-3.0-pro | 旗舰，4.5k token 输入、10px 小字、12 国语言、图中图密集排版 | Text+Image → Image | 见控制台 | — |
| qwen-image-3.0 | 均衡版，批量产出成本更优 | Text+Image → Image | 见控制台 | — |
| qwen-image-2.1-pro | 7B 单流 DiT，原生 RGBA 透明生成、最多 10 张参考图、局部蒙版编辑 | Text+Image → Image | 见控制台 | — |
| qwen-image-2.1-turbo | 轻量高性价比，生成/编辑一体 | Text+Image → Image | 0.1 | — |
| qwen-image-2.0-pro | 2.0 满血版，1k token 指令、最强文字渲染 | Text+Image → Image | 0.5 | 2 |
| qwen-image-2.0 | 2.0 加速版，效果/性能平衡 | Text+Image → Image | 0.2 | 120 |

- 3.0 系列在**华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚）** 六地域均支持负向提示词与提示词改写，详见 [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md)。
- 2.1 系列**不支持负向提示词**（北京地域明确标注"不支持"），仅支持提示词改写；其他地域的能力表未列出负向提示词项。
- 2.1-pro 支持透明 RGBA 生成与主体提取，但**不支持一次请求拆出多个独立可叠加图层**，需按对象逐次提取，参见 [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md)。

> **注意**：[qwen-image-2.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0-pro.md) 正文称"功能等同于快照模型 qwen-image-2.0-pro-2026-04-22"，但同页"快照版本"章节列出的是 `qwen-image-2.0-pro-2026-06-22`。锁定版本前请以控制台实际可用的快照名为准。

### 2. 万相 Wan 2.x 系列

| 模型 | 能力要点 | 北京单价（元/张） | RPM（北京） |
| --- | --- | --- | --- |
| wan2.7-image-pro | 文生图/文生组图/图生组图/编辑/多图参考/交互式编辑 | 0.5 | 300 |
| wan2.7-image | 同上，标准版 | 0.2 | 300 |
| wan2.6-image | 图文一体化推理、多图创意融合、一致性、美学迁移、镜头光影控制 | 0.2 | 300 |
| wan2.6-t2i | 文生图，艺术风格控制、真实人像、长文本生图 | 0.2 | 60 |
| wan2.5-i2i-preview | 指令式图像编辑、多图参考、文字生成 | 0.2 | 300 |
| wan2.5-t2i-preview | 文生图，中英文/小语种文字、结构化长文本与图表 | 0.2 | 300 |
| wan2.2-t2i-plus | 细节更丰富，最大 200 万像素 | 0.2 | 120 |
| wan2.2-t2i-flash | 速度更快，最大 200 万像素 | 0.14 | 120 |
| wanx2.1-imageedit | 风格化、线稿生图、局部重绘、参考图生成、外扩、超分 | 0.14 | 120 |
| wanx2.1-t2i-plus / turbo | 2.1 文生图（仅北京） | 0.2 / 0.14 | 120 |
| wan2.1-t2i-plus / turbo | 2.1 文生图国际版（仅新加坡） | 0.366962 / 0.183481 | 120 |
| wanx2.0-t2i-turbo | 质感人像与创意设计 | 0.04 | 120 |
| wanx-v1 | 中英文双语文生图，多画风 | 0.16 | 120（TPM 3,000） |

> **注意**：`wanx2.1-*` 与 `wan2.1-*` 是同一代模型的不同地域命名：前者仅在华北2（北京）提供，后者仅在新加坡（部署范围：国际）提供，且价格不同。跨地域迁移时需同时更换模型名。

### 3. 专用/垂类模型（多为北京地域）

| 模型 | 用途 | 单价（元/张） | RPM |
| --- | --- | --- | --- |
| qwen-mt-image / qwen-mt-image-2.0 | 图片翻译（11 语种），保留排版，支持术语定义、敏感词过滤、商品主体检测 | 0.003 / 0.004 | 60 |
| z-image-turbo | 6B 参数、8 步推理，照片级真实感，中英双语渲染 | 标准 0.1 / 思考 0.2 | 120 |
| wanx-poster-generation-v1 | 创意海报（背景 + 文字排版） | 暂无公开定价 | 120 |
| wanx-sketch-to-image-lite | 涂鸦作画，5 种风格 | 0.06 | 120（TPM 3,000） |
| wanx-style-repaint-v1 | 人像风格重绘 | 0.12 | 120（TPM 3,000） |
| wanx-x-painting | 基于 mask + prompt 的局部重绘 | 暂无公开定价 | 120 |
| image-erase-completion | 按 mask 擦除人/物/文字/水印并补全背景 | 暂无公开定价 | 120 |
| image-instance-segmentation | 人物实例分割，输出像素级 mask | 暂无公开定价 | 120 |
| facechain-facedetect | 人脸质量校验（数量/大小/角度/光照/清晰度） | 暂无公开定价 | 300 |
| wanx-virtualmodel / virtualmodel-v2 | 虚拟模特换人换背景，保持姿态 | 暂无公开定价 | 120 |
| shoemodel-v1 | 鞋靴 AI 试穿与模特布局重绘 | 暂无公开定价 | 120 |

图像翻译可先在控制台 [Playground](https://bailian.console.aliyun.com/mt_image_playground) 验证效果，再写代码，见 [qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md)。

### 4. 第三方模型：可灵 Kling

| 模型 | 能力 | 计费 | RPM / 并发 |
| --- | --- | --- | --- |
| kling/kling-v4-image-generation | 文生图、参考图生图、组图、官方多图主体参考 | 按积分，0.025 元/积分（输入参考图、参考主体、输出图均计费） | 300 / 10（共享） |
| kling/kling-v4-long-image-generation | 电商详情页、网页设计长图 | 按积分，0.025 元/积分 | 300 / 10（共享） |
| kling/kling-v3-image-generation | 最多 10 张参考图，锁定主体/元素/色调，风格转绘、局部重绘 | 1K/2K 均 0.2 元/张 | 300 |
| kling/kling-v3-omni-image-generation | 系列组图、2K/4K 直出，影视级分镜 | 1K/2K 0.2、4K 0.4 元/张 | 300 |

v4 系列有独立的 API 参考（可灵-图像生成 / 长图生成），不与万相接口通用，详见 [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md)。

### 5. 第三方模型：Vidu 参考生图系列

统一支持 **0–14 张参考图**或纯文本输入，覆盖参考生图、文生图、图片编辑。

| 模型 | 1K/1080P | 2K | 4K |
| --- | --- | --- | --- |
| vidu/vidu-image-pro_reference2image | 1.6875 | 3.1875 | 5.125 |
| vidu/vidu-image_reference2image | 0.625 | 1 | 1.46875 |
| vidu/vidu-image-lite_reference2image | 0.3125 | 0.34375 | 0.40625 |
| vidu/viduq2-pro_reference2image | 0.9375 | 0.9375 | 1.71875 |
| vidu/viduq2-fast_reference2image | 0.28125 | — | — |
| vidu/viduq3-fast_reference2image | 0.46875 | 0.78125 | 1.09375 |
| vidu/viduq3.1-fast_reference2image | 0.25 | 0.34375 | 0.71875 |
| vidu/vidu-i2.5-fos_reference2image | 按积分 0.03125 元/积分 | 同左 | 同左 |
| vidu/vidu-i2.5-solis_reference2image | 按积分 0.03125 元/积分 | 同左 | 同左 |

（单位：元/张，华北2 北京；i2.5 系列输入图像/文本与输出图像/文本均按 Token 换算积分计费。）

`vidu-i2.5-*` 支持自定义输出尺寸、一次生成多张、多种输出格式与**透明背景**；`viduq3.1-fast` 通过分辨率 + 画幅比例指定尺寸。

## 二、关键参数与能力维度

- **输入模态**：Qwen-Image 2.x/3.x 明确为 `Text + Image → Image`，可用于纯文生图与图像编辑；Wan 系列按 `t2i`（文生图）/ `i2i`（图像编辑）/ `image`（统一）区分。
- **提示词长度**：qwen-image-3.0 系列最大 4.5k token；qwen-image-2.0 系列为 1k token 指令。各模型页"上下文限制"表中的最大输入/输出长度均为 `—`，不要据此推断上限。
- **负向提示词 / 提示词改写**：3.0 与 2.0 系列两者均支持；2.1 系列不支持负向提示词。Wan 2.0–2.2 系列支持智能提示词改写。
- **参考图数量**：qwen-image-2.1-pro 最多 10 张；kling-v3 最多 10 张；Vidu 系列 0–14 张。
- **分辨率**：Wan 2.0/2.1/2.2 最大 200 万像素；Kling/Vidu 按 1K/2K/4K（或 1080P）分档计价，分辨率直接影响单价。
- **透明输出**：qwen-image-2.1-pro/turbo 原生 RGBA；vidu-i2.5 系列支持透明背景。

## 三、计费与限流

1. **自研模型**按张计费（元/张），价格随地域不同：国际站（新加坡）价格通常高于北京，例如 wan2.6-image 北京 0.2、新加坡 0.220177；全球部署地域（东京、法兰克福、弗吉尼亚）与北京同价。
2. **第三方模型**部分按积分计费（Kling v4、Vidu i2.5），输入参考图/参考主体也计费，实际成本需按积分明细换算。
3. 文档价格均为**原价**，不含限时优惠，实际以控制台与账单为准。
4. **RPM 差异极大**，选型时必须核对：qwen-image-2.0-pro 仅 **2 RPM**，而 qwen-image-2.0 为 120 RPM；wan2.6-t2i 北京 60 RPM、新加坡 300 RPM。批量任务优先选择高 RPM 模型或提前申请提额。
5. **并发共享**：
   - Vidu 参考生图系列在同一 API Key 下共享 **5 个并发**（pro/lite/标准/viduq3-fast/viduq2-pro/viduq2-fast/viduq3.1-fast），运行中任务总数不得超过 5，见 [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md)。
   - Kling v4 图像/长图共享 **10 个并发**。
6. 部分老模型除 RPM 外还有 TPM 限制（如 wanx-v1、wanx-style-repaint-v1 为 3,000 TPM；wanx-x-painting 为 1,000,000 TPM）。

> **注意**：`vidu/vidu-i2.5-fos_reference2image` 与 `vidu/vidu-i2.5-solis_reference2image` 标注"5（共享）"，但未出现在其他 Vidu 文档列出的 7 个共享模型名单中。共享池的确切范围请以限流页为准，容量规划时按最保守假设（全部 Vidu 图像模型共用 5 并发）处理。

> **注意**：同一模型在不同地域的限流可能不同（如 wan2.6-image / wan2.6-t2i 在美国弗吉尼亚为 6000 RPM、60,000,000 TPM，而北京仅 300/60 RPM）。跨地域部署时不要沿用同一套限速配置。

## 四、使用方式

1. **确认地域与模型名**：先在目标地域的模型列表中确认模型可用（如 `wanx2.1-*` 仅北京、`wan2.1-*` 仅新加坡），再选择对应的接入点。
2. **在线验证**：图像翻译类可先用控制台 Playground 调参；其他模型可在百炼控制台模型市场查看开通状态与优惠。
3. **API 调用**：自研模型走百炼图像生成接口；第三方模型走各自的 API 参考（如可灵图像生成 / 长图生成 API），请求体与参数不通用。
4. **版本锁定**：需要结果稳定时使用快照版本（如 `qwen-image-2.0-2026-03-03`、`wan2.5-t2i-preview`），避免稳定别名随版本升级导致输出漂移。
5. **异步任务与轮询**：第三方模型受"同时处理中任务数"约束，需在客户端做任务队列与并发控制，而非仅按 RPM 限速。

## 五、限制与注意事项

- 模型列表页仅罗列部分模型条目（且末尾被截断），`z-image-turbo`、Kling、Vidu 等未出现在该目录中，但均有独立模型页；不要以目录页作为可用模型的完整依据。
- 多数模型页的"上下文限制"为空值（`—`），提示词长度上限需参考模型描述或 API 参考文档。
- 多个垂类模型（虚拟模特、鞋靴模特、局部重绘、擦除补全、实例分割、海报生成、人脸检测）**暂无公开定价**，商用前需向平台确认计费方式。
- `image-erase-completion` **不支持通过 prompt 指定消除对象**，只能通过 mask 指定区域。
- `qwen-image-2.1-pro` 不支持单次请求输出多个独立 RGBA 图层。
- Preview 后缀模型（`wan2.5-t2i-preview`、`wan2.5-i2i-preview`）为预览版本，接口与效果可能变更，生产环境建议评估后再使用。
- 国际地域价格以人民币标注但数值不同，结算币种与折扣以账单为准。

## 来源文档

- [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-image-generation)
- [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0-pro)
- [qwen-image-3.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0)
- [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-pro)
- [qwen-image-2.1-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-turbo)
- [qwen-image-2.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0-pro)
- [qwen-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0)
- [wan2.7-image-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-7-image-pro)
- [wan2.7-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-7-image.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-7-image)
- [wan2.6-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-image.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-6-image)
- [wan2.6-t2i](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-t2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-6-t2i)
- [wan2.5-i2i-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-5-i2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-i2i)
- [wan2.5-t2i-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-5-t2i.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-t2i)
- [wan2.2-t2i-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-flash)
- [wan2.2-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-plus)
- [wanx2.1-imageedit](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-imageedit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-imageedit)
- [wan2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-plus)
- [wanx2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-plus)
- [wan2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-turbo)
- [wanx2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-turbo)
- [qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image)
- [wanx2.0-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-0-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-0-t2i-turbo)
- [wanx-sketch-to-image-lite](../../raw/_short/wanx-sketch-to-image-lite-8dac3bc2d1179eef.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-lite)
- [wanx-style-repaint-v1](../../raw/_short/wanx-style-repaint-v1-263f38ea208f7a8e.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-style-repaint-v1)
- [wanx-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-v1)
- [wanx-virtualmodel](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-virtualmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-virtualmodel)
- [wanx-x-painting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-x-painting.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-x-painting)
- [z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-turbo)
- [virtualmodel-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/virtualmodel-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/virtualmodel-v2)
- [shoemodel-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/shoemodel-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/shoemodel-v1)
- [qwen-mt-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-2-0)
- [facechain-facedetect](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/facechain-facedetect.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-facedetect)
- [image-erase-completion](../../raw/_short/image-erase-completion-a4406c94956ddf76.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion)
- [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-image-generation)
- [kling/kling-v4-long-image-generation](../../raw/_short/kling-v4-long-image-generation-7fafc13d4241e14f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-long-image-generation)
- [kling/kling-v3-image-generation](../../raw/_short/kling-v3-image-generation-bb95fc4435bd7d49.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-image-generation)
- [wanx-poster-generation-v1](../../raw/_short/wanx-poster-generation-v1-4789907bb9ad7880.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-poster-generation-v1)
- [vidu/vidu-image_reference2image](../../raw/_short/vidu-image-reference2image-7e821c1528310c26.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-reference2image)
- [kling/kling-v3-omni-image-generation](../../raw/_short/kling-v3-omni-image-generation-00a050d6e1dca59f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-omni-image-generation)
- [vidu/vidu-image-lite_reference2image](../../raw/_short/vidu-image-lite-reference2image-99d749cca4ba6359.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-lite-reference2image)
- [vidu/viduq2-fast_reference2image](../../raw/_short/viduq2-fast-reference2image-8e4ef3717e4b44fa.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-fast-reference2image)
- [vidu/viduq2-pro_reference2image](../../raw/_short/viduq2-pro-reference2image-e1754bee1be8c0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-pro-reference2image)
- [vidu/viduq3-fast_reference2image](../../raw/_short/viduq3-fast-reference2image-4c390633bdbaac3f.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-fast-reference2image)
- [vidu/viduq3.1-fast_reference2image](../../raw/_short/viduq3-1-fast-reference2image-09b0b9c98dde0e9a.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-1-fast-reference2image)
- [vidu/vidu-i2.5-fos_reference2image](../../raw/_short/vidu-i2-5-fos-reference2image-f1c78315657fe477.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-fos-reference2image)
- [vidu/vidu-i2.5-solis_reference2image](../../raw/_short/vidu-i2-5-solis-reference2image-39e09043e76a3b0b.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-solis-reference2image)
- [image-instance-segmentation](../../raw/_short/model-image-instance-segmentation-5f046ae59c681103.md) · [官网](https://help.aliyun.com/zh/model-studio/model-image-instance-segmentation)
- [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-pro-reference2image)


