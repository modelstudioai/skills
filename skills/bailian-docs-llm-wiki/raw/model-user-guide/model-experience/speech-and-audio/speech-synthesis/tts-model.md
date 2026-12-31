---
source_url: https://help.aliyun.com/zh/model-studio/tts-model
---

# 语音合成概述

百炼语音合成可将文本转换为语音，支持系统音色，也可通过音色复刻、音色设计创建自定义音色，并可控制语速、情感、发音等合成效果。

<a id="模型选型"></a>

<a id="tts_model_selection"></a>

<a id="mg1a2b3c4d5e02"></a>

<a id="mg1a2b3c4d5e01"></a>

<a id="tts08_rec02"></a>

<a id="tts08_rec01"></a>

<a id="tts08_mm02"></a>

<a id="tts08_mm01"></a>

## 模型选型

推荐使用 [qwen-audio-4-tts](https://bailian.console.aliyun.com/cn-beijing/model/market/detail/qwen-audio-4-tts?serviceSite=asia-pacific-china) 进行实时或非实时语音合成。该模型支持指定合成时长、标记重音，适用于多语种配音、有声书和播客等场景。

各系列的模型 ID 参见[支持模型](#tts_supported_models)。

<a id="音色选择"></a>

<a id="tts_voice_selection"></a>

<a id="tts08_std_vs_custom02"></a>

<a id="tts08_std_vs_custom01"></a>

<a id="tts08_vc_vs_vd02"></a>

<a id="tts08_vc_vs_vd01"></a>

## 音色选择

前往[音色试听广场](https://creative.cosyvoice.net.cn/voice-plaza)试听音色。各模型可用的系统音色、`voice` 参数和试听音频参见下表中的音色列表。

<table><thead><tr><th><strong>音色来源</strong></th><th><strong>需要准备</strong></th><th><strong>适用场景</strong></th><th><strong>使用入口</strong></th></tr></thead><tbody><tr><td><p>系统音色</p></td><td><p>无需音频样本或音色描述，选择已有音色即可。</p></td><td><p>智能客服、有声阅读、内容播报等已有音色能够满足的场景。</p></td><td><ul><li><a href="tts-voice-list/qwen-audio-tts-voice-list.md">Qwen-Audio-TTS 音色列表</a></li><li><a href="tts-voice-list/cosyvoice-voice-list.md">CosyVoice 音色列表</a></li><li><a href="tts-voice-list/qwen-tts-voice-list.md">Qwen-TTS 音色列表</a></li></ul></td></tr><tr><td><p>复刻音色</p></td><td><p>提供目标说话人的音频样本。</p></td><td><p>复用品牌代言人、主播等已有声音，创建个性化语音助手或虚拟主播。</p></td><td><p><a href="voice-customization/voice-cloning-user-guide.md">音色复刻</a></p></td></tr><tr><td><p>设计音色</p></td><td><p>用文字描述期望的声音，例如“温暖的低音女声”。</p></td><td><p>没有录音素材，需要为品牌、游戏或动画角色创建新音色。</p></td><td><p><a href="voice-customization/voice-design-user-guide.md">音色设计</a></p></td></tr></tbody></table>

音色设计用于创建可重复使用的音色。如果只需在单次合成中调整语速、情感或说话方式，可使用[指令控制](#tts_synthesis_controls)。

<a id="合成方式"></a>

<a id="tts_synthesis_modes"></a>

<a id="tts08_rt02"></a>

<a id="tts08_rt01"></a>

## 合成方式

合成方式的区别在于一次输入完整文本还是分段持续输入，以及一次获取完整音频还是边合成边获取音频。流式输出音频与流式输入文本是两种不同的能力。

| 合成方式 | 文本输入 | 音频输出 | 适用场景 |
| --- | --- | --- | --- |
| 非流式 | 一次发送完整文本。 | 合成完成后获取完整音频。 | 无需边合成边播放的内容制作。 |
| 单向流式 | 一次发送完整文本。 | 边合成边分段返回音频。 | 文本已准备好，希望尽早开始播放。 |
| 双向流式 | 持续发送文本片段。 | 边合成边分段返回音频。 | 对接大模型等文本持续产生的实时交互。 |

-   **非实时合成**：一次提交完整文本，可选择非流式或流式获取音频，参见[非实时语音合成](non-realtime-tts-user-guide.md)。
    
-   **实时合成**：分段或持续提交文本，也可一次提交完整文本，参见[实时语音合成](realtime-tts-user-guide.md)。对于移动端等实时交互应用，可按 [Realtime API 概述](../../../../model-api-reference/realtime-api-directory/realtime-api-overview.md)选择可用的接入协议。其中，AOQ（AI over QUIC）针对低延迟和弱网传输进行优化，并内置回声消除和降噪能力。
    

<a id="合成效果控制"></a>

<a id="tts_synthesis_controls"></a>

<a id="tts08_ic02"></a>

<a id="tts08_ic01"></a>

## 合成效果控制

除了选择音色，还可以通过参数、指令或标签调整合成效果。

| 希望调整的效果 | 控制方式 |
| --- | --- |
| 语速、音调、音量 | 设置模型提供的对应合成参数。 |
| 情感、风格、说话方式 | 使用自然语言指令，例如“用温柔的语气，语速稍慢”。 |
| 局部情感及笑声、呼吸等表达 | 在待合成文本中加入情感与富语言标签。 |
| 发音、停顿、数字读法等 | 使用 [SSML](ssml-latex-user-guide.md#sl01_tagref_h3) 标签精细控制朗读。 |
| 数学公式朗读 | 使用 [LaTeX](ssml-latex-user-guide.md#sl02_symbols_h3) 表达公式。 |

按合成方式查看参数、支持条件和示例：

-   [非实时语音合成](non-realtime-tts-user-guide.md#12884a10929p9)
-   [实时语音合成](realtime-tts-user-guide.md#rt_advanced_h2)

<a id="应用于生产环境"></a>

<a id="tts_production"></a>

## 应用于生产环境

文本提交、音频接收与播放、连接与并发资源管理，以及性能评估和问题诊断，请参见[语音合成最佳实践](tts-high-concurrency-best-practices.md)。

<a id="支持模型"></a>

<a id="tts_supported_models"></a>

<a id="tts08_all02"></a>

<a id="tts08_all01"></a>

## 支持模型

选择调用地域，查看各系列的模型 ID。

<a id="sec-tabs"></a>

<a id="北京"></a>

<a id="北京-h4"></a>

#### 北京

-   **Qwen-Audio-TTS**：qwen-audio-4-tts、qwen-audio-3.1-tts-plus、qwen-audio-3.1-tts-flash、qwen-audio-3.0-tts-plus、qwen-audio-3.0-tts-flash
-   **CosyVoice**：cosyvoice-v3.5-plus、cosyvoice-v3.5-flash、cosyvoice-v3-plus、cosyvoice-v3-flash、cosyvoice-v2
-   **Qwen3-TTS**：qwen3-tts-flash-realtime、qwen3-tts-flash
-   **MiniMax**：MiniMax/speech-2.8-hd、MiniMax/speech-2.8-turbo、MiniMax/speech-02-hd、MiniMax/speech-02-turbo

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

-   **Qwen-Audio-TTS**：qwen-audio-4-tts、qwen-audio-3.1-tts-plus、qwen-audio-3.1-tts-flash、qwen-audio-3.0-tts-plus、qwen-audio-3.0-tts-flash
-   **CosyVoice**：cosyvoice-v3-plus、cosyvoice-v3-flash
-   **Qwen3-TTS**：qwen3-tts-flash-realtime、qwen3-tts-flash

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

部署范围：欧盟

-   **Qwen-Audio-TTS**：qwen-audio-3.1-tts-flash

<a id="语言与方言支持"></a>

<a id="tts_languages"></a>

## 语言与方言支持

按需要合成的语言或方言选择音色。下表按模型系列和音色类型列出支持范围。

<a id="sec-tabs-2"></a>

<a id="qwen-audio-tts"></a>

<a id="qwen-audio-tts-h4"></a>

#### Qwen-Audio-TTS

<a id="qat_all02"></a>

<a id="qat_all01"></a>

<table><thead><tr><th><strong>音色类型</strong></th><th><strong>合成输出语言与方言</strong></th></tr></thead><tbody><tr><td><p>系统音色</p></td><td><p>支持中文、英语等语言，具体范围因模型和音色而异，参见<a href="tts-voice-list/qwen-audio-tts-voice-list.md">Qwen-Audio-TTS 音色列表</a>。</p></td></tr><tr><td><p>复刻音色</p></td><td><ul><li><p>qwen-audio-4-tts：支持的语言、方言和口音与该模型的系统音色相同。</p></li><li><p>qwen-audio-3.1-tts、qwen-audio-3.0-tts 系列：中文（普通话、广东话、重庆话、东北话、甘肃话、贵州话、浙江话、河北话、河南话、湖北话、湖南话、江西话、宁波话、宁夏话、青岛话、陕西话、山西话、山东话、上海话、四川话、云南话）、英语、日语、韩语、俄语、法语、德语、葡萄牙语、泰语、印尼语、越南语、西班牙语、意大利语、马来西亚语、菲律宾语、阿拉伯语 （方言通过指令控制功能进行设置）</p><p>其他语种（适用于 qwen-audio-3.1-tts-flash）：保加利亚语、荷兰语、匈牙利语、罗马尼亚语、丹麦语、克罗地亚语、希腊语、捷克语、挪威语、瑞典语、印地语、斯洛伐克语、芬兰语、乌尔都语、塞尔维亚语、墨西哥西班牙语、立陶宛语、拉脱维亚语、土耳其语、波斯语、希伯来语、蒙古语、斯洛文尼亚语、阿塞拜疆语、波兰语、加泰罗尼亚语、高棉语、巴西葡萄牙语、老挝语、格鲁吉亚语、南非荷兰语、尼泊尔语、白俄罗斯语、马拉雅拉姆语、卢森堡语、阿尔巴尼亚语、泰米尔语、僧伽罗语、泰卢固语、爱沙尼亚语、宿务语、波斯尼亚语、缅甸语、亚美尼亚语、拉丁语、冰岛语、马耳他语、斯瓦希里语、哈萨克语、塞舌尔克里奥尔语、乌克兰语。</p></li></ul></td></tr><tr><td><p>设计音色</p></td><td><p>中文（普通话）、英文</p></td></tr></tbody></table>

<a id="cosyvoice"></a>

<a id="cosyvoice-h4"></a>

#### CosyVoice

<a id="tts08_cosy02"></a>

<a id="tts08_cosy01"></a>

<table><thead><tr><th><strong>音色类型</strong></th><th><strong>合成输出语言与方言</strong></th></tr></thead><tbody><tr><td><p>系统音色</p></td><td><ul><li>cosyvoice-v3.5-plus / cosyvoice-v3.5-flash: 不支持</li><li>cosyvoice-v3-plus（因音色而异）: 中文（普通话）、英文</li><li>cosyvoice-v3-flash（因音色而异，部分方言由系统音色直接支持，部分通过指令控制功能设置）: 中文（普通话、广东话、东北话、河南话、湖南话、陕西话、山东话、四川话、安徽话、闽南话）、英文、日语、韩语、印尼语</li><li>cosyvoice-v2（因音色而异）: 中文（普通话、粤语、东北话、闽南话、陕西话）、英文、日语、韩语</li></ul><div><div><p><strong>说明</strong>系统音色的具体语言、方言和试听参见<a href="tts-voice-list/cosyvoice-voice-list.md">CosyVoice 音色列表</a>。</p></div></div></td></tr><tr><td><p>复刻音色</p></td><td><ul><li>cosyvoice-v3.5-plus / cosyvoice-v3.5-flash（方言通过指令控制功能进行设置）: 中文（普通话、广东话、东北话、甘肃话、贵州话、河南话、湖北话、江西话、闽南话、宁夏话、山西话、陕西话、山东话、上海话、四川话、天津话、云南话）、英文、法语、德语、日语、韩语、俄语、葡萄牙语、泰语、印尼语、越南语</li><li>cosyvoice-v3-plus: 中文（普通话、广东话、东北话、甘肃话、贵州话、河南话、湖北话、江西话、闽南话、宁夏话、山西话、陕西话、山东话、上海话、四川话、天津话、云南话）、英文、法语、德语、日语、韩语、俄语</li><li>cosyvoice-v3-flash（方言通过指令控制功能进行设置）: 中文（普通话、广东话、东北话、甘肃话、贵州话、河南话、湖北话、江西话、闽南话、宁夏话、山西话、陕西话、山东话、上海话、四川话、天津话、云南话）、英文、法语、德语、日语、韩语、俄语、葡萄牙语、泰语、印尼语、越南语</li><li>cosyvoice-v2: 中文（普通话）、英文</li></ul></td></tr><tr><td><p>设计音色</p></td><td><ul><li>cosyvoice-v3.5-plus / cosyvoice-v3.5-flash: 中文（普通话）、英文</li><li>cosyvoice-v3-plus: 中文（普通话）、英文</li><li>cosyvoice-v3-flash: 中文（普通话）、英文</li><li>cosyvoice-v2: 不支持</li></ul></td></tr></tbody></table>

<a id="qwen3-tts"></a>

<a id="qwen3-tts-h4"></a>

#### Qwen3-TTS

<a id="tts08_q3tts02"></a>

<a id="tts08_q3tts01"></a>

| 音色类型 | 合成输出语言与方言 |
| --- | --- |
| 系统音色 | 中文（普通话、北京话、上海话、四川话、南京话、陕西话、闽南话、天津话、粤语，因音色而异）、英文、德语、意大利语、葡萄牙语、西班牙语、日语、韩语、法语、俄语<br><br>> **说明**<br>><br>> 系统音色的具体语言、方言和试听参见[Qwen-TTS 音色列表](tts-voice-list/qwen-tts-voice-list.md)。 |
| 复刻音色 | 不支持 |
| 设计音色 | 不支持 |
