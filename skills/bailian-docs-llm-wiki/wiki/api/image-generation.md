# image generation

百炼平台的图像生成能力涵盖文生图（T2I）、图生图/图像编辑（I2I）、多图参考生成、组图与长图生成，以及一批面向电商和设计场景的创意工具。可用模型来自千问（Qwen-Image）、万相（Wan/WanX）、Z-Image 三个自研系列，以及可灵、Vidu 两个第三方系列，统一通过 DashScope HTTP API 或 SDK 调用。本页汇总各系列的模型选型、关键参数、调用方式与限制，便于开发者快速定位对应 API 文档。

## 模型总览

完整目录见 [图像生成](../../raw/model-api-reference/image-generation.md)。按能力划分：

| 系列 | 代表模型 | 主要能力 | 详细文档 |
| --- | --- | --- | --- |
| 千问 Qwen-Image | `qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.1-pro`、`qwen-image-2.1-turbo` | T2I + I2I 二合一，最多 10 张参考图，可输出透明通道图像 | [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) |
| 千问早期模型 | `qwen-image-2.0-pro`、`qwen-image-2.0` | 文生图与图像编辑分接口提供，擅长复杂文本渲染 | [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)、[千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) |
| 万相 2.7 | `wan2.7-image-pro`、`wan2.7-image` | 文生图、文生组图、图生组图、图像编辑、多图参考；Pro 版文生图支持 4K | [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) |
| 万相 2.6 | `wan2.6-image`、`wan2.6-t2i` | `image` 侧重编辑与图文混排；`t2i` 为纯文生图 | [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) |
| 万相文生图 V2 | `wan2.5-t2i-preview`、`wan2.2-t2i-flash/plus`、`wanx2.1-t2i-turbo/plus`、`wanx2.0-t2i-turbo` | 多风格文生图，速度/质量分档 | [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) |
| 万相图像编辑 | `wan2.5-i2i-preview`、`wanx-image-edit`（2.1） | 单图编辑、多图融合；2.1 版覆盖扩图、去水印、超分、上色、线稿生图等 | [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)、[万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) |
| Z-Image | `z-image-turbo` | 轻量快速文生图，中英文字渲染 | [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) |
| 可灵 | `kling/kling-v4-image-generation`、`kling/kling-v3-omni-image-generation`、`kling/kling-v3-image-generation`、`kling/kling-v4-long-image-generation` | 文生图、参考图生图、关联/分镜组图、电商详情页与网页长图 | [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md)、[可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) |
| Vidu | `vidu/vidu-i2.5-*_reference2image`、`vidu/vidu-image*_reference2image`、`vidu/viduq3*-fast_reference2image`、`vidu/viduq2-*_reference2image` | 参考生图、文生图、图片编辑，最高 4K | [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) |
| 创意工具 | `wanx-style-repaint-v1`、`wanx-sketch-to-image-lite`、`wanx-x-painting`、`shoemodel-v1`、`virtualmodel-v2`、`wanx-poster-generation-v1`、`image-instance-segmentation`、`image-erase-completion`、FaceChain | 人像风格重绘、涂鸦作画、局部重绘、虚拟模特/鞋靴试穿、海报生成、实例分割、擦除补全、人物写真 | [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) |

> **注意**：千问系列存在两代并行的接口形态。3.0 / 2.1 系列在同一模型内同时支持 T2I 与 I2I；而 2.0 系列被归入"早期图像模型"，文生图与图像编辑使用不同接口文档。新项目建议直接使用 3.0 / 2.1 系列，避免在两套参数结构间迁移。

## 关键参数

### 输出尺寸（size）

各系列的像素约束差异较大，不能套用同一套取值：

- **千问 3.0 / 2.1**：T2I 与 I2I 总像素均需在 `512*512` ~ `2048*2048` 之间；不指定 `size` 时由模型根据提示词自动推荐分辨率。
- **千问 2.0（早期）**：文生图默认 `2048*2048`；图像编辑默认总像素接近 `1024*1024`，宽高比贴近输入图（多图输入时取最后一张）。
- **万相 2.6 / 2.5 t2i**：总像素在 `[1280*1280, 1440*1440]` 之间，宽高比 `[1:4, 4:1]`，可在面积约束内自由选尺寸（如 `768*2700`）。
- **万相 2.2 及以下 t2i**：宽高各自限制在 `[512, 1440]` 像素，不支持超长边。
- **万相 2.5 i2i**：未指定时默认总像素 `1280*1280`，宽高比跟随输入图（多图取最后一张）。
- **Z-Image**：总像素 `[512*512, 2048*2048]`，固定输出 1 张。
- **可灵**：以分辨率档位（1k/2k/4k/8k）+ 宽高比枚举指定，v4 支持 `auto` 及 `21:9` 等 9 种比例。
- **Vidu**：多数模型按 1K/2K/4K 档位输出；`vidu-i2.5-*` 支持自定义尺寸，最长边不超过 3840 像素。

> **注意**：万相 2.5/2.6 的"总像素面积约束"与 2.2 及以下的"单边上限"是两种不同的校验逻辑。从旧版本升级时，若沿用 `1440*1440` 之类的方形尺寸可能低于新版最小面积要求，需重新计算。

### 张数与组图

- 千问 2.0 系列：单次 1~6 张。
- Z-Image：固定 1 张。
- 可灵 v4 / v3-omni：单图模式用 `n`（1~9），组图模式用 `series_amount`（v4 为 2~10 或 `auto`，v3-omni 为 2~9）。
- Vidu `vidu-i2.5-*`：1~10 张；其余 Vidu 模型固定 1 张。
- 可灵长图：每次任务返回**一张完整长图**，详情页内的多个模块不会拆成多张图片返回。

### 输出格式

绝大多数模型仅输出 PNG。例外：Vidu `vidu-i2.5-fos/solis_reference2image` 支持 PNG、JPEG、WebP 及透明背景；千问 2.1 系列可根据提示词自动决定是否输出带透明通道的图像。

### 输入图像

- 千问 2.1 系列 I2I 最多 10 张参考图。
- 可灵长图参考图规格：JPG/JPEG/PNG，≤30 MB，宽高均 ≥300 像素，宽高比 2:5~5:2；`skill=ecommerce` 必须传 1~3 张商品图，`skill=webpage` 可选传风格图与主体图并用 `image_type` 区分。
- 可灵长图提示词中用 `<<<image_1>>>`、`<<<image_2>>>` 引用参考图，序号对应其在 `content` 数组中的出现顺序。
- FaceChain 训练需 1~10 张人脸图，单人脸、面部 >128×128、图像分辨率 256×256 ~ 4096×4096、文件 ≤5 MB。

## 使用方式

### 地域与域名

模型、Endpoint URL、API Key 必须属于**同一地域**，跨地域调用会鉴权失败。华北2（北京）、新加坡等地域拥有独立的 API Key 与请求地址。

推荐使用业务空间专属域名（性能与稳定性更好，旧域名仍可用）：

```
北京：   https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com
新加坡： https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com
弗吉尼亚：https://{WorkspaceId}.us-east-1.maas.aliyuncs.com
```

`{WorkspaceId}` 在控制台"业务空间详情"页查看。

### 同步 vs 异步

| 调用方式 | 适用模型 |
| --- | --- |
| HTTP 同步 | 千问图像生成与编辑、万相 2.7、万相 2.6、`wan2.6-t2i`、Z-Image |
| HTTP 异步（创建任务 → 轮询 task_id） | 万相 2.5 及以下 t2i、万相 V1、全部创意工具、可灵、Vidu |
| DashScope SDK（Python / Java） | 千问、万相各版本；人像风格重绘等部分工具**仅提供 HTTP，无 SDK** |
| OpenAI 兼容协议 | 千问图像生成与编辑 |

主要 Endpoint 路径：

- 多模态生成（千问、万相 2.6/2.7、Z-Image）：`/api/v1/services/aigc/multimodal-generation/generation`
- 文生图 V1/V2、海报生成：`/api/v1/services/aigc/text2image/image-synthesis`
- 图像编辑类、涂鸦、分割、擦除：`/api/v1/services/aigc/image2image/image-synthesis`
- 可灵、Vidu、人像风格重绘：`/api/v1/services/aigc/image-generation/generation`
- 虚拟模特 / 鞋靴模特：`/api/v1/services/aigc/virtualmodel/generation`
- FaceChain 检测：`/api/v1/services/vision/facedetection/detect`；训练：`/api/v1/fine-tunes`

异步调用必须携带请求头 `X-DashScope-Async: enable`，否则报错 `current user api does not support synchronous calls`。典型耗时：可灵图像生成约 1~2 分钟，可灵长图约 2~5 分钟。**返回的图像 URL 有效期 24 小时**，需及时转存。

### 第三方模型开通

可灵与 Vidu 需先在百炼控制台模型市场搜索对应模型卡片，点击"立即开通"并确认授权，之后才能用该地域 API Key 调用。

### 最小示例（异步）

```bash
export DASHSCOPE_API_KEY="YOUR_API_KEY"

curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{"model":"kling/kling-v4-image-generation","input":{...}}'
# 保存 output.task_id，再轮询任务查询接口获取图像 URL
```

## 限制与注意事项

### 地域覆盖

- 仅华北2（北京）：万相 V1、万相通用图像编辑 2.1、涂鸦作画、图像局部重绘、全部创意工具、FaceChain、Vidu、可灵。
- 北京 + 新加坡：千问图像生成与编辑、万相 2.7、Z-Image。
- 北京 + 新加坡 + 弗吉尼亚：万相 2.6（全球部署范围/法兰克福仅支持异步调用）。

### 限流

创意工具类模型普遍为**任务下发 QPS 2、同时处理中任务数 1**（主账号与 RAM 子账号共用）。FaceChain 人物图像检测为同步接口，QPS 5、无并发限制；人物形象训练 QPS 2、并发 1。高并发场景需自行做队列与重试。

### 仅供免费体验的模型

以下模型免费额度（多为 500 张）用完后**不可继续调用且不支持付费**，不应作为生产依赖：

- `wanx-x-painting`（图像局部重绘）
- `wanx-virtualmodel` / `virtualmodel-v2`（虚拟模特）
- `shoemodel-v1`（鞋靴模特）
- `wanx-poster-generation-v1`（创意海报生成）
- `image-instance-segmentation`（人物实例分割）
- `image-erase-completion`（图像擦除补全）

官方推荐的替代方案是千问图像编辑或万相 2.1 图像编辑；海报生成场景改用文生图模型。

### 计费参考

- `wanx-sketch-to-image-lite`：0.06 元/张
- `wanx-style-repaint-v1`：0.12 元/张
- `facechain-finetune`：2.5 元/次（免费 50 次，90 天有效）；`facechain-facedetect` 限时免费

其余模型价格与各地域可用性以控制台模型列表与价格页为准。

> **注意**：部分文档（如 [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md)）的示例仍使用旧域名 `https://dashscope.aliyuncs.com`，而同系列其他文档已切换到业务空间专属域名。两者均可用，但建议统一迁移至新域名。

> **注意**：万相官网提供的功能与 API 实际能力可能存在差异，集成时应以 API 文档为准。

## 来源文档

- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [图像生成](../../raw/model-api-reference/image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-generation)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)


