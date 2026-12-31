---
source_url: https://help.aliyun.com/zh/model-studio/happywan-video-generation-api-reference
---

# HappyWan-视频生成API参考

HappyWan 是全能参考（All-in-One）视频生成模型，支持文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频、视频编辑和视频延长。最长可生成 45 秒视频，默认输出帧率为 24 fps。最多支持 70 个参考输入，包括 50 张图片、10 个视频和 10 个音频。

模型使用方法请参见[HappyWan-视频生成](../../../model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model/happywan-guide.md)，提示词编写方法请参见[HappyWan 视频生成Prompt指南](../../../model-user-guide/use-cases/happywan-video-generation-prompt-guide.md)。

<a id="适用范围"></a>

<a id="hwscope"></a>

## 适用范围

为确保调用成功，请保证**模型、Endpoint URL 和 API Key 均属于同一地域**。跨地域调用将会失败。

-   [选择模型](https://bailian.console.aliyun.com/cn-beijing/model/market)：前往模型广场选择模型，并确认其所属地域。
-   **选择 URL**：使用对应地域的 Endpoint URL。
-   **配置 API Key**：在[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)获取 API Key，并将其设置为环境变量 `DASHSCOPE_API_KEY`。

<a id="fig-code-group"></a>

<a id="fig-code-group-macos-linux-tab"></a>

macOS/Linux

<a id="code-code-group-macos-linux"></a>

```bash
export DASHSCOPE_API_KEY="YOUR_API_KEY"
```

<a id="fig-code-group-windows-tab"></a>

Windows

<a id="code-code-group-windows"></a>

```powershell
$env:DASHSCOPE_API_KEY="YOUR_API_KEY"
```

> **说明**
>
> HappyWan 系列模型仅支持业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`）调用，不支持 DashScope 域名（`dashscope.aliyuncs.com`）。本文的示例代码适用于北京地域，调用前请将 `{WorkspaceId}` 替换为真实的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)。

<a id="http-调用"></a>

<a id="hwhttp"></a>

## HTTP 调用

视频生成任务耗时较长，API 采用异步调用。调用流程包含“创建任务 → 轮询获取”两个步骤。

<a id="步骤1-创建任务获取任务id"></a>

<a id="hwstep1"></a>

### 步骤1：创建任务获取任务ID

<a id="sec-tabs"></a>

<a id="北京"></a>

<a id="北京-h4"></a>

#### 北京

`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

`POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`

<a id="日本-东京"></a>

<a id="日本-东京-h4"></a>

#### 日本（东京）

`POST https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

`POST https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`

<a id="美国-弗吉尼亚"></a>

<a id="美国-弗吉尼亚-h4"></a>

#### 美国（弗吉尼亚）

`POST https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`

<a id="中国香港"></a>

<a id="中国香港-h4"></a>

#### 中国香港

`POST https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`

> **说明**
>
> -   创建成功后，使用返回的 `task_id` 查询结果，查询有效期为 24 小时。不要重复创建任务，轮询获取即可。

<table><tbody><tr><td><a id="hwcreate-request"></a><h4>请求参数</h4><a id="hwcreate-headers"></a><h5>请求头（Headers）</h5><p><strong>Content-Type</strong> <code>string</code> <strong>（必选）</strong></p><p>请求内容类型。必须设置为 <code>application/json</code>。</p><p><strong>Authorization</strong> <code>string</code> <strong>（必选）</strong></p><p>请求身份认证。使用阿里云百炼 API Key，格式为 <code>Bearer &lt;API Key&gt;</code>。</p><p><strong>X-DashScope-Async</strong> <code>string</code> <strong>（必选）</strong></p><p>异步处理配置。HTTP 请求只支持异步调用，必须设置为 <code>enable</code>。</p><div><div><p><strong>重要</strong>缺少此请求头将报错：“current user api does not support synchronous calls”。</p></div></div><a id="hwcreate-body"></a><h5>请求体（Request Body）</h5><p><strong>model</strong> <code>string</code> <strong>（必选）</strong></p><p>模型名称。可选值：</p><ul><li><code>happywan</code>：标准版。</li><li><code>happywan-prime</code>：优速版，任务完成速度更快，能力对齐标准版，并支持 4K 分辨率与 HDR 动态范围输出。</li><li><code>happywan-prime-us</code>：优速版，任务完成速度更快，能力对齐标准版，并支持 4K 分辨率与 HDR 动态范围输出。</li></ul><p><strong>input</strong> <code>object</code> <strong>（必选）</strong></p><p>输入的基本信息。<code>prompt</code> 和 <code>media</code> 必填其一。</p><a id="accordion-属性"></a><section><p>属性</p><div><p><strong>prompt</strong> <code>string</code> （条件必选）</p><p>文本提示词，用来描述期望生成的视频内容。最多 25,000 个字符，每个汉字或字母计为一个字符。超过上限时，任务会失败，查询结果中的 <code>output.code</code> 为 <code>InvalidParameter</code>。</p><p>支持中英文，与 <code>media</code> 必填其一。在全能参考模式下，可用“图1”“视频1”“音频1”等指代 <code>media</code> 数组中对应顺序的媒体素材。</p><p>提示词写作请参见<a href="../../../model-user-guide/use-cases/happywan-video-generation-prompt-guide.md">HappyWan 视频生成Prompt指南</a>。</p><p><strong>media</strong> <code>array</code> （条件必选）</p><p>媒体素材数组，支持图像、视频和音频输入，与 <code>prompt</code> 必填其一。</p><ul><li>每个元素为一个媒体对象，包含 <code>type</code> 和 <code>url</code> 字段。</li><li>参考生视频时，素材按数组顺序定义引用顺序，各类素材分别计数：<ul><li>第 1 个 <code>reference_image</code> 对应“图1”，第 2 个对应“图2”，以此类推。</li><li>第 1 个 <code>reference_video</code> 对应“视频1”，第 2 个对应“视频2”，以此类推。</li><li>第 1 个 <code>reference_audio</code> 对应“音频1”，第 2 个对应“音频2”，以此类推。</li></ul></li></ul><a id="accordion-属性-2"></a><section><p>属性</p><div><p><strong>type</strong> <code>string</code> <strong>（必选）</strong></p><p>媒体素材类型。可选值：</p><ul><li><code>first_frame</code>：首帧图像。最多 1 张，严格作为视频第一帧。</li><li><code>last_frame</code>：尾帧图像。最多 1 张，严格作为视频最后一帧。</li><li><code>reference_image</code>：参考图像。最多 50 张。</li><li><code>reference_video</code>：参考视频。最多 10 段，总时长不超过 45 秒。</li><li><code>reference_audio</code>：参考音频。最多 10 段，总时长不超过 45 秒。</li></ul><div><div><p><strong>重要</strong>不同 <code>type</code> 的组合规则和限制请参见<a href="#hwmedia-combinations">素材组合</a>。</p></div></div><p><strong>url</strong> <code>string</code> <strong>（必选）</strong></p><p>媒体素材 URL 或 Base64 编码数据。</p><a id="accordion-传入图像-type-first-frame-last-frame-reference-image"></a><section><p>传入图像（type=first_frame / last_frame / reference_image）</p><div><p>参考图像 URL 或 Base64 编码数据。</p><p>图像限制：</p><ul><li>格式：JPEG、JPG、PNG（不建议传入透明图）、BMP、WEBP、HEIC、HEIF、TIFF、GIF。GIF 作为首尾帧图像时，仅取第一帧画面。</li><li>分辨率：单边 [240, 8000] 像素。</li><li>长宽比：不超过 8:1。</li><li>文件大小：不超过 30 MB。大文件不要使用 Base64 编码。</li></ul><p>支持的输入格式：</p><ol><li>公网 URL：<ul><li>支持 HTTP 或 HTTPS 协议。</li><li>示例值：<code>https://xxx/xxx.png</code>。</li></ul></li><li>临时 URL：<ul><li>支持 OSS 协议，需先<a href="../../more-about-models/get-temporary-file-url.md">上传文件获取临时 URL</a>。</li><li>示例值：<code>oss://dashscope-instant/xxx/xxx.png</code>。</li></ul></li><li>Base64 编码图像字符串：<ul><li>格式：<code>data:{MIME_type};base64,{base64_data}</code>。</li><li>示例值：<code>data:image/png;base64,GDU7MtCZzEbTbmRZ......</code>（仅展示片段）。</li><li>详情请参见<a href="../../../model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md#32d9db99f1fk0">传入图像</a>。</li></ul></li></ol></div></section><a id="accordion-传入视频-type-reference-video"></a><section><p>传入视频（type=reference_video）</p><div><p>参考视频 URL。</p><p>视频限制：</p><ul><li>格式：mp4、mov。<ul><li>mp4：视频编码为 H.264/AVC、H.265/HEVC；音频编码为 AAC、MP3。</li><li>mov：视频编码为 H.264/AVC、H.265/HEVC；音频编码为 AAC、MP3、PCM。</li></ul></li><li>时长：单个 [2, 45] 秒，总时长不超过 45 秒。</li><li>帧率：[24, 60] fps。支持可变帧率（VFR）视频，平均帧率需在 [24, 60] 范围内。</li><li>分辨率：单边 [240, 4096] 像素。</li><li>长宽比：不超过 8:1。</li><li>单文件大小：不超过 200 MB。</li></ul><p>支持的输入格式：</p><ol><li>公网 URL：支持 HTTP 或 HTTPS 协议，示例值为 <code>https://xxx/xxx.mp4</code>。</li><li>临时 URL：支持 OSS 协议，需先<a href="../../more-about-models/get-temporary-file-url.md">上传文件获取临时 URL</a>，示例值为 <code>oss://dashscope-instant/xxx/xxx.mp4</code>。</li></ol></div></section><a id="accordion-传入音频-type-reference-audio"></a><section><p>传入音频（type=reference_audio）</p><div><p>参考音频 URL 或 Base64 编码数据。</p><p>音频限制：</p><ul><li>格式：wav、mp3。</li><li>时长：单个 [2, 45] 秒，总时长不超过 45 秒。</li><li>单文件大小：不超过 15 MB。</li></ul><p>支持的输入格式：</p><ol><li>公网 URL：支持 HTTP 或 HTTPS 协议，示例值为 <code>https://xxx/xxx.mp3</code>。</li><li>临时 URL：支持 OSS 协议，需先<a href="../../more-about-models/get-temporary-file-url.md">上传文件获取临时 URL</a>，示例值为 <code>oss://dashscope-instant/xxx/xxx.mp3</code>。</li><li>Base64 编码音频字符串：<ul><li>格式：<code>data:{MIME_type};base64,{base64_data}</code>。</li><li>示例值：<code>data:audio/mp3;base64,GDU7MtCZzEbTbmRZ......</code>（仅展示片段）。</li></ul></li></ol></div></section></div></section></div></section><p><strong>parameters</strong> <code>object</code> （可选）</p><p>视频处理参数。</p><a id="accordion-属性-3"></a><section><p>属性</p><div><p><strong>reference_task_type</strong> <code>string</code> （可选）</p><p>视频生成的任务类型。默认值为 <code>auto</code>。可选值：</p><ul><li><code>auto</code>：模型根据输入素材自动判定任务类型。</li><li><code>reference</code>：参考生视频任务，<code>ratio</code> 和 <code>duration</code> 无特殊限制。</li><li><code>edit</code>：视频编辑任务，<code>ratio</code> 必须为 <code>adaptive</code>，<code>duration</code> 必须为 <code>-1</code>。</li><li><code>extend</code>：视频延长任务，<code>ratio</code> 必须为 <code>adaptive</code>；输入素材仅限视频，<code>media.type</code> 必须为 <code>reference_video</code>。</li></ul><div><div><p><strong>说明</strong>文生视频和图生视频任务的 <code>reference_task_type</code> 必须为 <code>auto</code>。</p></div></div><p><strong>resolution</strong> <code>string</code> （可选）</p><p>生成视频的分辨率档位。默认值为 <code>1080P</code>。可选值：</p><ul><li><code>1080P</code></li><li><code>720P</code></li><li><code>480P</code></li><li><code>4K</code></li></ul><div><div><p><strong>说明</strong><code>4K</code> 仅 <code>happywan-prime</code> 和 <code>happywan-prime-us</code> 支持，标准版 <code>happywan</code> 传入 <code>4K</code> 会报错。4K 视频采用 12 bit 位深，编码为 H.265 或 ProRes 4444。</p></div></div><p><strong>dynamic_range</strong> <code>string</code> （可选）</p><p>生成视频的动态范围。默认值为 <code>sdr</code>。可选值：</p><ul><li><code>sdr</code>：标准动态范围。</li><li><code>hdr</code>：高动态范围。</li></ul><div><div><p><strong>说明</strong>仅在 <code>resolution</code> 设为 <code>4K</code> 时，动态范围支持选择 <code>hdr</code>。</p></div></div><p><strong>ratio</strong> <code>string</code> （可选）</p><p>生成视频的宽高比。默认值为 <code>adaptive</code>。可选值：</p><ul><li><code>adaptive</code>：根据输入媒体比例和意图自动推荐合适的宽高比。</li><li><code>21:9</code></li><li><code>16:9</code></li><li><code>4:3</code></li><li><code>1:1</code></li><li><code>3:4</code></li><li><code>9:16</code></li><li><code>UHD</code>：4K 分辨率专用，对应 16:9 画幅。</li><li><code>DCI</code>：4K 分辨率专用，对应 17:9 画幅。</li></ul><p>各档位的具体像素值请参见<a href="#hwpixels">视频宽高比与像素值</a>。</p><div><div><p><strong>说明</strong></p><ul><li>视频编辑和视频延长任务的 <code>ratio</code> 必须为 <code>adaptive</code>。</li><li>仅在 <code>resolution</code> 设为 <code>4K</code> 时，<code>ratio</code> 支持选择 <code>UHD</code> 或 <code>DCI</code>。4K 分辨率下，<code>ratio</code> 传 <code>UHD</code> 或 <code>16:9</code> 均生成 16:9 画幅视频。</li><li>图生视频时，若将 <code>ratio</code> 设为 <code>UHD</code> 或 <code>DCI</code>，输出视频使用指定画幅，不再沿用原图的宽高比。</li></ul></div></div><p><strong>duration</strong> <code>integer</code> （可选）</p><p>生成视频的时长，单位为秒。默认值为 <code>-1</code>。传具体秒数时，取值范围为 [2, 45] 的整数。</p><p>传 <code>-1</code> 时启用智能时长模式，模型根据 <code>prompt</code> 和媒体素材自动确定生成视频的时长，时长范围同样为 [2, 45] 秒。</p><div><div><p><strong>说明</strong></p><ul><li>视频编辑任务的 <code>duration</code> 必须为 <code>-1</code>。输出时长可能为非整数秒，且可能略短于输入视频，误差约 0.2 秒。</li><li>单向延长（向前或向后）时，输出为延长片段，<code>duration</code> 指定延长片段的时长；输入视频与输出的延长片段均计费。</li><li>双向延长（同时向前向后）时，输出为完整片段，<code>duration</code> 指定“延长片段+输入视频片段”的总时长；输入视频与输出的完整片段均计费。</li></ul></div></div><p><strong>audio</strong> <code>boolean</code> （可选）</p><p>输出视频是否包含音频。默认值为 <code>true</code>。可选值：</p><ul><li><code>true</code>：输出视频包含声音。</li><li><code>false</code>：输出视频不包含音轨。</li></ul><p>开关声音价格相同。</p><p><strong>return_last_frame</strong> <code>boolean</code> （可选）</p><p>是否返回生成视频的尾帧图像。默认值为 <code>false</code>。可选值：</p><ul><li><code>true</code>：返回 JPEG 格式的尾帧图像，宽高像素值与生成视频一致，无水印。</li><li><code>false</code>：不返回尾帧图像。</li></ul><p><strong>output_format</strong> <code>string</code> （可选）</p><p>输出视频的格式。默认值为 <code>mp4</code>。可选值：</p><ul><li><code>mp4</code></li><li><code>mov</code></li></ul><div><div><p><strong>说明</strong>当 <code>resolution</code> 为 <code>4K</code> 且 <code>output_format</code> 为 <code>mov</code> 时，默认不加水印（<code>watermark=false</code>），输出视频采用 12 bit 位深和 ProRes 4444 编码。设置 <code>watermark=true</code> 后，系统会添加水印并将视频重新编码为 H.265。</p></div></div><p><strong>watermark</strong> <code>boolean</code> （可选）</p><p>是否添加水印标识。默认值为 <code>false</code>。可选值：</p><ul><li><code>true</code>：添加水印。</li><li><code>false</code>：不添加水印。</li></ul><div><div><p><strong>说明</strong>设置 <code>watermark=true</code> 后，系统会在添加水印时重新编码视频。4K MOV 视频由 ProRes 4444 转为 H.265，其他视频采用 H.264 或 H.265 编码。</p></div></div></div></section></td><td><a id="sec-tabs-2"></a><section><a id="文生视频"></a><section><a id="文生视频-h4"></a><h4>文生视频</h4><p>仅通过 <code>prompt</code> 生成视频，不传入媒体文件，<code>reference_task_type</code> 设为 <code>auto</code>。</p><a id="code-block"></a><pre class="language-bash"><code>curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happywan-prime&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;一只小猫在月光下的屋顶上奔跑，城市的霓虹灯在远处闪烁，电影级画质，流畅运镜。&quot;
    },
    &quot;parameters&quot;: {
        &quot;reference_task_type&quot;: &quot;auto&quot;,
        &quot;resolution&quot;: &quot;720P&quot;,
        &quot;ratio&quot;: &quot;adaptive&quot;,
        &quot;duration&quot;: 5,
        &quot;audio&quot;: true
    }
}'
</code></pre></section><a id="首帧生视频"></a><section><a id="首帧生视频-h4"></a><h4>首帧生视频</h4><p>传入 <code>first_frame</code> 指定视频首帧，<code>reference_task_type</code> 设为 <code>auto</code>，<code>ratio</code> 设为 <code>adaptive</code>。</p><a id="code-block-2"></a><pre class="language-bash"><code>curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happywan-prime&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;清晨太阳刚刚升起，南瓜地里一颗挂着露珠的小南瓜缓缓裂开，从裂缝中透出金光。&quot;,
        &quot;media&quot;: [
            {
                &quot;type&quot;: &quot;first_frame&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/welyei/wan2.7-i2v-first-frame.webp&quot;
            }
        ]
    },
    &quot;parameters&quot;: {
        &quot;reference_task_type&quot;: &quot;auto&quot;,
        &quot;resolution&quot;: &quot;720P&quot;,
        &quot;ratio&quot;: &quot;adaptive&quot;,
        &quot;duration&quot;: 5,
        &quot;audio&quot;: true
    }
}'
</code></pre></section><a id="尾帧生视频"></a><section><a id="尾帧生视频-h4"></a><h4>尾帧生视频</h4><p>传入 <code>last_frame</code> 指定视频尾帧，<code>reference_task_type</code> 设为 <code>auto</code>，<code>ratio</code> 设为 <code>adaptive</code>。</p><a id="code-block-3"></a><pre class="language-bash"><code>curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happywan-prime&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;南瓜裂开后，一只小兔子在南瓜中央出现，镜头缓缓推进。&quot;,
        &quot;media&quot;: [
            {
                &quot;type&quot;: &quot;last_frame&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/zongha/wan2.7-i2v-last-frame.webp&quot;
            }
        ]
    },
    &quot;parameters&quot;: {
        &quot;reference_task_type&quot;: &quot;auto&quot;,
        &quot;resolution&quot;: &quot;720P&quot;,
        &quot;ratio&quot;: &quot;adaptive&quot;,
        &quot;duration&quot;: 5,
        &quot;audio&quot;: true
    }
}'
</code></pre></section><a id="首尾帧生视频"></a><section><a id="首尾帧生视频-h4"></a><h4>首尾帧生视频</h4><p>传入 <code>first_frame</code> 和 <code>last_frame</code> 指定首尾帧，<code>reference_task_type</code> 设为 <code>auto</code>，<code>ratio</code> 设为 <code>adaptive</code>。</p><a id="code-block-4"></a><pre class="language-bash"><code>curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happywan-prime&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;清晨太阳刚刚升起，在南瓜地里面，有一颗小南瓜上面挂着露珠，突然小南瓜咔擦一声，出现了裂缝，从裂缝中透出金光，小南瓜伴随着金光裂开，出现一团白雾，一只小兔子在南瓜裂开的南瓜中央出现。&quot;,
        &quot;media&quot;: [
            {
                &quot;type&quot;: &quot;first_frame&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/welyei/wan2.7-i2v-first-frame.webp&quot;
            },
            {
                &quot;type&quot;: &quot;last_frame&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260414/zongha/wan2.7-i2v-last-frame.webp&quot;
            }
        ]
    },
    &quot;parameters&quot;: {
        &quot;reference_task_type&quot;: &quot;auto&quot;,
        &quot;resolution&quot;: &quot;720P&quot;,
        &quot;ratio&quot;: &quot;adaptive&quot;,
        &quot;duration&quot;: 5,
        &quot;audio&quot;: true
    }
}'
</code></pre></section><a id="参考生视频"></a><section><a id="参考生视频-h4"></a><h4>参考生视频</h4><p>组合参考图片和视频，通过素材编号描述生成意图，<code>reference_task_type</code> 设为 <code>reference</code>。</p><a id="code-block-5"></a><pre class="language-bash"><code>curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happywan-prime&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;视频1抱着图3，在图4的椅子上弹奏一支舒缓的乡村民谣，并说道：\&quot;今天的阳光真好。\&quot;图1手中拿着图2，路过视频1，把手中的图2放到视频1旁边的桌子上，并说道：\&quot;真好听，能不能再唱一遍\&quot;。&quot;,
        &quot;media&quot;: [
            {
                &quot;type&quot;: &quot;reference_image&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260408/sjuytr/wan-r2v-object-girl.jpg&quot;
            },
            {
                &quot;type&quot;: &quot;reference_video&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260129/qigswt/wan-r2v-role2.mp4&quot;
            },
            {
                &quot;type&quot;: &quot;reference_image&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260129/rtjeqf/wan-r2v-object3.png&quot;
            },
            {
                &quot;type&quot;: &quot;reference_image&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260129/qpzxps/wan-r2v-object4.png&quot;
            },
            {
                &quot;type&quot;: &quot;reference_image&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260129/wfjikw/wan-r2v-backgroud5.png&quot;
            }
        ]
    },
    &quot;parameters&quot;: {
        &quot;reference_task_type&quot;: &quot;reference&quot;,
        &quot;resolution&quot;: &quot;720P&quot;,
        &quot;ratio&quot;: &quot;adaptive&quot;,
        &quot;duration&quot;: 5,
        &quot;audio&quot;: true
    }
}'
</code></pre></section><a id="视频编辑"></a><section><a id="视频编辑-h4"></a><h4>视频编辑</h4><p>传入待编辑视频，<code>reference_task_type</code> 设为 <code>edit</code>，<code>ratio</code> 设为 <code>adaptive</code>，<code>duration</code> 设为 <code>-1</code>。</p><a id="code-block-6"></a><pre class="language-bash"><code>curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happywan-prime&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;将整个画面转换为黏土风格&quot;,
        &quot;media&quot;: [
            {
                &quot;type&quot;: &quot;reference_video&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260402/ldnfdf/wan2.7-videoedit-style-change.mp4&quot;
            }
        ]
    },
    &quot;parameters&quot;: {
        &quot;reference_task_type&quot;: &quot;edit&quot;,
        &quot;resolution&quot;: &quot;720P&quot;,
        &quot;ratio&quot;: &quot;adaptive&quot;,
        &quot;duration&quot;: -1,
        &quot;audio&quot;: true
    }
}'
</code></pre></section><a id="视频延长"></a><section><a id="视频延长-h4"></a><h4>视频延长</h4><p>传入原始视频，通过提示词指定延长方向，<code>reference_task_type</code> 设为 <code>extend</code>，<code>ratio</code> 设为 <code>adaptive</code>。</p><a id="code-block-7"></a><pre class="language-bash"><code>curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;happywan-prime&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;将视频1向后延长，面包师端上刷好的面包，将刷子放到一旁，镜头跟随面包师，去斜后方的烤炉进行烤制&quot;,
        &quot;media&quot;: [
            {
                &quot;type&quot;: &quot;reference_video&quot;,
                &quot;url&quot;: &quot;https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260402/ldnfdf/wan2.7-videoedit-style-change.mp4&quot;
            }
        ]
    },
    &quot;parameters&quot;: {
        &quot;reference_task_type&quot;: &quot;extend&quot;,
        &quot;resolution&quot;: &quot;720P&quot;,
        &quot;ratio&quot;: &quot;adaptive&quot;,
        &quot;duration&quot;: -1,
        &quot;audio&quot;: true
    }
}'
</code></pre></section></section></td></tr></tbody></table>

<table><tbody><tr><td><a id="hwcreate-response"></a><h4>响应参数</h4><p><strong>output</strong> <code>object</code></p><p>任务输出信息。</p><a id="accordion-属性-4"></a><section><p>属性</p><div><p><strong>task_id</strong> <code>string</code></p><p>任务 ID，查询有效期为 24 小时。</p><p><strong>task_status</strong> <code>string</code></p><p>任务状态。可选值：</p><ul><li>PENDING：任务排队中。</li><li>RUNNING：任务处理中。</li><li>SUCCEEDED：任务执行成功。</li><li>FAILED：任务执行失败。</li><li>CANCELED：任务已取消。</li><li>UNKNOWN：任务不存在或状态未知。</li></ul></div></section><p><strong>request_id</strong> <code>string</code></p><p>请求唯一标识，用于请求明细溯源和问题排查。</p><p><strong>code</strong> <code>string</code></p><p>请求失败的错误码，成功时不返回。详情请参见<a href="../../preparations/error-code.md">错误码</a>。</p><p><strong>message</strong> <code>string</code></p><p>请求失败的详细信息，成功时不返回。详情请参见<a href="../../preparations/error-code.md">错误码</a>。</p></td><td><a id="sec-tabs-3"></a><section><a id="成功响应"></a><section><a id="成功响应-h4"></a><h4>成功响应</h4><p>创建成功后，保存 <code>task_id</code> 用于查询。</p><a id="code-block-8"></a><pre class="language-json"><code>{
    &quot;output&quot;: {
        &quot;task_status&quot;: &quot;PENDING&quot;,
        &quot;task_id&quot;: &quot;0385dc79-5ff8-4d82-bcb6-xxxxxx&quot;
    },
    &quot;request_id&quot;: &quot;4909100c-7b5a-9f92-bfe5-xxxxxx&quot;
}
</code></pre></section><a id="异常响应"></a><section><a id="异常响应-h4"></a><h4>异常响应</h4><p>创建任务失败时返回错误码和信息，请参见<a href="../../preparations/error-code.md">错误码</a>进行排查。</p><a id="code-block-9"></a><pre class="language-json"><code>{
    &quot;code&quot;: &quot;InvalidApiKey&quot;,
    &quot;message&quot;: &quot;No API-key provided.&quot;,
    &quot;request_id&quot;: &quot;7438d53d-6eb8-4596-8835-xxxxxx&quot;
}
</code></pre></section></section></td></tr></tbody></table>

<a id="步骤2-根据任务id查询结果"></a>

<a id="hwstep2"></a>

### 步骤2：根据任务ID查询结果

<a id="sec-tabs-4"></a>

<a id="北京-2"></a>

<a id="北京-2-h4"></a>

#### 北京

`GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}`

<a id="新加坡-2"></a>

<a id="新加坡-2-h4"></a>

#### 新加坡

`GET https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/tasks/{task_id}`

<a id="日本-东京-2"></a>

<a id="日本-东京-2-h4"></a>

#### 日本（东京）

`GET https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/api/v1/tasks/{task_id}`

<a id="德国-法兰克福-2"></a>

<a id="德国-法兰克福-2-h4"></a>

#### 德国（法兰克福）

`GET https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/tasks/{task_id}`

<a id="美国-弗吉尼亚-2"></a>

<a id="美国-弗吉尼亚-2-h4"></a>

#### 美国（弗吉尼亚）

`GET https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v1/tasks/{task_id}`

<a id="中国香港-2"></a>

<a id="中国香港-2-h4"></a>

#### 中国香港

`GET https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/api/v1/tasks/{task_id}`

> **说明**
>
> -   **轮询建议**：视频生成约需数分钟，可设置合理的查询间隔，如 15 秒。
> -   **任务状态流转**：PENDING（排队中）→ RUNNING（处理中）→ SUCCEEDED（成功）/ FAILED（失败）。
> -   **结果链接**：成功后返回视频链接，有效期为 24 小时，请及时下载并转存至永久存储，如[阿里云 OSS](https://help.aliyun.com/zh/oss/user-guide/what-is-oss)。
> -   **task\_id 有效期**：24 小时，超时后无法查询，接口返回 `UNKNOWN`。
> -   **RPS 限制**：查询接口默认 RPS 为 20。如需更高频查询或事件通知，可[配置异步任务回调](../../more-about-models/async-task-api.md)。
> -   **更多操作**：批量查询、取消任务等请参见[管理异步任务](../../more-about-models/manage-asynchronous-tasks.md)。

<table><tbody><tr><td><a id="hwquery-request"></a><h4>请求参数</h4><a id="hwquery-headers"></a><h5>请求头（Headers）</h5><p><strong>Authorization</strong> <code>string</code> <strong>（必选）</strong></p><p>请求身份认证。使用阿里云百炼 API Key，格式为 <code>Bearer &lt;API Key&gt;</code>。</p><a id="hwquery-path"></a><h5>URL 路径参数（Path parameters）</h5><p><strong>task_id</strong> <code>string</code> <strong>（必选）</strong></p><p>任务 ID。</p></td><td><a id="sec-tabs-5"></a><section><a id="查询任务结果"></a><section><a id="查询任务结果-h4"></a><h4>查询任务结果</h4><p>将 <code>{task_id}</code> 替换为创建任务时返回的 <code>task_id</code>，将 <code>{WorkspaceId}</code> 替换为真实的<a href="https://bailian.console.aliyun.com/cn-beijing/settings/workspace">业务空间 ID</a>。</p><a id="code-block-10"></a><pre class="language-bash"><code>curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
    --header &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot;
</code></pre></section></section></td></tr></tbody></table>

<table><tbody><tr><td><a id="hwquery-response"></a><h4>响应参数</h4><p><strong>output</strong> <code>object</code></p><p>任务输出信息。</p><a id="accordion-属性-5"></a><section><p>属性</p><div><p><strong>task_id</strong> <code>string</code></p><p>任务 ID，查询有效期为 24 小时。</p><p><strong>task_status</strong> <code>string</code></p><p>任务状态。可选值：</p><ul><li>PENDING：任务排队中。</li><li>RUNNING：任务处理中。</li><li>SUCCEEDED：任务执行成功。</li><li>FAILED：任务执行失败。</li><li>CANCELED：任务已取消。</li><li>UNKNOWN：任务不存在或状态未知。</li></ul><p><strong>submit_time</strong> <code>string</code></p><p>任务提交时间，格式为 <code>YYYY-MM-DD HH:mm:ss.SSS</code>。</p><p><strong>scheduled_time</strong> <code>string</code></p><p>任务执行时间，格式为 <code>YYYY-MM-DD HH:mm:ss.SSS</code>。</p><p><strong>end_time</strong> <code>string</code></p><p>任务完成时间，格式为 <code>YYYY-MM-DD HH:mm:ss.SSS</code>。</p><p><strong>orig_prompt</strong> <code>string</code></p><p>原始输入的提示词。</p><p><strong>video_url</strong> <code>string</code></p><p>生成视频的 URL，任务成功时返回。默认输出 MP4，设置 <code>output_format=mov</code> 时输出 MOV。非 4K 分辨率下，默认的 MP4 视频采用 H.264 编码。</p><p><strong>last_frame_url</strong> <code>string</code></p><p>生成尾帧图像的 URL。设置 <code>return_last_frame=true</code> 且任务成功时返回，图像格式为 JPEG。</p><p><strong>output_format</strong> <code>string</code></p><p>生成视频的格式，由入参指定，默认值为 <code>mp4</code>。</p><p><strong>code</strong> <code>string</code></p><p>请求失败的错误码，成功时不返回。详情请参见<a href="../../preparations/error-code.md">错误码</a>。</p><p><strong>message</strong> <code>string</code></p><p>请求失败的详细信息，成功时不返回。详情请参见<a href="../../preparations/error-code.md">错误码</a>。</p></div></section><p><strong>usage</strong> <code>object</code></p><p>输出信息统计，只对成功的结果计数。</p><a id="accordion-属性-6"></a><section><p>属性</p><div><p><strong>video_count</strong> <code>integer</code></p><p>生成视频的数量，固定为 1。</p><p><strong>duration</strong> <code>float</code></p><p>总视频时长，单位为秒。无输入参考视频时，等于输出视频时长；有输入参考视频时，等于输入视频时长与输出视频时长之和。</p><p><strong>input_video_duration</strong> <code>float</code></p><p>输入视频时长，单位为秒。无视频输入时为 <code>0.0</code>。</p><p><strong>output_video_duration</strong> <code>float</code></p><p>输出视频时长，单位为秒。</p><p><strong>fps</strong> <code>integer</code></p><p>生成视频的帧率，默认值为 24。</p><p><strong>SR</strong> <code>integer</code></p><p>生成视频的分辨率。<code>2160</code> 对应 4K 分辨率。示例值：720。</p><p><strong>dynamic_range</strong> <code>string</code></p><p>生成视频的动态范围。4K 分辨率下按入参 <code>dynamic_range</code> 返回 <code>sdr</code> 或 <code>hdr</code>；480P、720P 和 1080P 分辨率下固定返回 <code>sdr</code>。示例值：sdr。</p><p><strong>ratio</strong> <code>string</code></p><p>生成视频的实际宽高比。<code>ratio</code> 为 <code>adaptive</code> 或编辑、延长任务时，可能返回不属于入参枚举的比例（例如 <code>1259:540</code>）。示例值：16:9。</p></div></section><p><strong>model</strong> <code>string</code></p><p>模型名称，与创建任务时传入的 <code>model</code> 一致。示例值：<code>happywan-prime</code>。</p><p><strong>request_id</strong> <code>string</code></p><p>请求唯一标识，用于请求明细溯源和问题排查。</p></td><td><a id="sec-tabs-6"></a><section><a id="任务执行成功"></a><section><a id="任务执行成功-h4"></a><h4>任务执行成功</h4><p>视频 URL 有效期为 24 小时，请及时保存。</p><a id="code-block-11"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;78c9b768-0285-996c-b682-xxxxxx&quot;,
    &quot;model&quot;: &quot;happywan-prime&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;17ed7e50-00cf-4509-aea1-xxxxxx&quot;,
        &quot;task_status&quot;: &quot;SUCCEEDED&quot;,
        &quot;submit_time&quot;: &quot;2026-08-06 10:01:35.452&quot;,
        &quot;scheduled_time&quot;: &quot;2026-08-06 10:01:35.507&quot;,
        &quot;end_time&quot;: &quot;2026-08-06 10:13:33.838&quot;,
        &quot;orig_prompt&quot;: &quot;A golden retriever running on a sunny beach, waves crashing in the background, cinematic lighting&quot;,
        &quot;video_url&quot;: &quot;https://dashscope-result-bj.oss-cn-beijing.aliyuncs.com/xxx/video.mp4&quot;,
        &quot;output_format&quot;: &quot;mp4&quot;
    },
    &quot;usage&quot;: {
        &quot;video_count&quot;: 1,
        &quot;duration&quot;: 5.0,
        &quot;input_video_duration&quot;: 0.0,
        &quot;output_video_duration&quot;: 5.0,
        &quot;fps&quot;: 24,
        &quot;SR&quot;: 720,
        &quot;dynamic_range&quot;: &quot;sdr&quot;,
        &quot;ratio&quot;: &quot;16:9&quot;
    }
}
</code></pre></section><a id="任务执行失败"></a><section><a id="任务执行失败-h4"></a><h4>任务执行失败</h4><p><code>task_status</code> 为 <code>FAILED</code> 时返回错误码和信息，详情请参见<a href="../../preparations/error-code.md">错误码</a>。</p><a id="code-block-12"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;e5e57877-c0fc-47ed-8fad-xxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;eff1443c-ccab-4676-aad3-xxxxxx&quot;,
        &quot;task_status&quot;: &quot;FAILED&quot;,
        &quot;code&quot;: &quot;InvalidParameter&quot;,
        &quot;message&quot;: &quot;The two modes are mutually exclusive. Do not pass reference_xx and first_frame/last_frame at the same time.&quot;
    }
}
</code></pre></section><a id="任务查询过期"></a><section><a id="任务查询过期-h4"></a><h4>任务查询过期</h4><p><code>task_id</code> 查询有效期为 24 小时，超时后返回 <code>UNKNOWN</code>。</p><a id="code-block-13"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;a4de7c32-7057-9f82-8581-xxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;502a00b1-19d9-4839-a82f-xxxxxx&quot;,
        &quot;task_status&quot;: &quot;UNKNOWN&quot;
    }
}
</code></pre></section></section></td></tr></tbody></table>

<a id="素材组合"></a>

<a id="hwmedia-combinations"></a>

## 素材组合

> **说明**
>
> 仅支持以下素材组合，传入其他组合将报错。

**文生视频**：仅传入 `prompt`，不传入 `media`。

<a id="code-block-14"></a>

```json
{
  "input": {
    "prompt": "xxx"
  }
}
```

**图生视频、参考生视频、视频编辑、视频延长**需通过 `media` 数组传入素材，每个元素指定 `type` 和 `url`。

-   `first_frame`/`last_frame` 与 `reference_image`/`reference_video`/`reference_audio` 互斥，不能在同一请求中混用。
-   `reference_image`、`reference_video`、`reference_audio` 之间可自由组合。
-   视频延长（`reference_task_type=extend`）仅限传入 `reference_video`，不能混入 `reference_image`、`reference_audio`。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-首帧生视频-tab"></a>

首帧生视频

<a id="code-code-group-2-首帧生视频"></a>

```json
{
  "media": [
    { "type": "first_frame", "url": "xxx" }
  ]
}
```

<a id="fig-code-group-2-尾帧生视频-tab"></a>

尾帧生视频

<a id="code-code-group-2-尾帧生视频"></a>

```json
{
  "media": [
    { "type": "last_frame", "url": "xxx" }
  ]
}
```

<a id="fig-code-group-2-首尾帧生视频-tab"></a>

首尾帧生视频

<a id="code-code-group-2-首尾帧生视频"></a>

```json
{
  "media": [
    { "type": "first_frame", "url": "xxx" },
    { "type": "last_frame", "url": "xxx" }
  ]
}
```

<a id="fig-code-group-2-参考生视频-tab"></a>

参考生视频

<a id="code-code-group-2-参考生视频"></a>

```json
// 仅参考图片
{
  "media": [
    { "type": "reference_image", "url": "xxx" }
  ]
}

// 仅参考视频
{
  "media": [
    { "type": "reference_video", "url": "xxx" }
  ]
}

// 仅参考音频
{
  "media": [
    { "type": "reference_audio", "url": "xxx" }
  ]
}

// 图片+视频
{
  "media": [
    { "type": "reference_image", "url": "xxx" },
    { "type": "reference_video", "url": "xxx" }
  ]
}

// 图片+音频
{
  "media": [
    { "type": "reference_image", "url": "xxx" },
    { "type": "reference_audio", "url": "xxx" }
  ]
}

// 视频+音频
{
  "media": [
    { "type": "reference_video", "url": "xxx" },
    { "type": "reference_audio", "url": "xxx" }
  ]
}

// 图片+视频+音频
{
  "media": [
    { "type": "reference_image", "url": "xxx" },
    { "type": "reference_video", "url": "xxx" },
    { "type": "reference_audio", "url": "xxx" }
  ]
}
```

<a id="fig-code-group-2-视频编辑-tab"></a>

视频编辑

<a id="code-code-group-2-视频编辑"></a>

```json
// 必须包含 reference_video，可与 reference_image/reference_audio 组合
// 提示词包含编辑意图

// 仅参考视频
{
  "media": [
    { "type": "reference_video", "url": "xxx" }
  ]
}

// 视频+图片
{
  "media": [
    { "type": "reference_video", "url": "xxx" },
    { "type": "reference_image", "url": "xxx" }
  ]
}

// 视频+音频
{
  "media": [
    { "type": "reference_video", "url": "xxx" },
    { "type": "reference_audio", "url": "xxx" }
  ]
}

// 视频+图片+音频
{
  "media": [
    { "type": "reference_video", "url": "xxx" },
    { "type": "reference_image", "url": "xxx" },
    { "type": "reference_audio", "url": "xxx" }
  ]
}
```

<a id="fig-code-group-2-视频延长-tab"></a>

视频延长

<a id="code-code-group-2-视频延长"></a>

```json
// 仅限参考视频，不能混入 reference_image/reference_audio
// 提示词说明延长方向

{
  "media": [
    { "type": "reference_video", "url": "xxx" }
  ]
}
```

<a id="视频宽高比与像素值"></a>

<a id="hwpixels"></a>

## 视频宽高比与像素值

<table><thead><tr><th>分辨率</th><th>宽高比</th><th>宽高像素</th></tr></thead><tbody><tr><td rowspan="6">480P</td><td>16:9</td><td>854×480</td></tr><tr><td>4:3</td><td>752×560</td></tr><tr><td>1:1</td><td>640×640</td></tr><tr><td>3:4</td><td>560×752</td></tr><tr><td>9:16</td><td>480×854</td></tr><tr><td>21:9</td><td>992×432</td></tr><tr><td rowspan="6">720P</td><td>16:9</td><td>1280×720</td></tr><tr><td>4:3</td><td>1112×834</td></tr><tr><td>1:1</td><td>960×960</td></tr><tr><td>3:4</td><td>834×1112</td></tr><tr><td>9:16</td><td>720×1280</td></tr><tr><td>21:9</td><td>1470×630</td></tr><tr><td rowspan="6">1080P</td><td>16:9</td><td>1920×1080</td></tr><tr><td>4:3</td><td>1664×1248</td></tr><tr><td>1:1</td><td>1440×1440</td></tr><tr><td>3:4</td><td>1248×1664</td></tr><tr><td>9:16</td><td>1080×1920</td></tr><tr><td>21:9</td><td>2206×946</td></tr><tr><td rowspan="7">4K</td><td>UHD（16:9）</td><td>3840×2160</td></tr><tr><td>DCI（17:9）</td><td>4096×2160</td></tr><tr><td>4:3</td><td>3336×2502</td></tr><tr><td>1:1</td><td>2880×2880</td></tr><tr><td>3:4</td><td>2502×3336</td></tr><tr><td>9:16</td><td>2160×3840</td></tr><tr><td>21:9</td><td>4410×1890</td></tr></tbody></table>

> **说明**
>
> 4K 分辨率仅 `happywan-prime` 和 `happywan-prime-us` 支持。

<a id="错误码"></a>

<a id="hwerror-codes"></a>

## 错误码

调用失败时，接口会返回错误码 `code` 和错误信息 `message`。具体错误及处理方法，请参见[错误码](../../preparations/error-code.md)。
