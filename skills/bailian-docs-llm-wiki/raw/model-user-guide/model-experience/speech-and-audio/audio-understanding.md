---
source_url: https://help.aliyun.com/zh/model-studio/audio-understanding
---

# 音频理解

通过文字提示词分析录音，完成语音转写、分角色转写、内容描述、问答和声音事件定位。

<a id="功能介绍"></a>

## 功能介绍

-   **分角色转写**：将转写文本与说话人、时间信息对应，保持跨轮次说话人标签一致，支持短应答与重叠发言。
-   **多语言与方言识别**：支持多语言、中文方言和语种混用，支持方言原文转写与方言转普通话。
-   **复杂场景识别**：支持噪声、远场及多人声等复杂声学场景下的语音识别。
-   **行业实体与热词定制**：支持人名、产品名、专业术语等业务实体识别，以及热词定制。
-   **上下文辅助识别**：利用历史转写内容辅助识别同音词、专业术语和实体名称。
-   **原生润色**：清理无意义语气词和冗余重复，处理自我纠正，并整理标点与文本格式。
-   **音频内容描述**：描述语音、环境声和音乐中的声音内容、声学环境、说话方式及音乐特征。
-   **音频问答**：回答关于音频内容、声学特征及事件时间关系的问题。
-   **声音事件识别与定位**：识别声音事件，并定位其在录音中出现的时间区间。
-   **流式输出**：支持在生成过程中逐步接收文本结果。

> **说明**
>
> -   需要按固定结构对语音、音乐、环境声和音效进行打标时，可选择[音频打标](audio-tagging.md)。
> -   需要实时或非实时语音识别时，请参见[语音识别概述](speech-recognition/asr-model.md)。

<a id="开始使用"></a>

## 开始使用

在[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)获取 API Key，并将其设为环境变量 `DASHSCOPE_API_KEY` 的值。将示例中的 `{WorkspaceId}` 替换为同一地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)。

以下示例转写录音中的说话内容。

<a id="code-block"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: disable" \
  -d '{
  "model": "qwen-audio-3.1-understanding",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "请准确转写这段音频中的说话内容。"
          },
          {
            "type": "input_audio",
            "input_audio": {
              "data": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav",
              "format": "wav"
            }
          }
        ]
      }
    ]
  },
  "parameters": {
    "sample_rate": 16000,
    "incremental_output": false
  }
}'
```

<a id="使用提示词"></a>

## 使用提示词

提示词用于指定音频分析的任务和关注点，例如按说话人整理转写、描述声音内容或回答录音相关的问题。

用文字描述期望的结果，例如：

-   请按说话人整理这段录音的转写文本，并标明时间。
-   描述音频中的环境声和音乐。
-   这段录音提到了哪些待办事项？用一句话概括。
-   音频中有哪些声音事件？分别出现在什么时间？

> **说明**
>
> 当前仅支持单轮交互。

<a id="输入要求"></a>

<a id="audio-understanding-input"></a>

## 输入要求

-   每次请求提交一个音频文件，支持公网 HTTP(S) URL 或 Base64 Data URI。
-   音频时长不超过 10 分钟，文件大小不超过 2 GB。
-   支持的音频格式： `aac`、`amr`、`avi`、`flac`、`flv`、`m4a`、`mkv`、`mov`、`mp3`、`mp4`、`mpeg`、`ogg`、`opus`、`wav`、`webm`、`wma`、`wmv`、`pcm`。

<a id="支持的模型"></a>

## 支持的模型

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

-   **Qwen-Audio-Understanding：**qwen-audio-3.1-understanding

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

-   **Qwen-Audio-Understanding：**qwen-audio-3.1-understanding

<a id="api-参考"></a>

## API 参考

-   [音频理解 HTTP API](../../../model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md)
