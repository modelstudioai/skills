# get started with models model list visual understanding

百炼平台的视觉理解模型分类下包含通用视觉理解模型（qwen3-vl-plus）、OCR 专用模型（qwen-vl-ocr、qwen3.5-ocr）以及图形界面交互模型（gui-plus）。这些模型均以图像（部分支持视频）作为输入、文本作为输出，但在上下文长度、可用地域、Function Calling / 批量推理 / 缓存等能力上差异较大。本页汇总各模型的选型要点、关键限制与计费/限流参数，便于开发者快速定位合适的模型。

## 模型总览

根据 [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) 分类页，当前包含 4 个模型系列：

| 模型 | 定位 | 输入模态 | 输出模态 | 可用地域 |
| --- | --- | --- | --- | --- |
| `qwen3-vl-plus` | 通用视觉理解、视觉 Agent、超长视频理解 | Text / Image / Video | Text | 北京、新加坡、法兰克福、弗吉尼亚、中国香港 |
| `qwen-vl-ocr` | 通用图文识别、文档解析、文字定位 | Text / Image | Text | 北京、新加坡、法兰克福、弗吉尼亚 |
| `qwen3.5-ocr` | 文档解析、文本定位、卡证关键信息抽取 | Image | Text | 仅北京 |
| `gui-plus` | 手机端/电脑端 GUI 理解与多步交互 | Text / Image | Text | 仅北京 |

选型建议：

- 需要视频输入、Function Calling、结构化输出或前缀续写 → `qwen3-vl-plus`。
- 大批量、低成本的通用 OCR → `qwen-vl-ocr`（北京地域输入 0.3 元/百万 tokens）。
- 身份证、驾驶证等卡证类结构化字段抽取 → `qwen3.5-ocr`。
- 屏幕截图理解 + 操作规划（GUI Agent）→ `gui-plus`，需要工具调用时使用快照版 `gui-plus-2026-02-26`。

## 关键参数：上下文与思考模式

| 模型 | 上下文长度 | 最大输入 | 最大输出 | 思考模式下最大输入 | 最大思维链 |
| --- | --- | --- | --- | --- | --- |
| `qwen3-vl-plus` | 262144 | 260096 | 32768 | 258048 | 81920 |
| `qwen-vl-ocr` / `qwen-vl-ocr-2025-11-20` | 38192 | 30000 | 8192 | — | — |
| `qwen3.5-ocr` | 65536 | 49152 | 16384 | — | — |
| `gui-plus` | 256000 | 254976 | 32768 | — | — |
| `gui-plus-2026-02-26` | 256000 | 253952 | 32768 | 5209 | 80896 |

> **注意**：[gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) 中 `gui-plus-2026-02-26` 的「最大输入长度（思考模式下）= 5209」与非思考模式的 253952、以及 80896 的思维链上限明显不自洽，疑为原文数值缺位或笔误。开启思考模式前请以控制台/最新文档实测为准，不要按 5209 设计输入截断逻辑。

## 能力差异（按地域）

### qwen3-vl-plus

| 能力 | 北京 | 新加坡 / 法兰克福 / 弗吉尼亚 / 中国香港 |
| --- | --- | --- |
| Function Calling | 支持 | 不支持 |
| 结构化输出 | 支持 | 支持 |
| 前缀续写 | 支持 | 支持 |
| cache 缓存 | 支持 | 支持 |
| 批量推理 | 支持 | 不支持 |
| 联网搜索 | 不支持 | 不支持 |

即：**Function Calling 与批量推理仅在华北2（北京）可用**，跨地域部署时需重新评估链路设计。详见 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md)。

### OCR 与 GUI 模型

- `qwen-vl-ocr`、`qwen3.5-ocr`、`gui-plus` 稳定版：均**不支持** Function Calling、结构化输出、联网搜索、前缀续写、cache 缓存。
- `qwen-vl-ocr` 稳定版在北京支持批量推理（Batch File），其他地域不支持。
- `gui-plus-2026-02-26` 快照版**支持 Function Calling**，并支持思考/非思考模式，这是与稳定版最主要的功能差异。

> **注意**：[qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) 声明稳定版「功能等同于快照模型 qwen-vl-ocr-2025-11-20」，但两者的能力表并不一致：稳定版北京地域标注「批量推理：支持」，快照版标注「不支持」；海外地域稳定版输入模态为 Text+Image，快照版仅 Image。若依赖批量推理或海外文本提示词，请显式指定稳定版模型名并做验证。

## 使用方式

1. **确定地域与模型名**：`qwen3.5-ocr`、`gui-plus` 目前仅在北京提供，海外业务需改用 `qwen3-vl-plus` 或 `qwen-vl-ocr`。
2. **构造多模态消息**：在对话消息中混排图像（`qwen3-vl-plus` 还可传视频）与文本；`qwen3.5-ocr` 及海外快照版 OCR 仅接受图像输入，不要依赖纯文本指令承载业务逻辑，必要时把指令写入图像外的通用文本字段前先确认该地域支持 Text 模态。
3. **控制输入长度**：按上表的最大输入长度做截断/分片。长文档 OCR 建议按页切分后合并结果；长视频/多图场景优先选 `qwen3-vl-plus`。
4. **选择输出形态**：只有 `qwen3-vl-plus` 支持结构化输出与前缀续写；OCR/GUI 模型需在应用侧自行解析文本（如约定 JSON 文本格式再做校验）。
5. **降本手段**：
   - `qwen3-vl-plus`：北京地域可用 Batch File（输入/输出半价）与 cache 缓存（缓存命中输入约为原价 20%，显式缓存命中约 10%）。
   - `qwen-vl-ocr`：北京地域 Batch File 为 0.15 / 0.25 元每百万 tokens。
   - 其余模型无缓存与批量能力，只能通过压缩图像分辨率、减少无效轮次降本。
6. **锁定版本**：生产环境建议固定快照名（`qwen-vl-ocr-2025-11-20`、`gui-plus-2026-02-26`），避免稳定版滚动升级带来的行为漂移。

## 价格与限流速查

### 输入/输出单价（元 / 百万 tokens，原价）

| 模型 | 地域 | 输入 | 输出 |
| --- | --- | --- | --- |
| `qwen3-vl-plus`（输入 ≤32k） | 北京 / 法兰克福(全球) / 弗吉尼亚 | 1 | 10 |
| `qwen3-vl-plus`（32k–128k） | 同上 | 1.5 | 15 |
| `qwen3-vl-plus`（128k–256k） | 同上 | 3 | 30 |
| `qwen3-vl-plus`（≤32k / 32k–128k / 128k–256k） | 新加坡 | 1.468 / 2.202 / 4.404 | 11.743 / 17.614 / 35.228 |
| `qwen3-vl-plus`（≤32k / 32k–128k / 128k–256k） | 法兰克福（欧盟） | 1.499 / 2.248 / 4.497 | 11.991 / 17.986 / 35.972 |
| `qwen-vl-ocr` | 北京 / 法兰克福 / 弗吉尼亚 | 0.3 | 0.5 |
| `qwen-vl-ocr` | 新加坡 | 0.514 | 1.174 |
| `qwen3.5-ocr` | 北京 | 0.5 | 2 |
| `gui-plus` / `gui-plus-2026-02-26` | 北京 | 1.5 | 4.5 |

`qwen3-vl-plus` 采用**按输入长度分档计价**：单次请求输入越长，整次请求的输入与输出单价越高。北京地域另有 Batch File（半价）、Batch Chat（与实时同价）、显式缓存创建（约 1.25× 输入价）与显式缓存命中（约 0.1× 输入价）等计费项。

> **注意**：`qwen3-vl-plus` 的 Batch Chat 价格与实时调用完全相同，只有 Batch File 才有 5 折折扣；不要误以为「批量」一律半价。

### 限流（RPM / TPM）

| 模型 | 地域 | RPM | TPM |
| --- | --- | --- | --- |
| `qwen3-vl-plus` | 北京 | 3000 | 5,000,000 |
| `qwen3-vl-plus` | 新加坡 | 1200 | 1,000,000 |
| `qwen3-vl-plus` | 法兰克福（欧盟/全球） | 2000 | 1,000,000 |
| `qwen3-vl-plus` | 弗吉尼亚 | 6000 | 10,000,000 |
| `qwen3-vl-plus` | 中国香港 | 6000 | 1,000,000 |
| `qwen-vl-ocr` | 北京 / 新加坡 | 60,000 | 30,000,000 |
| `qwen-vl-ocr` | 法兰克福 | 600 | 6,000,000 |
| `qwen-vl-ocr` | 弗吉尼亚 | 60 | 100,000 |
| `qwen-vl-ocr-2025-11-20` | 北京 | 6000 | 30,000,000 |
| `qwen-vl-ocr-2025-11-20` | 新加坡 | 60,000 | 30,000,000 |
| `qwen-vl-ocr-2025-11-20` | 法兰克福 | 1200 | 6,000,000 |
| `qwen-vl-ocr-2025-11-20` | 弗吉尼亚 | 60 | 100,000 |
| `qwen3.5-ocr` | 北京 | 6000 | 30,000,000 |
| `gui-plus` | 北京 | 80 | 540,000 |
| `gui-plus-2026-02-26` | 北京 | 100 | 540,000 |

> **注意**：`qwen-vl-ocr` 稳定版与快照版在北京的 RPM 相差 10 倍（60,000 vs 6,000），法兰克福相差 2 倍（600 vs 1200）。做压测和容量规划时必须区分具体模型名，不能沿用「同一模型」的假设。

## 限制与注意事项

- **GUI 模型吞吐极低**：`gui-plus` 仅 80–100 RPM、540,000 TPM，且单次输入可达 25 万 tokens，实际并发很容易被 TPM 先打满。多步 GUI Agent 场景需做请求排队与截图压缩。
- **OCR 模型无结构化输出**：需要 JSON 结果时应在提示词中约定格式并在应用侧做容错解析，不能依赖平台的结构化输出能力。
- **海外能力收敛**：海外地域普遍不支持 Function Calling、批量推理；部分快照版海外仅支持 Image 输入。跨地域迁移前先核对能力表。
- **价格仅为原价**：以上价格不含限时优惠，实际计费请以[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)模型市场为准。
- **快照时间戳**：`gui-plus-2026-02-26` 为 2026 年 2 月 26 日快照，`qwen-vl-ocr-2025-11-20` 基于 Qwen-VL3 架构升级（文档解析、文字定位增强，时延与幻觉降低），二者与各自稳定版的能力/限流并不完全一致，升级前需回归测试。

## 来源文档

- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)


