# get started with models model list visual understanding

百炼平台的视觉理解模型族包含通用多模态理解、OCR 文字识别和 GUI 界面交互三类能力，均以文本形式输出结果。本页汇总各模型的输入模态、上下文限制、计费与限流参数，帮助开发者快速选型并接入。所有模型的推理服务供应商均为阿里云百炼，通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK 调用。

## 模型总览

| 模型 | 定位 | 输入模态 | 可用区域 |
| --- | --- | --- | --- |
| `qwen3-vl-plus` | 通用视觉理解，支持思考/非思考模式融合、超长视频理解 | Text / Image / Video | 北京、新加坡、法兰克福、弗吉尼亚、中国香港 |
| `qwen-vl-ocr` | 基于 Qwen-VL 的 OCR 识别，聚合图文识别与解析任务 | Text / Image | 北京、新加坡、法兰克福、弗吉尼亚 |
| `qwen3.5-ocr` | 文档解析、文本定位、卡证关键信息抽取 | Image | 仅北京 |
| `gui-plus` | 手机端/电脑端图形界面理解与交互、多步任务规划 | Text / Image | 仅北京 |

完整清单见 [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md)。

### 选型建议

- **图像/视频问答、视觉 coding、空间感知**：选 `qwen3-vl-plus`，它是本类目中唯一支持视频输入、Function Calling、结构化输出和 cache 缓存的模型。
- **纯文字提取、票据/文档解析**：选 `qwen-vl-ocr`（成本最低）或 `qwen3.5-ocr`（身份证、驾驶证等业务卡证抽取效果更好）。
- **Agent 操作屏幕、跨 App 任务执行**：选 `gui-plus`；需要工具调用时使用快照版 `gui-plus-2026-02-26`。

## 上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 | 思考模式最大输入 | 最大思维链 |
| --- | --- | --- | --- | --- | --- |
| `qwen3-vl-plus` | 262144 | 260096 | 32768 | 258048 | 81920 |
| `qwen-vl-ocr` | 38192 | 30000 | 8192 | — | — |
| `qwen3.5-ocr` | 65536 | 49152 | 16384 | — | — |
| `gui-plus` | 256000 | 254976 | 32768 | — | — |
| `gui-plus-2026-02-26` | 256000 | 253952 | 32768 | 5209 | 80896 |

> **注意**：[gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) 中快照版 `gui-plus-2026-02-26` 的「思考模式下最大输入长度」标注为 5209，与非思考模式的 253952 相差两个数量级，疑为原文数据异常。开启思考模式前请以控制台实际返回为准，避免长上下文请求被截断。

## 能力矩阵（华北2·北京）

| 能力项 | qwen3-vl-plus | qwen-vl-ocr | qwen3.5-ocr | gui-plus | gui-plus-2026-02-26 |
| --- | --- | --- | --- | --- | --- |
| Function Calling | 支持 | 不支持 | 不支持 | 不支持 | 支持 |
| 结构化输出 | 支持 | 不支持 | 不支持 | 不支持 | 不支持 |
| 前缀续写 | 支持 | 不支持 | 不支持 | 不支持 | 不支持 |
| cache 缓存 | 支持 | 不支持 | 不支持 | 不支持 | 不支持 |
| 批量推理 | 支持 | 支持 | 不支持 | 不支持 | 不支持 |
| 联网搜索 | 不支持 | 不支持 | 不支持 | 不支持 | 不支持 |

海外区域能力有裁剪：`qwen3-vl-plus` 在新加坡、法兰克福、弗吉尼亚、中国香港均**不支持 Function Calling 和批量推理**，仅保留结构化输出、前缀续写与 cache 缓存。详见 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md)。

> **注意**：`qwen-vl-ocr` 主版本在北京支持批量推理（Batch File），但其快照版 `qwen-vl-ocr-2025-11-20` 在所有区域均标注为不支持批量推理，尽管文档声明二者「功能等同」。需要跑批的场景请直接使用主版本名 `qwen-vl-ocr`。

> **注意**：`qwen-vl-ocr` 主版本海外区域输入模态为 Text + Image，而快照版 `qwen-vl-ocr-2025-11-20` 在新加坡/法兰克福/弗吉尼亚仅支持 Image 输入。跨区域迁移时不要假设 prompt 文本一定生效。

## 价格（元 / 百万 tokens，原价）

### qwen3-vl-plus（按输入长度阶梯计价）

| 输入区间 | 输入 | 输出 | 缓存命中输入 | Batch File 输入 / 输出 |
| --- | --- | --- | --- | --- |
| ≤ 32k | 1 | 10 | 0.2 | 0.5 / 5 |
| 32k ~ 128k | 1.5 | 15 | 0.3 | 0.75 / 7.5 |
| 128k ~ 256k | 3 | 30 | 0.6 | 1.5 / 15 |

显式缓存创建价格为对应档位输入价的 1.25 倍，显式缓存命中为 0.1 倍。Batch Chat 与实时调用同价，只有 Batch File 享五折。

### 其他模型（北京）

| 模型 | 输入 | 输出 |
| --- | --- | --- |
| `qwen-vl-ocr` | 0.3 | 0.5 |
| `qwen-vl-ocr`（Batch File） | 0.15 | 0.25 |
| `qwen3.5-ocr` | 0.5 | 2 |
| `gui-plus` / `gui-plus-2026-02-26` | 1.5 | 4.5 |

海外区域价格不同：`qwen3-vl-plus` 新加坡 ≤32k 档为输入 1.468 / 输出 11.743；法兰克福「欧盟」部署范围为 1.499 / 11.991，而「全球」部署范围与北京同价（1 / 10）。`qwen-vl-ocr` 新加坡为 0.514 / 1.174，法兰克福与弗吉尼亚与北京同价。以上均为原价，活动优惠请在[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看。

## 限流（RPM / TPM）

| 模型 | 北京 | 新加坡 | 法兰克福 | 弗吉尼亚 | 中国香港 |
| --- | --- | --- | --- | --- | --- |
| `qwen3-vl-plus` | 3000 / 5,000,000 | 1200 / 1,000,000 | 2000 / 1,000,000 | 6000 / 10,000,000 | 6000 / 1,000,000 |
| `qwen-vl-ocr` | 600 / 6,000,000 | 6000 / 30,000,000 | 600 / 6,000,000 | 60 / 100,000 | — |
| `qwen-vl-ocr-2025-11-20` | 6000 / 30,000,000 | 6000 / 30,000,000 | 1200 / 6,000,000 | 60 / 100,000 | — |
| `qwen3.5-ocr` | 6000 / 30,000,000 | — | — | — | — |
| `gui-plus` | 80 / 540,000 | — | — | — | — |
| `gui-plus-2026-02-26` | 100 / 540,000 | — | — | — | — |

`gui-plus` 系列 RPM 仅 80~100，属于强约束。做批量截图分析或多智能体并发时必须自建队列与退避重试，否则会大量触发 429。

## 使用方式

所有模型均通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用，图像以 `image_url` 类型的 content 传入，视频以 `video_url` 或图片序列传入（仅 `qwen3-vl-plus`）。

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_DASHSCOPE_API_KEY",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

resp = client.chat.completions.create(
    model="qwen3-vl-plus",
    messages=[{
        "role": "user",
        "content": [
            {"type": "image_url",
             "image_url": {"url": "https://example.com/invoice.jpg"}},
            {"type": "text", "text": "提取发票号码与金额，以 JSON 返回"},
        ],
    }],
)
print(resp.choices[0].message.content)
```

要点：

1. **区域切换**：调用海外区域需替换 `base_url` 为对应地域 endpoint，并确认该区域已开通目标模型；`qwen3.5-ocr` 与 `gui-plus` 目前只在北京可用。
2. **结构化输出**：仅 `qwen3-vl-plus` 支持 `response_format`。OCR 与 GUI 模型需要 JSON 时，只能在 prompt 中约定格式并自行做解析容错。
3. **降本手段**：长 system prompt 或重复图片场景优先用 `qwen3-vl-plus` 的 cache 缓存；离线大批量任务用 Batch File（五折），但注意上文关于快照版不支持批量的说明。
4. **思考模式**：`qwen3-vl-plus` 与 `gui-plus-2026-02-26` 支持思考模式，会额外消耗思维链 tokens（上限分别为 81920 / 80896），且计入输出计费，需预留预算。
5. **版本固定**：生产环境建议锁定快照版本（如 `qwen-vl-ocr-2025-11-20`、`gui-plus-2026-02-26`）以避免主版本滚动更新带来的行为漂移，但要接受其能力裁剪与限流差异。

## 限制与注意事项

- 全部视觉理解模型的输出模态均为 **Text**，不生成图像。
- 全类目均**不支持联网搜索**。
- `qwen3.5-ocr` 输入模态仅 Image，不接受纯文本对话轮次；`gui-plus` 虽支持 Text + Image，但不支持前缀续写与缓存。
- 图像与视频会被折算为 tokens 计入输入长度，`qwen3-vl-plus` 的阶梯计价按**折算后的总输入长度**判定档位，长视频容易直接落入 128k~256k 高价档。
- 上下文长度为输入与输出之和的上限，构造请求时需同时预留输出空间。
- 更多参数细节参考 [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) 与 [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md)。

## 来源文档

- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)


