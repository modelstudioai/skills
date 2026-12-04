# image generation

百炼平台的图像生成能力覆盖文生图（T2I）、图生图/图像编辑（I2I）、组图与长图生成，以及人像重绘、虚拟模特、海报排版等垂直创意工具。模型来源包括千问（Qwen-Image）、万相（Wan/WanX）、Z-Image 自研系列，以及可灵、Vidu 等第三方模型；调用协议分为 OpenAI 兼容、DashScope HTTP（同步/异步）和 DashScope SDK 三类。本文汇总各系列的模型选型、关键参数、调用方式与限制，供集成时快速查阅。

## 支持的模型与功能

### 千问 Qwen-Image

统一入口为 [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)，同一模型同时支持 T2I 与 I2I：

| 模型 | 说明 |
| --- | --- |
| `qwen-image-3.0-pro` / `qwen-image-3.0` | 3.0 系列，Pro 侧重质量，标准版兼顾质量与速度 |
| `qwen-image-2.1-pro` / `qwen-image-2.1-turbo` | I2I 最多传入 10 张参考图；可根据提示词自动输出带透明通道的图像 |

早期版本按任务拆分为两个独立接口：[千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)（`qwen-image-2.0-pro`、`qwen-image-2.0` 及日期快照，擅长复杂文本渲染、多行/段落级图文混排）与 [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)（多图输入输出，改字、增删移动物体、风格迁移）。新项目建议直接使用 3.0 / 2.1 统一接口。

### 万相 Wan / WanX

完整清单见 [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md)。核心模型：

- **通用生成与编辑**：`wan2.7-image-pro` / `wan2.7-image` 支持文生图、文生组图、图生组图、图像编辑、多图参考生成，Pro 的文生图（非组图）支持 4K；`wan2.6-image` 支持图像编辑与图文混排输出。详见 [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。
- **纯文生图**：`wan2.6-t2i`、`wan2.5-t2i-preview`、`wan2.2-t2i-flash/plus`、`wanx2.1-t2i-turbo/plus`、`wanx2.0-t2i-turbo`，见 [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)。
- **图像编辑**：`wan2.5-i2i-preview` 支持单图编辑与多图融合（主体一致）；`wanx-imageedit` 系列（2.1）提供风格化、指令编辑、局部重绘、去文字水印、扩图、超分、上色、线稿生图等 function 化能力。
- **专用工具**：`wanx-sketch-to-image-lite`（涂鸦作画）、`wanx-x-painting`（局部重绘）、`wanx-v1`（文生图 V1，仅北京地域）。

> **注意**：`wan2.6-image` 与 `wan2.6-t2i` 是两个不同模型。前者定位图像编辑与图文混排，纯文生图场景官方建议使用后者；不要按版本号相同就认为能力等价。

### Z-Image

`z-image-turbo` 为轻量文生图模型，出图快、支持中英文字渲染，总像素范围 512×512～2048×2048，**固定输出 1 张**。参见 [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)。

### 第三方模型（需先在控制台开通）

- **可灵**：`kling/kling-v4-image-generation`（2k/4k/8k，单图 `n`=1~9，组图 `series_amount`=2~10 或 `auto`）、`kling/kling-v3-omni-image-generation`（多图输入、分镜组图）、`kling/kling-v3-image-generation`（仅单图参考）。另有 `kling/kling-v4-long-image-generation` 生成电商详情页/网页长图，见 [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md)。
- **Vidu**：`vidu/vidu-i2.5-fos_reference2image`、`vidu/vidu-image-pro_reference2image`、`vidu/viduq3-fast_reference2image` 等，均支持文生图、参考生图与图片编辑，见 [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md)。

### 创意工具

人像风格重绘（`wanx-style-repaint-v1`）、虚拟模特（`wanx-virtualmodel` / `virtualmodel-v2`）、鞋靴模特（`shoemodel-v1`）、创意海报（`wanx-poster-generation-v1`）、人物实例分割（`image-instance-segmentation`）、图像擦除补全（`image-erase-completion`）、FaceChain 人物写真（检测 + 形象训练 + 生成）。索引见 [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md)。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID，第三方模型带厂商前缀（如 `kling/...`、`vidu/...`） |
| `input.messages[].content` | 多模态数组，元素为 `{"text": ...}` 与 `{"image": ...}`；图像可为 HTTP(S) URL 或 Base64 |
| `parameters.size` | 输出尺寸，格式 `宽*高`（像素）。不传时由模型推荐或按输入图宽高比推导 |
| `parameters.n` | 生成张数（千问 2.0 系列 1~6；可灵 1~9；Z-Image 固定 1） |
| `parameters.prompt_extend` | 提示词智能改写开关（文生图系列常用） |
| `parameters.watermark` | 是否添加水印标识 |
| `negative_prompt` | 反向提示词，描述不希望出现的内容 |
| `X-DashScope-Async: enable` | 请求头，异步调用必填 |

分辨率约束差异较大，选型时需对齐：

- 千问 3.0 / 2.1、Z-Image：总像素在 512×512 ~ 2048×2048 之间，可自由设宽高。
- 千问 2.0 文生图默认 2048×2048；千问 2.0 图像编辑默认总像素接近 1024×1024，宽高比贴近（最后一张）输入图。
- `wan2.6-t2i` / `wan2.5-t2i-preview`：总像素 [1280×1280, 1440×1440]，宽高比 [1:4, 4:1]，支持 768×2700 这类极端长条；`wan2.2` 及以下单边限制在 [512, 1440]。
- `wan2.5-i2i-preview`：未指定 size 时默认总像素 1280×1280，宽高比对齐输入图（多图取最后一张）。
- `wan2.7-image-pro`：仅文生图（非组图）支持 4K，图像编辑与组图最高 2K。

> **注意**：千问 2.0 的"文生图默认 2048×2048"与"图像编辑默认约 1024×1024"分别写在两篇早期文档中，容易被误读为同一模型的统一默认值。使用 3.0/2.1 统一接口时，不指定 `size` 的行为是"模型根据提示词自动推荐分辨率"，与 2.0 不同。

## 使用方式

### 地域与域名

模型、Endpoint、API Key 必须属于**同一地域**，跨地域调用会鉴权失败。华北2（北京）、新加坡、美国（弗吉尼亚）各自独立；多数早期模型与全部创意工具**仅支持北京地域**。

推荐使用业务空间专属域名（性能与稳定性更好，旧域名仍可用）：

```
北京：   https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com
新加坡： https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com
弗吉尼亚：https://{WorkspaceId}.us-east-1.maas.aliyuncs.com
```

`{WorkspaceId}` 在控制台"业务空间详情"页获取。

### 三种接入协议

1. **OpenAI 兼容**：千问图像生成与编辑支持，便于复用现有 OpenAI SDK 代码。
2. **DashScope HTTP 同步**：一次请求返回结果，路径 `/api/v1/services/aigc/multimodal-generation/generation`，适用于 `wan2.7-image*`、`wan2.6-image`、`wan2.6-t2i`、`z-image-turbo` 等新模型。
3. **DashScope HTTP 异步**：两步式——创建任务拿 `output.task_id`，再轮询任务查询接口取结果。请求头必须带 `X-DashScope-Async: enable`，否则报 `current user api does not support synchronous calls`。路径按能力区分：
   - 文生图：`/api/v1/services/aigc/text2image/image-synthesis`
   - 图生图/编辑类：`/api/v1/services/aigc/image2image/image-synthesis`
   - 第三方与部分工具：`/api/v1/services/aigc/image-generation/generation`
   - 虚拟模特/鞋靴：`/api/v1/services/aigc/virtualmodel/generation`

DashScope Python / Java SDK 对上述大部分模型均有封装；人像风格重绘等少数工具**仅提供 HTTP，无 SDK**。

> **注意**：`wan2.5-t2i-preview` 及以下版本不支持 HTTP 同步调用，只能异步；而 `wan2.6-t2i` 同步/异步都支持。从 2.5 升级到 2.6 时若沿用异步轮询逻辑仍可工作，但可简化为同步。

### 最小异步示例

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{
    "model": "kling/kling-v4-image-generation",
    "input": {"messages": [{"role": "user", "content": [{"text": "雪地中的红色木屋，电影感光影"}]}]},
    "parameters": {"n": 1}
  }'
```

拿到 `task_id` 后轮询任务接口，成功后从返回的图像 URL 下载。

### FaceChain 特殊流程

人物写真不是单次生图：先调 `facechain-facedetect`（同步，可选的质量前置校验）→ 上传/打包训练图（1~10 张，URL 或 `file_id`）→ 调 `POST /api/v1/fine-tunes`（`model=facechain-finetune`）异步训练获得形象 resource → 基于该 resource 生成写真。详见 [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md)。

## 限制与注意事项

**输出与时效**

- 绝大多数模型输出 PNG；Vidu i2.5 系列额外支持 JPEG/WebP 与透明背景，千问 2.1 系列可自动输出透明通道图像。
- 异步任务返回的图像 URL **有效期 24 小时**，需及时转存到自有存储。
- 可灵长图每次任务返回**一张完整长图**，详情页的多个模块不会拆成多张；耗时约 2~5 分钟，普通图像生成通常 1~2 分钟。

**输入约束**

- 可灵长图参考图：JPG/JPEG/PNG，≤30 MB，宽高均 ≥300 px，宽高比 2:5~5:2；`skill=ecommerce` 必须传 1~3 张商品图，`skill=webpage` 最多 1 张 `style` + 1 张 `subject`，且需用 `<<<image_1>>>` 在文本中引用。
- 可灵长图提示词长度按语言折算：英文 ≤166,000 字符，非英文 ≤71,000 字符，混合时 `英文数/166000 + 非英文数/71000 ≤ 1`。
- FaceChain 训练图：单人脸、正面、面部 >128×128，图像分辨率 256×256 ~ 4096×4096，文件 ≤5 MB。

**限流与计费**

- 限流以主账号 + RAM 子账号合并计算，模型间独立。典型值为任务下发 QPS 2、同时处理中任务数 1（涂鸦作画、局部重绘、虚拟模特、海报、擦除补全、实例分割等）；`facechain-facedetect` 为同步接口，QPS 5。
- 多数创意工具提供 500 张免费额度；`facechain-finetune` 为 2.5 元/次，免费 50 次（审批通过后 90 天内有效），`wanx-style-repaint-v1` 0.12 元/张，`wanx-sketch-to-image-lite` 0.06 元/张。

> **注意**：`wanx-x-painting`、`wanx-virtualmodel`、`virtualmodel-v2`、`shoemodel-v1`、`wanx-poster-generation-v1`、`image-erase-completion`、`image-instance-segmentation` 当前**仅供免费体验，额度用尽后不可调用且不支持付费**。官方建议迁移到千问图像编辑或万相 2.1 图像编辑；海报场景迁移到通用文生图。生产链路不要依赖这些模型。

> **注意**：[图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) 的示例仍使用旧域名 `https://dashscope.aliyuncs.com`，与同组其他文档已切换到 `{WorkspaceId}` 专属域名的写法不一致。集成时统一按业务空间专属域名构造 URL。

**其他**

- 万相官网（tongyi.aliyun.com/wan）的能力与 API 可能存在差异，以 API 文档为准。
- 第三方模型（可灵、Vidu）需先在百炼控制台模型市场搜索并"立即开通"授权，否则调用报错。
- 全球部署范围（法兰克福）对 `wan2.6-image` 仅支持异步调用。

## 来源文档

- [千问-图像生成与编辑 API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)
- [千问](../../raw/model-api-reference/image-generation/qwen-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api-reference)
- [千问-早期图像模型](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-qwen-image-models)
- [千问-图像编辑API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-edit-api)
- [千问-文生图API参考](../../raw/model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-api)
- [万相-文生图V2版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-v2-api-reference)
- [万相-文生图V1版API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/text-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-api-reference)
- [万相-图像生成与编辑2.6 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-api-reference)
- [万相-通用图像编辑2.5](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-5-image-edit-api-reference)
- [万相-通用图像编辑API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-image-edit-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit-api-reference)
- [万相-涂鸦作画API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wanx-sketch-to-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-api-reference)
- [万相](../../raw/model-api-reference/image-generation/wan-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-api-reference)
- [万相-图像生成与编辑2.7 API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-image-generation-and-editing-api-reference)
- [Z-Image API参考](../../raw/model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-api-reference)
- [可灵](../../raw/model-api-reference/image-generation/kling-image-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-api-reference)
- [万相-图像局部重绘API参考](../../raw/model-api-reference/image-generation/wan-image-api-reference/vary-region-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region-api-reference)
- [可灵-长图生成 API 参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-long-image-generation-api-reference)
- [Vidu](../../raw/model-api-reference/image-generation/vidu-image-models.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-models)
- [Vidu-图像生成API参考](../../raw/model-api-reference/image-generation/vidu-image-models/vidu-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-generation-api-reference)
- [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-creative-tools-api-reference)
- [人像风格重绘API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/portrait-style-redraw-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/portrait-style-redraw-api-reference)
- [虚拟模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-api-details)
- [Z-Image](../../raw/model-api-reference/image-generation/z-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-generation-api-reference)
- [鞋靴模特API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/shoe-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/shoe-model-api)
- [创意海报生成API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/creative-poster-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-api)
- [可灵-图像生成API参考](../../raw/model-api-reference/image-generation/kling-image-api-reference/kling-image-generation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-image-generation-api-reference)
- [人物写真生成FaceChain](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/facechain-portrait-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-portrait-generation)
- [FaceChain人物形象训练快速开始](../../raw/_short/facechain-quick-start-20c922b5dddad051.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-quick-start)
- [人物图像检测API详情](../../raw/_short/facechain-face-detection-api-3fa0c8f9a08beb3a.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-face-detection-api)
- [人物形象训练API详情](../../raw/_short/facechain-finetune-api-98000a80fe5f2fef.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-finetune-api)
- [图像擦除补全API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-erase-completion-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion-api-reference)
- [FaceChain人物写真生成模型计量计费](../../raw/_short/facechain-billing-eb89b38a921f33a8.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-billing)
- [人物实例分割API参考](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference/image-instance-segmentation-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation-api-reference)


