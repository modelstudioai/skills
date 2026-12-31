---
source_url: https://help.aliyun.com/zh/model-studio/image-model
---

# 图像生成与编辑

比较千问图像、万相和 Z-Image 的文生图与编辑能力，按参考图数量、透明背景、局部改色或组图需求选择模型。

[![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af9.webp)

**千问图像生成与编辑**

设计海报、渲染室内空间、合成角色与场景，或提取透明素材。





](image-model/qwen-image-edit-guide.md)[![](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a9d.webp)

**万相图像生成与编辑**

编辑橱窗、更换相机材质、指定插画配色，或生成商品组图。





](image-model/wan-image-edit.md)

[推荐模型](#e1a2c3d4e5f1b)[图像尺寸与生成选项](#5bd93b7176yb7)[下载与保存图片](#6abae810fehug)

<a id="文生图"></a>

<a id="e1a2c3d4e5f02"></a>

<a id="e1a2c3d4e5f01"></a>

<a id="1255ee2cf19kw"></a>

<a id="25f28e763f3kl"></a>

## 文生图

-   <a id="29c51b3b75zh5"></a>
    
    [千问](image-model/qwen-image-edit-guide.md#image-create)　用标题、日期和版式描述生成海报。千问 3.5 可在同一画面排布多种文字和图形。
-   <a id="6c339bc578yf1"></a>
    
    <a id="e1a2c3d4e5f0e"></a>
    
    <a id="e1a2c3d4e5f0d"></a>
    
    万相 2.7 可[生成玩具店橱窗照片](image-model/wan-image-edit.md#image-create)、[用两套色板绘制海滨救生站](image-model/wan-image-edit.md#image-palette)，也可根据文字生成组图。生成 4K 图片时，使用 wan2.7-image-pro，关闭组图且不传参考图。
-   <a id="e1a2c3d4e5f05"></a>
    
    <a id="e1a2c3d4e5f04"></a>
    
    [Z-Image](../../../model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)　只需快速生成单张图片时，可使用 z-image-turbo。该模型不支持编辑。

<a id="图像编辑"></a>

<a id="e1a2c3d4e5f15"></a>

<a id="e1a2c3d4e5f14"></a>

## 图像编辑

-   用千问图像[修改图中文字](image-model/qwen-image-edit-guide.md#image-edit)，或[用线稿和两张实物图渲染阅读室](image-model/qwen-image-edit-guide.md#image-compose)。3.5 和 2.1 支持 1～10 张参考图，3.0 支持 1～3 张。
-   <a id="e1a2c3d4e5f18"></a>
    
    <a id="e1a2c3d4e5f17"></a>
    
    万相 2.7 支持 1～9 张参考图。可[用提示词把街景改成雪夜](image-model/wan-image-edit.md#image-prompt-edit)、[更换相机外壳材质](image-model/wan-image-edit.md#image-blend)，或[用一张商品照生成组图](image-model/wan-image-edit.md#image-series)。要[框选局部区域进行编辑](image-model/wan-image-edit.md#image-edit)，每张图最多可指定两个选框。

<a id="推荐模型"></a>

<a id="e1a2c3d4e5f1b"></a>

<a id="e1a2c3d4e5f1a"></a>

## 推荐模型

用千问图像 3.5 [继续编辑上一轮生成的图片](image-model/qwen-image-edit-guide.md#image-continue)。千问图像 3.5 和 2.1 支持[合成四张参考图](image-model/qwen-image-edit-guide.md#ec1bc82f88x04)和[提取透明素材](image-model/qwen-image-edit-guide.md#image-alpha)。需要[交替输出文字和图片](image-model/wan-image-edit.md#image-interleave)时，使用 wan2.6-image。

| 模型 ID（Model ID） | 适用场景 | 文生图 | 编辑 | 最大输出数 | 最大总像素（以正方形为例） |
| --- | --- | --- | --- | --- | --- |
| qwen-image-3.5 | 持续编辑、输出透明背景图片、多图合成 | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-3.0-pro` | 复杂版面生成、小字渲染、多语言字体 | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-3.0` | 同上，生成速度更快 | 支持 | 支持 | 6 | 2048x2048 |
| `wan2.7-image-pro` | 文字渲染、品牌色、角色一致性多图生成、多图编辑 | 支持 | 支持 | 非组图 4 张<br>组图最多 12 张 | 4096 × 4096（非组图文生图）<br>2048 × 2048（编辑或组图） |
| `wan2.7-image` | 同上，生成速度更快，最高2K | 支持 | 支持 | 非组图 4 张<br>组图最多 12 张 | 2048x2048 |
| `z-image-turbo` | 快速生成、低成本、写实人像 | 支持 | 不支持 | 1 | 2048x2048 |

<a id="接入与调用"></a>

<a id="23ac07f22beyj"></a>

## 接入与调用

[控制台体验](https://bailian.console.aliyun.com/model/experience/vision/imageGenerate) · [万相官网](https://tongyi.aliyun.com/wan)

<a id="52fe871aee8n2"></a>

在控制台切换到目标地域，选择模型，输入提示词并提交。通过 API 调用时，请使用同一地域的模型、业务空间和 API Key。请设置 `DASHSCOPE_API_KEY`，并将示例中的 `{WorkspaceId}` 替换为同一地域的业务空间 ID。

[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) · [Workspace ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) · [配置环境变量](../../../model-api-reference/preparations/get-api-key.md#20b17d4430qvt) · [SDK](../../../model-api-reference/preparations/install-sdk.md) · [Base URL](../../../model-api-reference/preparations/base-url.md)

<a id="313139d6e2grg"></a>

在千问和万相 2.7 的 DashScope 请求中，将一条图像描述放入 `input.messages[].content[].text`。文生图时省略图片输入。千问的 OpenAI 兼容接口使用 `prompt`。

同步调用直接返回结果。异步调用先返回 `task_id`，请在提交任务的地域查询状态，成功后再下载图片。

| 模型 | 同步请求 | 异步提交与查询 |
| --- | --- | --- |
| 千问 3.5 / 3.0 / 2.1 | <a id="4df3fe32e3vgd"></a><br><br><a id="20d2a7a72bgev"></a><br><br>[DashScope](../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md#6740266-sync-title) · [OpenAI](../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md#6740266-openai-title) | [DashScope](../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md#6740266-async-title) |
| 万相 2.7 | [DashScope](../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md#wan27-sync-title) | [DashScope](../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md#wan27-async-title) |
| z-image-turbo | [DashScope](../../../model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md#39337f0fd0wzt) | — |

<a id="accordion-dashscope-cli"></a>

DashScope CLI

<a id="code-block"></a>

```bash
export DASHSCOPE_HTTP_BASE_URL="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1"
dashscope image-synthesis create -m qwen-image-3.5 -p "一册翻开的书，蓝色书页像波浪一样展开，米白色背景" -n 1
```

[DashScope SDK Expert](../../../model-api-reference/preparations/dashscope-sdk-expert.md)

<a id="图像尺寸与生成选项"></a>

<a id="5bd93b7176yb7"></a>

## 图像尺寸与生成选项

<a id="527b35fad3899"></a>

在[文生图提示词](../../use-cases/text-to-image-prompt.md)中写清主体、场景和构图。将需要准确显示的文字放在引号内，说明位置和大小。长段文字容易出现错漏，生成后请逐字核对。

<a id="ebc41fe492cyx"></a>

DashScope 使用星号（`1024*1024`），千问 OpenAI 兼容接口使用字母 x（`1024x1024`）。下表按宽高比列出示例。分辨率范围按总像素计算。

| 文生图模型 | 总像素范围 | 默认值 |
| --- | --- | --- |
| Qwen-Image 3.5 / 3.0 / 2.1 | 512 × 512 – 2048 × 2048 | 自动选择 |
| Qwen-Image 2.0 | 512 × 512 – 2048 × 2048 | 2048 × 2048 |
| wan2.7-image-pro | 768 × 768 – 4096 × 4096 | 2K |
| wan2.7-image | 768 × 768 – 2048 × 2048 | 2K |

使用千问图像时，按下表 2K 列的具体宽高设置 `size`。wan2.6-image 的 `1K` 档位仅用于普通编辑。图文混排时如需指定尺寸，请填写具体宽高。

| 宽高比 | 4K (wan2.7-image-pro) | 2K (Qwen-Image / Wan 2.7) | 1K (wan2.6-image) |
| --- | --- | --- | --- |
| 1:1 | 4096 × 4096 | 2048 × 2048 | 1280 × 1280 |
| 16:9 | 4096 × 2304 | 2688 × 1536 | 1696 × 960 |
| 9:16 | 2304 × 4096 | 1536 × 2688 | 960 × 1696 |
| 4:3 | 4096 × 3072 | 2368 × 1728 | 1472 × 1104 |
| 3:4 | 3072 × 4096 | 1728 × 2368 | 1104 × 1472 |

-   <a id="5ad5ca93c187i"></a>
    
    **Qwen-Image 3.5** 自动选择尺寸。文生图和编辑默认使用 `agent` 改写提示词，也可将 `prompt_extend_mode` 设为 `direct`。
-   **Qwen-Image 3.0 / 2.1** 默认自动推荐尺寸。文生图可用 `prompt_extend_mode` 选择 `direct` 或 `agent`，编辑时只支持 `direct`。
-   <a id="e3f4a5b6c7d50"></a>
    
    <a id="f0a1b2c3d4e57"></a>
    
    **Wan 2.7** 只有 wan2.7-image-pro 在无输入图片、关闭组图时支持 4K。生成系列图时，`n` 是返回张数上限。指定色板和思考模式时需关闭组图，思考模式还要求没有图片输入。使用组图时上限为 2K。

<a id="fe3018ccc6uxn"></a>

<a id="bf1b2c3d4e7h3"></a>

同一批图片需要构图连贯时，用万相 2.7 的组图模式。只需要多个独立结果时，按对应模型的参数说明设置 `n`。每次请求的输出张数和分辨率会影响费用。

<a id="下载与保存图片"></a>

<a id="6abae810fehug"></a>

## 下载与保存图片

临时图片 URL 有效期为 24 小时。生成成功后请及时下载图片，并将需要长期保存的文件转存到自己的存储空间，例如 OSS。

<a id="image-download-domains"></a>

**下载域名白名单**：临时图片 URL 中的 OSS 域名可能变化。如果防火墙限制出站访问，请联系客户经理获取最新的下载域名列表。常见域名格式为 `dashscope-{标识}.oss-accelerate.aliyuncs.com` 或 `dashscope-{标识}.oss-cn-{地域}.aliyuncs.com`。

异步调用时，可在前 30 秒每 3 秒查询一次，之后逐步延长间隔。为轮询设置超时时间。遇到 HTTP 429 或 `Throttling` 时，降低请求频率并检查[限流规则](../../get-started-with-models/rate-limit.md)。

仅使用有权使用的素材。发布前请核对商标、肖像及受版权保护内容的授权范围。

<a id="计费与限流"></a>

<a id="t2i_billing_h"></a>

## 计费与限流

-   计费详情请参见[模型调用计费](../../test-1/model-pricing.md)。
-   限流详情请参见[限流](../../get-started-with-models/rate-limit.md)。

> 调用万相模型时，账户需有可用余额。

<a id="常见问题"></a>

<a id="c27080cae8905"></a>

## 常见问题

**调用 API 返回 `DataInspectionFailed`，如何处理？**

输入或输出未通过[内容安全审核](../../../model-api-reference/preparations/error-code.md#f836121381tv2)。请根据返回信息检查提示词和参考图片，调整后重试。

**[体验中心](https://bailian.console.aliyun.com/model/experience/vision/imageGenerate)如何清空当前对话？**

点击控制台右上角**清空当前对话**。

<a id="错误码"></a>

<a id="OajFO"></a>

### 错误码

调用失败时，请根据返回的[错误码](../../../model-api-reference/preparations/error-code.md)排查。

<a id="api-参考"></a>

<a id="189eed0801tx2"></a>

## API 参考

-   [千问图像 3.5 / 3.0 / 2.1](../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md)
-   千问图像 2.0 · [文生图](../../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md) · [图像编辑](../../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-edit-api.md)
-   [万相 2.7 图像生成与编辑](../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)
-   [万相 2.6 图像生成与编辑](../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md)
-   [万相 2.5 图像编辑](../../../model-api-reference/image-generation/wan-image-api-reference/wan2-5-image-edit-api-reference.md)
-   [万相文生图 V2](../../../model-api-reference/image-generation/wan-image-api-reference/text-to-image-v2-api-reference.md)
-   [Z-Image 文生图](../../../model-api-reference/image-generation/z-image-generation-api-reference/z-image-api-reference.md)

<a id="从闭源模型迁移到百炼"></a>

<a id="mg1a2b3c4d5e02"></a>

<a id="mg1a2b3c4d5e01"></a>

## 从闭源模型迁移到百炼

如果您正在使用 Nano Banana、GPT Image、Midjourney 或 Seedream，可参考下表选择对应的百炼模型。

| 能力档位 | 闭源模型代表 | 百炼推荐 |
| --- | --- | --- |
| 高质量 | Nano Banana Pro、GPT Image、Seedream 4.0 | qwen-image-3.5、`wan2.7-image-pro` |
| 平衡 | Imagen 4 Ultra、Midjourney v7 | `qwen-image-3.0`、`wan2.7-image` |
| 快速低成本 | FLUX.2 | `z-image-turbo` |

<a id="所有模型"></a>

<a id="e1a2c3d4e5f6e"></a>

<a id="e1a2c3d4e5f6d"></a>

## 所有模型

<a id="wan"></a>

<a id="e1a2c3d4e5f70"></a>

<a id="e1a2c3d4e5f6f"></a>

### Wan

<table><thead><tr><th><strong>模型 ID（Model ID）</strong></th><th><strong>文生图</strong></th><th><strong>编辑</strong></th><th><strong>最大输出数</strong></th><th><strong>最大总像素（以正方形为例）</strong></th></tr></thead><tbody><tr><td><p><code>wan2.7-image-pro</code></p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>非组图 4 张<br>组图最多 12 张</p></td><td><p>4096 × 4096（非组图文生图）<br>2048 × 2048（编辑或组图）</p></td></tr><tr><td><p><code>wan2.7-image</code></p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>非组图 4 张<br>组图最多 12 张</p></td><td><p>2048x2048</p></td></tr><tr><td><p><code>wan2.6-t2i</code></p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>4</p></td><td><p>1440x1440</p></td></tr><tr><td><p><code>wan2.6-image</code></p></td><td><p>图文混排</p></td><td><p>支持</p></td><td><p>4（编辑）<br>5（图文混排）</p></td><td><p>2048 × 2048（编辑）<br>1280 × 1280（图文混排）</p></td></tr><tr><td><p><code>wan2.5-t2i-preview</code></p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>4</p></td><td><p>1440x1440</p></td></tr><tr><td><p><code>wan2.5-i2i-preview</code></p></td><td><p>不支持</p></td><td><p>支持</p></td><td><p>4</p></td><td><p>1280x1280</p></td></tr><tr><td><p><code>wan2.2-t2i-plus</code></p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>4</p></td><td><p>1440x1440</p></td></tr><tr><td><p><code>wan2.2-t2i-flash</code></p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>4</p></td><td><p>1440x1440</p></td></tr><tr><td><p><code>wan2.1-t2i-plus</code></p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>4</p></td><td><p>1440x1440</p></td></tr><tr><td><p><code>wan2.1-t2i-turbo</code></p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>4</p></td><td><p>1440x1440</p></td></tr><tr><td colspan="5"><strong>Legacy</strong></td></tr><tr><td><p><code>wanx2.1-imageedit</code></p><blockquote><p>仅支持北京地域</p></blockquote></td><td><p>不支持</p></td><td><p>支持</p></td><td><p>1</p></td><td><p>1024x1024</p></td></tr></tbody></table>

<a id="qwen-image"></a>

<a id="e1a2c3d4e5fee"></a>

<a id="e1a2c3d4e5fed"></a>

### Qwen Image

| 模型 ID（Model ID） | 文生图 | 编辑 | 最大输出数 | 最大总像素（以正方形为例） |
| --- | --- | --- | --- | --- |
| `qwen-image-2.1-pro` | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-2.1-turbo` | 支持 | 支持 | 6 | 2048x2048 |
| qwen-image-3.5 | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-3.0-pro` | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-3.0` | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-2.0-pro` | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-2.0-pro-2026-06-22` | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-2.0-pro-2026-04-22` | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-2.0-pro-2026-03-03` | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-2.0` | 支持 | 支持 | 6 | 2048x2048 |
| `qwen-image-2.0-2026-03-03` | 支持 | 支持 | 6 | 2048x2048 |

<a id="z-image"></a>

<a id="e1a2c3d4e60a3"></a>

<a id="e1a2c3d4e60a2"></a>

### Z-Image

| 模型 ID（Model ID） | 文生图 | 编辑 | 最大输出数 | 最大总像素（以正方形为例） |
| --- | --- | --- | --- | --- |
| `z-image-turbo` | 支持 | 不支持 | 1 | 2048x2048 |
