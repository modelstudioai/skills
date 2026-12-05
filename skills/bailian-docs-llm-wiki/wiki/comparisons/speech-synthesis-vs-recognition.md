# 语音合成与语音识别对比

## 背景与目的

百炼平台同时提供**语音合成（TTS, Text-to-Speech）**和**语音识别（ASR, Automatic Speech Recognition）**两大音频能力。两者在技术方向上互为逆过程——前者将文本转换为音频，后者将音频转换为文本——但在 API 设计、模型体系、调用模式和参数结构上存在显著差异。

本文从开发者视角出发，系统对比两类服务的关键维度，帮助团队在构建语音交互、内容生产、数据分析等场景时快速完成技术选型。

---

## 核心维度对比

| 对比维度 | 语音合成（TTS） | 语音识别（ASR） |
|---|---|---|
| **数据流向** | 文本 → 音频 | 音频 → 文本 |
| **输入格式** | 纯文本 / SSML / LaTeX（`input.text`） | 音频 URL 或 Base64 Data URI（`input_audio.data` / `file_urls`） |
| **输出格式** | mp3 / pcm / wav / opus 音频文件或流式音频块 | JSON 结构化文本（含时间戳、说话人标签等） |
| **支持模型系列** | Qwen-Audio-TTS、CosyVoice、Qwen-TTS、MiniMax（共 4 类） | Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR、Fun-ASR-Flash、Qwen-ASR、Paraformer（共 6 类） |
| **API 端点** | 专属 TTS 端点 `/audio/tts/SpeechSynthesizer`；部分模型走 `/aigc/multimodal-generation/generation` | 同步模型走 `/aigc/multimodal-generation/generation`；异步模型走 `/audio/asr/transcription` |
| **调用模式** | 同步返回完整音频 / SSE 流式逐块返回 | 同步返回 / SSE 流式中间结果 / 异步提交+轮询+下载 |
| **SDK 支持** | Java ≥2.19.0 / Python ≥2.0.1（因模型而异） | DashScope SDK + [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)（部分模型） |
| **地域可用性** | Qwen-Audio-TTS / CosyVoice 仅华北2（北京）；Qwen-TTS / MiniMax 使用通用域名 | 华北2（北京）、新加坡；美国地域不支持 OpenAI 兼容模式 |
| **计费方式** | 按合成字符数计费（具体费率因模型而异） | 按音频时长计费（具体费率因模型而异） |
| **定制能力** | 声音复刻 / 声音设计创建自定义音色；热词纠音（hot_fix）；SSML 精细控制 | 定制热词列表提升专有词汇识别率；上下文增强（context）；说话人分离 |
| **典型延迟特征** | Flash 模型首包延迟低，适合实时播报；Plus 模型音质更高但延迟稍大 | Flash 模型同步秒级返回；Filetrans 异步模型适合分钟级以上长音频 |

---

## 请求结构差异详解

### 语音合成请求体示例

```json
{
  "model": "cosyvoice-v3.5-plus",
  "input": {
    "text": "欢迎使用百炼平台语音合成服务。",
    "voice": "longxiaochun"
  },
  "parameters": {
    "format": "mp3",
    "sample_rate": 22050,
    "volume": 50,
    "rate": 1.0,
    "pitch": 1.0
  }
}
```

核心关注点：`input.text`（待合成文本）+ `input.voice`（音色选择）+ `parameters`（音频输出规格）。

### 语音识别请求体示例（同步）

```json
{
  "model": "qwen-audio-3.1-asr-flash",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "input_audio",
            "input_audio": {
              "data": "https://example.com/audio.wav"
            }
          }
        ]
      }
    ]
  }
}
```

核心关注点：`input.messages`（多模态消息结构）+ `input_audio.data`（音频来源）。

### 语音识别请求体示例（异步）

```json
{
  "model": "qwen-audio-3.1-asr-flash-filetrans",
  "input": {
    "file_urls": ["https://example.com/recording.mp3"]
  },
  "parameters": {
    "diarization_enabled": true,
    "speaker_count": 2
  }
}
```

核心关注点：`file_urls`（音频文件地址）+ `parameters`（说话人分离等后处理选项）。需设置请求头 `X-DashScope-Async: enable`。

---

## 高级功能对比

| 功能类别 | 语音合成（TTS） | 语音识别（ASR） |
|---|---|---|
| **流式能力** | SSE 逐块推送音频数据，支持边合成边播放 | SSE 推送中间识别文本，支持实时字幕展示 |
| **时间戳** | 字级时间戳（`word_timestamp_enabled`），用于口型同步、字幕对齐 | 句级/词级时间戳，用于音视频定位、会议纪要 |
| **情感/风格控制** | `instruction` 自然语言指令控制方言、情感、角色；MiniMax `emotion` 参数 | 不适用（识别侧无情感生成需求） |
| **多语种支持** | `language_hints` 指定目标语言；多语种/方言音色 | 自动语种检测或多语种混合识别 |
| **AIGC 标识** | `enable_aigc_tag` 嵌入隐性水印，满足合规要求 | 不适用 |
| **可复现性** | `seed` 参数固定随机种子，相同输入产出一致音频 | 不适用（识别结果具有确定性） |
| **批量处理** | 单次请求对应单段文本 | 异步 Filetrans 支持长音频批量转写 |
| **说话人分离** | 不适用 | `diarization_enabled` + `speaker_count` 区分多人对话 |

---

## 适用场景建议

### 语音合成（TTS）典型场景

| 场景 | 推荐模型 | 关键理由 |
|---|---|---|
| **智能客服 / IVR 播报** | Qwen-Audio-TTS Flash / CosyVoice Flash | 首包延迟低，SSE 流式播放体验好 |
| **有声读物 / 播客生产** | CosyVoice Plus / Qwen-Audio-TTS Plus | 高音质、SSML 精细控制停顿与重音 |
| **品牌定制音色** | CosyVoice（声音复刻） | 支持自定义音色克隆，保持品牌一致性 |
| **多语种内容本地化** | Qwen-Audio-TTS（language_hints） | 覆盖多语种及方言，一次集成多语言输出 |
| **数学/科学教育朗读** | Qwen-Audio-TTS / CosyVoice（LaTeX 支持） | 原生支持公式朗读，无需预处理 |
| **情感丰富的虚拟角色** | MiniMax speech-2.8-hd | emotion 参数 + 混合音色，表现力强 |
| **轻量快速集成** | Qwen-TTS（qwen3-tts-flash） | multimodal-generation 通用端点，参数简洁 |

### 语音识别（ASR）典型场景

| 场景 | 推荐模型 | 关键理由 |
|---|---|---|
| **实时字幕 / 直播转写** | Qwen-Audio-ASR Flash / Fun-ASR-Flash | 同步+SSE 流式，秒级返回中间结果 |
| **会议录音转写** | Qwen-Audio-ASR-Filetrans / Paraformer | 异步长音频处理 + 说话人分离 |
| **客服质检 / 通话分析** | Fun-ASR / Paraformer | 异步批量处理，支持说话人分离和热词定制 |
| **专业领域听写（医疗/法律）** | Qwen-Audio-ASR + 定制热词 | 热词列表显著提升专有名词准确率 |
| **短视频内容提取** | Qwen-Audio-ASR Flash | 短音频同步识别，延迟低、集成简单 |
| **跨平台兼容集成** | Qwen-ASR（千问3-ASR-Flash） | 支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，迁移成本低 |
| **海外业务部署** | Fun-ASR / Paraformer（新加坡地域） | 新加坡节点可用，注意 parameters 必填 |

---

## 技术选型决策参考

### 第一步：明确数据流向

```
用户输入文本，需要生成音频？ → 语音合成（TTS）
用户输入音频，需要提取文字？ → 语音识别（ASR）
双向语音交互（如语音助手）？ → TTS + ASR 组合使用
```

### 第二步：确定延迟与音频时长要求

| 需求特征 | TTS 选型方向 | ASR 选型方向 |
|---|---|---|
| 实时交互（< 1s 首包） | Flash 系列 + SSE 流式 | Flash 同步模型 + SSE |
| 离线批处理（分钟级音频） | Plus 系列（音质优先） | Filetrans 异步模型 |
| 超长音频（小时级） | 分段合成后拼接 | Filetrans / Paraformer 异步 |

### 第三步：评估定制需求

- **需要独特音色？** → TTS 侧选择支持声音复刻的 CosyVoice / Qwen-Audio-TTS
- **需要识别专业术语？** → ASR 侧配置定制热词列表（`speech-biasing`）
- **需要区分多个说话人？** → ASR 侧启用 `diarization_enabled`
- **需要合规水印？** → TTS 侧启用 `enable_aigc_tag`

### 第四步：确认地域与接入约束

| 约束条件 | 影响范围 |
|---|---|
| 仅华北2（北京）可用 | Qwen-Audio-TTS、CosyVoice 的 HTTP API 和 SDK |
| 新加坡地域 `parameters` 必填 | Fun-ASR 异步任务（即使为空对象 `{}`） |
| 美国地域无 OpenAI 兼容 | Qwen-ASR 系列需使用 DashScope 原生接口 |
| 新加坡子业务空间无热词 | 定制热词功能暂不可用 |
| 自定义音色绑定模型 | TTS 复刻音色的目标模型必须与请求 `model` 一致 |

### 第五步：统一鉴权与域名规范

两类服务均推荐使用业务空间专属域名：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...
```

请求头统一使用 `Authorization: Bearer <API_KEY>`，确保 API Key 与部署地域匹配。旧域名 `dashscope.aliyuncs.com` 仍可用但建议尽快迁移。

---

## 组合使用模式

在实际产品中，TTS 与 ASR 常以管线形式协同工作：

```
┌──────────┐    音频     ┌──────────┐    文本     ┌──────────┐
│  用户麦克风 │ ────────→ │  ASR 识别  │ ────────→ │  LLM 推理  │
└──────────┘           └──────────┘           └──────────┘
                                                    │ 文本
                                                    ▼
┌──────────┐    音频     ┌──────────┐
│  扬声器播放 │ ←──────── │  TTS 合成  │
└──────────┘           └──────────┘
```

**集成建议：**

1. ASR 和 TTS 均选用 Flash 系列以降低端到端延迟
2. 两端均开启 SSE 流式，实现"边识别边思考边合成"的流水线效果
3. 利用 ASR 的字级时间戳判断用户说完（VAD 端点检测），再触发 LLM + TTS 链路
4. TTS 侧的 `word_timestamp_enabled` 可驱动前端口型动画或逐字高亮

---

## 总结

| 维度 | 语音合成（TTS） | 语音识别（ASR） |
|---|---|---|
| 核心价值 | 让机器"开口说话" | 让机器"听懂人话" |
| 模型数量 | 4 个系列，侧重音色与表现力 | 6 个系列，侧重准确率与处理规模 |
| 复杂度重心 | 音色选择、韵律控制、音频格式 | 音频来源管理、异步流程、后处理 |
| 选型关键词 | 音质 vs 延迟、音色定制、情感表达 | 短音频 vs 长音频、热词定制、说话人分离 |

开发者应根据业务的数据流向、延迟容忍度、定制需求和部署地域，分别在 TTS 和 ASR 模型矩阵中选择最合适的方案。对于双向语音交互场景，建议优先采用 Flash 系列 + SSE 流式的组合，以获得最佳实时体验。

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


