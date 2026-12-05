# get started with models model list visual understanding

百炼平台的视觉理解模型列表包含通用多模态理解、OCR 文字识别和 GUI 界面交互三类模型，均以文本形式输出结果。本页汇总各模型的输入模态、上下文限制、计费与限流参数，帮助开发者按场景选型并估算调用成本。所有模型的推理服务供应商均为阿里云百炼。

## 支持的模型

根据 [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) 的模型清单，当前可用模型如下：

| 模型 | 定位 | 输入模态 | 部署地域 |
| --- | --- | --- | --- |
| `qwen3-vl-plus` | 通用视觉理解，支持思考/非思考模式融合、超长视频理解 | Text / Image / Video | 北京、新加坡、法兰克福、弗吉尼亚、中国香港 |
| `qwen-vl-ocr` | 基于 Qwen-VL 的 OCR 识别，聚合图文识别与解析任务 | Text / Image | 北京、新加坡、法兰克福、弗吉尼亚 |
| `qwen3.5-ocr` | 文档解析、文本定位、卡证关键信息抽取 | Image | 仅北京 |
| `gui-plus` | 手机端/电脑端图形界面理解与交互、多步任务规划 | Text / Image | 仅北京 |

### 能力矩阵（华北2·北京）

| 能力项 | qwen3-vl-plus | qwen-vl-ocr | qwen3.5-ocr | gui-plus |
| --- | --- | --- | --- | --- |
| Function Calling | 支持 | 不支持 | 不支持 | 不支持 |
| 结构化输出 | 支持 | 不支持 | 不支持 | 不支持 |
| 前缀续写 | 支持 | 不支持 | 不支持 | 不支持 |
| cache 缓存 | 支持 | 不支持 | 不支持 | 不支持 |
| 批量推理 | 支持 | 支持 | 不支持 | 不支持 |
| 联网搜索 | 不支持 | 不支持 | 不支持 | 不支持 |

> **注意**：`qwen3-vl-plus` 的 Function Calling 与批量推理仅在华北2（北京）支持；新加坡、法兰克福、弗吉尼亚、中国香港均不支持这两项能力。跨地域迁移代码时需重新校验。

## 关键参数

### 上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 | 思考模式最大输入 | 最大思维链 |
| --- | --- | --- | --- | --- | --- |
| `qwen3-vl-plus` | 262144 | 260096 | 32768 | 258048 | 81920 |
| `qwen-vl-ocr` | 38192 | 30000 | 8192 | — | — |
| `qwen3.5-ocr` | 65536 | 49152 | 16384 | — | — |
| `gui-plus` | 256000 | 254976 | 32768 | — | — |
| `gui-plus-2026-02-26` | 256000 | 253952 | 32768 | 5209 | 80896 |

> **注意**：[gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) 中快照版 `gui-plus-2026-02-26` 的「思考模式最大输入长度」标注为 5209，与非思考模式的 253952 相差近 50 倍，且远小于最大思维链长度 80896，疑为原始文档笔误。启用思考模式前建议先以小请求实测确认实际上限。

### 价格（华北2·北京，元/百万 tokens）

| 模型 | 输入 | 输出 | Batch File 输入/输出 |
| --- | --- | --- | --- |
| `qwen3-vl-plus`（输入 ≤32k） | 1 | 10 | 0.5 / 5 |
| `qwen3-vl-plus`（32k<输入≤128k） | 1.5 | 15 | 0.75 / 7.5 |
| `qwen3-vl-plus`（128k<输入≤256k） | 3 | 30 | 1.5 / 15 |
| `qwen-vl-ocr` | 0.3 | 0.5 | 0.15 / 0.25 |
| `qwen3.5-ocr` | 0.5 | 2 | 不支持 |
| `gui-plus` | 1.5 | 4.5 | 不支持 |

`qwen3-vl-plus` 采用阶梯计价，按单次请求的输入长度落入的区间整体计费，长上下文场景成本上升明显。该模型另支持缓存优惠：隐式缓存命中为输入价的 20%（如 ≤32k 档 0.2），显式缓存创建 1.25、命中 0.1（≤32k 档）。Batch Chat 与实时调用同价，只有 Batch File 享五折。

海外地域价格不同：`qwen3-vl-plus` 在新加坡（国际）≤32k 档为输入 1.468 / 输出 11.743；法兰克福「欧盟」部署范围为 1.499 / 11.991，而「全球」部署范围与北京同价（1 / 10）。`qwen-vl-ocr` 新加坡为 0.514 / 1.174，法兰克福与弗吉尼亚均为 0.3 / 0.5。以上均为原价，活动优惠请在百炼控制台查看。

### 限流（华北2·北京）

| 模型 | RPM | TPM |
| --- | --- | --- |
| `qwen3-vl-plus` | 3000 | 5,000,000 |
| `qwen-vl-ocr` | 600 | 6,000,000 |
| `qwen-vl-ocr-2025-11-20` | 6000 | 30,000,000 |
| `qwen3.5-ocr` | 6000 | 30,000,000 |
| `gui-plus` | 80 | 540,000 |
| `gui-plus-2026-02-26` | 100 | 540,000 |

`gui-plus` 系列配额极低（RPM 80~100），高并发 GUI 自动化场景需提前申请提额或做请求排队。

## 使用方式

- **通用视觉问答 / 视频理解**：选 `qwen3-vl-plus`，是唯一支持 Video 输入的模型，也是唯一支持 Function Calling、结构化输出与前缀续写的模型，适合需要工具编排或 JSON 约束输出的链路。
- **纯文字识别与文档解析**：优先 `qwen3.5-ocr`（上下文 65536、输出 16384，卡证抽取效果更好），但只接受 Image 输入且仅在北京可用；需要 Text+Image 混合提示词或海外部署时用 `qwen-vl-ocr`。
- **GUI 智能体**：用 `gui-plus`；若需要工具调用与思考模式，改用快照版 `gui-plus-2026-02-26`（Function Calling 支持，主版本不支持）。
- **降本手段**：大批量离线任务走 Batch File（`qwen3-vl-plus`、`qwen-vl-ocr` 支持，五折）；重复前缀的多轮请求利用 `qwen3-vl-plus` 的 cache 缓存。
- **版本锁定**：生产环境建议固定到快照版本（如 `qwen-vl-ocr-2025-11-20`、`gui-plus-2026-02-26`），避免主版本滚动更新导致行为漂移。

## 限制和注意事项

> **注意**：[qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) 声明「该模型版本功能等同于快照模型 qwen-vl-ocr-2025-11-20」，但两者的能力表并不一致：主版本在北京支持批量推理、各地域输入模态为 Text+Image；快照版不支持批量推理，且海外地域输入模态仅为 Image。以「等同」为前提替换模型名可能触发参数报错，切换前请逐项核对。

> **注意**：同一份文档中 `qwen-vl-ocr` 主版本北京 RPM 为 600，而快照版为 6000，相差 10 倍；美国（弗吉尼亚）两者均为 RPM 60 / TPM 100,000，远低于其他地域。压测与容量规划请以实际调用地域的数值为准，不要沿用地域间经验值。

其他要点：

- 所有视觉理解模型的输出模态均为 Text，不生成图像。
- 全部模型均不支持联网搜索；除 `qwen3-vl-plus` 外均不支持 cache 缓存与结构化输出，需要严格 JSON schema 的场景应自行做输出校验与重试。
- `qwen3.5-ocr` 与 `gui-plus` 目前只在华北2（北京）提供，无海外部署，有数据驻留要求的业务需评估合规性。
- `qwen3-vl-plus` 开启思考模式后最大输入从 260096 降至 258048，长视频/长文档拼接时需预留思维链空间（上限 81920）。
- 详细的能力开关与地域差异见 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) 与 [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md)。

## 来源文档

- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)


