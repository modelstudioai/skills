---
source_url: https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api
---

# Paraformer HTTP API

本文介绍Paraformer非实时语音识别HTTP API的参数和接口细节。

> **重要**
>
> 阿里云百炼为华北2（北京）地域推出了业务空间专属域名，能够为推理请求提供卓越的性能和更高的稳定性，建议从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。
>
> `{WorkspaceId}`需要替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。现有域名仍可正常使用。

**用户指南：**[非实时语音识别](../model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md)

目前提供了[提交任务接口](paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#418f2ac8ecxm4)和[查询任务接口](paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#480630e0582sb)，通常情况下，您可以先调用提交任务接口上传识别任务，然后循环调用查询任务接口，直至任务完成。

<a id="前提条件"></a>

<a id="1af55f16ac01q"></a>

## 前提条件

已开通服务并[获取与配置 API Key](../model-api-reference/preparations/get-api-key.md)。请[配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)，而非硬编码在代码中，防范因代码泄露导致的安全风险。

> **说明**
>
> 当您需要为第三方应用或用户提供临时访问权限，或者希望严格控制敏感数据访问、删除等高风险操作时，建议使用[临时鉴权Token](../model-api-reference/more-about-models/generate-temporary-api-key.md)。
>
> 与长期有效的 API Key 相比，临时鉴权 Token 具备时效性短（60秒）、安全性高的特点，适用于临时调用场景，能有效降低API Key泄露的风险。
>
> 使用方式：在代码中，将原本用于鉴权的 API Key 替换为获取到的临时鉴权 Token 即可。

<a id="提交任务接口"></a>

<a id="418f2ac8ecxm4"></a>

## 提交任务接口

<a id="基本信息"></a>

<a id="0af2cd66b6lwa"></a>

### 基本信息

<table><tbody><tr><td><strong>接口描述</strong></td><td><p>提交语音识别任务。</p></td></tr><tr><td><strong>URL</strong></td><td><div><a id="code-block"></a><pre class="language-http"><code>https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription
</code></pre></div></td></tr><tr><td><strong>请求方法</strong></td><td><p>POST</p></td></tr><tr><td><strong>请求头</strong></td><td><div><a id="code-block-2"></a><pre class="language-http"><code>Authorization: Bearer {api-key} // 需替换为您自己的API Key
Content-Type: application/json
X-DashScope-Async: enable // 请勿遗漏该请求头，否则无法提交任务
</code></pre></div></td></tr><tr><td><strong>消息体</strong></td><td><div><p>包含所有<a href="paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#493b0f8f2ap0y">请求参数</a>的消息体如下，对于可选字段，在实际业务中可根据需求省略：</p><a id="code-block-3"></a><pre class="language-json"><code>{
    &quot;model&quot;:&quot;paraformer-v2&quot;, //模型名，必选
    &quot;input&quot;:{
        &quot;file_urls&quot;:[
            &quot;{YOUR_AUDIO_URL}&quot;
        ] //待识别文件，必选
    }
    &quot;parameters&quot;:{
        &quot;channel_id&quot;:[
            0
        ], //音轨索引，可选
        &quot;disfluency_removal_enabled&quot;:false, //过滤语气词开关，可选
        &quot;timestamp_alignment_enabled&quot;: false, //是否启用时间戳校准功能，可选
        &quot;special_word_filter&quot;: &quot;xxx&quot;, //敏感词，可选
        &quot;language_hints&quot;:[ // 当前该参数仅适用于paraformer-v2模型，其他模型不要使用该字段
            &quot;zh&quot;,
            &quot;en&quot;
        ],
        &quot;diarization_enabled&quot;:false, //自动说话人分离，可选
        &quot;speaker_count&quot;: 2 //说话人数量参考，可选
    }
}
</code></pre></div></td></tr></tbody></table>

<a id="请求参数"></a>

<a id="493b0f8f2ap0y"></a>

### 请求参数

<a id="accordion-点击查看请求示例"></a>

点击查看请求示例

以下为调用提交任务接口的cURL示例：

<a id="code-block-4"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription' \
     --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
     --header "Content-Type: application/json" \
     --header "X-DashScope-Async: enable" \
     --data '{"model":"paraformer-v2","input":{"file_urls":["{YOUR_AUDIO_URL}"]},"parameters":{"channel_id":[0]}}'
```

<table><thead><tr><th><strong>参数</strong></th><th><strong>类型</strong></th><th><strong>默认值</strong></th><th><strong>是否必须</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><p>model</p></td><td><p>string</p></td><td><ul><li></li></ul></td><td><p>是</p></td><td><p>指定用于音视频文件转写的Paraformer模型名。参见<a href="https://help.aliyun.com/zh/model-studio/recording-file-recognition">支持的模型</a>。</p></td></tr><tr><td><p>file_urls</p></td><td><p>array[string]</p></td><td><ul><li></li></ul></td><td><p>是</p></td><td><p>音视频文件转写的URL列表，支持HTTP / HTTPS协议，单次请求仅支持1个URL。</p><div><div><p><strong>重要</strong>文件URL的路径中如果包含空格、中文或其他需要编码的字符，请先进行URL编码（例如将空格编码为<code>%20</code>），避免文件下载失败。已编码的URL请勿重复编码。</p></div></div><p>若录音文件存储在阿里云OSS，使用RESTful API方式支持使用以 oss://为前缀的临时 URL。</p><div><div><p><strong>重要</strong></p><ul><li>临时 URL 有效期48小时，过期后无法使用，<strong>请勿用于生产环境。</strong></li><li>文件上传凭证接口限流为 100 QPS 且不支持扩容，<strong>请勿用于生产环境、高并发及压测场景。</strong></li><li>生产环境建议使用<a href="https://help.aliyun.com/zh/oss/user-guide/what-is-oss">阿里云OSS</a> 等稳定存储，确保文件长期可用并规避限流问题。</li></ul></div></div></td></tr><tr><td><p>vocabulary_id</p></td><td><p>string</p></td><td><ul><li></li></ul></td><td><p>否</p></td><td><p>最新热词ID，支持最新v2系列模型并配置语种信息，此次语音识别中生效此热词ID对应的热词信息。默认不启用。使用方法请参考<a href="../model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md">定制热词</a>。</p></td></tr><tr><td><p>channel_id</p></td><td><p>array[integer]</p></td><td><p>[0]</p></td><td><p>否</p></td><td><p>指定在多音轨音频文件中需要识别的音轨索引，索引从 0 开始。例如，[0] 表示识别第一个音轨，[0, 1] 表示同时识别第一和第二个音轨。如果省略此参数，则默认处理第一个音轨。</p><div><div><p><strong>重要</strong>指定的每一个音轨都将独立计费。例如，为单个文件请求 [0, 1] 会产生两笔独立的费用。</p></div></div></td></tr><tr><td><p>disfluency_removal_enabled</p></td><td><p>boolean</p></td><td><p>false</p></td><td><p>否</p></td><td><p>过滤语气词，默认关闭。</p></td></tr><tr><td><p>timestamp_alignment_enabled</p></td><td><p>boolean</p></td><td><p>false</p></td><td><p>否</p></td><td><p>是否启用时间戳校准功能，默认关闭。</p></td></tr><tr><td><p>special_word_filter</p></td><td><p>string</p></td><td><ul><li></li></ul></td><td><p>否</p></td><td><p>指定在语音识别过程中需要处理的敏感词，并支持对不同敏感词设置不同的处理方式。</p><p>若未传入该参数，系统将启用系统内置的敏感词过滤逻辑，识别结果中与<a href="https://dashscope.oss-cn-beijing.aliyuncs.com/samples/audio/paraformer/%E7%99%BE%E7%82%BC%E6%95%8F%E6%84%9F%E8%AF%8D%E5%88%97%E8%A1%A8_20230716.words.txt">阿里云百炼敏感词表</a>匹配的词语将被替换为等长的<code>*</code>。</p><p>若传入该参数，则可实现以下敏感词处理策略：</p><ul><li>替换为 <code>*</code>：将匹配的敏感词替换为等长的 <code>*</code>；</li><li>直接过滤：将匹配的敏感词从识别结果中完全移除。</li></ul><p>该参数的值应为一个 JSON 字符串，其结构如下所示：</p><a id="code-block-5"></a><pre class="language-json"><code>{
  &quot;filter_with_signed&quot;: {
    &quot;word_list&quot;: [&quot;测试&quot;]
  },
  &quot;filter_with_empty&quot;: {
    &quot;word_list&quot;: [&quot;开始&quot;, &quot;发生&quot;]
  },
  &quot;system_reserved_filter&quot;: true
}
</code></pre><p>JSON字段说明：</p><ul><li><p><code>filter_with_signed</code></p><ul><li><p>类型：对象。</p></li><li><p>是否必填：否。</p></li><li><p>描述：配置需替换为<code>*</code>的敏感词列表。识别结果中匹配的词语将被等长的 <code>*</code> 替代。</p></li><li><p>示例：以上述JSON为例，“帮我测试一下这段代码”的语音识别结果将会是“帮我**一下这段代码”。</p></li><li><p>内部字段：</p><ul><li><code>word_list</code>: 字符串数组，列出需被替换的敏感词。</li></ul></li></ul></li><li><p><code>filter_with_empty</code></p><ul><li><p>类型：对象。</p></li><li><p>是否必填：否。</p></li><li><p>描述：配置需从识别结果中移除（过滤）的敏感词列表。识别结果中匹配的词语将被完全删除。</p></li><li><p>示例：以上述JSON为例，“比赛这就要开始了吗？”的语音识别结果将会是“比赛这就要了吗”。</p></li><li><p>内部字段：</p><ul><li><code>word_list</code>: 字符串数组，列出需被完全移除（过滤）的敏感词。</li></ul></li></ul></li><li><p><code>system_reserved_filter</code></p><ul><li>类型：布尔值。</li><li>是否必填：否。</li><li>默认值：true。</li><li>描述：是否启用系统预置的敏感词规则。设为<code>true</code>时，将同时启用系统内置的敏感词过滤逻辑，识别结果中与<a href="https://dashscope.oss-cn-beijing.aliyuncs.com/samples/audio/paraformer/%E7%99%BE%E7%82%BC%E6%95%8F%E6%84%9F%E8%AF%8D%E5%88%97%E8%A1%A8_20230716.words.txt">阿里云百炼敏感词表</a>匹配的词语将被替换为等长的<code>*</code>。</li></ul></li></ul></td></tr><tr><td><p>language_hints</p></td><td><p>array[string]</p></td><td><p>[&quot;zh&quot;, &quot;en&quot;]</p></td><td><p>否</p></td><td><p>指定待识别语音的语言代码。</p><p>该参数仅适用于paraformer-v2模型。</p><p>支持的语言代码：</p><ul><li>zh: 中文</li><li>en: 英文</li><li>ja: 日语</li><li>yue: 粤语</li><li>ko: 韩语</li><li>de：德语</li><li>fr：法语</li><li>ru：俄语</li></ul></td></tr><tr><td><p>diarization_enabled</p></td><td><p>boolean</p></td><td><p>false</p></td><td><p>否</p></td><td><p>自动说话人分离，默认关闭。</p><p>仅适用于单声道音频，多声道音频不支持说话人分离。</p><p>启用该功能后，识别结果中将显示<code>speaker_id</code>字段，用于区分不同说话人。</p><div><div><p><strong>说明</strong>如果启用说话人分离功能，建议音频时长不超过2小时，否则可能导致识别失败或超时。</p></div></div><p>有关<code>speaker_id</code>的示例，请参见<a href="paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#a9021178ccl7s">识别结果说明</a>。</p></td></tr><tr><td><p>speaker_count</p></td><td><p>integer</p></td><td><ul><li></li></ul></td><td><p>否</p></td><td><p>说话人数量参考值。取值范围为2至100的整数（包含2和100）。</p><p>开启说话人分离功能后（diarization_enabled设置为true）生效。</p><p>默认自动判断说话人数量，如果配置此项，只能辅助算法尽量输出指定人数，无法保证一定会输出此人数。</p></td></tr></tbody></table>

<a id="响应参数"></a>

<a id="21472429744eg"></a>

### 响应参数

<a id="accordion-点击查看响应示例"></a>

点击查看响应示例

<a id="code-block-6"></a>

```json
{
  "output": {
    "task_status": "PENDING",
    "task_id": "c2e5d63b-96e1-4607-bb91-************"
  },
  "request_id": "77ae55ae-be17-97b8-9942--************"
}
```

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| task\_status | string | 任务状态。 |
| task\_id | string | 任务ID。该ID在[查询任务接口](paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#480630e0582sb)中作为[请求参数](paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#0634617fe8jqg)传入。 |

<a id="查询任务接口"></a>

<a id="480630e0582sb"></a>

## 查询任务接口

<a id="基本信息-2"></a>

<a id="40b8db117f4of"></a>

### 基本信息

<table><tbody><tr><td><strong>接口描述</strong></td><td><p>查询语音识别任务执行情况和结果。</p></td></tr><tr><td><strong>URL</strong></td><td><div><a id="code-block-7"></a><pre class="language-http"><code>https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
</code></pre></div></td></tr><tr><td><strong>请求方法</strong></td><td><p>POST</p></td></tr><tr><td><strong>请求头</strong></td><td><div><a id="code-block-8"></a><pre class="language-http"><code>Authorization: Bearer {api-key} // 需替换为您自己的API Key
</code></pre></div></td></tr><tr><td><strong>消息体</strong></td><td><p>无。</p></td></tr></tbody></table>

<a id="请求参数-2"></a>

<a id="0634617fe8jqg"></a>

### 请求参数

<a id="accordion-点击查看请求示例-2"></a>

点击查看请求示例

<a id="code-block-9"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' --header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

| 参数 | 类型 | 默认值 | 是否必须 | 说明 |
| --- | --- | --- | --- | --- |
| task\_id | string | \- | 是 | 查询任务需指定其ID，该ID为[提交任务接口](paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#418f2ac8ecxm4)被调用后返回的`task_id`。 |

<a id="响应参数-2"></a>

<a id="ca477b4b6ftiz"></a>

### 响应参数

<a id="accordion-点击查看响应示例-2"></a>

点击查看响应示例

当任务包含多个子任务时，只要存在任一子任务成功，整个任务状态将标记为`SUCCEEDED`，需通过`subtask_status`字段判断具体子任务结果。

<a id="sec-tabs"></a>

<a id="正常示例"></a>

<a id="正常示例-h4"></a>

#### 正常示例

<a id="code-block-10"></a>

```json
{
  "request_id": "f9e1afad-94d3-997e-a83b-************",
  "output": {
    "task_id": "f86ec806-4d73-485f-a24f-************",
    "task_status": "SUCCEEDED",
    "submit_time": "2024-09-12 15:11:40.041",
    "scheduled_time": "2024-09-12 15:11:40.071",
    "end_time": "2024-09-12 15:11:40.903",
    "results": [
      {
        "file_url": "{YOUR_AUDIO_URL}",
        "transcription_url": "https://dashscope-result-bj.oss-cn-beijing.aliyuncs.com/pre/filetrans-16k/20240912/15%3A11/409a4b92-445b-4dd8-8c1d-f110954d82d8-1.json?Expires=1726211500&OSSAccessKeyId=YOUR_ACCESS_KEY_ID&Signature=YOUR_SIGNATURE",
        "subtask_status": "SUCCEEDED"
      }
    ],
    "task_metrics": {
      "TOTAL": 1,
      "SUCCEEDED": 1,
      "FAILED": 0
    }
  },
  "usage": {
    "duration": 9
  }
}
```

<a id="异常示例"></a>

<a id="异常示例-h4"></a>

#### 异常示例

“`code`”为错误码，“`message`”为错误信息，只有异常情况才有这两个字段，您可以通过这两个字段，对照[错误码](paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#1dd0e8e854p6w)排查问题。

<a id="code-block-11"></a>

```json
{
    "task_id": "7bac899c-06ec-4a79-8875-xxxxxxxxxxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2024-12-16 16:30:59.170",
    "scheduled_time": "2024-12-16 16:30:59.204",
    "end_time": "2024-12-16 16:31:02.375",
    "results": [
        {
            "file_url": "{YOUR_AUDIO_URL}",
            "code": "InvalidFile.DownloadFailed",
            "message": "The audio file cannot be downloaded.",
            "subtask_status": "FAILED"
        }
    ],
    "task_metrics": {
        "TOTAL": 1,
        "SUCCEEDED": 0,
        "FAILED": 1
    }
}
```

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| task\_id | string | 被查询任务的ID。 |
| task\_status | string | 被查询任务的状态。<br><br>当任务包含多个子任务时，只要存在任一子任务成功，整个任务状态将标记为`SUCCEEDED`，需通过`subtask_status`字段判断具体子任务结果。 |
| subtask\_status | string | 子任务状态。 |
| file\_url | string | 文件转写任务中所处理的文件URL。 |
| transcription\_url | string | 获取识别结果对应的链接。该链接有效期为24小时，超时后无法查询任务或通过先前查询结果中的URL下载结果。<br><br>识别结果保存为JSON文件，您可以通过上述链接下载该文件或直接通过HTTP请求读取该文件中的内容。<br><br>JSON数据中各字段含义请参见[识别结果说明](paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#a9021178ccl7s)。 |

<a id="识别结果说明"></a>

<a id="a9021178ccl7s"></a>

### 识别结果说明

识别结果保存为JSON文件。

<a id="accordion-点击查看识别结果示例"></a>

点击查看识别结果示例

<a id="code-block-12"></a>

```json
{
    "file_url":"{YOUR_AUDIO_URL}",
    "properties":{
        "audio_format":"pcm_s16le",
        "channels":[
            0
        ],
        "original_sampling_rate":16000,
        "original_duration_in_milliseconds":3834
    },
    "transcripts":[
        {
            "channel_id":0,
            "content_duration_in_milliseconds":3720,
            "text":"Hello world, 这里是阿里巴巴语音实验室。",
            "sentences":[
                {
                    "begin_time":100,
                    "end_time":3820,
                    "text":"Hello world, 这里是阿里巴巴语音实验室。",
                    "sentence_id":1,
                    "speaker_id":0, //当开启自动说话人分离功能时才会显示该字段
                    "words":[
                        {
                            "begin_time":100,
                            "end_time":596,
                            "text":"Hello ",
                            "punctuation":""
                        },
                        {
                            "begin_time":596,
                            "end_time":844,
                            "text":"world",
                            "punctuation":", "
                        }
                        // 这里省略其它内容
                    ]
                }
            ]
        }
    ]
}
```

需要关注的参数如下：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| audio\_format | string | 源文件中音频的格式。 |
| channels | array\[integer\] | 源文件中音频的音轨索引信息，对单轨音频返回\[0\]，对双轨音频返回\[0, 1\]，以此类推。 |
| original\_sampling\_rate | integer | 源文件中音频的采样率（Hz）。 |
| original\_duration | integer | 源文件中的原始音频时长（ms）。 |
| channel\_id | integer | 转写结果的音轨索引，以0为起始。 |
| content\_duration | integer | 音轨中被判定为语音内容的时长（ms）。<br><br>Paraformer语音识别模型服务仅对音轨中被判定为语音内容的时长进行语音转写，并据此进行计量计费，非语音内容不计量、不计费。通常情况下语音内容时长会短于原始音频时长。由于对是否存在语音内容的判定是由AI模型给出的，可能与实际情况存在一定误差。 |
| transcript | string | 段落级别的语音转写结果。 |
| sentences | array | 句子级别的语音转写结果。 |
| words | array | 词级别的语音转写结果。 |
| begin\_time | integer | 开始时间戳（ms）。 |
| end\_time | integer | 结束时间戳（ms）。 |
| text | string | 语音转写结果。 |
| speaker\_id | integer | 当前说话人的索引，以0为起始，用于区分不同的说话人。<br><br>仅在启用说话人分离功能时，该字段才会显示于识别结果中。 |
| punctuation | string | 预测出的词之后的标点符号（如有）。 |

<a id="其他接口-批量查询任务状态-取消任务"></a>

<a id="afbd594d9a7hx"></a>

## 其他接口：批量查询任务状态/取消任务

详情请参见[管理异步任务](../model-api-reference/more-about-models/manage-asynchronous-tasks.md)：支持批量查询24小时内提交的非实时语音识别任务，同时支持取消`PENDING`（排队）状态的任务。

<a id="完整示例"></a>

<a id="b764ab46ee6ef"></a>

## 完整示例

您可以使用编程语言自带的HTTP类库，来实现提交和查询任务的请求：先调用提交任务接口上传识别任务，然后循环调用查询任务接口，直至任务完成。

以Python为例，代码如下：

<a id="code-block-13"></a>

```python
import requests
import json
import time

api_key = "your-dashscope-api-key"  # 在此处替换为您的API Key
file_urls = [
    "{YOUR_AUDIO_URL}",
]
language_hints = ["zh", "en"]

# 提交文件转写任务，包含待转写文件url列表
def submit_task(apikey, file_urls) -> str:

    headers = {
        "Authorization": f"Bearer {apikey}",
        "Content-Type": "application/json",
        "X-DashScope-Async": "enable",
    }
    data = {
        "model": "paraformer-v2",
        "input": {"file_urls": file_urls},
        "parameters": {
            "channel_id": [0],
            "language_hints": language_hints
        },
    }
    # 录音文件转写服务url
    service_url = (
        "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription"
    )
    response = requests.post(
        service_url, headers=headers, data=json.dumps(data)
    )

    # 打印响应内容
    if response.status_code == 200:
        return response.json()["output"]["task_id"]
    else:
        print("task failed!")
        print(response.json())
        return None

# 循环查询任务状态直到成功
def wait_for_complete(task_id):
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-DashScope-Async": "enable",
    }

    pending = True
    while pending:
        # 查询任务状态服务url
        service_url = f"https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}"
        response = requests.post(
            service_url, headers=headers
        )
        if response.status_code == 200:
            status = response.json()['output']['task_status']
            if status == 'SUCCEEDED':
                print("task succeeded!")
                pending = False
                return response.json()['output']['results']
            elif status == 'RUNNING' or status == 'PENDING':
                pass
            else:
                print("task failed!")
                pending = False
        else:
            print("query failed!")
            pending = False
        print(response.json())
        time.sleep(0.1)

task_id = submit_task(apikey=api_key, file_urls=file_urls)
print("task_id: ", task_id)
result = wait_for_complete(task_id)
print("transcription result: ", result)
```

<a id="错误码"></a>

<a id="1dd0e8e854p6w"></a>

## 错误码

如遇报错问题，请参见[错误码](../model-api-reference/preparations/error-code.md)进行排查。

若问题仍未解决，请加入[开发者群](https://github.com/aliyun/alibabacloud-bailian-speech-demo)反馈遇到的问题，并提供Request ID，以便进一步排查问题。

当任务包含多个子任务时，只要存在任一子任务成功，整个任务状态将标记为`SUCCEEDED`，需通过`subtask_status`字段判断具体子任务结果。

错误返回示例：

<a id="code-block-14"></a>

```json
{
    "task_id": "7bac899c-06ec-4a79-8875-xxxxxxxxxxxx",
    "task_status": "SUCCEEDED",
    "submit_time": "2024-12-16 16:30:59.170",
    "scheduled_time": "2024-12-16 16:30:59.204",
    "end_time": "2024-12-16 16:31:02.375",
    "results": [
        {
            "file_url": "{YOUR_AUDIO_URL}",
            "code": "InvalidFile.DownloadFailed",
            "message": "The audio file cannot be downloaded.",
            "subtask_status": "FAILED"
        }
    ],
    "task_metrics": {
        "TOTAL": 1,
        "SUCCEEDED": 0,
        "FAILED": 1
    }
}
```

<a id="更多示例"></a>

<a id="4c2fd163e80k0"></a>

## 更多示例

更多示例，请参见[GitHub](https://github.com/aliyun/alibabacloud-bailian-speech-demo)。

<a id="常见问题"></a>

<a id="9684d0f31d53e"></a>

## 常见问题

<a id="功能特性"></a>

<a id="ef653d0bb7ol9"></a>

### 功能特性

<a id="q-是否支持base64编码方式的音频"></a>

<a id="326a5e31a2p0m"></a>

#### Q：是否支持Base64编码方式的音频？

不支持Base64编码方式的音频。仅支持可通过公网访问的 URL 所指向的音频的识别，不支持识别二进制流，也不支持直接识别本地文件。

<a id="q-如何将音频文件以公网可访问的url形式提供"></a>

<a id="01d5f797c8ksz"></a>

#### Q：如何将音频文件以公网可访问的URL形式提供？

通常遵循以下几个步骤（这里为您提供一种思路，具体情况因不同存储产品而异，推荐将音频[上传至阿里云OSS](https://help.aliyun.com/zh/oss/user-guide/simple-upload#a632b50f190j8)）：

<a id="accordion-1-选择存储和托管方式"></a>

1、选择存储和托管方式

如以下这几种：

-   对象存储服务（推荐）：
    
    -   使用云服务商的对象存储服务（如[阿里云OSS](https://help.aliyun.com/zh/oss/user-guide/simple-upload#a632b50f190j8)），将音频文件上传到存储桶中，并设置为公开访问。
    -   优点：高可用性、支持 CDN 加速、易于管理。
-   Web 服务器：
    
    -   将音频文件放置在支持 HTTP/HTTPS 访问的 Web 服务器上（如 Nginx、Apache）。
    -   优点：适合小型项目或本地测试。
-   内容分发网络（CDN）：
    
    -   将音频文件托管在 CDN 上，通过 CDN 提供的 URL 访问。
    -   优点：加速文件传输，适合高并发场景。

<a id="accordion-2-上传音频文件"></a>

2、上传音频文件

根据选择的存储/托管方式，将音频上传，如：

-   对象存储服务：
    
    -   登录云服务商的控制台，创建存储桶。
    -   上传音频文件，并设置文件权限为“公共读”或生成临时访问链接。
-   Web 服务器：
    
    -   将音频文件放置在服务器指定目录下（如 `/var/www/html/audio/`）。
    -   确保文件可以通过 HTTP/HTTPS 访问。

<a id="accordion-3-生成公网可访问的url"></a>

3、生成公网可访问的URL

例如：

-   对象存储服务：
    
    -   文件上传后，系统会自动生成一个公网访问 URL（通常格式为 `https://<bucket-name>.<region>.aliyuncs.com/<file-name>`）。
    -   如果需要更友好的域名，可以绑定自定义域名并开启 HTTPS。
-   Web 服务器：
    
    -   文件的访问 URL 通常是服务器地址加上文件路径（如 `https://your-domain.com/audio/file.mp3`）。
-   CDN：
    
    -   配置 CDN 加速后，使用 CDN 提供的 URL（如 `https://cdn.your-domain.com/audio/file.mp3`）。

<a id="accordion-4-验证url的可用性"></a>

4、验证URL的可用性

公网环境下，确保生成的 URL 可以正常访问，例如：

-   在浏览器中打开 URL，检查是否能播放音频文件。
-   使用工具（如 `curl` 或 Postman）验证 URL 是否返回正确的 HTTP 响应（状态码 200）。

使用SDK时，若录音文件存储在[阿里云OSS](https://help.aliyun.com/zh/oss/user-guide/simple-upload#a632b50f190j8)，不支持使用以 `oss://`为前缀的临时 URL。

使用RESTful API时，若录音文件存储在[阿里云OSS](https://help.aliyun.com/zh/oss/user-guide/simple-upload#a632b50f190j8)，支持使用以 `oss://`为前缀的临时 URL：

> **重要**
>
> -   临时 URL 有效期48小时，过期后无法使用，**请勿用于生产环境。**
> -   文件上传凭证接口限流为 100 QPS 且不支持扩容，**请勿用于生产环境、高并发及压测场景。**
> -   生产环境建议使用[阿里云OSS](https://help.aliyun.com/zh/oss/user-guide/what-is-oss) 等稳定存储，确保文件长期可用并规避限流问题。

<a id="q-多久能获取识别结果"></a>

<a id="33c69cf322xkf"></a>

#### Q：多久能获取识别结果？

任务提交后将进入排队（PENDING）状态，排队时间取决于队列长度和文件时长，无法明确给出，通常在数分钟内，请耐心等待。并且音频时长越长，所需时间越久。

<a id="故障排查"></a>

<a id="abe43b2c2a8sq"></a>

### 故障排查

如遇代码报错问题，请根据[错误码](paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#1dd0e8e854p6w)中的信息进行排查。

<a id="q-识别结果和语音播放不同步怎么办"></a>

<a id="2cecceb3af4uc"></a>

#### Q：识别结果和语音播放不同步怎么办？

将[请求参数](paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md#493b0f8f2ap0y)`timestamp_alignment_enabled`设为`true`将启用时间戳校准功能，能够让识别结果和语音播放同步。

<a id="q-文件url包含特殊字符时如何处理"></a>

<a id="f4a8b6c2d3e5r"></a>

#### Q：文件URL包含特殊字符时如何处理？

如果文件URL的路径中包含空格、中文等需要编码的字符，请对相应路径进行URL编码后再传入`file_urls`参数。例如，将文件名中的空格编码为`%20`。已编码的URL请勿重复编码。

<a id="q-录音文件url设置成oss临时公网访问不通该如何处理"></a>

<a id="e9d2192840nqc"></a>

#### Q：录音文件URL设置成OSS临时公网访问不通该如何处理？

headers中将`X-DashScope-OssResourceResolve`设为`enable`。

不推荐该方式。

[Java SDK](paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md)或者[Python SDK](paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md)不支持对headers进行配置。

<a id="q-一直轮询不到结果"></a>

<a id="ed3d52b907dbl"></a>

#### Q：一直轮询不到结果？

可能是限流原因，请耐心等待。若需扩容，请加入[开发者群](https://github.com/aliyun/alibabacloud-bailian-speech-demo)进行申请。

<a id="q-无法识别语音-无识别结果-是什么原因"></a>

<a id="88d8b9a4b6xv7"></a>

#### Q：无法识别语音（无识别结果）是什么原因？

-   请检查音频是否符合要求（格式、采样率）。
-   若是使用了`paraformer-v2`模型，检查`language_hints`的设置是否正确。
-   以上都没问题，可通过定制热词，提升对特定词语的识别效果。

<a id="更多问题"></a>

<a id="6c1d546e27vq0"></a>

### 更多问题

请参见GitHub [QA](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/docs/QA)。
