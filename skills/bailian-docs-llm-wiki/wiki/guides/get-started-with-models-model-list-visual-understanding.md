# get started with models model list visual understanding

百炼平台的视觉理解模型列表涵盖通用多模态理解、OCR 文字识别和 GUI 界面交互三大方向，当前提供 qwen3-vl-plus、qwen-vl-ocr、qwen3.5-ocr 和 gui-plus 四个模型系列。所有模型的推理服务均由阿里云百炼提供，输入以图像/视频为主，输出统一为文本。本文汇总各模型的能力差异、上下文限制、价格和限流信息，帮助开发者快速选型。

## 支持的模型与功能概览

根据 [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) 模型列表，当前可用的视觉理解模型如下：

| 模型 | 定位 | 输入模态 | 核心能力 |
|------|------|----------|----------|
| **qwen3-vl-plus** | 通用视觉理解 | Text + Image + Video | 思考/非思考模式融合、视觉 coding、空间感知、超长视频理解、Function Calling（北京区域） |
| **qwen-vl-ocr** | OCR 文字识别 | Text + Image | 图文识别与解析、文档解析、文字定位 |
| **qwen3.5-ocr** | 新一代 OCR | Image | 文档解析、文本定位、关键信息提取、卡证抽取（身份证/驾驶证等） |
| **gui-plus** | GUI 界面交互 | Text + Image | 跨平台界面理解、多步任务规划、精细化动作执行、多智能体协作 |

### 各模型高级能力对比（华北2-北京区域）

| 能力 | qwen3-vl-plus | qwen-vl-ocr | qwen3.5-ocr | gui-plus |
|------|:---:|:---:|:---:|:---:|
| Function Calling | ✅ | ❌ | ❌ | ❌ |
| 结构化输出 | ✅ | ❌ | ❌ | ❌ |
| 前缀续写 | ✅ | ❌ | ❌ | ❌ |
| Cache 缓存 | ✅ | ❌ | ❌ | ❌ |
| 批量推理 | ✅ | ✅ | ❌ | ❌ |
| 联网搜索 | ❌ | ❌ | ❌ | ❌ |

> **注意**：qwen3-vl-plus 的 Function Calling 仅在华北2（北京）区域支持，新加坡、德国、美国、中国香港区域均不支持。批量推理同样仅限北京区域。详见 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md)。

## 关键参数：上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 | 思考模式最大输入 | 最大思维链 |
|------|-----------|---------|---------|----------------|-----------|
| qwen3-vl-plus | 262,144 | 260,096 | 32,768 | 258,048 | 81,920 |
| qwen-vl-ocr | 38,192 | 30,000 | 8,192 | — | — |
| qwen3.5-ocr | 65,536 | 49,152 | 16,384 | — | — |
| gui-plus | 256,000 | 254,976 | 32,768 | — | — |

gui-plus 的快照版本 `gui-plus-2026-02-26` 新增思考模式支持，思考模式下最大输入仅 5,209 tokens，最大思维链长度 80,896 tokens。

> **注意**：gui-plus 主版本不支持 Function Calling，但其快照版本 `gui-plus-2026-02-26` 已支持 Function Calling 和思考模式。如需工具调用能力，应使用快照版本。详见 [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md)。

## 价格（华北2-北京，元/百万 tokens）

### qwen3-vl-plus（按输入长度阶梯计费）

| 输入区间 | 输入价格 | 输出价格 | 缓存命中输入 | Batch File 输入 | Batch File 输出 |
|----------|---------|---------|-------------|----------------|----------------|
| ≤32k | 1 | 10 | 0.2 | 0.5 | 5 |
| 32k–128k | 1.5 | 15 | 0.3 | 0.75 | 7.5 |
| 128k–256k | 3 | 30 | 0.6 | 1.5 | 15 |

### 其他模型

| 模型 | 输入价格 | 输出价格 |
|------|---------|---------|
| qwen-vl-ocr | 0.3 | 0.5 |
| qwen3.5-ocr | 0.5 | 2 |
| gui-plus | 1.5 | 4.5 |

OCR 场景下 qwen-vl-ocr 成本最低；qwen3.5-ocr 输出单价较高但在卡证抽取等场景效果更好，参见 [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md)。国际区域价格普遍高于北京区域，具体请查阅各模型详情页或百炼控制台。

## 限流（华北2-北京）

| 模型 | RPM | TPM |
|------|-----|-----|
| qwen3-vl-plus | 3,000 | 5,000,000 |
| qwen-vl-ocr | 600 | 6,000,000 |
| qwen-vl-ocr-2025-11-20（快照） | 6,000 | 30,000,000 |
| qwen3.5-ocr | 6,000 | 30,000,000 |
| gui-plus | 80 | 540,000 |
| gui-plus-2026-02-26（快照） | 100 | 540,000 |

> **注意**：qwen-vl-ocr 主版本与其快照版本 `qwen-vl-ocr-2025-11-20` 的限流配额差异显著（RPM 600 vs 6000）。文档说明两者功能等同，但高并发场景建议直接使用快照版本以获得更高配额。详见 [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md)。

## 部署区域

- **qwen3-vl-plus**：华北2（北京）、新加坡、德国（法兰克福）、美国（弗吉尼亚）、中国香港
- **qwen-vl-ocr**：华北2（北京）、新加坡、德国（法兰克福）、美国（弗吉尼亚）
- **qwen3.5-ocr**：仅华北2（北京）
- **gui-plus**：仅华北2（北京）

需要海外部署的开发者应优先选择 qwen3-vl-plus 或 qwen-vl-ocr。

## 限制和注意事项

1. **所有视觉理解模型均不支持联网搜索**，无法在推理过程中实时获取网络信息。
2. **输出模态统一为 Text**，不支持生成图像或视频。
3. **qwen3.5-ocr 输入仅支持 Image**，不接受纯文本输入；而 qwen-vl-ocr 支持 Text + Image 混合输入。
4. **gui-plus 限流较低**（RPM 80），不适合高并发批量调用场景，更适合交互式 Agent 应用。
5. **快照版本与主版本可能存在能力和配额差异**，生产环境建议锁定快照版本以保证行为一致性。
6. 价格信息为原价，实际费用可能因限时优惠活动而不同，请以百炼控制台为准。

## 来源文档

- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)


