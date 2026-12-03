# model experience

`model experience` 是百炼平台统一的模型调用抽象层，为开发者提供一致的 API 接口与参数语义，屏蔽底层模型类型（文本、视觉、语音等）和部署细节。它支持同步推理、流式响应、批量请求及上下文管理，并通过 `model_id` 路由到具体模型实例。所有能力均基于 [原文标题](../../raw/model-user-guide/model-experience.md) 定义的路由结构实现。

## 支持的模型与功能

当前 `model experience` 覆盖以下模态类别，每类对应独立的子文档说明：
- 文本生成：包括大语言模型（LLM）的 chat/completion 调用，详见 [原文标题](../../raw/model-user-guide/model-experience/text-generation-model.md)  
- 视觉生成：支持图像/视频生成与理解任务，如 `image-to-image`、`video-generation`，参见 [原文标题](../../raw/model-user-guide/model-experience/image-and-video-generation.md)  
- 语音与音频：涵盖 TTS、ASR、音色克隆等，定义于 [原文标题](../../raw/model-user-guide/model-experience/speech-and-audio.md)  
- 向量服务：包括 embedding 生成与重排序（rerank），适用于检索增强场景  
- 全模态（omni-modal）：实验性支持多模态联合输入（如图文混合 prompt），但生产环境需谨慎评估稳定性  

> **注意**：`omni-modal` 模型在部分 SDK 版本中尚未启用 streaming 响应，而 [原文标题](../../raw/model-user-guide/model-experience/omni-modal.md) 中描述的 `stream: true` 行为与 v3.2+ API 网关实际返回不一致，请以 OpenAPI Schema 为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model_id` | string | 是 | 模型唯一标识，如 `qwen-max`、`wanx-v1`；必须与所选模态匹配 |
| `input` | object | 是 | 模态相关输入结构：文本为 `{"messages": [...]}`，图像为 `{"image_url": "..."}`，语音为 `{"audio_url": "..."}` 等 |
| `parameters` | object | 否 | 模型级超参，如 `temperature`、`top_p`（文本）、`seed`（视觉）、`sample_rate`（语音） |
| `enable_streaming` | boolean | 否 | 是否启用流式响应；仅对支持流式的模型生效（文本/部分语音模型） |

## 使用方式

1. **HTTP 调用**：向 `POST /v1/models/{model_id}/invoke` 发送 JSON 请求，`Content-Type: application/json`  
2. **SDK 调用**（Python）：
   ```python
   from alibabacloud_bailian20231229 import models as bailian_models
   client = BailianClient(...)
   req = bailian_models.InvokeModelRequest(
       model_id="qwen-max",
       input={"messages": [{"role": "user", "content": "你好"}]},
       parameters={"temperature": 0.7}
   )
   resp = client.invoke_model(req)
   ```
3. **流式处理**：设置 `enable_streaming=True`，响应体为 SSE 格式，每行含一个 `data:` 字段（参考 [原文标题](../../raw/model-user-guide/model-experience/text-generation-model.md) 的 streaming 示例）

## 限制和注意事项

- 单次请求 `input` 总大小上限为 20 MB（视觉/语音类模型受此约束更严格）  
- 文本模型最大 `max_tokens` 默认为 8192，超出需显式传入 `parameters.max_tokens`（部分旧版文档未明确该行为）  
- 向量模型（embedding/rerank）不支持 `streaming`，且 `input` 必须为纯文本数组或单条文本，不接受消息历史结构  
- 所有模型调用均受项目级 QPS 与并发数配额限制，超出将返回 `429 Too Many Requests`  
- 模型 ID 区分大小写，且 `model_id` 与模态类型强绑定——例如 `qwen-vl-plus` 仅接受图像+文本输入，传入纯文本 `input` 将返回 `400 InvalidInput`

## 来源文档

- [模型调用](../../raw/model-user-guide/model-experience.md)


