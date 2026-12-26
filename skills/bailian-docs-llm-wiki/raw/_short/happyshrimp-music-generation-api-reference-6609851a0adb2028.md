---
source_url: https://help.aliyun.com/zh/model-studio/happyshrimp-music-generation-api-reference
---

# HappyShrimp-音乐生成API参考

HappyShrimp 2.0 支持文生音乐、参考生音乐和音乐编辑，通过提示词描述曲风、情绪、乐器与歌曲结构，或引入最多 3 条参考音频，生成 10 秒至 10 分钟的音乐，输出采样率 44.1 kHz 的 MP3 与 WAV 音频。

模型使用方法请参见[HappyShrimp-音乐生成](../model-user-guide/model-experience/speech-and-audio/music-generation/happyshrimp-guide.md)，提示词编写方法请参见[HappyShrimp 音乐生成Prompt指南](../model-user-guide/use-cases/happyshrimp-music-generation-prompt-guide.md)。

<a id="适用范围"></a>

<a id="hsscope"></a>

## 适用范围

-   仅支持华北2（北京）地域。
-   调用前，请[开通模型](../model-user-guide/model-experience/model-activation-usage-and-refund.md)，并确保账号余额充足。
-   [获取并配置 API Key](../model-api-reference/preparations/get-api-key.md)，将其设置为环境变量 `DASHSCOPE_API_KEY`。

> **说明**
>
> HappyShrimp 仅支持业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，不支持 `dashscope.aliyuncs.com`。请将示例中的 `{WorkspaceId}` 替换为华北2（北京）的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并使用同一地域的 API Key。

<a id="http-调用"></a>

<a id="hshttp"></a>

## HTTP 调用

音乐生成任务耗时较长，API 采用异步调用。调用流程包含“创建任务 → 轮询获取”两个步骤。

<a id="步骤1-创建任务获取任务-id"></a>

<a id="hsstep1"></a>

### 步骤1：创建任务获取任务 ID

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/music-generation/music-synthesis`

> **说明**
>
> 创建任务后，保存响应中的 `output.task_id`，用于轮询任务结果。请勿重复创建任务。

<table><tbody><tr><td><a id="hscreate-request"></a><h4>请求参数</h4></td><td rowspan="9"><a id="sec-tabs-2"></a><section><a id="文生音乐-模型生成歌词"></a><section><a id="文生音乐-模型生成歌词-h4"></a><h4>文生音乐（模型生成歌词）</h4><p>仅通过 <code>prompt</code> 描述创作要求，不传入参考音频，模型自动创作歌词并生成歌曲。</p><a id="code-block"></a><pre class="language-bash"><code>curl --request POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/music-generation/music-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happyshrimp-2.0&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;写一首轻快的中文民谣，讲毕业后第一次回学校。木吉他指弹开场，女声演唱，副歌加入钢琴与轻鼓。&quot;
    }
}'
</code></pre></section><a id="文生音乐-自定义歌词"></a><section><a id="文生音乐-自定义歌词-h4"></a><h4>文生音乐（自定义歌词）</h4><p>传入 <code>lyrics</code> 指定演唱内容，传入 <code>title</code> 指定歌名，并通过 <code>parameters.enable_aigc_watermark</code> 关闭 AIGC 水印。</p><a id="code-block-2"></a><pre class="language-bash"><code>curl --request POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/music-generation/music-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happyshrimp-2.0&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;中文民谣流行，女声轻唱，木吉他开场，副歌加入钢琴与轻鼓。&quot;,
        &quot;lyrics&quot;: &quot;[Verse]\n校门口的树叶落满了台阶\n你笑着问我明天还来不来\n[Chorus]\n等下次见面，我们还唱这首歌&quot;,
        &quot;title&quot;: &quot;下次见面&quot;
    },
    &quot;parameters&quot;: {
        &quot;enable_aigc_watermark&quot;: false
    }
}'
</code></pre></section><a id="参考生音乐-沿用曲风"></a><section><a id="参考生音乐-沿用曲风-h4"></a><h4>参考生音乐（沿用曲风）</h4><p>在 <code>input.ref_audios</code> 中传入一首中文 Trap 歌曲的 URL，在 <code>input.prompt</code> 中指定只参考曲风和律动，重新创作歌词和旋律。</p><a id="code-block-3"></a><pre class="language-bash"><code>curl --request POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/music-generation/music-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happyshrimp-2.0&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;只参考音频1的曲风和律动，写一首关于老面馆清晨开门的中文歌。主歌、副歌和桥段的歌词与旋律全部重写。&quot;,
        &quot;ref_audios&quot;: [
            {
                &quot;url&quot;: &quot;https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9459.mp3&quot;
            }
        ]
    }
}'
</code></pre></section></section></td></tr><tr><td><a id="hscreate-headers"></a><h5>请求头（Headers）</h5></td></tr><tr><td><p><strong>Content-Type</strong> <code>string</code> <strong>（必选）</strong></p><p>请求内容类型。必须设置为 <code>application/json</code>。</p></td></tr><tr><td><p><strong>Authorization</strong> <code>string</code> <strong>（必选）</strong></p><p>请求身份认证。使用阿里云百炼 API Key，格式为 <code>Bearer &lt;API Key&gt;</code>。</p></td></tr><tr><td><p><strong>X-DashScope-Async</strong> <code>string</code> <strong>（必选）</strong></p><p>异步处理配置。HTTP 请求只支持异步调用，必须设置为 <code>enable</code>。</p><div><div><p><strong>重要</strong>缺少此请求头将报错：&quot;current user api does not support synchronous calls&quot;。</p></div></div></td></tr><tr><td><a id="hscreate-body"></a><h5>请求体（Request Body）</h5></td></tr><tr><td><p><strong>model</strong> <code>string</code> <strong>（必选）</strong></p><p>模型名称。固定为 <code>happyshrimp-2.0</code>。</p></td></tr><tr><td><p><strong>input</strong> <code>object</code> <strong>（必选）</strong></p><p>音乐创作输入。</p><a id="accordion-属性"></a><section><p>属性</p><div><p><strong>prompt</strong> <code>string</code> <strong>（必选）</strong></p><p>文本提示词，可描述音乐主题、曲风、情绪、乐器、唱法、结构、期望时长和段落时间点。生成歌曲支持 10 秒至 10 分钟，实际时长或时间点可能与描述有偏差。支持任意语言输入，最长 5000 个字符，超过部分自动截断。</p><p><strong>lyrics</strong> <code>string</code> （可选）</p><p>自定义歌词；不传时由模型根据提示词创作歌词。支持 <code>[Verse]</code>、<code>[Chorus]</code> 等段落标签。最长 5000 个字符；传入后歌词内容不做改写。</p><p><strong>title</strong> <code>string</code> （可选）</p><p>歌名；不传时由模型生成。最长 50 个字符。</p><p><strong>ref_audios</strong> <code>array</code> （可选）</p><p>参考音频列表。不使用参考音频时不传；使用时传入 1～3 条。参考生音乐和音乐编辑任务通过参考音频指定需要参考或修改的内容，列表中的素材按数组顺序编号，第一条为“音频1”，第二条为“音频2”，依此类推，可在提示词中用“音频1”等指代。</p><a id="accordion-属性-2"></a><section><p>属性</p><div><p><strong>url</strong> <code>string</code> <strong>（使用参考音频时必选）</strong></p><p>参考音频输入，支持公网可访问的 HTTP(S) URL 或 Base64 数据 URI。</p><a id="accordion-传入音频"></a><section><p>传入音频</p><div><p>音频限制：</p><ul><li>音频格式：MP3、WAV；不支持 M4A。</li><li>文件大小：320 KB～25 MB。</li><li>输入采样率：16～48 kHz。</li><li>单条时长：10 秒～10 分钟。</li><li>素材权利：请使用自己有权用于生成的音频；涉及他人声音、歌曲或歌词时需取得相应授权。</li></ul><p>支持的输入格式：</p><ol><li>公网 URL：使用 HTTP 或 HTTPS 协议，地址须能被服务端访问，示例值为 <code>https://xxx/xxx.mp3</code>。</li><li>Base64 编码音频：使用 <code>data:{MIME_type};base64,{base64_data}</code> 格式，例如 MP3 音频的 <code>data:audio/mpeg;base64,{base64_data}</code>。请传入完整数据，不能只传原始 Base64 字符串。</li></ol><p>不支持本地文件路径或直接传入音频二进制内容。</p></div></section><p><strong>tags</strong> <code>array</code> （可选）</p><p>参考音频的素材类型标签，如“人声”、“完整歌曲”、“歌曲小样”、“乐器分轨”。每条音频最多 3 个标签，每个标签不超过 10 个字符。</p><p><strong>start_ms</strong> <code>integer</code> （可选）</p><p>仅使用音频片段时，传入片段在原音频中的起始时间，单位为毫秒；须与 <code>end_ms</code> 同时传入。</p><p><strong>end_ms</strong> <code>integer</code> （可选）</p><p>仅使用音频片段时，传入片段在原音频中的结束时间，单位为毫秒；须与 <code>start_ms</code> 同时传入。</p></div></section></div></section></td></tr><tr><td><p><strong>parameters</strong> <code>object</code> （可选）</p><p>生成与输出控制参数；不传时使用各字段默认值。</p><a id="accordion-属性-3"></a><section><p>属性</p><div><p><strong>enable_aigc_watermark</strong> <code>boolean</code> （可选）</p><p>是否添加可听 AIGC 水印。默认值为 <code>true</code>，在歌曲结尾添加“当前内容由AI生成”；设为 <code>false</code> 时不添加。</p></div></section></td></tr></tbody></table>

<table><tbody><tr><td><a id="hscreate-response"></a><h4>响应参数</h4></td><td rowspan="5"><a id="sec-tabs-3"></a><section><a id="成功响应"></a><section><a id="成功响应-h4"></a><h4>成功响应</h4><p>创建成功后，保存 <code>output.task_id</code> 用于查询。</p><a id="code-block-4"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;4909100c-7b5a-9f92-bfe5-xxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_status&quot;: &quot;PENDING&quot;,
        &quot;task_id&quot;: &quot;0385dc79-5ff8-4d82-bcb6-xxxxxx&quot;
    }
}
</code></pre></section><a id="异常响应"></a><section><a id="异常响应-h4"></a><h4>异常响应</h4><p>创建任务失败时，查看响应中的 <code>code</code> 和 <code>message</code>。以下示例的错误码为 <a href="../model-api-reference/preparations/error-code.md#f0a70479b3nre">InvalidApiKey</a>。</p><a id="code-block-5"></a><pre class="language-json"><code>{
    &quot;code&quot;: &quot;InvalidApiKey&quot;,
    &quot;message&quot;: &quot;No API-key provided.&quot;,
    &quot;request_id&quot;: &quot;7438d53d-6eb8-4596-8835-xxxxxx&quot;
}
</code></pre></section></section></td></tr><tr><td><p><strong>output</strong> <code>object</code></p><p>任务输出信息。</p><a id="accordion-属性-4"></a><section><p>属性</p><div><p><strong>task_id</strong> <code>string</code></p><p>任务 ID，创建成功后用于查询结果。</p><p><strong>task_status</strong> <code>string</code></p><p>任务状态。创建成功通常为 <code>PENDING</code>。</p></div></section></td></tr><tr><td><p><strong>request_id</strong> <code>string</code></p><p>请求唯一标识，用于请求明细溯源和问题排查。</p></td></tr><tr><td><p><strong>code</strong> <code>string</code></p><p>请求失败的错误码，成功时不返回。详情请参见<a href="../model-api-reference/preparations/error-code.md">百炼通用错误码</a>。</p></td></tr><tr><td><p><strong>message</strong> <code>string</code></p><p>请求失败的详细信息，成功时不返回。</p></td></tr></tbody></table>

<a id="步骤2-根据任务-id-查询结果"></a>

<a id="hsstep2"></a>

### 步骤2：根据任务 ID 查询结果

<a id="sec-tabs-4"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

`GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}`

> **说明**
>
> -   **轮询建议**：音乐生成约需数分钟，可设置合理的查询间隔与客户端等待上限，间隔查询同一任务。
> -   **任务状态流转**：PENDING（排队中）→ RUNNING（处理中）→ SUCCEEDED（成功）/ FAILED（失败）。
> -   **查询失败处理**：查询暂时失败时，可稍后重查同一任务，不要重复创建任务。返回 `UNKNOWN` 时任务不存在或已无法查询，请核对任务 ID、账号及调用地域。
> -   **结果链接**：任务成功后返回的 MP3 和 WAV 下载链接有效期均为 **24 小时**。请及时下载并转存至永久存储，如[阿里云 OSS](https://help.aliyun.com/zh/oss/user-guide/what-is-oss)。
> -   **更多操作**：批量查询、取消任务等请参见[管理异步任务](../model-api-reference/more-about-models/manage-asynchronous-tasks.md)。

<table><tbody><tr><td><a id="hsquery-request"></a><h4>请求参数</h4></td><td rowspan="5"><a id="sec-tabs-5"></a><section><a id="查询任务结果"></a><section><a id="查询任务结果-h4"></a><h4>查询任务结果</h4><p>将 <code>{task_id}</code> 替换为创建任务时返回的 <code>output.task_id</code>，将 <code>{WorkspaceId}</code> 替换为真实的<a href="https://bailian.console.aliyun.com/cn-beijing/settings/workspace">业务空间 ID</a>。</p><a id="code-block-6"></a><pre class="language-bash"><code>curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
    --header &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot;
</code></pre></section></section></td></tr><tr><td><a id="hsquery-headers"></a><h5>请求头（Headers）</h5></td></tr><tr><td><p><strong>Authorization</strong> <code>string</code> <strong>（必选）</strong></p><p>请求身份认证。使用阿里云百炼 API Key，格式为 <code>Bearer &lt;API Key&gt;</code>。</p></td></tr><tr><td><a id="hsquery-path"></a><h5>URL 路径参数（Path parameters）</h5></td></tr><tr><td><p><strong>task_id</strong> <code>string</code> <strong>（必选）</strong></p><p>任务 ID。</p></td></tr></tbody></table>

<table><tbody><tr><td><a id="hsquery-response"></a><h4>响应参数</h4></td><td rowspan="4"><a id="sec-tabs-6"></a><section><a id="任务执行成功-人声歌曲"></a><section><a id="任务执行成功-人声歌曲-h4"></a><h4>任务执行成功（人声歌曲）</h4><p><code>output.audio_url</code> 和 <code>output.raw_audio_url</code> 分别为同一首歌曲的 MP3 和 WAV 下载链接。</p><a id="code-block-7"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;78c9b768-0285-996c-b682-xxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;17ed7e50-00cf-4509-aea1-xxxxxx&quot;,
        &quot;task_status&quot;: &quot;SUCCEEDED&quot;,
        &quot;submit_time&quot;: &quot;2026-12-18 10:01:35.452&quot;,
        &quot;scheduled_time&quot;: &quot;2026-12-18 10:01:35.507&quot;,
        &quot;end_time&quot;: &quot;2026-12-18 10:06:33.838&quot;,
        &quot;audio_url&quot;: &quot;https://example.com/result/song.mp3&quot;,
        &quot;raw_audio_url&quot;: &quot;https://example.com/result/song.wav&quot;,
        &quot;title&quot;: &quot;下次见面&quot;,
        &quot;lyrics&quot;: &quot;[Verse]\n校门口的树叶落满了台阶&quot;,
        &quot;timed_lyrics&quot;: [
            {
                &quot;text&quot;: &quot;校门口的树叶落满了台阶&quot;,
                &quot;start_ms&quot;: 1200,
                &quot;end_ms&quot;: 5500,
                &quot;confidence&quot;: 0.93,
                &quot;estimated&quot;: false
            }
        ]
    },
    &quot;usage&quot;: {
        &quot;song_count&quot;: 1,
        &quot;output_audio_duration&quot;: 152.4,
        &quot;ref_audio_count&quot;: 0
    }
}
</code></pre></section><a id="任务执行成功-纯音乐"></a><section><a id="任务执行成功-纯音乐-h4"></a><h4>任务执行成功（纯音乐）</h4><p>生成纯音乐时，响应不包含 <code>lyrics</code> 和 <code>timed_lyrics</code>。</p><a id="code-block-8"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;6d7b1eab-902e-4a3b-9f62-xxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;5b3f6a11-4e94-4a8c-b95a-xxxxxx&quot;,
        &quot;task_status&quot;: &quot;SUCCEEDED&quot;,
        &quot;audio_url&quot;: &quot;https://example.com/result/instrumental.mp3&quot;,
        &quot;raw_audio_url&quot;: &quot;https://example.com/result/instrumental.wav&quot;,
        &quot;title&quot;: &quot;木吉他小品&quot;
    },
    &quot;usage&quot;: {
        &quot;song_count&quot;: 1,
        &quot;output_audio_duration&quot;: 61.2,
        &quot;ref_audio_count&quot;: 0
    }
}
</code></pre></section><a id="任务执行失败"></a><section><a id="任务执行失败-h4"></a><h4>任务执行失败</h4><p>即使查询请求返回 HTTP <code>200</code>，仍需检查 <code>output.task_status</code>。若为 <code>FAILED</code>，请根据 <code>output.code</code> 和 <code>output.message</code> 对照<a href="../model-api-reference/preparations/error-code.md#happyshrimp-errors">百炼通用错误码</a>排查。</p><a id="code-block-9"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;e5e57877-c0fc-47ed-8fad-xxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;eff1443c-ccab-4676-aad3-xxxxxx&quot;,
        &quot;task_status&quot;: &quot;FAILED&quot;,
        &quot;code&quot;: &quot;InvalidParameter&quot;,
        &quot;message&quot;: &quot;The requested duration is out of range. Supported range: 10 seconds to 10 minutes.&quot;
    }
}
</code></pre></section></section></td></tr><tr><td><p><strong>output</strong> <code>object</code></p><p>任务状态和生成结果。</p><a id="accordion-属性-5"></a><section><p>属性</p><div><p><strong>task_id</strong> <code>string</code></p><p>任务 ID。</p><p><strong>task_status</strong> <code>string</code></p><p>任务状态。可选值：</p><ul><li>PENDING：任务排队中。</li><li>RUNNING：任务处理中。</li><li>SUCCEEDED：任务执行成功。</li><li>FAILED：任务执行失败。</li><li>CANCELED：任务已取消。</li><li>UNKNOWN：任务不存在或已无法查询。</li></ul><p><strong>submit_time</strong> <code>string</code></p><p>任务提交时间，格式为 <code>YYYY-MM-DD HH:mm:ss.SSS</code>。</p><p><strong>scheduled_time</strong> <code>string</code></p><p>任务执行时间，格式为 <code>YYYY-MM-DD HH:mm:ss.SSS</code>。</p><p><strong>end_time</strong> <code>string</code></p><p>任务完成时间，格式为 <code>YYYY-MM-DD HH:mm:ss.SSS</code>。</p><p><strong>audio_url</strong> <code>string</code></p><p>任务成功时返回的 MP3 下载链接，有效期为 <strong>24 小时</strong>。</p><p><strong>raw_audio_url</strong> <code>string</code></p><p>任务成功时返回的 WAV 下载链接，有效期为 <strong>24 小时</strong>。与 MP3 是同一首歌的两种格式。</p><p><strong>title</strong> <code>string</code></p><p>最终歌名；用户传入或模型生成的标题均在此返回。</p><p><strong>lyrics</strong> <code>string</code></p><p>最终歌词；人声歌曲成功时返回，纯音乐不返回。用户自定义歌词内容不改写；返回文本可带结构化段落标签。</p><p><strong>timed_lyrics</strong> <code>array</code></p><p>逐句歌词时间信息；人声歌曲成功时返回，纯音乐不返回。</p><a id="accordion-属性-6"></a><section><p>属性</p><div><p><strong>text</strong> <code>string</code></p><p>歌词句文本。</p><p><strong>start_ms</strong> <code>integer</code></p><p>该句歌词的开始时间，单位为毫秒。</p><p><strong>end_ms</strong> <code>integer</code></p><p>该句歌词的结束时间，单位为毫秒。</p><p><strong>confidence</strong> <code>number</code></p><p>该句歌词对齐的置信度。</p><p><strong>estimated</strong> <code>boolean</code></p><p>是否为估算时间戳；为 <code>true</code> 时表示未获得直接匹配，时间由相邻结果或可用识别区间推算。</p></div></section><p><strong>code</strong> <code>string</code></p><p>任务失败的错误码，成功时不返回。详情请参见<a href="../model-api-reference/preparations/error-code.md#happyshrimp-errors">百炼通用错误码</a>。</p><p><strong>message</strong> <code>string</code></p><p>任务失败的详细信息，成功时不返回。</p></div></section></td></tr><tr><td><p><strong>usage</strong> <code>object</code></p><p>本次任务的结果统计，任务成功时返回。</p><a id="accordion-属性-7"></a><section><p>属性</p><div><p><strong>song_count</strong> <code>integer</code></p><p>本次任务生成的歌曲首数，固定为 <code>1</code>；MP3 和 WAV 是同一首歌，不分别计数。</p><p><strong>output_audio_duration</strong> <code>number</code></p><p>生成音频的实际时长，单位为秒；不作为计费量。</p><p><strong>ref_audio_count</strong> <code>integer</code></p><p>本次任务使用的参考音频条数。<code>0</code> 表示文生音乐；<code>1</code>～<code>3</code> 表示参考生音乐，用于区分计费档位，同档位内不按条数加价。 使用两条参考音频生成时，<code>usage.ref_audio_count</code> 为 <code>2</code>，仍按一首参考生音乐作品计数。</p></div></section></td></tr><tr><td><p><strong>request_id</strong> <code>string</code></p><p>请求唯一标识，用于请求明细溯源和问题排查。</p></td></tr></tbody></table>

<a id="输出音频规格"></a>

<a id="hsoutput-spec"></a>

## 输出音频规格

-   **时长**：10 秒至 10 分钟。
-   **格式**：同一首作品提供 MP3（`output.audio_url`）和 WAV（`output.raw_audio_url`）两种格式。
-   **采样率与声道**：44.1 kHz，双声道。
-   **MP3 码率**：默认为 192 kbps。
-   **WAV 编码**：16-bit PCM。
