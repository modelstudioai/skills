# get started with models model list omni

百炼平台的全模态（Omni）模型系列支持文本、图片、音频、视频的多模态输入，部分模型还支持语音输出和实时音视频交互。该系列涵盖 Qwen3.8、Qwen3.5 和 Qwen3 三代模型，分为非实时（离线理解与分析）和实时（流式音视频对话）两种调用模式，适用于语音助手、多媒体内容分析、实时客服等场景。

## 模型总览

根据 [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) 模型列表，当前可用的 Omni 模型共 7 个：

| 模型名称 | 代际 | 调用模式 | 输出模态 |
|---|---|---|---|
| qwen3.8-omni-flash | Qwen3.8 | 非实时 | 文本 |
| qwen3.8-omni-flash-realtime | Qwen3.8 | 实时 | 文本 + 音频 |
| qwen3.5-omni-plus | Qwen3.5 | 非实时 | 文本 + 音频 |
| qwen3.5-omni-flash | Qwen3.5 | 非实时 | 文本 + 音频 |
| qwen3.5-omni-plus-realtime | Qwen3.5 | 实时 | 文本 + 音频 |
| qwen3.5-omni-flash-realtime | Qwen3.5 | 实时 | 文本 + 音频 |
| qwen3-omni-flash | Qwen3 | 非实时 | 文本 + 音频 |

**选型建议：**
- **纯文本输出的音视频理解/分析** → `qwen3.8-omni-flash`（1M 上下文，支持深度思考）
- **实时语音对话** → `qwen3.8-omni-flash-realtime`（支持 MCP、多通道音频）或 Qwen3.5 Realtime 系列
- **需要语音输出的离线处理** → `qwen3.5-omni-plus`（高质量）或 `qwen3.5-omni-flash`（性价比）
- **批量推理** → `qwen3.5-omni-plus` 或 `qwen3.5-omni-flash`

## 核心能力对比

### 非实时模型

| 能力 | qwen3.8-omni-flash | qwen3.5-omni-plus | qwen3.5-omni-flash | qwen3-omni-flash |
|---|---|---|---|---|
| Function Calling | ✅ | ✅（文本输出时） | ✅（文本输出时） | ✅（仅北京） |
| 结构化输出 | ❌ | ✅ JSON Object | ❌ | ❌ |
| 联网搜索 | ✅ | ✅ | ✅ | ❌ |
| 深度思考 | ✅（默认开启） | ❌ | ❌ | ❌ |
| 缓存 | ✅ 隐式缓存 + Session 缓存 | ❌ | ❌ | ❌ |
| 批量推理 | ❌ | ✅ | ✅ | ❌ |
| 流式输出 | ❌ | ✅ | ✅ | ❌ |
| 多通道音频 | ✅（空间音频） | — | — | — |

> **注意**：[qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) 不支持流式输出，这与 Qwen3.5 非实时系列不同。如需流式文本+音频输出，应选择 Qwen3.5 系列或使用 Realtime 模型。

### 实时模型

| 能力 | qwen3.8-omni-flash-realtime | qwen3.5-omni-plus-realtime | qwen3.5-omni-flash-realtime |
|---|---|---|---|
| Function Calling | ✅ | ✅ | ✅ |
| MCP 工具 | ✅ | ❌ | ❌ |
| 联网搜索 | ✅ | ✅ | ✅ |
| 语音打断 | ✅ | ✅ | ✅ |
| 多通道音频 | ✅（1/2/4 声道） | — | — |
| 接入协议 | WebSocket / WebRTC / AOQ | WebSocket | WebSocket |

## 上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
|---|---|---|---|
| qwen3.8-omni-flash | **1,000,000** | 991,808（非思考）/ 983,616（思考） | 131,072 |
| qwen3.8-omni-flash-realtime | 196,608（输入上限） | — | 65,536 |
| qwen3.5-omni-plus / flash | 262,144 | 196,608 | 65,536 |
| qwen3.5-*-realtime | 262,144 | 196,608 | 65,536 |
| qwen3-omni-flash | 65,536 | 49,152 | 16,384 |

[qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) 的实时会话还有额外的媒体历史限制：音频最多 100 轮 / 累计 600 秒，视频最多 50 轮 / 累计 240 秒。超出后自动丢弃更早的历史。

## 关键参数与配置

### 深度思考（仅 qwen3.8-omni-flash）

默认开启，支持调节思考强度。思考模式下最大输入为 983,616 Token。详见深度思考文档。

### 多通道音频

- **qwen3.8-omni-flash**：Chat Completions 通过 `use_multichannel` 参数开启空间音频输入。
- **qwen3.8-omni-flash-realtime**：WebSocket 接入支持 1、2、4 声道，多通道使用 16 kHz PCM。

### 视频聚合（仅 qwen3.8-omni-flash-realtime）

通过 `session.video.input.representation_compact` 配置，默认 `none`，可设为 `normal`。

### 音色（Realtime 模型）

qwen3.8-omni-flash-realtime 默认音色为 `Tina`，完整音色列表见音色文档。

### 语言支持

- **Qwen3.8 / Qwen3.5 系列**：113 种语言和方言的音频输入（Qwen3.8），60+ 种语言音频输入、30+ 种语言语音输出（Qwen3.5）。
- **Qwen3 系列**：119 种语言文本交互，20 种语言语音交互。

## 调用方式

### 非实时调用

通过 **Chat Completions API** 或 **Responses API**（仅 qwen3.8-omni-flash）发起请求，兼容 OpenAI SDK。

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-api-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

response = client.chat.completions.create(
    model="qwen3.8-omni-flash",  # 或其他非实时模型
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "描述这段音频的内容"},
            {"type": "input_audio", "input_audio": {"data": "<base64>", "format": "wav"}}
        ]
    }]
)
```

### 实时调用

通过 **WebSocket**、**WebRTC** 或 **AOQ** 协议接入（具体协议支持因模型而异）。WebSocket 接入时必须使用绑定业务空间的地址。

详细接入流程参见各模型的接入指南：
- 非实时：[qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) 等模型的调用方式章节
- 实时：各 Realtime 模型的调用方式章节

## 部署地域与限流

| 模型 | 支持地域 | RPM | TPM |
|---|---|---|---|
| qwen3.8-omni-flash | 北京、新加坡、中国香港、东京、法兰克福、弗吉尼亚 | 见限流文档 | 见限流文档 |
| qwen3.8-omni-flash-realtime | 北京、新加坡 | 60 | 2,000,000 |
| qwen3.5-omni-plus / flash | 北京、新加坡 | 60 | 100,000 |
| qwen3.5-*-realtime | 北京、新加坡 | 60 | 100,000 |
| qwen3-omni-flash | 北京、新加坡 | 60 | 100,000 |

需使用对应地域的 API Key。

> **注意**：qwen3.8-omni-flash-realtime 的 TPM 限额为 2,000,000，远高于其他模型的 100,000。高并发实时场景下需注意这一差异。

## 计费要点

- **音频输入**单独计价，通常高于文本/图片/视频输入。
- **语音输出**时，Qwen3.5 系列和 Qwen3 系列的文本部分不计费（仅按音频输出计费）；而 [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) 的音频和对应文本**分别计费**。
- **批量推理**（Batch File）享受约 50% 折扣，仅 qwen3.5-omni-plus 和 qwen3.5-omni-flash 支持。
- qwen3.8-omni-flash-realtime 提供 **100 万 Token 免费额度**（仅限北京地域，90 天有效期）。

> **注意**：[qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) 的主版本支持批量推理，但其快照版本 `qwen3.5-omni-plus-2026-03-15` 明确标注不支持批量推理。如需使用批量推理功能，请使用主版本模型名称而非快照版本。qwen3.5-omni-flash 存在同样的情况。

## 注意事项

1. **API Key 地域匹配**：所有模型均需使用部署地域对应的 API Key，跨地域调用会失败。
2. **快照版本**：Qwen3.5 系列均提供 `*-2026-03-15` 快照版本，功能与主版本基本一致，但部分能力（如批量推理）可能存在差异。生产环境建议锁定快照版本以保证行为一致性。
3. **Qwen3 vs Qwen3.5**：qwen3-omni-flash 上下文仅 65K，不支持联网搜索和流式输出，功能较受限。新项目建议优先选择 Qwen3.5 或 Qwen3.8 系列。
4. **实时模型的历史管理**：实时会话中音频和视频历史有轮次和累计时长上限，超限后自动丢弃早期历史，开发者无需手动管理但需了解此行为对长会话的影响。

## 来源文档

- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)


