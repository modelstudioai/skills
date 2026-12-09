# get started with models model list image generation

百炼平台提供丰富的图像生成模型，涵盖 Qwen-Image 系列、万相（Wan）系列以及第三方模型（可灵 AI、Vidu），支持文生图、图像编辑、图片翻译、虚拟模特等多种场景。本文汇总各模型的核心能力、定价与限流信息，帮助开发者快速选型并接入。完整模型目录见 [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md)。

---

## 一、Qwen-Image 系列

Qwen-Image 系列由通义千问团队推出，主打文字渲染、多语言支持和图文一体化生成与编辑。

### 1.1 模型概览

| 模型 | 定位 | 输入模态 | 负向提示词 | 提示词改写 | 北京单价（元/张） | RPM |
|------|------|----------|-----------|-----------|------------------|-----|
| [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) | 旗舰版，4.5k token 输入，10px 小字渲染，12 国语言 | Text + Image | ✅ | ✅ | — | — |
| qwen-image-3.0 | 加速版，批量产出性价比优 | Text + Image | ✅ | ✅ | — | — |
| qwen-image-2.1-pro | 70 亿参数 DiT，原生 RGBA 透明图，最多 10 张参考图编辑 | Text + Image | ❌ | ✅ | — | — |
| qwen-image-2.1-turbo | 轻量高性价比，生成与编辑一体 | Text + Image | ❌ | ✅ | 0.1 | — |
| qwen-image-2.0-pro | 满血版，1k token 指令，最强文字渲染 | Text + Image | ✅ | ✅ | 0.5 | 2 |
| qwen-image-2.0 | 加速版，效果与性能平衡 | Text + Image | ✅ | ✅ | 0.2 | 120 |

> **注意**：`qwen-image-2.0-pro` 的 RPM 仅为 **2**，远低于同系列其他模型（如 `qwen-image-2.0` 为 120）。高并发场景请优先选择加速版或 2.1/3.0 系列。详见 [qwen-image-2.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0-pro.md) 和 [qwen-image-2.0](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-0.md)。

### 1.2 关键特性

- **文字渲染**：3.0 系列支持最大 4.5k token 输入、10px 小字精准渲染、12 国语言及多种字体原生渲染；2.0 系列支持 1k token 指令。
- **透明图生成**：2.1 系列原生支持 RGBA 透明图像生成与主体提取，但不支持一次请求拆分多个独立图层。
- **多图参考编辑**：2.1-pro 支持最多 10 张参考图，可通过圆形标注、手绘标注或蒙版指定局部编辑区域。
- **部署区域**：3.0 和 2.1 系列覆盖华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚）共 6 个区域；2.0 系列仅覆盖北京和新加坡。

### 1.3 快照版本

部分模型提供日期快照版本以锁定行为：
- `qwen-image-2.0-pro` → `qwen-image-2.0-pro-2026-04-22`（另有 `2026-06-22` 快照）
- `qwen-image-2.0` → `qwen-image-2.0-2026-03-03`

---

## 二、图片翻译模型

| 模型 | 功能 | 北京单价（元/张） | RPM |
|------|------|------------------|-----|
| qwen-mt-image | 11 语言图片翻译，支持术语定义、敏感词过滤、商品主体检测 | 0.003 | 60 |
| qwen-mt-image-2.0 | 同上，升级版本 | 0.004 | 60 |

两个模型均仅部署于华北2（北京），可通过控制台 Playground 在线体验。

---

## 三、万相（Wan）系列

万相系列覆盖从文生图到图像编辑的完整链路，按版本号从高到低排列。

### 3.1 新一代模型（2.5+）

| 模型 | 核心能力 | 北京单价（元/张） | RPM |
|------|---------|------------------|-----|
| wan2.7-image-pro | 文生图/组图、图生组图、交互式编辑、多图参考，旗舰版 | 0.5 | 300 |
| wan2.7-image | 同上，标准版 | 0.2 | 300 |
| wan2.6-image | 图文一体化推理，多图创意融合，美学迁移与光影控制 | 0.2 | 300 |
| wan2.6-t2i | 纯文生图，艺术风格控制、真实人像、长文本生图 | 0.2 | 60 |
| wan2.5-i2i-preview | 图像编辑，指令控制，多图参考，文字生成 | 0.2 | 300 |
| wan2.5-t2i-preview | 文生图，中英文及小语种文字，结构化长文本/图表生成 | 0.2 | 300 |

> **注意**：`wan2.6-t2i` 在北京的 RPM 为 **60**，而同价位的 `wan2.6-image` 为 **300**。如需高并发文生图，建议评估 `wan2.6-image` 是否满足需求。参见 [wan2.6-t2i](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-t2i.md)。

### 3.2 经典模型（2.0–2.2）

| 模型 | 核心能力 | 北京单价（元/张） | RPM |
|------|---------|------------------|-----|
| wan2.2-t2i-flash | 快速文生图，最大 200 万像素，多风格 | 0.14 | 120 |
| wan2.2-t2i-plus | 丰富细节文生图，最大 200 万像素 | 0.2 | 120 |
| wanx2.1-imageedit | 预设编辑任务 + 指令式编辑（风格化、线稿、局部重绘、超分等） | 0.14 | 120 |
| wanx2.1-t2i-plus / wan2.1-t2i-plus | 文生图 Plus，丰富细节（wanx 前缀为北京部署，wan 前缀为新加坡部署） | 0.2 / 0.367 | 120 |
| wanx2.1-t2i-turbo / wan2.1-t2i-turbo | 文生图 Turbo，更快速度 | 0.14 / 0.183 | 120 |
| wanx2.0-t2i-turbo | 质感人像与创意设计 | 0.04 | 120 |

> **注意**：`wanx2.1-t2i-plus` 与 `wan2.1-t2i-plus` 功能相同但部署区域不同（前者北京，后者新加坡），价格因区域而异。`wanx2.1-t2i-turbo` 与 `wan2.1-t2i-turbo` 同理。选型时请根据业务所在区域选择对应前缀的模型。

### 3.3 专用工具模型

| 模型 | 用途 | 北京单价（元/张） | RPM |
|------|------|------------------|-----|
| wanx-poster-generation-v1 | 创意海报自动生成（背景 + 文字排版） | 暂无公开定价 | 120 |
| wanx-sketch-to-image-lite | 涂鸦作画（5 种风格：扁平插画、油画、二次元、3D 卡通、水彩） | 0.06 | 120 |
| wanx-style-repaint-v1 | 人像风格重绘 | 0.12 | 120 |
| wanx-v1 | 中英文文生图（水彩、油画、中国画、素描等风格） | 0.16 | 120 |
| wanx-x-painting | 图像局部重绘（基于 Composer 框架） | 暂无公开定价 | 120 |
| wanx-virtualmodel / virtualmodel-v2 | 虚拟模特（商品展示图模特替换） | 暂无公开定价 | 120 |
| shoemodel-v1 | 鞋靴 AI 试穿 | 暂无公开定价 | 120 |
| facechain-facedetect | 人脸检测（facechain 微调前置校验） | 暂无公开定价 | 300 |
| image-instance-segmentation | 人物实例分割（像素级 mask） | 暂无公开定价 | 120 |
| image-erase-completion | 图像擦除补全（移除人物/物体/水印，不支持 [prompt](prompt.md) 消除） | 暂无公开定价 | 120 |

---

## 四、Z-Image 模型

| 模型 | 核心能力 | 北京单价（元/张） | RPM |
|------|---------|------------------|-----|
| z-image-turbo | 60 亿参数、8 步推理，照片级真实感，中英双语文字渲染 | 标准 0.1 / 思考 0.2 | 120 |

该模型区分"标准"和"思考"两种生成模式，思考模式价格翻倍。部署于北京和新加坡。

---

## 五、第三方模型

### 5.1 可灵 AI（Kling）

| 模型 | 核心能力 | 计费方式 | RPM | 并发 |
|------|---------|---------|-----|------|
| kling/kling-v4-image-generation | 文生图、参考图生图、组图、多图主体参考 | 0.025 元/积分 | 300 | 10（共享） |
| kling/kling-v4-long-image-generation | 电商详情页 / 网页设计长图 | 0.025 元/积分 | 300 | 10（共享） |
| kling/kling-v3-image-generation | 最多 10 张参考图，风格转绘、人像参考、局部重绘 | 1K/2K: 0.2 元/张 | 300 | — |
| kling/kling-v3-omni-image-generation | 影视级叙事画面，系列组图，2K/4K 直出 | 1K/2K: 0.2, 4K: 0.4 元/张 | 300 | — |

v4 系列按积分计费，输入参考图和输出图像均消耗积分；v3 系列按张计费。调用方式请参见对应的 API 参考文档。

### 5.2 Vidu

| 模型 | 定位 | 1K 单价（元/张） | 2K | 4K | RPM | 并发 |
|------|------|-----------------|-----|-----|-----|------|
| vidu/vidu-image-pro_reference2image | Pro 版，复杂逻辑与工业级稳定性 | 1.6875 (1080P) | 3.1875 | 5.125 | 300 | 5（共享） |
| vidu/vidu-image_reference2image | 标准版，中英文字渲染、UI/图表还原 | 0.625 | 1.0 | 1.469 | 300 | — |
| vidu/vidu-image-lite_reference2image | Lite 版，低成本 | 0.3125 (1080P) | 0.344 | 0.406 | 300 | 5（共享） |
| vidu/viduq3-fast_reference2image | Q3 Fast，高速高质低成本 | 0.469 | 0.781 | 1.094 | 300 | — |
| vidu/viduq3.1-fast_reference2image | Q3.1 Fast，分辨率与画幅比例可控 | 0.25 | 0.344 | 0.719 | 300 | 5（共享） |
| vidu/viduq2-pro_reference2image | Q2 Pro，专业设计/漫剧制作 | 0.9375 | 0.9375 | 1.719 | 300 | — |
| vidu/viduq2-fast_reference2image | Q2 Fast，语义理解提升 | 0.281 | — | — | 300 | — |
| vidu/vidu-i2.5-fos_reference2image | I2.5 FOS，自定义尺寸、多图、透明背景 | 0.03125 元/积分 | — | — | 300 | 5（共享） |
| vidu/vidu-i2.5-solis_reference2image | I2.5 Solis，同上 | 0.03125 元/积分 | — | — | 300 | 5（共享） |

所有 Vidu 参考生图模型均支持 0–14 张参考图输入。

> **注意**：Vidu 参考生图系列中多个模型**共享 5 个并发数**（同一 API Key 下运行状态任务总数不超过 5），包括 pro、lite、标准版、q3-fast、q2-pro、q2-fast、q3.1-fast 以及 i2.5 系列。高并发场景需特别注意此限制。详见 [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md)。

---

## 六、选型建议速查

| 场景 | 推荐模型 | 理由 |
|------|---------|------|
| 高精度文字渲染（海报/试卷/菜单） | qwen-image-3.0-pro | 4.5k token、10px 小字、12 国语言 |
| 日常批量文生图 | qwen-image-3.0 / wan2.7-image | 性价比优，RPM 高 |
| 图像编辑 + 透明图 | qwen-image-2.1-pro/turbo | 原生 RGBA、多图参考编辑 |
| 极致低成本文生图 | wanx2.0-t2i-turbo | 0.04 元/张 |
| 图片翻译/本地化 | qwen-mt-image-2.0 | 11 语言，0.004 元/张 |
| 电商虚拟模特 | virtualmodel-v2 / shoemodel-v1 | 专用模特替换 |
| 影视级分镜/概念图 | kling/kling-v3-omni-image-generation | 4K 直出，系列组图 |
| 高分辨率参考生图（4K） | vidu/vidu-image-pro_reference2image | 最高 4K，工业级稳定性 |

---

## 七、通用注意事项

1. **区域与定价差异**：同一模型在不同区域的价格可能不同（国际区域通常略高于北京），请以实际部署区域的价格为准。
2. **限流共享**：部分第三方模型（可灵 v4、Vidu 系列）存在并发数共享机制，同一 API Key 下多个模型共用并发配额。
3. **快照版本**：生产环境建议使用带日期后缀的快照版本（如 `qwen-image-2.0-pro-2026-04-22`），避免模型更新导致输出变化。
4. **活动优惠**：本文所列价格均为原价，实际费用请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看限时优惠。
5. **推理服务供应商**：Qwen-Image、万相、Z-Image 系列均由阿里云百炼提供推理服务；可灵系列由可灵 AI 提供；Vidu 系列由 Vidu 提供。

## 来源文档

- [qwen-image-3.0-pro](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-0-pro.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-image-3-0-pro)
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
- [图像生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-image-generation)
- [wan2.2-t2i-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-flash)
- [wan2.2-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-2-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-2-t2i-plus)
- [wanx2.1-imageedit](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-imageedit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-imageedit)
- [wanx2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-plus)
- [wan2.1-t2i-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-plus)
- [wan2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wan2-1-t2i-turbo)
- [wanx2.1-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-1-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-1-t2i-turbo)
- [wanx2.0-t2i-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx2-0-t2i-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx2-0-t2i-turbo)
- [wanx-poster-generation-v1](../../raw/_short/wanx-poster-generation-v1-4789907bb9ad7880.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-poster-generation-v1)
- [wanx-style-repaint-v1](../../raw/_short/wanx-style-repaint-v1-263f38ea208f7a8e.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-style-repaint-v1)
- [wanx-sketch-to-image-lite](../../raw/_short/wanx-sketch-to-image-lite-8dac3bc2d1179eef.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-sketch-to-image-lite)
- [wanx-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-v1)
- [wanx-x-painting](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-x-painting.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-x-painting)
- [wanx-virtualmodel](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/wanx-virtualmodel.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-virtualmodel)
- [z-image-turbo](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/z-image-turbo.md) · [官网](https://help.aliyun.com/zh/model-studio/z-image-turbo)
- [virtualmodel-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/virtualmodel-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/virtualmodel-v2)
- [shoemodel-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/shoemodel-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/shoemodel-v1)
- [facechain-facedetect](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-image-generation/facechain-facedetect.md) · [官网](https://help.aliyun.com/zh/model-studio/facechain-facedetect)
- [image-instance-segmentation](../../raw/_short/model-image-instance-segmentation-5f046ae59c681103.md) · [官网](https://help.aliyun.com/zh/model-studio/model-image-instance-segmentation)
- [image-erase-completion](../../raw/_short/image-erase-completion-a4406c94956ddf76.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erase-completion)
- [kling/kling-v4-image-generation](../../raw/_short/kling-v4-image-generation-bb497c802abba4de.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-image-generation)
- [kling/kling-v4-long-image-generation](../../raw/_short/kling-v4-long-image-generation-7fafc13d4241e14f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v4-long-image-generation)
- [vidu/vidu-image_reference2image](../../raw/_short/vidu-image-reference2image-7e821c1528310c26.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-reference2image)
- [vidu/vidu-image-pro_reference2image](../../raw/_short/vidu-image-pro-reference2image-e43b5b00850a669a.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-pro-reference2image)
- [vidu/vidu-image-lite_reference2image](../../raw/_short/vidu-image-lite-reference2image-99d749cca4ba6359.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-image-lite-reference2image)
- [vidu/viduq2-fast_reference2image](../../raw/_short/viduq2-fast-reference2image-8e4ef3717e4b44fa.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-fast-reference2image)
- [vidu/viduq2-pro_reference2image](../../raw/_short/viduq2-pro-reference2image-e1754bee1be8c0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq2-pro-reference2image)
- [vidu/viduq3-fast_reference2image](../../raw/_short/viduq3-fast-reference2image-4c390633bdbaac3f.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-fast-reference2image)
- [kling/kling-v3-image-generation](../../raw/_short/kling-v3-image-generation-bb95fc4435bd7d49.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-image-generation)
- [vidu/vidu-i2.5-fos_reference2image](../../raw/_short/vidu-i2-5-fos-reference2image-f1c78315657fe477.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-fos-reference2image)
- [vidu/vidu-i2.5-solis_reference2image](../../raw/_short/vidu-i2-5-solis-reference2image-39e09043e76a3b0b.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-i2-5-solis-reference2image)
- [vidu/viduq3.1-fast_reference2image](../../raw/_short/viduq3-1-fast-reference2image-09b0b9c98dde0e9a.md) · [官网](https://help.aliyun.com/zh/model-studio/viduq3-1-fast-reference2image)
- [kling/kling-v3-omni-image-generation](../../raw/_short/kling-v3-omni-image-generation-00a050d6e1dca59f.md) · [官网](https://help.aliyun.com/zh/model-studio/kling-v3-omni-image-generation)


