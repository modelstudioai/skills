---
source_url: https://help.aliyun.com/zh/model-studio/cli/speech
---

# 语音合成与识别

阿里云百炼 CLI 语音合成（TTS）、语音识别（ASR）与热词词汇表管理的命令速查。

一条命令即可在终端调用阿里云百炼语音合成与识别能力，并管理热词词汇表提升识别准确率。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl speech synthesize --help`。全部接受文件 URL 的参数也接受本地路径——CLI 会自动上传到临时存储（有效期 48 小时），无需手动托管为 URL。本文命令明细中，原有命令以 bl 2.8.0 为基准核实，默认 TTS 模型与音色约束以 bl 2.12.0 为基准核实，非流式超时约束以 bl 2.25.0 为基准核实，语音音色与语音生成命令以 bl 2.25.0 为基准核实，语音合成参数用法以 bl 2.29.0 为基准核实。

<a id="语音合成"></a>

## 语音合成

<a id="bl-speech-synthesize"></a>

### bl speech synthesize

将文本合成为语音。需要 API Key 鉴权。

**语法**

<a id="code-block"></a>

```bash
bl speech synthesize (--list-voices | (--text <text> | --text-file <path>) --voice <voice>) [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--text <text>` | string | 否 | 要合成为语音的文本（也可使用 --text-file） |
| `--text-file <path>` | string | 否 | 从文件读取文本，而非使用 --text |
| `--model <model>` | string | 否 | 模型 ID（默认：Profile 配置的 TTS 模型，否则为 qwen-audio-3.1-tts-flash）。系统音色因模型而异；使用 CosyVoice 音色时需显式指定 cosyvoice-v3-flash |
| `--voice <voice>` | string | 否 | 合成时必填。音色 ID。使用 --list-voices 查看所选模型的内置音色（如 qwen-audio-3.1-tts-flash/plus、qwen-audio-3.0-tts-plus/flash、cosyvoice-v3-flash）；使用 v3.5-flash 时需提供复刻/设计音色 ID |
| `--list-voices` | switch | 否 | 列出所选模型的内置系统音色并退出（输出中会显示控制台链接） |
| `--format <format>` | string | 否 | 音频格式：mp3、pcm、wav、opus（默认：mp3；流式模式默认：pcm） |
| `--sample-rate <rate>` | string | 否 | 音频采样率，单位为 Hz（例如 24000） |
| `--volume <volume>` | string | 否 | 音量 0–100（默认：50） |
| `--rate <rate>` | string | 否 | 语速 0.5–2.0（默认：1.0） |
| `--pitch <pitch>` | string | 否 | 音高倍数 0.5–2.0（默认：1.0） |
| `--seed <seed>` | string | 否 | 用于复现合成结果的随机种子 0–65535 |
| `--language <lang>` | string | 否 | 语言提示（例如 zh、en、ja、ko、fr、de） |
| `--instruction <text>` | string | 否 | 用于控制语音风格的自然语言指令（例如“使用温柔的语气”） |
| `--enable-ssml` | switch | 否 | 解析输入文本中的 SSML 标记 |
| `--out <path>` | string | 否 | 将音频保存到文件（默认：在临时目录中自动生成路径） |
| `--stream` | switch | 否 | 将原始 PCM 音频流式输出到 stdout（可通过管道传给播放器） |
| `--concurrent <n>` | number | 否 | 并行发送 N 个请求（默认：1） |

**示例**：预览可用音色列表

<a id="code-block-2"></a>

```bash
bl speech synthesize --list-voices --model qwen-audio-3.0-tts-plus
```

-   `--model auto` 通过百炼自研 MCP 自动路由 AIGC 模型，只使用 MCP 工具支持的参数（文本和音色）。不兼容的参数（如 `--format`、`--sample-rate`、`--stream`）直接返回用法错误，不会回退到 REST 调用。
-   流式输出指定 JSON 格式时，需要通过 `--out` 指定保存文件，避免音频数据与 JSON 结果混在同一输出流。
-   非流式模式下，`--timeout` 同样约束音频下载；超时后中止全部并发请求和下载，并按超时退出。

<a id="语音生成"></a>

## 语音生成

<a id="bl-speech-generate"></a>

### bl speech generate

根据文本提示词生成播客、对话类音频。需要 API Key 鉴权。

**语法**

<a id="code-block-3"></a>

```bash
bl speech generate --text-prompt <text> [--audio <url-or-path>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--text-prompt <text>` | string | 是 | 音频生成提示词（最长 3000 个字符） |
| `--audio <url-or-path>` | array | 否 | 参考音频 URL、本地文件或 Data URI（可重复，最多 3 个；仅支持 WAV、MP3、OGG Opus）。按顺序以 `@voice1`、`@voice2`、`@voice3` 引用 |
| `--model <model>` | string | 否 | 模型 ID（默认：qwen-audio-3.1-tts-next） |
| `--workspace-id <id>` | string | 否 | 默认 MaaS 端点使用的 Workspace ID（也可设置 BAILIAN\_WORKSPACE\_ID） |
| `--format <fmt>` | string | 否 | 输出格式：wav、mp3、pcm（默认：wav） |
| `--sample-rate <hz>` | number | 否 | 采样率：8000、16000、24000、44100、48000 |
| `--channels <n>` | number | 否 | 声道数：1 或 2 |
| `--volume <n>` | number | 否 | 音量 0–100（整数） |
| `--rate <n>` | number | 否 | 语速 0.5–2 |
| `--seed <n>` | number | 否 | 随机种子（整数） |
| `--aigc-tag <bool>` | boolean | 否 | 启用 AIGC 标识（enable\_aigc\_tag） |
| `--enable-cbr <bool>` | boolean | 否 | 启用 MP3 CBR 编码（仅 MP3） |
| `--bit-rate <bps>` | number | 否 | 启用 CBR 时的 MP3 码率 |
| `--quality <0-9>` | number | 否 | 关闭 CBR 时的 MP3 VBR 质量 0–9 |
| `--out-dir <path>` | string | 否 | 生成音频的输出目录 |
| `--out-prefix <text>` | string | 否 | 文件名前缀（仅文件名部分，不能超出输出目录） |

**示例**：预览生成播客音频请求

<a id="code-block-4"></a>

```bash
bl speech generate --workspace-id <id> --text-prompt "生成一段关于城市夜景的简短播客。" --dry-run --output json
```

**示例**：使用参考音频生成音频

<a id="code-block-5"></a>

```bash
bl speech generate --workspace-id <id> --text-prompt "用 @voice1 介绍今天的天气。" --audio ./reference.wav --out-dir ./audio
```

-   与 `speech synthesize` 不同，本命令使用 `text_prompt` 和 `references`，不接受系统音色或已克隆音色 ID。
-   默认端点为北京 MaaS，需要提供 Workspace ID。使用新加坡或其他主机时，显式设置 `--base-url`、`DASHSCOPE_BASE_URL` 或 Profile 的 `base_url`（例如 `https://<ws>.ap-southeast-1.maas.aliyuncs.com`）；覆盖端点后无需提供 Workspace ID。

<a id="语音识别"></a>

## 语音识别

<a id="bl-speech-recognize"></a>

### bl speech recognize

识别音频文件中的语音（FunAudio-ASR / Qwen-ASR Flash）。需要 API Key 鉴权。

**语法**

<a id="code-block-6"></a>

```bash
bl speech recognize --url <audio-url> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--url <url>` | array | 是 | 音频文件 URL 或本地文件路径（可重复，最多 100 个） |
| `--model <model>` | string | 否 | 模型 ID（默认：Profile 配置的 ASR 模型，否则为 fun-asr）。异步：fun-asr / _\-filetrans / paraformer-_；同步：qwen3-asr-flash\* / fun-asr-flash\* / qwen-audio-\*-asr-flash |
| `--language <lang>` | string | 否 | 语言提示（例如 zh、en、ja）。传统异步/input-audio：language\_hints；qwen3-filetrans：language；qwen3 同步：asr\_options.language |
| `--diarization` | switch | 否 | 启用自动说话人分离 |
| `--speaker-count <n>` | number | 否 | 预期的说话人数量（需启用 --diarization） |
| `--vocabulary-id <id>` | string | 否 | 预编译热词列表 ID（可用 `speech vocabulary create` 创建）。其 target\_model 必须与 --model 完全一致，否则静默失效且无报错。支持模型比 --vocabulary 更广，含 Fun-ASR 与 Paraformer 系列 |
| `--vocabulary <json>` | string | 否 | 即时热词，JSON 对象“热词→权重”，例如 '{"奋斗者":4}'。权重 1-5（推荐 4，过高会拖累其他词），50 表示超级热词。无需预先创建热词表。仅 Qwen-Audio-3.0-ASR-Flash 系列模型生效 |
| `--context <text>` | string | 否 | 上下文增强词表，提升专有名词准确率；须包含待识别的原词本身（只写主题描述效果有限），最长 400 字符。仅 Qwen-Audio-3.0-ASR-Flash 系列与 Fun-ASR-Flash 模型生效 |
| `--channel-id <n>` | number | 否 | 音频声道 ID（默认：0） |
| `--out <path>` | string | 否 | 将完整转写结果保存到 JSON 文件 |
| `--async` | switch | 否 | 直接返回异步任务 ID，不等待任务完成 |
| `--poll-interval <seconds>` | number | 否 | 轮询间隔，单位为秒（默认：2） |

**示例**：识别指定音频文件中的语音

<a id="code-block-7"></a>

```bash
bl speech recognize --url https://example.com/audio.mp3
```

-   `--model auto` 通过百炼自研 MCP 自动路由 AIGC 模型，只使用 MCP 工具支持的参数，并简化文本输出。不兼容的参数直接返回用法错误，不会回退到 REST 调用。音频仅支持公网 http(s) URL；本地文件需改用 `--model <id>` 指定具体模型。
-   JSON 输出保留完整响应和转写结果。没有转写结果时仍返回任务信息。

<a id="自定义音色管理"></a>

## 自定义音色管理

管理自定义音色，包括克隆、设计、查询、更新、删除和获取参考音频。

<a id="bl-speech-voice-clone"></a>

### bl speech voice clone

从参考音频克隆自定义音色。需要 API Key 鉴权。

**语法**

<a id="code-block-8"></a>

```bash
bl speech voice clone --audio <url-or-path> --prefix <text> --target-model <model> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--audio <url-or-path>` | string | 是 | 参考音频 URL 或本地文件 |
| `--prefix <text>` | string | 是 | 音色名称前缀（CosyVoice/Qwen-Audio：1–10 位字母或数字）或 Omni preferred\_name（1–16 位字母、数字或下划线） |
| `--target-model <model>` | string | 是 | 该音色的目标模型（必填）。CosyVoice/Qwen-Audio 对应后续 `speech synthesize --model`；Omni CLI 克隆对应 qwen3.5-omni-flash/plus，后续使用 `omni --model <same-target-model> --voice <id>`（Realtime 目标会被拒绝） |
| `--language-hint <code>` | array | 否 | 语言提示（最多一个）。CosyVoice/Qwen-Audio 对应 language\_hints\[\]；Omni 对应 language |
| `--volume-normalize <bool>` | boolean | 否 | 启用音量归一化（仅 CosyVoice/Qwen-Audio；以字符串 `true` 或 `false` 发送） |
| `--max-prompt-audio-length <seconds>` | number | 否 | 提示音频最大长度，单位为秒（3–30；仅 CosyVoice/Qwen-Audio） |
| `--preprocess <bool>` | boolean | 否 | 启用音频预处理（enable\_preprocess；仅 CosyVoice/Qwen-Audio） |
| `--text <transcript>` | string | 否 | 与参考音频匹配的文本（仅 Omni，可选） |
| `--voice-clone-mode <mode>` | string | 否 | Omni voice\_clone\_mode：normal、dialect、crosslingual（CLI 支持的 qwen3.5-omni-flash/plus 可选） |
| `--skip-audio-process <bool>` | boolean | 否 | 跳过 Omni 音频预处理（parameters.skip\_audio\_process；默认：false） |

**示例**：预览克隆 CosyVoice 音色的请求

<a id="code-block-9"></a>

```bash
bl speech voice clone --audio ./reference.wav --prefix demo --target-model cosyvoice-v3-flash --dry-run --output json
```

**示例**：克隆 Omni 音色

<a id="code-block-10"></a>

```bash
bl speech voice clone --audio ./reference.wav --prefix guanyu --target-model qwen3.5-omni-flash --language-hint zh --dry-run --output json
```

-   必须具备参考音频或所描述音色的使用权。未经授权，不得克隆或模仿真实人物。
-   音色 ID 与目标模型绑定。后续 `speech synthesize --model` 或 `omni --model` 必须与克隆时的 `--target-model` 一致。
-   CosyVoice/Qwen-Audio 使用模型 voice-enrollment（先调用 create\_voice 获取 voice\_id）。审核状态为 DEPLOYING、OK、UNDEPLOYED，可通过 `speech voice get` 或 `speech voice preview` 查询。
-   CLI 的 Omni 克隆仅支持非实时目标 qwen3.5-omni-flash/plus（允许带日期后缀），通过 qwen-voice-enrollment 注册并从 output.voice 获取音色 ID，后续使用 `omni --model <same-target-model> --voice <id>`（必须与创建时的 `--target-model` 一致；省略 `--model` 且会自动将 qwen3.8-omni-flash 切换为 plus 时，以退出码 2 拒绝）。Realtime（`*-realtime`）注册在此被拒绝（本 CLI 没有 Realtime 命令）。Omni 不支持 get、update、preview、design。

<a id="bl-speech-voice-design"></a>

### bl speech voice design

根据文字描述设计自定义音色。需要 API Key 鉴权。

**语法**

<a id="code-block-11"></a>

```bash
bl speech voice design --prompt <text> --preview-text <text> --prefix <text> --target-model <model> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--prompt <text>` | string | 是 | 音色描述（最长 500 个字符） |
| `--preview-text <text>` | string | 是 | 设计样例中朗读的试听文本（15–200 个字符） |
| `--prefix <text>` | string | 是 | 自定义音色前缀。仅限数字和字母，1–10 个字符 |
| `--target-model <model>` | string | 是 | 该音色的目标 TTS 模型（必填）。必须与后续 `speech synthesize --model` 一致 |
| `--language-hint <code>` | array | 否 | 语言提示（zh/en；最多一个；服务端默认：zh） |
| `--sample-rate <hz>` | number | 否 | 试听采样率：16000、24000、48000（服务端默认：24000） |
| `--format <fmt>` | string | 否 | 试听格式：pcm、wav、mp3（服务端默认：wav） |
| `--out <path>` | string | 否 | 试听音频的本地路径（可选；默认保存在音频输出目录下） |

**示例**：根据文字描述设计音色

<a id="code-block-12"></a>

```bash
bl speech voice design --prompt "沉稳温暖的中文播音员" --preview-text "各位听众朋友们大家好，欢迎收听今天的节目。" --prefix demo --target-model cosyvoice-v3.5-plus --dry-run --output json
```

-   必须具备参考音频或所描述音色的使用权。未经授权，不得克隆或模仿真实人物。
-   音色 ID 与目标模型绑定。后续 `speech synthesize --model` 或 `omni --model` 必须与设计时的 `--target-model` 一致。
-   响应中包含一次性的 preview\_audio（Base64）。后续查询音色时可能不再返回 preview\_audio。正式试听使用 `speech synthesize`。

<a id="bl-speech-voice-list"></a>

### bl speech voice list

列出自定义音色。需要 API Key 鉴权。

**语法**

<a id="code-block-13"></a>

```bash
bl speech voice list [--prefix <text>] [--target-model <model>] [--page <n>] [--page-size <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--prefix <text>` | string | 否 | 自定义音色前缀。仅限数字和字母，1–10 个字符 |
| `--target-model <model>` | string | 否 | 仅用于切换协议（不是筛选条件）：任意 qwen3.x-omni\* 模型 ID 会选择 qwen-voice-enrollment 并列出全部 Omni 音色；省略时使用 CosyVoice/Qwen-Audio 的 voice-enrollment |
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1）。映射为 API 的 page\_index：page - 1 |
| `--page-size <n>` | number | 否 | 每页结果数（默认：10） |

**示例**：列出指定前缀的自定义音色

<a id="code-block-14"></a>

```bash
bl speech voice list --prefix demo
```

**示例**：切换 Omni 协议并列出音色

<a id="code-block-15"></a>

```bash
bl speech voice list --target-model qwen3.5-omni-flash --dry-run --output json
```

-   仅列出一页（CLI 默认：page=1、page-size=10）。CosyVoice/Qwen-Audio 状态：DEPLOYING、OK、UNDEPLOYED。Omni 的 `--target-model` 仅切换协议（返回全部 Omni 音色；无服务端模型筛选；不支持 `--prefix`）。

<a id="bl-speech-voice-get"></a>

### bl speech voice get

查看自定义音色详情。需要 API Key 鉴权。

**语法**

<a id="code-block-16"></a>

```bash
bl speech voice get --id <voice-id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--id <voice-id>` | string | 是 | 音色 ID（必填） |

**示例**：查看指定音色的详情

<a id="code-block-17"></a>

```bash
bl speech voice get --id <voice-id> --output json
```

-   状态 DEPLOYING、OK、UNDEPLOYED 作为数据返回，不视为 CLI 失败。存在参考音频时，使用 `speech voice preview` 获取参考音频 URL。

<a id="bl-speech-voice-update"></a>

### bl speech voice update

更新已克隆音色的参考音频。需要 API Key 鉴权。

**语法**

<a id="code-block-18"></a>

```bash
bl speech voice update --id <voice-id> --audio <url-or-path>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--id <voice-id>` | string | 是 | 音色 ID（必填） |
| `--audio <url-or-path>` | string | 是 | 新的参考音频 URL 或本地文件 |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

> **警告**
>
> 该操作会替换该音色 ID 的参考音频。使用该音色的全部语音合成都会受影响。

**示例**：预览更新音色参考音频

<a id="code-block-19"></a>

```bash
bl speech voice update --id <voice-id> --audio ./new-reference.wav --dry-run --output json
```

-   必须具备参考音频或所描述音色的使用权。未经授权，不得克隆或模仿真实人物。
-   音色 ID 与目标模型绑定。后续 `speech synthesize --model` 或 `omni --model` 必须与克隆时的 `--target-model` 一致。
-   仅可更新参考音频。设计音色不支持通过本命令更新 voice\_prompt。

<a id="bl-speech-voice-delete"></a>

### bl speech voice delete

删除自定义音色。需要 API Key 鉴权。

**语法**

<a id="code-block-20"></a>

```bash
bl speech voice delete --id <voice-id> [--target-model <model>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--id <voice-id>` | string | 是 | 音色 ID（必填） |
| `--target-model <model>` | string | 否 | 仅用于切换协议：任意 qwen3.x-omni\* 模型 ID 会选择 qwen-voice-enrollment 的删除接口。`--id` 以 qwen-omni-vc- 开头时也会自动识别 |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

> **警告**
>
> 该操作会永久删除该音色 ID。仍引用该音色的语音合成会失败，且无法撤销。

**示例**：预览删除自定义音色

<a id="code-block-21"></a>

```bash
bl speech voice delete --id <voice-id> --dry-run --output json
```

-   删除不可撤销。建议先使用 `--dry-run` 确认请求体。CosyVoice/Qwen-Audio 使用 delete\_voice 与 voice\_id；Omni 使用 delete 与 voice。

<a id="bl-speech-voice-preview"></a>

### bl speech voice preview

获取已克隆音色的参考音频 URL。需要 API Key 鉴权。

**语法**

<a id="code-block-22"></a>

```bash
bl speech voice preview --id <voice-id> [--out <path>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--id <voice-id>` | string | 是 | 音色 ID（必填） |
| `--out <path>` | string | 否 | 将参考音频下载到该路径 |

**示例**：获取参考音频 URL

<a id="code-block-23"></a>

```bash
bl speech voice preview --id <voice-id> --output json
```

**示例**：下载参考音频

<a id="code-block-24"></a>

```bash
bl speech voice preview --id <voice-id> --out reference.wav
```

-   返回 query\_voice 的 resource\_link。该地址是注册时的参考音频，不是合成试听。如需试听音色，请使用 `speech synthesize`。设计音色可能不包含 resource\_link。

<a id="热词词汇表管理"></a>

## 热词词汇表管理

管理可复用的预构建热词词汇表，提升 ASR 对专有名词的识别准确率。

<a id="bl-speech-vocabulary-create"></a>

### bl speech vocabulary create

创建用于语音识别的预编译热词表。需要 API Key 鉴权。

**语法**

<a id="code-block-25"></a>

```bash
bl speech vocabulary create --model <model> --prefix <prefix> (--words <json> | --words-file <path>) [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 是 | 该热词表服务的 ASR 模型（必填）。必须与后续 `speech recognize` 的 --model 完全一致，否则热词表静默失效 |
| `--prefix <prefix>` | string | 是 | 热词表自定义前缀（必填）。仅允许数字和小写字母，最长 10 个字符 |
| `--words <json>` | string | 否 | 热词，JSON 对象“热词→权重”，例如 '{"奋斗者":4}'；需要逐条指定语言时可传 API 的条目数组。权重 1-5（推荐 4）；当热词表的 target\_model 为 Qwen-Audio-3.0-ASR-Flash 系列时还可使用 50（超级热词）。也可使用 --words-file |
| `--words-file <path>` | string | 否 | 包含热词的 JSON 文件（使用 - 从 stdin 读取） |
| `--lang <code>` | string | 否 | 对象形态时应用到所有热词的语言代码（选填；数组形态忽略）。Paraformer 支持 zh/en/ja/yue/ko/de/fr/ru；Fun-ASR 支持 zh/en/ja |

**示例**：创建指定前缀的热词表

<a id="code-block-26"></a>

```bash
bl speech vocabulary create --model fun-asr --prefix demo --words '{"奋斗者":4,"鲸落":4}'
```

-   \--model 必须与后续 `speech recognize --vocabulary-id` 使用的 --model 完全一致；不一致时热词表会静默失效且无报错。

<a id="bl-speech-vocabulary-list"></a>

### bl speech vocabulary list

列出预编译热词表。需要 API Key 鉴权。

**语法**

<a id="code-block-27"></a>

```bash
bl speech vocabulary list [--prefix <prefix>] [--page <n>] [--page-size <n>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--prefix <prefix>` | string | 否 | 按热词表前缀过滤 |
| `--page <n>` | number | 否 | 页码，从 1 开始（默认：1）。映射为 API 的 page\_index（从 0 开始）：page - 1 |
| `--page-size <n>` | number | 否 | 每页结果数（默认：10） |

**示例**：列出指定前缀的热词表

<a id="code-block-28"></a>

```bash
bl speech vocabulary list --prefix demo
```

-   list 响应不含 target\_model；要对齐模型请使用 `speech vocabulary get`。
-   status 为 UNDEPLOYED 的热词表会被 ASR 静默忽略。

<a id="bl-speech-vocabulary-get"></a>

### bl speech vocabulary get

查看预编译热词表详情。需要 API Key 鉴权。

**语法**

<a id="code-block-29"></a>

```bash
bl speech vocabulary get --id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--id <id>` | string | 是 | 热词表 ID |

**示例**：查看指定热词表的详情

<a id="code-block-30"></a>

```bash
bl speech vocabulary get --id vocab-demo-xxx
```

-   调用 `speech recognize --vocabulary-id` 前请用本命令确认 target\_model；模型不一致会导致静默失效。

<a id="bl-speech-vocabulary-update"></a>

### bl speech vocabulary update

完全替换预编译热词表的内容。需要 API Key 鉴权。

**语法**

<a id="code-block-31"></a>

```bash
bl speech vocabulary update --id <id> (--words <json> | --words-file <path>) [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--id <id>` | string | 是 | 热词表 ID |
| `--words <json>` | string | 否 | 热词，JSON 对象“热词→权重”，例如 '{"奋斗者":4}'；需要逐条指定语言时可传 API 的条目数组。权重 1-5（推荐 4）；当热词表的 target\_model 为 Qwen-Audio-3.0-ASR-Flash 系列时还可使用 50（超级热词）。也可使用 --words-file |
| `--words-file <path>` | string | 否 | 包含热词的 JSON 文件（使用 - 从 stdin 读取） |
| `--lang <code>` | string | 否 | 对象形态时应用到所有热词的语言代码（选填；数组形态忽略）。Paraformer 支持 zh/en/ja/yue/ko/de/fr/ru；Fun-ASR 支持 zh/en/ja |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

> **警告**
>
> 该操作会完全替换热词表中的全部词条。未列出的词将被丢弃，且无法撤销。

**示例**：预览更新热词表内容

<a id="code-block-32"></a>

```bash
bl speech vocabulary update --id vocab-demo-xxx --words '{"奋斗者":4}' --dry-run
```

-   update 是完全替换，不是增量追加。建议先用 --dry-run 预览将要写入的完整词表。

<a id="bl-speech-vocabulary-delete"></a>

### bl speech vocabulary delete

删除预编译热词表。需要 API Key 鉴权。

**语法**

<a id="code-block-33"></a>

```bash
bl speech vocabulary delete --id <id>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--id <id>` | string | 是 | 热词表 ID |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

> **警告**
>
> 该操作会永久删除指定的热词表，且无法撤销。

**示例**：预览删除热词表

<a id="code-block-34"></a>

```bash
bl speech vocabulary delete --id vocab-demo-xxx --dry-run
```
