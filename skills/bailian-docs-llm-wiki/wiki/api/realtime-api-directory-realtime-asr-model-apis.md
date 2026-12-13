# realtime api directory realtime asr model apis

本页面是百炼平台 Realtime API 中「实时语音识别（ASR）」部分的目录索引，对应原文 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md)。该目录本身不包含参数定义或代码示例，仅将实时 ASR 能力拆分为三类接口文档：Qwen-Audio-ASR-Streaming、Qwen-Audio-ASR-Message 与其他模型。开发者应先根据交互形态选定接口分支，再进入对应子文档查阅具体参数与协议细节。

## 支持的模型 / 接口分支

| 分支名称 | 子文档路径（相对于原文目录） | 适用场景 |
| --- | --- | --- |
| Qwen-Audio-ASR-Streaming | `realtime-asr-model-apis/qwen-audio-asr-streaming-api.md` | 流式识别：音频持续输入、识别结果增量返回 |
| Qwen-Audio-ASR-Message | `realtime-asr-model-apis/qwen-asr-message-api.md` | 以消息（message）为单位组织请求与响应的调用方式 |
| 其他模型 | `realtime-asr-model-apis/realtime-asr-other-models.md` | 上述两类接口之外的实时 ASR 模型调用说明 |

以上三个条目即 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 目录页的全部内容；具体支持的模型名称、版本（含快照版/最新版）与计费信息均在子文档中给出，目录页不做枚举。

> **注意**：目录中显示的名称为 **Qwen-Audio-ASR-Message**，但其链接文件名是 `qwen-asr-message-api.md`（缺少 `audio` 段）。按名称拼接路径会导致 404，请以原文中的实际链接为准。

## 关键参数（需到子文档确认）

目录页未定义任何请求参数。选定分支后，建议在子文档中重点核对以下几类信息：

- **模型标识**：`model` 取值及可用版本，不同分支的模型名不通用。
- **音频输入约束**：编码格式（如 PCM/Opus）、采样率、声道数、单次分片大小与发送节奏。
- **识别控制项**：语种/多语种设置、标点与逆文本规整（ITN）、中间结果（partial/intermediate result）开关、静音断句（VAD）阈值。
- **会话与事件**：连接建立、任务开始/结束指令、结果事件与错误事件的名称与字段结构。
- **鉴权与地域**：API Key 传递方式、Endpoint 与地域（北京/新加坡等）差异。

## 使用方式

1. **确定交互形态**：需要边说边出字、低延迟增量结果 → 走 Streaming 分支；按消息轮次提交音频并获取结果 → 走 Message 分支；使用非 Qwen-Audio 系列的实时 ASR 模型 → 走「其他模型」分支。
2. **进入对应子文档**：从 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 中的链接跳转，避免自行推测 URL。
3. **按子文档协议实现**：Realtime 类接口通常基于长连接（WebSocket）交互，需实现「建连 → 发送配置/开始指令 → 分片推送音频 → 接收增量与最终结果 → 发送结束指令 → 关闭连接」的完整生命周期，并处理服务端错误事件与重连。
4. **联调验证**：先用固定音频文件按固定分片大小回放，确认中间结果与最终结果的事件顺序，再接入麦克风等实时音源。

## 限制和注意事项

- **目录页不含规范性内容**：任何参数默认值、限流（QPS/并发）、单次会话时长上限、音频时长与体积限制，都以子文档为准，不要从本页推断。
- **分支之间不可混用**：Streaming 与 Message 的请求结构、事件名通常不同，切换分支时需同步修改客户端协议实现，而非仅替换 `model` 字段。
- **链接为相对路径**：原文使用相对链接指向 `realtime-asr-model-apis/` 子目录，文档迁移或本地镜像时需保持目录层级，否则链接失效。
- **模型清单会变动**：新增或下线的实时 ASR 模型可能先体现在「其他模型」子文档中，集成前建议复核该页的最新模型列表与生命周期公告。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)


