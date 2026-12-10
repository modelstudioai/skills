# get started with models model list visual understanding

百炼平台的视觉理解模型族包含通用多模态理解、OCR 文字识别和 GUI 界面交互三类能力，均以文本形式输出结果。开发者可根据任务类型（图像/视频理解、文档解析、界面自动化）选择对应模型，并通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK 调用。本页汇总各模型的输入模态、上下文限制、价格与限流，便于选型和容量规划。

## 支持的模型

当前 [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) 分类下共 4 个模型系列：

| 模型 | 定位 | 输入模态 | 典型场景 |
| --- | --- | --- | --- |
| `qwen3-vl-plus` | 通用视觉理解，思考/非思考模式融合 | Text + Image + Video | 图像问答、超长视频理解、视觉 coding、空间感知 |
| `qwen-vl-ocr` | 基于 Qwen-VL 的 OCR 大模型 | Text + Image | 图文识别、文档解析、文字定位 |
| `qwen3.5-ocr` | Qwen3.5 系列 OCR | Image | 文档解析、关键信息抽取、卡证识别 |
| `gui-plus` | GUI 图形界面交互基础模型 | Text + Image | 手机/电脑端界面理解、跨应用多步任务执行 |

所有模型的推理服务供应商均为阿里云百炼。

### 快照版本

- `qwen-vl-ocr` 当前功能等同于快照 `qwen-vl-ocr-2025-11-20`（基于 Qwen-VL3 架构，文档解析与文字定位升级，时延与幻觉降低）。详见 [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md)。
- `gui-plus` 提供快照 `gui-plus-2026-02-26`，新增思考/非思考模式与工具调用支持。详见 [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md)。

> **注意**：`qwen-vl-ocr` 主版本与其快照 `qwen-vl-ocr-2025-11-20` 虽被描述为"功能等同"，但能力表并不一致——主版本在华北2（北京）支持批量推理且输入含 Text，快照版本不支持批量推理，且海外地域输入模态仅为 Image。生产环境建议显式锁定版本号并实测验证。

## 关键参数

### 上下文限制（单位：tokens）

| 模型 | 上下文长度 | 最大输入 | 最大输出 | 思考模式最大输入 | 最大思维链 |
| --- | --- | --- | --- | --- | --- |
| `qwen3-vl-plus` | 262144 | 260096 | 32768 | 258048 | 81920 |
| `qwen-vl-ocr` / `-2025-11-20` | 38192 | 30000 | 8192 | — | — |
| `qwen3.5-ocr` | 65536 | 49152 | 16384 | — | — |
| `gui-plus` | 256000 | 254976 | 32768 | — | — |
| `gui-plus-2026-02-26` | 256000 | 253952 | 32768 | 5209 | 80896 |

> **注意**：`gui-plus-2026-02-26` 的思考模式最大输入仅 5209 tokens，与非思考模式的 253952 相差极大。GUI 任务通常携带大量截图 token，开启思考模式前务必确认输入预算，否则极易触发长度超限。

### 能力矩阵（华北2·北京）

| 能力 | qwen3-vl-plus | qwen-vl-ocr | qwen3.5-ocr | gui-plus | gui-plus-2026-02-26 |
| --- | --- | --- | --- | --- | --- |
| Function Calling | ✅ | ❌ | ❌ | ❌ | ✅ |
| 结构化输出 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 前缀续写 | ✅ | ❌ | ❌ | ❌ | ❌ |
| cache 缓存 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 批量推理 | ✅ | ✅ | ❌ | ❌ | ❌ |
| 联网搜索 | ❌ | ❌ | ❌ | ❌ | ❌ |

只有 `qwen3-vl-plus` 具备完整的工程化能力（工具调用、JSON 结构化输出、缓存降本、批量推理）。OCR 与 GUI 系列均为纯推理模型，需要结构化结果时应通过 prompt 约束或后处理实现。

### 价格（华北2·北京，元/百万 tokens）

| 模型 | 输入 | 输出 |
| --- | --- | --- |
| `qwen3-vl-plus`（输入 ≤32k） | 1 | 10 |
| `qwen3-vl-plus`（32k–128k） | 1.5 | 15 |
| `qwen3-vl-plus`（128k–256k） | 3 | 30 |
| `qwen-vl-ocr` | 0.3 | 0.5 |
| `qwen3.5-ocr` | 0.5 | 2 |
| `gui-plus` / `-2026-02-26` | 1.5 | 4.5 |

`qwen3-vl-plus` 采用阶梯计价，按单次请求的输入长度落入的档位计费；同时提供缓存命中价（0.2 / 0.3 / 0.6）、显式缓存创建（1.25 / 1.875 / 3.75）与命中（0.1 / 0.15 / 0.3），以及 Batch File 半价（输入 0.5 / 0.75 / 1.5，输出 5 / 7.5 / 15）。`qwen-vl-ocr` 同样支持 Batch File 半价（0.15 / 0.25）。以上为原价，活动优惠请在百炼控制台查看。

### 限流（华北2·北京）

| 模型 | RPM | TPM |
| --- | --- | --- |
| `qwen3-vl-plus` | 3,000 | 5,000,000 |
| `qwen-vl-ocr` | 60,000 | 30,000,000 |
| `qwen-vl-ocr-2025-11-20` | 6,000 | 30,000,000 |
| `qwen3.5-ocr` | 6,000 | 30,000,000 |
| `gui-plus` | 80 | 540,000 |
| `gui-plus-2026-02-26` | 100 | 540,000 |

> **注意**：`gui-plus` 的 RPM 仅 80–100，远低于其他模型，不适合高并发在线服务；批量界面自动化任务需自行做请求排队与退避重试。另外 `qwen-vl-ocr` 主版本 RPM 为 60,000，而其快照仅 6,000，切换版本号会直接影响吞吐上限。

## 使用方式

1. **开通与鉴权**：在百炼控制台开通模型服务，获取 API Key，配置为环境变量 `DASHSCOPE_API_KEY`。
2. **选择接入点**：国内使用华北2（北京）endpoint；海外业务按部署范围选择新加坡（国际）、德国法兰克福（欧盟/全球）、美国弗吉尼亚（全球）等地域。
3. **构造多模态消息**：在 `messages` 的 `content` 数组中混合传入 `image_url` / `video_url` 与 `text` 元素，图像可使用公网 URL 或 Base64。
4. **按模型裁剪参数**：
   - `qwen3-vl-plus`：可启用思考模式、`tools`（Function Calling）、`response_format`（结构化输出）、前缀续写与上下文缓存；离线大批量任务走 Batch File 接口以享受半价。
   - OCR 系列：直接传图 + 指令（如"提取全部文字""解析为 Markdown""定位指定字段"），不要依赖 `tools` 或 `response_format`。
   - `gui-plus`：传入界面截图与任务描述，模型返回动作规划；需要工具调用时使用 `gui-plus-2026-02-26`。

关于各模型的完整能力表与地域差异，参见 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) 与 [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md)。

## 限制和注意事项

- **地域覆盖不均**：`qwen3.5-ocr` 与 `gui-plus` 目前仅在华北2（北京）提供服务；`qwen3-vl-plus` 和 `qwen-vl-ocr` 覆盖北京、新加坡、法兰克福、弗吉尼亚（`qwen3-vl-plus` 另含中国香港）。海外部署前先确认目标模型是否可用。
- **海外能力缩水**：`qwen3-vl-plus` 仅在北京支持 Function Calling 与批量推理，其余地域均不支持；海外单价也高于国内（如新加坡 ≤32k 档输入 1.468 / 输出 11.743）。跨境架构设计需重新评估成本与功能可行性。
- **海外限流差异极大**：`qwen-vl-ocr` 在美国弗吉尼亚 RPM 仅 60、TPM 100,000，法兰克福 RPM 600；而北京与新加坡为 60,000 / 30,000,000。不要把国内压测结论直接套用到海外地域。
- **视频输入仅 `qwen3-vl-plus` 支持**，OCR 与 GUI 系列不接受视频。
- **输出模态统一为 Text**，所有模型均不生成图像；也不支持联网搜索。
- **长上下文成本非线性**：`qwen3-vl-plus` 超过 128k 输入后单价翻倍至 3 / 30，长视频或多图场景应优先做帧采样、分辨率压缩或显式缓存复用。
- **快照版本会漂移**：不带日期的模型名指向最新快照，能力、限流可能随版本更新变化。对稳定性敏感的生产链路请固定到具体快照版本，并在升级前回归测试。

## 来源文档

- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)


