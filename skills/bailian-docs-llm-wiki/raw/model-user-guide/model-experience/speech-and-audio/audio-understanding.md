---
source_url: https://help.aliyun.com/zh/model-studio/audio-understanding
---

# 音频理解

通过文字提示词分析录音，完成语音转写、分角色转写、内容描述、问答和声音事件定位。

<a id="功能介绍"></a>

## 功能介绍

-   **语音转写（ASR）**：将语音转换为文本，适用于语音消息、会议转写和字幕生成，可通过提示词指定转写语种。
-   **分角色转写（SD）**：区分多人录音中的说话人，输出带说话人标签和时间信息的转写文本，适用于会议和访谈。
-   **语音翻译（S2TT）**：将音频中的语音翻译为目标语言文本，适用于制作双语字幕等场景。
-   **音频理解（AU）**：分析语音内容、音乐特征和环境声音，回答音频相关问题，并按提示词生成内容描述或标签。

> **说明**
>
> -   需要按固定结构对语音、音乐、环境声和音效进行打标时，可选择[音频打标](audio-tagging.md)。
> -   需要实时或非实时语音识别时，请参见[语音识别概述](speech-recognition/asr-model.md)。

<a id="开始使用"></a>

## 开始使用

在[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)获取 API Key，并将其设为环境变量 `DASHSCOPE_API_KEY` 的值。将示例中的 `{WorkspaceId}` 替换为同一地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)。

<a id="语音转写与翻译"></a>

### 语音转写与翻译

<a id="sec-tabs"></a>

<a id="常规转写"></a>

<a id="常规转写-h4"></a>

#### 常规转写

将录音中的语音转写为文本，并通过提示词指定方言处理、文本润色和归一化要求。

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
            "text": "中文方言请翻译为普通话文本\n是否进行文本润色和顺滑：否\n是否进行文本归一化：否\n语音转写："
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

<a id="指定语种转写"></a>

<a id="指定语种转写-h4"></a>

#### 指定语种转写

以下示例使用日语录音，指定只转写日语，不输出其他语种，也不将其他语种翻译为日语。

<a id="code-block-2"></a>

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
            "text": "输出指定语种：\n- 日语\n- 请只转写上述语种的语音内容，如果音频中出现其他语种，请不要输出该语种文字，也不要翻译成指定语种。\n中文方言请转写为对应语种正字文本\n是否进行文本润色和顺滑：否\n是否进行文本归一化：否\n语音转写："
          },
          {
            "type": "input_audio",
            "input_audio": {
              "data": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/audios/6a4b3c2d1e0f9062.wav",
              "format": "wav"
            }
          }
        ]
      }
    ]
  },
  "parameters": {
    "sample_rate": 24000,
    "incremental_output": false
  }
}'
```

<a id="分角色转写"></a>

<a id="分角色转写-h4"></a>

#### 分角色转写

以下示例使用双人对话录音，按 `[SPK|时间段]转录文本` 输出说话人标签、时间范围和对应内容。时间以秒为单位，从音频起点开始计算。

<a id="code-block-3"></a>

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
            "text": "请对音频进行说话人分离和语音转写，输出格式为[SPK|时间段]转录文本："
          },
          {
            "type": "input_audio",
            "input_audio": {
              "data": "https://cdn.jsdelivr.net/gh/pyannote/pyannote-audio@b5794f46d16f85de1551a7080658b6de7d62046f/tutorials/assets/sample.wav",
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

<a id="语音翻译"></a>

<a id="语音翻译-h4"></a>

#### 语音翻译

以下示例将中文录音翻译为英文。可将提示词改为 `Translate into Chinese:` 或 `Translate into Japanese:`，指定其他目标语言。

<a id="code-block-4"></a>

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
            "text": "Translate into English:"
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

<a id="音频理解"></a>

### 音频理解

<a id="sec-tabs-2"></a>

<a id="音乐理解"></a>

<a id="音乐理解-h4"></a>

#### 音乐理解

分析音乐体裁、主要乐器与人声、节奏律动，以及段落和情绪变化。

<a id="code-block-5"></a>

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
            "text": "请分析这段音乐：1. 判断主要音乐体裁及可能融合的风格，并说明听觉依据；2. 识别主要乐器和人声，说明它们承担的音乐角色；3. 描述速度、节奏和律动特点；4. 概括主要段落及情绪变化，为明显的变化标注大致时间范围。请只依据音频作答，无法确定的内容请明确说明。"
          },
          {
            "type": "input_audio",
            "input_audio": {
              "data": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251226/odkbkq/Quick+Metal+Riff+1.mp3",
              "format": "mp3"
            }
          }
        ]
      }
    ]
  },
  "parameters": {
    "sample_rate": 44100,
    "incremental_output": false
  }
}'
```

<a id="语音理解"></a>

<a id="语音理解-h4"></a>

#### 语音理解

从语义和声音特征两个方面理解录音，概括主要信息并描述音色、语速和表达方式。

<a id="code-block-6"></a>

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
            "text": "请从语义和声音特征两个方面理解这段语音，无需逐字转写：1. 语义概括：简要总结主要话题、核心信息和表达意图；如果存在多人对话，概括各说话人的主要观点及交流关系。2. 音色描述：描述说话人的性别、年龄、音高、语速和角色特征等；多人时使用说话人1、说话人2等标签分别描述。3. 表达方式：描述语速、停顿、重音和语调变化，以及这些特征呈现出的语气。请区分相对稳定的音色特点与当前的表达状态，只依据音频作答，无法确定的内容请明确说明。"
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

<a id="环境声音理解"></a>

<a id="环境声音理解-h4"></a>

#### 环境声音理解

按时间顺序识别主要声音事件，描述声学特征，并根据声音证据分析可能的场景。

<a id="code-block-7"></a>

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
            "text": "请分析这段环境音频：1. 按时间顺序列出主要声音事件，标注大致起止时间；2. 描述各事件的声学特征，例如持续或间歇、音高、响度变化和重复规律；3. 区分主要声音与背景声音，说明事件之间是否重叠或连续发生；4. 根据声音证据推断可能的场景，并说明依据。请区分直接听到的事实与场景推测；无法确定的声源可以给出候选，不要将先后发生直接解释为因果关系。"
          },
          {
            "type": "input_audio",
            "input_audio": {
              "data": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2-Audio/audio/glass-breaking-151256.mp3",
              "format": "mp3"
            }
          }
        ]
      }
    ]
  },
  "parameters": {
    "sample_rate": 48000,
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

<a id="sec-tabs-3"></a>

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
