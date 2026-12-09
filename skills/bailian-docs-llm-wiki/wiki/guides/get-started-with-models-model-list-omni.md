# get started with models model list omni

百炼平台的全模态（Omni）模型系列支持文本、图片、音频、视频的多模态输入，部分型号还支持语音输出和实时音视频交互。当前提供 Qwen3.8-Omni、Qwen3.5-Omni 和 Qwen3-Omni 三代共 7 个模型变体，覆盖非实时内容理解与实时对话两大场景。本文汇总各模型的能力差异、上下文限制、计费规则和调用方式，帮助开发者快速选型。

## 模型总览

根据 [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) 模型列表，当前可用的 Omni 模型分为两类：

### 非实时模型（内容理解与分析）

| 模型 | 输入模态 | 输出模态 | 上下文长度 | 最大输出 |
|------|---------|---------|-----------|---------|
| qwen3.8-omni-flash | 文本/图片/音频/视频 | 文本 | **1M Token** | 131,072 |
| qwen3.5-omni-plus | 文本/图片/音频/视频 | 文本 + 音频 | 262,144 | 65,536 |
| qwen3.5-omni-flash | 文本/图片/音频/视频 | 文本 + 音频 | 262,144 | 65,536 |
| qwen3-omni-flash | 文本/图片/音频/视频 | 文本 + 音频 | 65,536 | 16,384 |

### 实时模型（音视频交互）

| 模型 | 输入模态 | 输出模态 | 上下文长度 | 最大输出 |
|------|---------|---------|-----------|---------|
| qwen3.8-omni-flash-realtime | 文本/流式音频/视频帧 | 文本 + 音频 | 196,608（输入上限） | 65,536 |
| qwen3.5-omni-plus-realtime | 文本/图片/音频/视频 | 文本 + 音频 | 262,144 | 65,536 |
| qwen3.5-omni-flash-realtime | 文本/图片/音频/视频 | 文本 + 音频 | 262,144 | 65,536 |

## 核心能力对比

### 功能特性矩阵

| 能力 | qwen3.8-omni-flash | qwen3.5-omni-plus | qwen3.5-omni-flash | qwen3-omni-flash |
|------|:--:|:--:|:--:|:--:|
| Function Calling | ✅ | ✅（仅文本输出） | ✅（仅文本输出） | ✅（北京） |
| 结构化输出 | ❌ | ✅ JSON Object | ❌ | ❌ |
| 联网搜索 | ✅ | ✅ | ✅ | ❌ |
| 深度思考 | ✅（默认开启） | ❌ | ❌ | ❌ |
| 缓存 | ✅ 隐式缓存 + Session 缓存 | ❌ | ❌ | ❌ |
| 批量推理 | ❌ | ✅ | ✅ | ❌ |
| 流式输出 | ❌ | ✅ | ✅ | ❌ |
| 多通道音频 | ✅ 空间音频 | — | — | — |

> **注意**：[qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) 不支持流式输出，这与同系列其他非实时模型不同。如需流式文本输出，应选择 qwen3.5-omni-plus 或 qwen3.5-omni-flash。

### 实时模型特有能力

| 能力 | qwen3.8-omni-flash-realtime | qwen3.5-omni-plus-realtime | qwen3.5-omni-flash-realtime |
|------|:--:|:--:|:--:|
| Function Calling | ✅ | ✅ | ✅ |
| MCP 工具 | ✅（远程 MCP） | ❌ | ❌ |
| 语音打断 | ✅ | ✅ | ✅ |
| 联网搜索 | ✅ | ✅ | ✅ |
| 多通道音频 | ✅（1/2/4 声道） | — | — |
| 接入协议 | WebSocket / WebRTC / AOQ | WebSocket | WebSocket |

根据 [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md)，该模型的实时会话有额外的历史限制：音频最多 100 轮（累计 600 秒），视频最多 50 轮（累计 240 秒）。超出后自动丢弃更早的历史。

### 语言支持

- **Qwen3.8-Omni**：音频输入支持 113 种语言和方言
- **Qwen3.5-Omni**：60+ 种语言音频输入，30+ 种语言语音输出；支持超过 10 小时音频理解及 400 秒以上 720P（1 FPS）音视频理解
- **Qwen3-Omni-Flash**：119 种语言文本交互，20 种语言语音交互

## 部署地域与限流

### 地域可用性

| 模型 | 华北2（北京） | 新加坡 | 其他地域 |
|------|:--:|:--:|:--:|
| qwen3.8-omni-flash | ✅ | ✅ | 中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚） |
| qwen3.8-omni-flash-realtime | ✅ | ✅ | — |
| qwen3.5-omni-plus / flash | ✅ | ✅ | — |
| qwen3.5-omni-*-realtime | ✅ | ✅ | — |
| qwen3-omni-flash | ✅ | ✅ | — |

所有模型需使用对应地域的 API Key。

### 限流

大部分模型的默认限流为 **60 RPM / 100,000 TPM**。例外情况：

- `qwen3.8-omni-flash-realtime`：**60 RPM / 2,000,000 TPM**（显著高于其他模型）

> **注意**：[qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) 的主版本支持批量推理，但其快照版本 `qwen3.5-omni-plus-2026-03-15` 明确标注批量推理为"不支持"。如果需要批量推理能力，请使用主版本名称而非快照版本。qwen3.5-omni-flash 存在同样的差异。

## 计费概要（华北2-北京，元/百万 Token）

### 非实时模型

| 模型 | 音频输入 | 文本/图片/视频输入 | 纯文本输出 | 文本+音频输出 |
|------|---------|------------------|-----------|-------------|
| qwen3.8-omni-flash | — | — | — | — |
| qwen3.5-omni-plus | 53 | 7 | 40 | 213（文本不计费） |
| qwen3.5-omni-flash | 18 | 2.2 | 13.3 | 72（文本不计费） |
| qwen3-omni-flash | 15.8 | 文本 1.8 / 图片视频 3.3 | 6.9～12.7 | 62.6（文本不计费） |

qwen3.8-omni-flash 的具体价格请参见官方定价页面。qwen3.5-omni-plus 和 qwen3.5-omni-flash 支持 Batch File 模式，输入价格减半。

### 实时模型

| 模型 | 音频输入 | 文本/图片/视频输入 | 纯文本输出 | 音频输出 |
|------|---------|------------------|-----------|---------|
| qwen3.8-omni-flash-realtime | 6 | 1.5 | 4.5 | 12 |
| qwen3.5-omni-plus-realtime | 80 | 10 | 60 | 300（文本不计费） |
| qwen3.5-omni-flash-realtime | 27 | 3.3 | 20 | 107（文本不计费） |

> **注意**：`qwen3.8-omni-flash-realtime` 输出语音时，音频和对应文本**分别计费**；而 Qwen3.5-Omni-Realtime 系列仅对音频计费，对应文本不额外收费。这一计费差异在成本估算时需特别留意。

`qwen3.8-omni-flash-realtime` 提供 **100 万 Token 免费额度**（仅限北京地域，有效期 90 天）。

## 调用方式

### 非实时调用

通过 **Chat Completions API** 或 **Responses API**（仅 qwen3.8-omni-flash）发起请求，兼容 OpenAI SDK 格式。

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-api-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

response = client.chat.completions.create(
    model="qwen3.5-omni-flash",  # 或其他非实时模型
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "描述这段音频的内容"},
            {"type": "input_audio", "input_audio": {"data": "<base64>", "format": "wav"}}
        ]
    }],
    stream=True  # qwen3.5 系列支持流式；qwen3.8-omni-flash 不支持
)
```

关键参数说明：
- `use_multichannel`：qwen3.8-omni-flash 通过此参数开启空间音频输入
- 深度思考：qwen3.8-omni-flash 默认开启，可调节思考强度
- 联网搜索：Responses API 中使用内置工具 `web_search`

### 实时调用

通过 **WebSocket**（所有实时模型）、**WebRTC** 或 **AOQ**（仅 qwen3.8-omni-flash-realtime）建立长连接。

关键配置：
- WebSocket 地址必须绑定业务空间
- `session.video.input.representation_compact`：视频聚合模式，默认 `none`，可设为 `normal`（qwen3.8-omni-flash-realtime）
- 多通道音频使用 16 kHz PCM 格式
- 音色默认为 `Tina`，完整音色列表见官方文档

### 快照版本

qwen3.5 系列均提供日期快照版本（如 `qwen3.5-omni-plus-2026-03-15`），功能与主版本等同但行为固定，适合需要结果一致性的生产环境。根据 [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md)，快照版本在部分能力上可能与主版本存在差异（如批量推理支持情况），选型时需核实具体能力表。

## 选型建议

| 场景 | 推荐模型 | 理由 |
|------|---------|------|
| 长音视频内容分析（>10h 音频） | qwen3.8-omni-flash | 1M 上下文，113 语种，深度思考 |
| 需要语音输出的多模态理解 | qwen3.5-omni-plus | 支持音频输出 + 结构化 JSON |
| 性价比优先的多模态理解 | qwen3.5-omni-flash | 价格约为 plus 的 1/3 |
| 低延迟实时语音对话 | qwen3.8-omni-flash-realtime | 最低单价，支持 WebRTC，MCP 工具 |
| 高质量实时语音交互 | qwen3.5-omni-plus-realtime | Plus 级别理解能力 |
| 批量离线处理 | qwen3.5-omni-plus / flash | 支持 Batch File，输入半价 |

## 来源文档

- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)


