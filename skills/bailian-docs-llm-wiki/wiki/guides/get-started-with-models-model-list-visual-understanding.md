# get started with models model list visual understanding

百炼平台的视觉理解类目下目前提供 4 个模型系列：通用视觉理解 `qwen3-vl-plus`、OCR 识别 `qwen-vl-ocr` 与 `qwen3.5-ocr`、图形界面交互 `gui-plus`。它们均以图文（部分含视频）为输入、以文本为输出，但在上下文长度、地域覆盖、Function Calling / 批量推理等能力上差异明显。本页汇总各模型的能力矩阵、上下文与限流参数，供选型和工程接入时快速对照。

## 模型清单与定位

模型清单见 [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md)，推理服务供应商均为阿里云百炼。

| 模型 | 定位 | 输入模态 | 可用地域 |
| --- | --- | --- | --- |
| `qwen3-vl-plus` | 通用视觉理解，思考/非思考融合，视觉 Agent、视觉 coding、空间感知、超长视频 | Text / Image / Video | 北京、新加坡、法兰克福、弗吉尼亚、中国香港 |
| `qwen-vl-ocr` | 基于 Qwen-VL 的 OCR 大模型，统一图文识别/解析/处理任务 | Text / Image | 北京、新加坡、法兰克福、弗吉尼亚 |
| `qwen3.5-ocr` | Qwen3.5 系列 OCR，文档解析、文本定位、卡证关键信息抽取 | Image | 仅北京 |
| `gui-plus` | 手机端/电脑端 GUI 理解与交互、多步任务规划 | Text / Image | 仅北京 |

选型建议：
- 需要视频、工具调用、结构化输出 → `qwen3-vl-plus`。
- 纯文字识别/文档解析、成本敏感、高并发 → `qwen-vl-ocr`（输入 0.3 元/百万 tokens）。
- 身份证、驾驶证等卡证字段抽取 → `qwen3.5-ocr`。
- 屏幕截图驱动的自动化操作 → `gui-plus`（或其快照版）。

## 关键参数对照（华北2·北京）

| 参数 | qwen3-vl-plus | qwen-vl-ocr | qwen3.5-ocr | gui-plus |
| --- | --- | --- | --- | --- |
| 上下文长度 | 262144 | 38192 | 65536 | 256000 |
| 最大输入 | 260096（思考模式 258048） | 30000 | 49152 | 254976 |
| 最大输出 | 32768 | 8192 | 16384 | 32768 |
| 最大思维链 | 81920 | — | — | —（快照版 80896） |
| 输入价（元/百万 tokens） | 1 / 1.5 / 3（按 32k、128k、256k 分档） | 0.3 | 0.5 | 1.5 |
| 输出价（元/百万 tokens） | 10 / 15 / 30（同上分档） | 0.5 | 2 | 4.5 |
| RPM | 3000 | 60000 | 6000 | 80 |
| TPM | 5,000,000 | 30,000,000 | 30,000,000 | 540,000 |

`qwen3-vl-plus` 按输入长度阶梯计价，长上下文请求单价显著上升；同时支持缓存命中（0.2 元/百万起）、显式缓存（创建 1.25 / 命中 0.1）与 Batch File 半价（输入 0.5 / 输出 5）。Batch Chat 与实时调用同价。详见 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md)。

## 能力矩阵与地域差异

以 `qwen3-vl-plus` 为例，同一模型在不同地域的能力并不一致：

| 能力 | 北京 | 新加坡 | 法兰克福 | 弗吉尼亚 | 中国香港 |
| --- | --- | --- | --- | --- | --- |
| Function Calling | 支持 | 不支持 | 不支持 | 不支持 | 不支持 |
| 结构化输出 | 支持 | 支持 | 支持 | 支持 | 支持 |
| 前缀续写 | 支持 | 支持 | 支持 | 支持 | 支持 |
| cache 缓存 | 支持 | 支持 | 支持 | 支持 | 支持 |
| 批量推理 | 支持 | 不支持 | 不支持 | 不支持 | 不支持 |
| 联网搜索 | 不支持 | 不支持 | 不支持 | 不支持 | 不支持 |
| RPM / TPM | 3000 / 5M | 1200 / 1M | 2000 / 1M | 6000 / 10M | 6000 / 1M |

其余三个模型（`qwen-vl-ocr`、`qwen3.5-ocr`、`gui-plus` 稳定版）在所有地域均**不支持** Function Calling、结构化输出、前缀续写、cache 缓存和联网搜索。`qwen-vl-ocr` 仅北京支持批量推理（Batch File 半价：输入 0.15 / 输出 0.25）。

海外地域限流普遍低于北京，例如 `qwen-vl-ocr` 在弗吉尼亚仅 60 RPM / 100,000 TPM，法兰克福 600 RPM / 6M TPM，跨境部署前务必按目标地域核对配额。

## 使用方式

1. **确定地域与模型名**：在请求的 `model` 参数中填入模型 ID（如 `qwen3-vl-plus`），并使用对应地域的接入点；`qwen3.5-ocr` 与 `gui-plus` 目前只在北京提供，海外业务需自行做跨地域路由。
2. **按模态组织输入**：图像/视频与文本一起放入多模态消息内容中；`qwen3.5-ocr` 输入模态标注为 Image，不要依赖纯文本对话式用法。
3. **控制长度预算**：输入 token 数需同时满足"最大输入长度"和"上下文长度 − 预留输出"。开启思考模式时按思考模式的最大输入长度计算，并为思维链预留额度。
4. **降本手段**：长文档/重复前缀场景优先用 `qwen3-vl-plus` 的 cache 缓存或显式缓存；离线大批量任务用 Batch File（仅北京、且仅 `qwen3-vl-plus` 与 `qwen-vl-ocr` 稳定版支持）。
5. **需要工具调用/结构化 JSON**：只有 `qwen3-vl-plus`（北京）和 `gui-plus-2026-02-26` 快照具备 Function Calling；OCR 系列需在应用层自行解析文本结果。
6. **锁定版本**：对输出稳定性敏感的生产链路建议固定到快照版本（如 `qwen-vl-ocr-2025-11-20`、`gui-plus-2026-02-26`），避免稳定版滚动升级带来的行为漂移。

## 快照版本

- `qwen-vl-ocr-2025-11-20`：基于 Qwen-VL3 架构，文档解析与文字定位升级，时延与幻觉降低。上下文与稳定版一致（38192 / 30000 / 8192），价格相同。
- `gui-plus-2026-02-26`：新增思考/非思考模式与工具调用（Function Calling 支持），跨平台多 App 任务能力提升。上下文 256000，最大输入 253952，最大输出 32768，最大思维链 80896；RPM 100（稳定版 80），TPM 540,000，价格与稳定版一致。

> **注意**：[qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) 声明稳定版"功能等同于 `qwen-vl-ocr-2025-11-20`"，但两者能力表并不一致：稳定版北京支持批量推理、快照版不支持；稳定版各地域输入模态为 Text+Image，快照版海外地域仅 Image；北京 RPM 稳定版 60,000、快照版 6,000。若依赖 Batch 或文本提示词，请以稳定版能力表为准并实测验证。

> **注意**：[gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) 中 `gui-plus-2026-02-26` 的"最大输入长度（思考模式下）= 5209"与上下文 256000、最大思维链 80896 明显不自洽，疑为文档笔误。接入思考模式前请以控制台/实测为准，不要按该数值设计截断逻辑。

> **注意**：`qwen3-vl-plus` 上下文长度为 262144，但价格分档只到"128k<输入<=256k"，超过 256k 输入的计费口径文档未说明；同时最大输入 260096 已超出 256k 档位上界，长输入请求建议先小额验证账单。

## 其他限制与注意事项

- 所有模型输出模态均为 Text，不生成图像；均不支持联网搜索。
- `gui-plus` 系列限流极低（80~100 RPM、540K TPM），不适合高并发线上服务，需做请求排队与重试退避。
- `qwen3.5-ocr` 不支持批量推理与缓存，大批量卡证抽取需自行做并发控制（6000 RPM / 30M TPM）。
- 文档价格均为调用原价，不含限时优惠；实际计费以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 模型市场为准。海外地域价格以人民币标注但数值不同（如 `qwen3-vl-plus` 新加坡输入 1.468 元/百万 tokens），跨境成本核算需按地域分别计算。
- 法兰克福地域的 `qwen3-vl-plus` 同时提供"欧盟"和"全球"两种部署范围，价格与能力不同（全球部署价格与北京一致），选择时需明确数据合规边界；`qwen-vl-ocr` 在法兰克福仅标注"全球"部署范围。

## 来源文档

- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)


