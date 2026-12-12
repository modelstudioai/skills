# get started with models model list image generation

百炼平台的图像生成模型列表涵盖通义千问 Qwen-Image、万相 Wan/Wanx、Z-Image 等自研模型，以及可灵（Kling）、Vidu 等第三方模型，能力覆盖文生图、图像编辑、多图参考生成、图像翻译与电商专用场景。本文按模型族梳理各模型的能力差异、计费单价、限流配额与地域可用性，供开发者选型与接入时参考。完整清单见 [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md)。

## 一、模型族与选型

### 1. Qwen-Image 系列（生成 + 编辑一体化）

| 模型 | 定位 | 输入模态 | 负向提示词 | 提示词改写 |
| --- | --- | --- | --- | --- |
| `qwen-image-3.0-pro` | 旗舰，密集信息排版、10px 小字、12 国语言 | Text + Image | 支持 | 支持 |
| `qwen-image-3.0` | 均衡版，4.5k token 指令，批量产出 | Text + Image | 支持 | 支持 |
| `qwen-image-2.1-pro` | 70 亿参数单流 DiT，原生 RGBA、最多 10 张参考图 | Text + Image | 不支持 | 支持 |
| `qwen-image-2.1-turbo` | 2.1 系列性价比版，开源 | Text + Image | 不支持 | 支持 |
| `qwen-image-2.0-pro` | 2.0 满血版，1k token 指令，文字渲染最强 | Text + Image | 支持 | 支持 |
| `qwen-image-2.0` | 2.0 加速版，效果/性能平衡 | Text + Image | 支持 | 支持 |

- 3.0 系列主打"复杂图文指令一次生成到位"，适合海报、网页、UI 界面、信息图等含密集文字的场景，详见 [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) 与 [qwen-image-3.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0.md)。
- 2.1 系列强调**原生透明（RGBA）**：可从文本生成普通或透明图像、编辑透明图层、从照片提取主体，并支持圆形/手绘标注/独立蒙版指定局部编辑区域，参见 [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md)。

> **注意**：`qwen-image-2.1-pro` 支持透明 RGBA 生成与主体提取，但**不支持一次请求拆出多个独立可叠加图层**；如需分层，只能按对象逐次提取。

> **注意**：`qwen-image-2.0-pro` 正文声明"功能等同于快照模型 `qwen-image-2.0-pro-2026-04-22`"，但同页"快照版本"章节列出的是 `qwen-image-2.0-pro-2026-06-22`，两处快照日期不一致。锁定版本前请以控制台实际可用的快照 ID 为准。

### 2. 万相 Wan / Wanx 系列

| 模型 | 能力 |
| --- | --- |
| `wan2.7-image-pro` / `wan2.7-image` | 文生图、文生组图、图生组图、图像编辑、多图参考、交互式编辑 |
| `wan2.6-image` | 图文一体化推理、多图创意融合、一致性、美学迁移、镜头光影控制 |
| `wan2.6-t2i` | 纯文生图，艺术风格控制、真实人像、长文本生图 |
| `wan2.5-t2i-preview` / `wan2.5-i2i-preview` | 文生图 / 指令式图像编辑，中英文与小语种文字生成 |
| `wan2.2-t2i-plus` / `wan2.2-t2i-flash` | 文生图，最大 200 万像素，plus 重细节、flash 重速度 |
| `wanx2.1-imageedit` | 预设编辑任务：风格化、线稿生图、局部重绘、外扩、超分 |
| `wanx2.1-t2i-plus` / `wanx2.1-t2i-turbo` | 2.1 文生图（北京地域命名） |
| `wan2.1-t2i-plus` / `wan2.1-t2i-turbo` | 同上能力的国际站命名（新加坡） |
| `wanx2.0-t2i-turbo` | 质感人像与创意设计，低价 |
| `wanx-v1` | 早期中英文文生图，多绘画风格 |

> **注意**：`wanx2.1-t2i-plus` 与 `wan2.1-t2i-plus`（turbo 同理）是同一代能力的两套模型 ID，前者仅在华北2（北京）列出、后者仅在新加坡列出，**模型名不可跨地域直接复用**，切换地域时需同步改模型 ID 与 Endpoint。

### 3. 专用工具类模型

- **图像翻译**：`qwen-mt-image`、`qwen-mt-image-2.0`，支持中/英/日等 11 种语言互译，保留原排版，支持术语定义、敏感词过滤、商品主体检测。可先在控制台 Playground 体验，见 [qwen-mt-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image-2-0.md)。
- **电商/设计**：`wanx-poster-generation-v1`（创意海报自动排版）、`wanx-virtualmodel` / `virtualmodel-v2`（虚拟模特换装换背景）、`shoemodel-v1`（鞋靴 AI 试穿）、`wanx-sketch-to-image-lite`（涂鸦作画，5 种风格）、`wanx-style-repaint-v1`（人像风格重绘）。
- **图像处理/检测**：`image-erase-completion`（按 mask 擦除补全，**不支持 prompt 驱动消除**）、`wanx-x-painting`（局部重绘）、`image-instance-segmentation`（像素级实例分割 mask）、`facechain-facedetect`（人脸质量校验，用于 facechain 微调前的数据筛查）。

### 4. 第三方模型

| 模型 | 供应商 | 特点 |
| --- | --- | --- |
| `kling/kling-v4-image-generation` | 可灵 AI | 文生图、参考图生图、组图、官方多图主体参考 |
| `kling/kling-v4-long-image-generation` | 可灵 AI | 电商详情页、网页设计长图 |
| `kling/kling-v3-omni-image-generation` | 可灵 AI | 系列组图，2K/4K 直出，影视级叙事 |
| `kling/kling-v3-image-generation` | 可灵 AI | 最多 10 张参考图，锁定主体/元素/色调 |
| `vidu/vidu-image-pro_reference2image` 等 reference2image 系列 | Vidu | 0–14 张参考图，参考生图/文生图/图片编辑 |
| `vidu/vidu-i2.5-fos` / `solis_reference2image` | Vidu | 自定义输出尺寸、一次多图、多格式与透明背景 |

Vidu 系列按质量/成本分档：`pro` > `image` > `q3-fast` / `q3.1-fast` > `lite` / `q2-fast`，其中 `viduq3-fast` 官方描述成本较 Pro 降低约 50%。

## 二、关键参数与能力约束

- **输入长度**：Qwen-Image 3.0 系列支持最大 **4.5k token** 输入；2.0 系列为 **1k token** 指令。
- **参考图数量**：`qwen-image-2.1-pro` 最多 10 张；`kling/kling-v3-image-generation` 最多 10 张；Vidu reference2image 系列 0–14 张。
- **分辨率**：Wan 2.0/2.1/2.2 文生图支持最大 **200 万像素**；Kling 与 Vidu 按 1K/2K/4K（或 1080P）档位计费；`z-image-turbo` 区分"标准"与"思考"两种生成模式。
- **文字渲染**：Qwen-Image 3.0 支持 10px 小字与 12 国语言原生渲染；`wan2.5-t2i-preview` 擅长中英文与小语种、结构化长文本与图表。
- **上下文长度字段**：绝大多数图像模型文档中"最大输入长度/输出长度/上下文长度"均为 `—`。

> **注意**：模型简介中提到的 4.5k / 1k token 指令上限，与"上下文限制"表格中的 `—` 并不对应。表格未填不代表无限制，实际约束请以对应 API 参考文档为准。

## 三、计费（华北2·北京，原价，元/张）

| 模型 | 单价 |
| --- | --- |
| `qwen-image-2.0-pro` | 0.5 |
| `qwen-image-2.0` / `wan2.7-image` / `wan2.6-image` / `wan2.6-t2i` / `wan2.5-*-preview` / `wan2.2-t2i-plus` / `wanx2.1-t2i-plus` | 0.2 |
| `wan2.7-image-pro` | 0.5 |
| `wan2.2-t2i-flash` / `wanx2.1-imageedit` / `wanx2.1-t2i-turbo` | 0.14 |
| `z-image-turbo` | 标准 0.1 / 思考 0.2 |
| `qwen-image-2.1-turbo` | 0.1 |
| `wanx2.0-t2i-turbo` | 0.04 |
| `wanx-v1` / `wanx-style-repaint-v1` / `wanx-sketch-to-image-lite` | 0.16 / 0.12 / 0.06 |
| `qwen-mt-image` / `qwen-mt-image-2.0` | 0.003 / 0.004 |

第三方模型计费方式不同：

- **按张 + 分辨率**：如 `kling/kling-v3-image-generation` 1K/2K 均 0.2；`kling-v3-omni` 4K 为 0.4；`vidu/vidu-image-pro_reference2image` 1080P 1.6875、2K 3.1875、4K 5.125。
- **按积分**：`kling/kling-v4-image-generation` 与 `kling-v4-long-image-generation` 为 0.025 元/积分，**输入参考图、参考主体与输出图像均计费**；`vidu/vidu-i2.5-fos` / `solis` 为 0.03125 元/积分，输入输出的图像与文本按 Token 换算积分。

> **注意**：以上均为原价，不含限时优惠；国际地域单价与国内不同（例如 `wan2.6-image` 新加坡 0.220177、`qwen-image-2.0-pro` 新加坡 0.550443）。部分工具类模型（`wanx-poster-generation-v1`、`virtualmodel-v2`、`shoemodel-v1`、`image-erase-completion`、`wanx-x-painting`、`facechain-facedetect`、`image-instance-segmentation`）文档标注"暂无公开定价信息"，接入前需在控制台确认。

## 四、限流与并发

- **RPM 常见档位**：Wan 2.5/2.6/2.7 与第三方模型多为 300；Wan 2.1/2.2、`wanx-*`、`z-image-turbo` 多为 120；`qwen-mt-image*` 为 60；`facechain-facedetect` 为 300。
- **低配额特例**：`qwen-image-2.0-pro` 北京与新加坡 RPM 均为 **2**，不适合线上批量调用，仅建议评测使用。
- **地域差异**：`wan2.6-t2i` 北京/法兰克福 RPM 60，新加坡 300，美国（弗吉尼亚）6000 且 TPM 60,000,000；`wan2.6-image` 美国同为 6000 RPM。`wan2.7-image` 东京额外标注 TPM 1,000,000。
- **TPM 限制**：`wanx-v1`、`wanx-style-repaint-v1`、`wanx-sketch-to-image-lite`、`wanx-virtualmodel` 为 3,000；`wanx-x-painting` 为 1,000,000。
- **并发（同时处理中任务数）**：
  - 可灵 v4 图像/长图：10（共享）。
  - Vidu 参考生图系列：5（共享）。同一 API Key 下 `vidu-image-pro`、`vidu-image-lite`、`vidu-image`、`viduq3-fast`、`viduq2-pro`、`viduq2-fast`、`viduq3.1-fast` 的 reference2image 运行中任务总数不得超过 5。

> **注意**：Vidu 各模型页对并发的描述不一致——`vidu-image-pro`、`vidu-image-lite`、`viduq3.1-fast`、`vidu-i2.5-*` 明确写出共享 5 并发，而 `vidu-image`、`viduq2-pro`、`viduq2-fast`、`viduq3-fast` 页面只列 RPM 300。但共享清单已包含这些模型，实际应按**共享 5 并发**做客户端排队与重试。

## 五、地域与部署

- **华北2（北京）**：全部模型均可用，是默认地域。
- **新加坡（国际部署）**：Qwen-Image 全系、Wan 2.1–2.7 主力模型、`z-image-turbo` 可用，单价高于北京。
- **日本（东京）/ 德国（法兰克福）/ 美国（弗吉尼亚）（全球部署）**：`wan2.7-image`（东京）、`wan2.6-image` 与 `wan2.6-t2i`（法兰克福、弗吉尼亚）价格与北京一致（0.2）。
- Qwen-Image 3.0 / 3.0-pro / 2.1 系列在六个地域（北京、新加坡、中国香港、东京、法兰克福、弗吉尼亚）均列出能力表。

> **注意**：`qwen-image-2.1-pro` / `2.1-turbo` 仅北京表格显式写明"负向提示词：不支持"，其余地域表格省略该项。省略不等于支持，跨地域调用时不要假设 `negative_prompt` 生效。

## 六、使用方式

1. **先体验后编码**：图像翻译可先用控制台 [Playground](https://bailian.console.aliyun.com/mt_image_playground) 验证效果；其他模型可在百炼控制台模型市场查看优惠与开通状态。
2. **选择模型 ID 与地域**：模型 ID、Endpoint、单价、RPM 四者绑定地域，切换地域需同步调整（参见上文 `wanx2.1-*` 与 `wan2.1-*` 的差异）。
3. **调用 API**：第三方模型有独立 API 参考，例如可灵图像生成与长图生成分别对应各自的 API Reference 文档，请求/响应结构与自研 Wan 系列不同，不能直接套用。
4. **异步任务与并发控制**：图像生成多为异步任务制，客户端需按 RPM 与"同时处理中任务数"双重约束做限流；共享并发模型建议统一队列管理。
5. **版本锁定**：对效果稳定性敏感的业务，使用快照版本（如 `qwen-image-2.0-2026-03-03`、`wan2.5-t2i-preview`）而非滚动更新的主版本。

## 七、限制与注意事项

- `image-erase-completion` 只接受 mask 指定区域，**不支持通过 prompt 描述要消除的内容**。
- `qwen-image-2.1-pro` 不支持单次请求输出多个可叠加还原的 RGBA 图层。
- `wanx-poster-generation-v1`、`wanx-virtualmodel`、`virtualmodel-v2`、`shoemodel-v1` 等工具模型无公开定价，商用前需确认计费口径。
- 第三方模型（可灵、Vidu）由各自供应商提供推理服务，SLA、内容审核策略与自研模型可能不同；积分类计费的输入侧也计费，多参考图场景成本会显著上升。
- 所有价格均为原价快照，实际以账单与控制台活动为准。

## 来源文档

- [qwen-image-3.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0)
- [qwen-image-2.1-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-pro)
- [qwen-image-2.1-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-1-turbo)
- [qwen-image-2.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0-pro)
- [qwen-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-2-0)
- [qwen-mt-image](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image)
- [qwen-mt-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-mt-image-2-0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-image-2-0)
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
- [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-image-generation)
- [wanx2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-turbo)
- [wanx2.0-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-0-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-0-t2i-turbo)
- [wanx-poster-generation-v1](../../raw/_short/wanx-poster-generation-v1-4789907bb9ad7880.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-poster-generation-v1)
- [wanx-sketch-to-image-lite](../../raw/_short/wanx-sketch-to-image-lite-8dac3bc2d1179eef.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-lite)
- [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0-pro)
- [wanx-style-repaint-v1](../../raw/_short/wanx-style-repaint-v1-263f38ea208f7a8e.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-style-repaint-v1)
- [wanx-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-v1)
- [wanx-virtualmodel](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-virtualmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-virtualmodel)
- [z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-turbo)
- [virtualmodel-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/virtualmodel-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/virtualmodel-v2)
- [wanx-x-painting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-x-painting.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-x-painting)
- [shoemodel-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/shoemodel-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/shoemodel-v1)
- [image-erase-completion](../../raw/_short/image-erase-completion-a4406c94956ddf76.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion)
- [facechain-facedetect](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/facechain-facedetect.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-facedetect)
- [image-instance-segmentation](../../raw/_short/model-image-instance-segmentation-5f046ae59c681103.md) · [官网](https://help.aliyun.com/zh/model-studio/model-image-instance-segmentation)
- [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-image-generation)
- [kling/kling-v4-long-image-generation](../../raw/_short/kling-v4-long-image-generation-7fafc13d4241e14f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-long-image-generation)
- [kling/kling-v3-image-generation](../../raw/_short/kling-v3-image-generation-bb95fc4435bd7d49.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-image-generation)
- [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-pro-reference2image)
- [kling/kling-v3-omni-image-generation](../../raw/_short/kling-v3-omni-image-generation-00a050d6e1dca59f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-omni-image-generation)
- [vidu/vidu-image_reference2image](../../raw/_short/vidu-image-reference2image-7e821c1528310c26.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-reference2image)
- [vidu/vidu-image-lite_reference2image](../../raw/_short/vidu-image-lite-reference2image-99d749cca4ba6359.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-lite-reference2image)
- [vidu/viduq2-pro_reference2image](../../raw/_short/viduq2-pro-reference2image-e1754bee1be8c0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-pro-reference2image)
- [vidu/viduq2-fast_reference2image](../../raw/_short/viduq2-fast-reference2image-8e4ef3717e4b44fa.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-fast-reference2image)
- [vidu/viduq3-fast_reference2image](../../raw/_short/viduq3-fast-reference2image-4c390633bdbaac3f.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-fast-reference2image)
- [vidu/vidu-i2.5-fos_reference2image](../../raw/_short/vidu-i2-5-fos-reference2image-f1c78315657fe477.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-fos-reference2image)
- [vidu/vidu-i2.5-solis_reference2image](../../raw/_short/vidu-i2-5-solis-reference2image-39e09043e76a3b0b.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-solis-reference2image)
- [vidu/viduq3.1-fast_reference2image](../../raw/_short/viduq3-1-fast-reference2image-09b0b9c98dde0e9a.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-1-fast-reference2image)


