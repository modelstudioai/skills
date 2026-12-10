# get started with models model list visual understanding

百炼平台的「视觉理解」类目下提供 4 个模型系列：通用视觉理解 `qwen3-vl-plus`、OCR 专用的 `qwen-vl-ocr` 与 `qwen3.5-ocr`、以及面向图形界面智能体的 `gui-plus`。它们的输入模态、上下文长度、能力开关（Function Calling / 缓存 / 批量推理）和可用地域差异较大，选型时需按任务类型和部署地域分别核对。本页汇总各模型的能力矩阵、上下文与限流参数、计费口径，并标注文档中存在的不一致之处。

## 模型清单与定位

依据 [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) 的目录，当前包含：

| 模型 | 定位 | 输入模态（北京） | 已知快照版本 |
| --- | --- | --- | --- |
| `qwen3-vl-plus` | 通用视觉理解，思考/非思考融合，视觉 coding、空间感知、超长视频理解 | Text / Image / Video | 文档未列出 |
| `qwen-vl-ocr` | 基于 Qwen-VL 的 OCR 大模型，统一图文识别、解析、处理任务 | Text / Image | `qwen-vl-ocr-2025-11-20` |
| `qwen3.5-ocr` | Qwen3.5 系 OCR，文档解析、文本定位、卡证关键信息抽取 | Image | 文档未列出 |
| `gui-plus` | 手机/电脑 GUI 界面理解与交互、多步任务规划 | Text / Image | `gui-plus-2026-02-26` |

所有模型的推理服务供应商均为阿里云百炼。

## 能力矩阵（华北2·北京）

| 能力 | qwen3-vl-plus | qwen-vl-ocr | qwen3.5-ocr | gui-plus | gui-plus-2026-02-26 |
| --- | --- | --- | --- | --- | --- |
| 输出模态 | Text | Text | Text | Text | Text |
| Function Calling | 支持 | 不支持 | 不支持 | 不支持 | 支持 |
| 结构化输出 | 支持 | 不支持 | 不支持 | 不支持 | 不支持 |
| 前缀续写 | 支持 | 不支持 | 不支持 | 不支持 | 不支持 |
| cache 缓存 | 支持 | 不支持 | 不支持 | 不支持 | 不支持 |
| 批量推理 | 支持 | 支持 | 不支持 | 不支持 | 不支持 |
| 联网搜索 | 不支持 | 不支持 | 不支持 | 不支持 | 不支持 |

要点：

- 只有 `qwen3-vl-plus` 具备完整的工程化能力组合（工具调用 + 结构化输出 + 缓存 + 批量）。需要 JSON Schema 约束输出或降本缓存时，OCR 系列与 `gui-plus` 稳定版都不可用。
- `qwen3-vl-plus` 的 Function Calling **仅北京地域支持**；新加坡、法兰克福、弗吉尼亚、中国香港均为「不支持」，其余能力（结构化输出、前缀续写、缓存）各地域一致。详见 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md)。
- 批量推理同样只在 `qwen3-vl-plus` 北京地域可用；海外地域全部不支持。

## 上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 | 思考模式最大输入 | 最大思维链 |
| --- | --- | --- | --- | --- | --- |
| `qwen3-vl-plus` | 262144 | 260096 | 32768 | 258048 | 81920 |
| `qwen-vl-ocr` / `qwen-vl-ocr-2025-11-20` | 38192 | 30000 | 8192 | — | — |
| `qwen3.5-ocr` | 65536 | 49152 | 16384 | — | — |
| `gui-plus` | 256000 | 254976 | 32768 | — | — |
| `gui-plus-2026-02-26` | 256000 | 253952 | 32768 | 5209 | 80896 |

> **注意**：[gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) 中 `gui-plus-2026-02-26` 的「最大输入长度（思考模式下）= 5209」与其 256000 上下文、80896 思维链长度明显不自洽，疑为原始文档笔误。开启思考模式前请以控制台/实际 API 返回为准，不要按 5209 做输入裁剪。

> **注意**：`qwen3-vl-plus` 标称上下文 262144（256K），但计费档位最高只到「128k < 输入 <= 256k」。输入落在 256K～262144 区间时的计费口径文档未说明，长上下文场景建议实测确认。

## 计费

价格均为原价（元/百万 tokens），不含限时优惠，活动价请查百炼控制台模型市场。

### qwen3-vl-plus（阶梯计价，按单次请求输入长度分档）

华北2（北京）：

| 输入档位 | 输入 | 输出 | 输入（缓存命中） | 显式缓存创建 | 显式缓存命中 | 输入/输出（Batch File） |
| --- | --- | --- | --- | --- | --- | --- |
| ≤32k | 1 | 10 | 0.2 | 1.25 | 0.1 | 0.5 / 5 |
| 32k–128k | 1.5 | 15 | 0.3 | 1.875 | 0.15 | 0.75 / 7.5 |
| 128k–256k | 3 | 30 | 0.6 | 3.75 | 0.3 | 1.5 / 15 |

- Batch Chat 与实时调用同价（1/10、1.5/15、3/30），只有 Batch File 是五折。
- 海外地域价格更高：新加坡 ≤32k 为 1.468 / 11.743；法兰克福「欧盟」部署为 1.499 / 11.991，而法兰克福「全球」部署与北京同价（1 / 10）。同一物理地域下不同部署范围价格不同，接入时需确认所用 endpoint 的部署范围。

### OCR 与 GUI 系列（北京）

| 模型 | 输入 | 输出 | 备注 |
| --- | --- | --- | --- |
| `qwen-vl-ocr` | 0.3 | 0.5 | Batch File 五折：0.15 / 0.25 |
| `qwen3.5-ocr` | 0.5 | 2 | 仅北京地域 |
| `gui-plus` | 1.5 | 4.5 | 快照版同价 |

`qwen-vl-ocr` 海外：新加坡 0.514 / 1.174，法兰克福与美国（弗吉尼亚）均为 0.3 / 0.5。

## 限流（RPM / TPM）

| 模型 | 北京 | 新加坡 | 法兰克福 | 美国（弗吉尼亚） | 中国香港 |
| --- | --- | --- | --- | --- | --- |
| `qwen3-vl-plus` | 3000 / 5,000,000 | 1200 / 1,000,000 | 2000 / 1,000,000 | 6000 / 10,000,000 | 6000 / 1,000,000 |
| `qwen-vl-ocr` | 60,000 / 30,000,000 | 60,000 / 30,000,000 | 600 / 6,000,000 | 60 / 100,000 | — |
| `qwen-vl-ocr-2025-11-20` | 6000 / 30,000,000 | 60,000 / 30,000,000 | 1200 / 6,000,000 | 60 / 100,000 | — |
| `qwen3.5-ocr` | 6000 / 30,000,000 | — | — | — | — |
| `gui-plus` | 80 / 540,000 | — | — | — | — |
| `gui-plus-2026-02-26` | 100 / 540,000 | — | — | — | — |

`gui-plus` 的 RPM 仅 80～100，做批量 GUI 轨迹回放或多智能体并发时必须做请求排队与退避重试。

## 使用方式与选型建议

1. **确定模型名**：在请求的 `model` 字段填入稳定版名（如 `qwen3-vl-plus`）或快照名（如 `qwen-vl-ocr-2025-11-20`）。生产环境建议锁定快照版本，避免稳定版滚动升级导致输出格式漂移。
2. **按任务选型**：
   - 通用图像/视频问答、需要工具调用或结构化 JSON → `qwen3-vl-plus`（北京地域）。
   - 纯文字识别、文档解析、文字定位 → `qwen-vl-ocr`；卡证类关键信息抽取（身份证、驾驶证等）→ `qwen3.5-ocr`，其上下文（65536）与最大输出（16384）均大于 `qwen-vl-ocr`（38192 / 8192），更适合长文档整页输出。
   - GUI 截图理解与动作规划 → `gui-plus`；需要工具调用与思考模式 → 快照 `gui-plus-2026-02-26`。
3. **降本手段**：只有 `qwen3-vl-plus` 支持隐式/显式缓存与批量推理；`qwen-vl-ocr` 北京地域可用 Batch File 半价。离线大批量 OCR 优先走北京的 Batch File 通道。
4. **地域合规**：`qwen3.5-ocr` 与 `gui-plus` 目前文档仅列出华北2（北京），海外业务需改用 `qwen-vl-ocr` 或 `qwen3-vl-plus` 的国际/全球部署。

## 已知文档不一致与注意事项

> **注意**：[qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) 声明「该模型版本功能等同于快照模型 `qwen-vl-ocr-2025-11-20`」，但两者能力表并不一致：稳定版北京地域「批量推理：支持」且价格表含 Batch File 折扣项，快照版北京地域「批量推理：不支持」且无 Batch 价格项。需要批量推理时请使用稳定版 `qwen-vl-ocr`，不要直接替换为快照名。

> **注意**：同一文档中，`qwen-vl-ocr` 稳定版在海外三地域的输入模态为 **Text + Image**，而快照 `qwen-vl-ocr-2025-11-20` 在海外仅标注 **Image**。若在海外依赖纯文本 [prompt](prompt.md) 配合图像输入，切换到快照前需实测验证。

> **注意**：`qwen-vl-ocr` 稳定版与快照的限流也不一致（北京 60,000 vs 6000 RPM；法兰克福 600 vs 1200 RPM）。容量规划应按实际调用的模型名取值，不能沿用稳定版数字。

> **注意**：`gui-plus` 稳定版不支持 Function Calling，而快照 `gui-plus-2026-02-26` 支持工具调用并引入思考/非思考模式。两者不是简单等价升级，切换会改变可用能力与输出结构，需同步调整解析逻辑。

> **注意**：[qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) 输入模态仅为 Image（不含 Text），意味着自定义 [prompt](prompt.md) 的传入方式与 `qwen-vl-ocr` 不同，迁移时需核对 API 参考中的字段约束。

> **注意**：本页所有价格与限流均取自原始文档快照，属于会随运营策略变动的数值；上线前请以百炼控制台模型详情页的实时数据为准。

## 来源文档

- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)
- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)


