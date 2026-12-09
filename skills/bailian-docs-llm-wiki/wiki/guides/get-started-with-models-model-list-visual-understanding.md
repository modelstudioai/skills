# get started with models model list visual understanding

百炼平台的视觉理解模型列表涵盖通用多模态理解、OCR 文字识别和 GUI 界面交互三大方向，当前包含 `qwen3-vl-plus`、`qwen-vl-ocr`、`qwen3.5-ocr` 和 `gui-plus` 四个模型系列。所有模型的推理服务均由阿里云百炼提供，输入支持图像（部分支持视频），输出统一为文本。开发者可根据任务类型选择合适的模型，并关注各模型在上下文长度、功能支持和部署区域上的差异。

## 支持的模型与核心能力

### qwen3-vl-plus — 通用视觉理解

Qwen3 系列旗舰视觉理解模型，融合思考模式与非思考模式，支持视觉 coding、空间感知、多模态推理及超长视频理解。详见 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md)。

| 特性 | 说明 |
|---|---|
| 输入模态 | Text、Image、Video |
| Function Calling | 华北2（北京）支持，其他区域不支持 |
| 结构化输出 | 全区域支持 |
| Cache 缓存 | 全区域支持 |
| 批量推理 | 仅华北2（北京）支持 |
| 前缀续写 | 全区域支持 |

### qwen-vl-ocr — OCR 文字识别

基于 Qwen-VL 训练的 OCR 专用模型，聚合图文识别、解析、处理类任务。当前版本等同于快照 `qwen-vl-ocr-2025-11-20`，基于 Qwen-VL3 架构升级，文档解析与文字定位能力显著提升。详见 [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md)。

| 特性 | 说明 |
|---|---|
| 输入模态 | Text、Image（海外快照版仅 Image） |
| Function Calling / 结构化输出 | 均不支持 |
| 批量推理 | 仅华北2（北京）主版本支持 |

> **注意**：`qwen-vl-ocr` 主版本在华北2（北京）支持批量推理，但其快照版本 `qwen-vl-ocr-2025-11-20` 在同一区域不支持批量推理。此外，海外区域的快照版本输入模态仅为 Image（不含 Text），与主版本存在差异，接入时需注意区分。

### qwen3.5-ocr — 新一代 OCR

Qwen3.5 系列 OCR 模型，在文档解析、文本定位、关键信息提取方面全面升级，尤其擅长身份证、驾驶证等业务卡证的抽取场景。详见 [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md)。

| 特性 | 说明 |
|---|---|
| 输入模态 | 仅 Image |
| 部署区域 | 仅华北2（北京） |
| Function Calling / 结构化输出 / 缓存 / 批量推理 | 均不支持 |

### gui-plus — GUI 界面交互

面向手机端与电脑端图形界面的理解与交互模型，支持跨平台界面理解、多步任务规划及多智能体协作。详见 [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md)。

| 特性 | 说明 |
|---|---|
| 输入模态 | Text、Image |
| 部署区域 | 仅华北2（北京） |
| Function Calling | 主版本不支持；快照 `gui-plus-2026-02-26` 支持 |
| 思考模式 | 仅快照 `gui-plus-2026-02-26` 支持 |

> **注意**：`gui-plus` 主版本不支持 Function Calling，但快照版本 `gui-plus-2026-02-26` 新增了 Function Calling 和思考模式支持。如需工具调用能力，应显式指定快照版本名称。

## 关键参数对比

### 上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 | 思考模式最大输入 | 最大思维链 |
|---|---|---|---|---|---|
| qwen3-vl-plus | 262,144 | 260,096 | 32,768 | 258,048 | 81,920 |
| qwen-vl-ocr | 38,192 | 30,000 | 8,192 | — | — |
| qwen3.5-ocr | 65,536 | 49,152 | 16,384 | — | — |
| gui-plus | 256,000 | 254,976 | 32,768 | — | — |
| gui-plus-2026-02-26 | 256,000 | 253,952 | 32,768 | 5,209 | 80,896 |

### 价格概览（华北2-北京，元/百万 tokens）

| 模型 | 输入价格 | 输出价格 | 备注 |
|---|---|---|---|
| qwen3-vl-plus（≤32k） | 1 | 10 | 按输入长度分三档阶梯计价 |
| qwen3-vl-plus（32k–128k） | 1.5 | 15 | |
| qwen3-vl-plus（128k–256k） | 3 | 30 | |
| qwen-vl-ocr | 0.3 | 0.5 | Batch File 半价 |
| qwen3.5-ocr | 0.5 | 2 | |
| gui-plus | 1.5 | 4.5 | |

`qwen3-vl-plus` 支持缓存命中折扣（隐式缓存命中价为输入价的 20%，显式缓存命中价为输入价的 10%）和 Batch File 半价优惠。其他模型暂不支持缓存。

### 限流（华北2-北京）

| 模型 | RPM | TPM |
|---|---|---|
| qwen3-vl-plus | 3,000 | 5,000,000 |
| qwen-vl-ocr | 60,000 | 30,000,000 |
| qwen3.5-ocr | 6,000 | 30,000,000 |
| gui-plus | 80 | 540,000 |

> **注意**：`gui-plus` 的 RPM 仅为 80，远低于其他模型，高并发场景需提前评估是否满足业务需求。`qwen-vl-ocr` 在美国（弗吉尼亚）区域的 RPM 仅为 60、TPM 为 100,000，与北京区域差异极大。

## 部署区域与使用方式

各模型的区域覆盖情况如下：

| 模型 | 华北2（北京） | 新加坡 | 德国（法兰克福） | 美国（弗吉尼亚） | 中国香港 |
|---|---|---|---|---|---|
| qwen3-vl-plus | ✅ | ✅ | ✅ | ✅ | ✅ |
| qwen-vl-ocr | ✅ | ✅ | ✅ | ✅ | ❌ |
| qwen3.5-ocr | ✅ | ❌ | ❌ | ❌ | ❌ |
| gui-plus | ✅ | ❌ | ❌ | ❌ | ❌ |

调用时通过百炼 API 指定模型名称即可。如需使用特定快照版本（如 `qwen-vl-ocr-2025-11-20` 或 `gui-plus-2026-02-26`），在请求中将 `model` 参数设为对应快照名称。海外区域的价格和限流策略与国内不同，建议参考各模型详情页确认。

## 限制和注意事项

1. **输出模态统一为文本**：所有视觉理解模型均不支持图像生成或音频输出。
2. **联网搜索均不支持**：视觉理解类模型目前均不具备联网搜索能力。
3. **OCR 模型功能受限**：`qwen-vl-ocr` 和 `qwen3.5-ocr` 不支持 Function Calling、结构化输出、前缀续写和缓存，适合纯识别任务而非复杂 Agent 流程。
4. **思考模式的输入限制**：`qwen3-vl-plus` 开启思考模式后最大输入从 260,096 降至 258,048；`gui-plus-2026-02-26` 思考模式下最大输入仅 5,209 tokens，需特别注意截断风险。
5. **阶梯计价**：`qwen3-vl-plus` 按实际输入 token 数分为 ≤32k、32k–128k、128k–256k 三档，长上下文场景成本显著增加，建议合理控制输入长度或利用缓存降低成本。

## 来源文档

- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)


