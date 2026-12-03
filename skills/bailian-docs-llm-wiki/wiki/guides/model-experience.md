# model experience

`model experience` 是百炼平台统一的模型调用抽象层，为开发者提供一致的 API 接口与参数语义，屏蔽底层模型类型（文本、视觉、语音等）和部署形态（SaaS/私有化）的差异。所有模型能力均通过该层接入，支持同步推理、流式响应及批量处理。其设计目标是降低多模态模型集成复杂度，提升跨模型迁移效率。

## 支持的模型与功能

当前 `model experience` 覆盖以下五大能力域，各域对应独立子文档说明具体模型列表、输入输出格式及典型用例：

- 文本生成：包括大语言模型（LLM）的对话、补全、指令遵循等任务，详见 [文本](../../raw/model-user-guide/model-experience/text-generation-model.md)  
- 视觉生成：涵盖图像生成、编辑、视频生成与理解，详见 [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md)  
- 语音处理：支持语音转文本（ASR）、文本转语音（TTS）、语音识别与合成，详见 [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md)  
- 向量服务：提供嵌入（embedding）与重排序（rerank）模型，适用于检索增强场景，详见 [向量](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)  
- 全模态：支持图文音视频多模态联合理解与生成，详见 [全模态](../../raw/model-user-guide/model-experience/omni-modal.md)

> **注意**：`omni-modal.md` 中描述的 `input_type: "auto"` 自动模态推断功能，在 v3.2.0+ SDK 中已弃用，实际需显式指定 `input_type`；请以 [全模态](../../raw/model-user-guide/model-experience/omni-modal.md) 的最新版为准。

## 关键参数

所有请求共用以下核心参数（部分参数在特定模型类型中为必填）：

| 参数名 | 类型 | 说明 |
|--------|------|------|
| `model` | string | 模型唯一标识符（如 `qwen-max`, `wanx-v1`），必须与所选能力域匹配 |
| `input` | object | 模型输入数据，结构依能力域而异（如文本为 `{"messages": [...]}`，图像为 `{"image_url": "..."}`） |
| `parameters` | object | 可选，控制生成行为（如 `temperature`, `top_p`, `max_tokens`）；**不跨模态通用**，需查阅对应子文档 |
| `stream` | boolean | 是否启用流式响应（仅部分文本/语音模型支持） |

## 使用方式

1. **HTTP 调用**：向 `https://dashscope.aliyuncs.com/api/v1/services/aigc/<capability>` 发送 POST 请求（`<capability>` 如 `text-generation`, `image-generation`）  
2. **SDK 调用**：使用 `dashscope` Python/Java SDK，统一调用 `ModelAPI.call()` 方法，传入 `model` 和 `input` 即可  
3. **认证**：所有请求需携带 `Authorization: Bearer <api_key>` 头；私有化部署需配置 `base_url`  

示例（文本生成）：
```python
from dashscope import ModelAPI
resp = ModelAPI.call(
    model='qwen-max',
    input={'messages': [{'role': 'user', 'content': '你好'}]},
    parameters={'temperature': 0.8}
)
```

## 限制和注意事项

- 单次请求最大 `input` 数据大小为 10 MB（视觉/语音类模型受此限制更严格，详见 [视觉](../../raw/model-user-guide/model-experience/image-and-video-generation.md) 和 [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md)）  
- 流式响应仅支持 `text-generation` 和 `speech-to-text` 模型；其他类型返回完整 JSON 响应  
- `parameters` 中的 `stop` 字符串在 `rerank` 模型中被忽略，该参数仅对生成类模型生效  
- 私有化部署环境下，`model` 名称可能与公有云不同（如 `qwen-max-onprem`），须以 [文本](../../raw/model-user-guide/model-experience/text-generation-model.md) 中的私有化模型列表为准

## 来源文档

- [模型调用](../../raw/model-user-guide/model-experience.md)


