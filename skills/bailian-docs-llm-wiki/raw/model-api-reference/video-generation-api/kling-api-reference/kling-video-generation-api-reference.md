---
source_url: https://help.aliyun.com/zh/model-studio/kling-video-generation-api-reference
---

# 可灵-视频生成API文档

可灵-视频生成模型支持 文生视频、图生视频-基于首帧、图生视频-基于首尾帧、参考生视频以及视频编辑 。

> **重要**
>
> 本文档仅适用于华北2（北京）地域，且必须使用该地域的[API Key](https://bailian.console.aliyun.com/model/settings/api-key)。

<a id="服务开通"></a>

<a id="kl004a0h2svco"></a>

<a id="kl003a0sesvco"></a>

## 服务开通

请前往[阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)，搜索“kling”，找到**可灵AI**模型卡片，单击**立即开通**，在弹窗内确认开通及授权。

<a id="适用范围"></a>

<a id="kl013a0h2scop"></a>

<a id="kl012a0scope"></a>

## 适用范围

为确保调用成功，请务必保证**模型、Endpoint URL 和 API Key 均属于同一地域**。跨地域调用将会失败。

-   [**选择模型**](../../../model-user-guide/model-experience/image-and-video-generation/video-generate-edit-model.md)：确认模型所属的地域。
-   **选择 URL**：选择对应的地域 Endpoint URL，支持HTTP URL。
-   **配置 API Key**：选择地域并[获取与配置 API Key](../../preparations/get-api-key.md)，再[配置API Key到环境变量](../../preparations/get-api-key.md)。

<a id="模型概览"></a>

## 模型概览

| 模型名称 | 能力支持 | 输入模态 | 输出视频规格 |
| --- | --- | --- | --- |
| kling/kling-v4.5-preview-video-generation | 文生视频、首帧生视频、首尾帧生视频、样片转正片 | 文本、图片或样片 ID | 480P 样片或 1080P 正片（默认），3～45 秒，24 fps，SDR，有声 |
| kling/kling-v4-flash-video-generation | 文生视频、首帧生视频 | 文本、首帧图 | 仅 `std`（720P），21:9、16:9、9:16、1:1，3～20 秒，24 fps |
| kling/kling-v4-flash-omni-reference-video-generation | 文生视频、首帧或尾帧生视频、首尾帧生视频、参考生视频、视频编辑 | 文本、首尾帧图、参考图、视频、主体 | 仅 `std`（720P），21:9、16:9、9:16、1:1，3～20 秒，24 fps |
| kling/kling-v4-video-generation | 文生视频、关键帧生视频（首帧、中间帧、尾帧可任意组合） | 文本、帧图 | `std`（720P）、`pro`（1080P）、`4k`（4K）；21:9、16:9、9:16、1:1；3～30秒；MP4（H.264） |
| kling/kling-v4-omni-reference-video-generation | 文生视频、关键帧生视频、参考生视频、视频编辑 | 文本、帧图、参考图、视频、主体 | `std`（720P）、`pro`（1080P）、`4k`（4K）；21:9、16:9、9:16、1:1；3～30秒；MP4（H.264） |
| kling/kling-v3-turbo-video-generation | 文生视频；图生视频-基于首帧 | 文本、图像 | 分辨率模式：std（720P）、pro（1080P）；宽高比：16:9、9:16、1:1；视频时长：3-15秒；视频格式：MP4 |
| kling/kling-v3-video-generation | 文生视频；图生视频-基于首帧；图生视频-基于首尾帧 | 文本、图像 | 分辨率模式：std（720P）、pro（1080P）、4k；宽高比：16:9、9:16、1:1；视频时长：3-15秒；视频格式：MP4 |
| kling/kling-v3-omni-video-generation | 文生视频；图生视频-基于首帧；图生视频-基于首尾帧；参考生视频；视频编辑 | 文本、图像、视频 | 分辨率模式：std（720P）、pro（1080P）、4k；宽高比：16:9、9:16、1:1；视频时长：3-15秒；视频格式：MP4 |

-   **4.5 Preview 样片与正片**：默认直接生成 1080P 正片。如果需要多次尝试才能选出满意的视频，可以先用单价较低的 480P 样片预览效果，只将选中的样片转为 1080P 正片，降低试错成本。
    -   **生成样片**：设置 `parameters.resolution` 为 `480p`。任务成功后，查看样片并保存查询结果中的样片 ID（`output.id`）。
    -   **转为正片**：选定样片后，再次调用视频生成接口，将样片 ID 传给 `input.draft_id`。生成的 1080P 正片沿用样片的提示词、素材、时长和宽高比。
    -   **有效期与计费**：样片生成成功后 14 天内可多次转为正片。生成样片和每次转为正片均为独立任务，分别[计费](../../../model-user-guide/test-1/model-pricing.md#9cb8313752li4)。
-   **4.0 系列的声音设置**：下文中的 4.0 系列包括 4.0 和 4.0 Flash，均默认生成音频。仅 4.0 Flash 全能参考模型支持设置 `parameters.keep_original_sound=true` 保留输入视频原声。
-   **从 4.0 切换到 4.0 Flash**：请检查以下参数，否则请求可能返回 `InvalidParameter`。
    -   清晰度：将 `mode` 设为 `std` 或省略该参数。
    -   时长：如指定 `duration`，请填写 3～20 之间的整数，单位为秒。
    -   帧图：移除中间帧。如需指定尾帧，请使用 4.0 Flash 全能参考模型。
    -   音色：省略 `voice_list` 或传入空数组。

<a id="http调用"></a>

<a id="kl101a0h2http"></a>

<a id="kl100a0httpsec"></a>

## HTTP调用

由于视频生成任务耗时较长（通常为1-5分钟），API采用异步调用。整个流程包含 **"创建任务 -> 轮询获取"** 两个核心步骤，具体如下：

<a id="步骤1-创建任务获取任务id"></a>

<a id="kl111a0h3stp1"></a>

<a id="kl110a0step1"></a>

### 步骤1：创建任务获取任务ID

**北京地域**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`

调用时请将`{WorkspaceId}`替换为真实的[业务空间ID](../../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

> **说明**
>
> -   创建成功后，使用接口返回的 `task_id` 查询结果，task\_id 有效期为 24 小时。**请勿重复创建任务**，轮询获取即可。

<table><tbody><tr><td><a id="kl123a0h4reqp"></a><h4>请求参数</h4><a id="kl142a0h5hdr1"></a><h5>请求头（Headers）</h5><p><strong>Content-Type</strong><code>string</code><strong>（必选）</strong></p><p>请求内容类型。此参数必须设置为<code>application/json</code>。</p><p><strong>Authorization</strong><code>string</code><strong>（必选）</strong></p><p>请求身份认证。接口使用阿里云百炼API Key进行身份认证。示例值：Bearer sk-xxxx。</p><p><strong>X-DashScope-Async</strong><code>string</code><strong>（必选）</strong></p><p>异步处理配置参数。HTTP请求只支持异步，<strong>必须设置为</strong><code>enable</code>。</p><div><div><p><strong>重要</strong>缺少此请求头将报错：“current user api does not support synchronous calls”。</p></div></div><a id="kl154a0h5body"></a><h5>请求体（Request Body）</h5><p><strong>model</strong> <code>string</code> <strong>（必选）</strong></p><p>模型名称。</p><p>可选值：</p><ul><li><code>kling/kling-v4.5-preview-video-generation</code></li><li><code>kling/kling-v4-flash-video-generation</code></li><li><code>kling/kling-v4-flash-omni-reference-video-generation</code></li><li><code>kling/kling-v4-video-generation</code></li><li><code>kling/kling-v4-omni-reference-video-generation</code></li><li><code>kling/kling-v3-turbo-video-generation</code></li><li><code>kling/kling-v3-video-generation</code></li><li><code>kling/kling-v3-omni-video-generation</code></li></ul><p><strong>input</strong> <code>object</code> <strong>（必选）</strong></p><p>输入的基本信息，如提示词、媒体素材等。</p><a id="accordion-属性"></a><section><p>属性</p><div><p><strong>prompt</strong> <code>string</code> （条件必填）</p><p>描述视频中的主体、场景、动作和镜头。</p><a id="accordion-kling-4-5-preview"></a><section><p>Kling 4.5 Preview</p><div><ul><li><strong>填写条件</strong>：文生视频时必填，图生视频时可选。样片转正片时不可传。</li><li><strong>长度限制</strong>：纯英文最多 52,000 个字符，纯非英文最多 22,000 个字符。混合输入须满足英文字符数 ÷ 52,000 + 非英文字符数 ÷ 22,000 ≤ 1。</li><li><strong>写法</strong>：将画面要求、负向描述和分镜要求直接写入 <code>prompt</code>。</li></ul></div></section><a id="accordion-kling-4-0-flash"></a><section><p>Kling 4.0 Flash</p><div><ul><li><code>kling/kling-v4-flash-video-generation</code>：文生视频时必填，传入首帧时可选。</li><li><code>kling/kling-v4-flash-omni-reference-video-generation</code>：必填。</li><li><strong>长度限制</strong>：纯英文最多 26,000 个字符，纯非英文最多 11,000 个字符。混合输入须满足英文字符数 ÷ 26,000 + 非英文字符数 ÷ 11,000 ≤ 1。</li><li><strong>写法</strong>：将负向描述和分镜要求直接写入 <code>prompt</code>。全能参考模型可用 <code>&lt;&lt;&lt;image_1&gt;&gt;&gt;</code>、<code>&lt;&lt;&lt;video_1&gt;&gt;&gt;</code> 和 <code>&lt;&lt;&lt;element_1&gt;&gt;&gt;</code> 引用素材。图片和视频按各自在 <code>media</code> 中的顺序分别编号，主体按 <code>element_list</code> 的顺序编号。不支持音色标记。</li></ul></div></section><a id="accordion-kling-4-0"></a><section><p>Kling 4.0</p><div><ul><li><code>kling/kling-v4-video-generation</code>：文生视频时必填，传入帧图时可选。</li><li><code>kling/kling-v4-omni-reference-video-generation</code>：必填。</li><li><strong>长度限制</strong>：纯英文最多 26,000 个字符，纯非英文最多 11,000 个字符。混合输入须满足英文字符数 ÷ 26,000 + 非英文字符数 ÷ 11,000 ≤ 1。</li><li><strong>写法</strong>：将负向描述和分镜要求直接写入 <code>prompt</code>。全能参考模型可用 <code>&lt;&lt;&lt;image_1&gt;&gt;&gt;</code>、<code>&lt;&lt;&lt;video_1&gt;&gt;&gt;</code> 和 <code>&lt;&lt;&lt;element_1&gt;&gt;&gt;</code> 引用素材。图片和视频按各自在 <code>media</code> 中的顺序分别编号，主体按 <code>element_list</code> 的顺序编号。还可用 <code>&lt;&lt;&lt;voice_1&gt;&gt;&gt;</code> 按 <code>voice_list</code> 顺序引用音色。</li></ul></div></section><a id="accordion-kling-3-0"></a><section><p>Kling 3.0</p><div><ul><li><strong>填写条件</strong>：智能分镜（<code>shot_type=intelligence</code>）时必填。自定义分镜（<code>shot_type=customize</code>）时，<code>prompt</code> 不生效，请在 <code>multi_prompt</code> 中分别填写各段提示词。</li><li><strong>长度限制</strong>：支持中英文，每个汉字或字母计一个字符。超过 2,500 个字符会报错。</li><li><strong>素材引用</strong>：<code>kling/kling-v3-omni-video-generation</code> 参考生视频时，可用 <code>&lt;&lt;&lt;element_1&gt;&gt;&gt;</code>、<code>&lt;&lt;&lt;image_1&gt;&gt;&gt;</code> 和 <code>&lt;&lt;&lt;video_1&gt;&gt;&gt;</code> 引用主体、图片和视频。图片和视频按 <code>media</code> 数组顺序编号。例如，<code>一只&lt;&lt;&lt;element_1&gt;&gt;&gt;在月光下奔跑</code>。</li></ul></div></section><p><strong>negative_prompt</strong> <code>string</code> （可选）</p><ul><li><strong>4.5 Preview、4.0 Flash、4.0 和 3.0 Turbo</strong>：此参数不生效。请将不希望出现的内容写入 <code>prompt</code>。</li><li><strong>3.0 和 3.0 Omni</strong>：可单独描述不希望出现的内容，最多 2,500 个字符。</li></ul><p><strong>draft_id</strong> <code>string</code> （可选，仅适用于 4.5 Preview）</p><p>传入 480P 样片生成成功后返回的 <code>output.id</code>，即可生成 1080P 正片。请使用当前账号的样片 ID，不要传入任务 ID（<code>output.task_id</code>）。同一样片在 14 天有效期内可多次转正片。</p><p>转正片时，不能传入 <code>input.prompt</code>、<code>input.media</code>、<code>parameters.duration</code> 或 <code>parameters.aspect_ratio</code>，这些设置沿用样片。可省略整个 <code>parameters</code>。如指定 <code>resolution</code>，只能传 <code>1080p</code>。水印由本次请求的 <code>watermark</code> 控制，默认关闭。样片不存在、无权访问、尚未成功、已过期或传入不允许的参数时，返回 <code>InvalidParameter</code>。</p><p><strong>media</strong> <code>array</code> （可选）</p><p>文生视频任务无需填写此参数。</p><p>媒体素材列表，用于指定图像或视频素材。</p><p>不同模型支持的媒体素材搭配不一样：</p><a id="accordion-素材组合规则"></a><section><p>素材组合规则</p><div><a id="accordion-kling-kling-v4-5-preview-video-generation"></a><section><p>kling/kling-v4.5-preview-video-generation</p><div><p>文生视频和样片转正片时不传 <code>media</code>。图生视频可传一张首帧，或各一张首帧和尾帧。不支持单独传入尾帧、中间帧、参考图或视频。</p></div></section><a id="accordion-kling-kling-v4-flash-video-generation"></a><section><p>kling/kling-v4-flash-video-generation</p><div><p>不传 <code>media</code> 时为文生视频。图生视频仅支持一张首帧图片，不支持尾帧、中间帧、参考素材或主体。</p></div></section><a id="accordion-kling-kling-v4-flash-omni-reference-video-generation"></a><section><p>kling/kling-v4-flash-omni-reference-video-generation</p><div><p>可单独传入尾帧，也可将待编辑视频与首尾帧、特征参考视频组合使用。不支持中间帧。</p><ul><li>首帧、尾帧和参考图合计最多 10 张，首帧和尾帧各最多 1 张。</li><li>特征参考视频和待编辑视频合计最多 5 个，其中待编辑视频最多 1 个。</li><li>主体最多 7 个，其中视频角色主体最多 3 个。视频角色主体与输入视频合计最多 5 个。</li><li>图片、视频和主体合计最多 15 个。</li></ul></div></section><a id="accordion-kling-kling-v4-video-generation"></a><section><p>kling/kling-v4-video-generation</p><div><p>支持 <code>first_frame</code>、<code>middle_frame</code>、<code>last_frame</code> 任意组合，也可不传 <code>media</code> 进行文生视频；可仅传尾帧或中间帧。首帧和尾帧各最多1张，帧图总数不超过10张。不支持 <code>refer</code>、<code>feature</code>、<code>base</code> 或 <code>element_list</code>。</p></div></section><a id="accordion-kling-kling-v4-omni-reference-video-generation"></a><section><p>kling/kling-v4-omni-reference-video-generation</p><div><p>支持帧图、参考图（<code>refer</code>）、特征参考视频（<code>feature</code>）、待编辑视频（<code>base</code>）及主体；3.0 的素材互斥限制不适用于此模型，尾帧无需与首帧同时传入，<code>base</code> 可与帧图和 <code>feature</code> 组合。</p><ul><li>图片（首帧、中间帧、尾帧和参考图）合计不超过10张，首帧和尾帧各最多1张。</li><li>视频（<code>feature</code> 和 <code>base</code>）合计不超过5个，<code>base</code> 最多1个；视频角色主体与参考视频合计不超过5个。</li><li>主体最多7个，其中视频角色主体最多3个；音色最多3个，已绑定音色的主体不占音色数量。</li><li>图片、视频、主体、音色合计不超过15个。素材规格见下文 <code>url</code> 参数。</li></ul></div></section><a id="accordion-kling-kling-v3-turbo-video-generation"></a><section><p>kling/kling-v3-turbo-video-generation</p><div><p>仅支持以下媒体素材组合，非法组合将报错。</p><ul><li><p><strong>图生视频-基于首帧</strong>：<code>first_frame</code>。</p><ul><li>数量限制：首帧恰好1张。不支持<code>last_frame</code>。</li></ul></li></ul></div></section><a id="accordion-kling-kling-v3-video-generation"></a><section><p>kling/kling-v3-video-generation</p><div><p>仅支持以下媒体素材组合，非法组合将报错。</p><ul><li><p><strong>图生视频-基于首帧</strong>：<code>first_frame</code>。</p><ul><li>数量限制：首帧1张。</li></ul></li><li><p><strong>图生视频-基于首尾帧</strong>：<code>first_frame+last_frame</code>。</p><ul><li>数量限制：首帧1张，尾帧1张。</li></ul></li></ul></div></section><a id="accordion-kling-kling-v3-omni-video-generation"></a><section><p>kling/kling-v3-omni-video-generation</p><div><p>仅支持以下媒体素材组合，非法组合将报错。</p><ul><li><p><strong>图生视频-基于首帧</strong>：<code>first_frame</code>。</p><ul><li>图像数量：首帧1张。</li></ul></li><li><p><strong>图生视频-基于首尾帧</strong>：<code>first_frame+last_frame</code>。</p><ul><li>图像数量：首帧1张，尾帧1张。</li></ul></li><li><p><strong>参考生视频</strong>：支持以下 <code>media</code> 组合。</p><ul><li>仅传入 <code>feature</code> 时：必须传入1个视频。</li><li>仅传入 <code>refer</code> 时：参考图片与多图主体数量（<code>element_list</code> 的数组长度）之和不得超过7。</li><li>传入 <code>feature+refer</code> 时：必须传入1个视频，且参考图片与多图主体数量（<code>element_list</code> 的数组长度）之和不得超过4。</li><li>传入 <code>feature+first_frame</code> 时：必须传入1个视频和1张首帧。</li></ul></li><li><p><strong>视频编辑</strong>：支持以下 <code>media</code> 组合。</p><ul><li>仅传入 <code>base</code> 时：必须传入1个视频。</li><li>传入 <code>base+refer</code> 时：必须传入1个视频，且参考图片与多图主体数量（<code>element_list</code> 的数组长度）之和不得超过4。</li></ul></li></ul></div></section></div></section><a id="accordion-属性-2"></a><section><p>属性</p><div><p><strong>type</strong> <code>string</code> <strong>（必选）</strong></p><p>媒体素材类型。可选值与所选模型有关：</p><a id="accordion-kling-kling-v4-5-preview-video-generation-2"></a><section><p>kling/kling-v4.5-preview-video-generation</p><div><p>仅支持 <code>first_frame</code>（首帧）和 <code>last_frame</code>（尾帧），各最多一张。传入尾帧时必须同时传入首帧。</p></div></section><a id="accordion-kling-kling-v4-flash-video-generation-2"></a><section><p>kling/kling-v4-flash-video-generation</p><div><p>仅支持 <code>first_frame</code>（首帧图片）。</p></div></section><a id="accordion-kling-kling-v4-flash-omni-reference-video-generation-2"></a><section><p>kling/kling-v4-flash-omni-reference-video-generation</p><div><p>支持 <code>first_frame</code>（首帧）、<code>last_frame</code>（尾帧）、<code>refer</code>（参考图）、<code>feature</code>（特征参考视频）和 <code>base</code>（待编辑视频）。</p></div></section><a id="accordion-kling-kling-v4-video-generation-2"></a><section><p>kling/kling-v4-video-generation</p><div><ul><li><code>first_frame</code>：首帧图片。</li><li><code>middle_frame</code>：中间帧图片，可传多张。</li><li><code>last_frame</code>：尾帧图片。</li></ul></div></section><a id="accordion-kling-kling-v4-omni-reference-video-generation-2"></a><section><p>kling/kling-v4-omni-reference-video-generation</p><div><ul><li><code>first_frame</code>、<code>middle_frame</code>、<code>last_frame</code>：首帧、中间帧和尾帧图片。</li><li><code>refer</code>：参考图片。</li><li><code>feature</code>：特征参考视频。</li><li><code>base</code>：待编辑视频。</li></ul></div></section><a id="accordion-kling-kling-v3-turbo-video-generation-2"></a><section><p>kling/kling-v3-turbo-video-generation</p><div><p>可选值：</p><ul><li><code>first_frame</code>：首帧图片。</li></ul><p>不支持<code>last_frame</code>。不同媒体素材之间的搭配限制，请参见 <code>media</code> 参数下的”素材组合规则”。</p></div></section><a id="accordion-kling-kling-v3-video-generation-2"></a><section><p>kling/kling-v3-video-generation</p><div><p>可选值：</p><ul><li><code>first_frame</code>：首帧图片。</li><li><code>last_frame</code>：尾帧图片。</li></ul><p>不同媒体素材之间的搭配限制，请参见 <code>media</code> 参数下的”素材组合规则”。</p></div></section><a id="accordion-kling-kling-v3-omni-video-generation-2"></a><section><p>kling/kling-v3-omni-video-generation</p><div><p>可选值：</p><ul><li><code>first_frame</code>：首帧图片。</li><li><code>last_frame</code>：尾帧图片。</li><li><code>refer</code>：参考图片。</li><li><code>base</code>：待编辑视频。</li><li><code>feature</code>：特征参考视频。</li></ul><p>不同媒体素材之间的搭配限制，请参见 <code>media</code> 参数下的“素材组合规则”。</p></div></section><p><strong>url</strong> <code>string</code> <strong>（必选）</strong></p><p>媒体素材URL。素材包括图像、视频。</p><a id="accordion-传入图像-type-first-frame-middle-frame-last-frame或refer"></a><section><p>传入图像（type=first_frame、middle_frame、last_frame或refer）</p><div><p>图像URL。</p><ul><li>支持 HTTP 或 HTTPS 协议。</li><li>示例值：<code>https://example.com/image.png</code>。</li></ul><p>4.5 Preview 和 4.0 系列的图像限制：</p><ul><li>格式：JPG、JPEG、PNG。</li><li>分辨率：宽和高均不小于300像素。</li><li>宽高比：2:5～5:2。</li><li>文件大小：不超过30MB。</li></ul><p>3.0 模型的图像限制：</p><ul><li>格式：JPEG、JPG、PNG（不支持透明通道）。</li><li>分辨率：宽和高的范围为[300, 8000]像素。</li><li>宽高比：1:2.5 ~ 2.5:1。</li><li>文件大小：不超过10MB。</li></ul></div></section><a id="accordion-传入视频-type-base或feature"></a><section><p>传入视频（type=base或feature）</p><div><p>视频文件的 URL。</p><ul><li>支持 HTTP 和 HTTPS 协议。</li><li>示例值：<code>https://example.com/video.mp4</code>。</li></ul><p>4.0 Flash 和 4.0 全能参考模型的视频限制（<code>feature</code>、<code>base</code>）：</p><ul><li>格式：MP4、MOV；单个文件不超过300MB。</li><li>单个视频和全部输入视频的总时长均须在以下范围内：4.0 Flash 为 3～20 秒，4.0 为 3～30 秒。视频角色主体的时长计入总时长。</li><li>宽和高均在700～4553像素之间，像素总面积不超过8294400；宽高比2:5～5:2，帧率24～60fps。</li></ul><p>3.0 Omni 模型的视频限制：</p><ul><li>格式：mp4、mov。</li><li>文件大小：不超过200MB。</li><li>时长：3～15.5s。</li><li>分辨率：宽和高的范围为[700, 4553]像素，像素总面积不超过8294400。</li><li>宽高比：0.4～2。</li><li>帧率：24～60fps。</li></ul></div></section><p><strong>keep_original_sound</strong> <code>string</code> （可选）</p><ul><li><strong>4.0 Flash 全能参考模型</strong>：省略此字段或传 <code>&quot;no&quot;</code>。传 <code>&quot;yes&quot;</code> 会返回 <code>InvalidParameter</code>。如需保留原声，请将 <code>parameters.keep_original_sound</code> 设为布尔值 <code>true</code>。</li><li><strong>4.0 全能参考模型</strong>：不支持保留原声。省略此字段或传 <code>&quot;no&quot;</code>，传 <code>&quot;yes&quot;</code> 会报错。</li><li><strong>3.0 Omni</strong>：仅在传入 <code>base</code> 或 <code>feature</code> 视频时生效。<code>&quot;no&quot;</code>（默认）不保留原声，<code>&quot;yes&quot;</code> 保留原声。</li></ul></div></section><p><strong>multi_shot</strong> <code>boolean</code> （可选）</p><ul><li><strong>4.5 Preview、4.0 Flash 和 4.0</strong>：默认智能分镜，忽略此参数。请在 <code>prompt</code> 中描述分镜。</li><li><strong>3.0 系列</strong>：<code>false</code>（默认）关闭多镜头，<code>true</code> 开启多镜头。使用特征参考视频（<code>feature</code>）时仅支持智能分镜（<code>shot_type=intelligence</code>）。视频编辑（<code>base</code>）不支持多镜头。</li></ul><p><strong>shot_type</strong> <code>string</code> （条件必填）</p><ul><li><strong>4.5 Preview、4.0 Flash 和 4.0</strong>：无需设置。传入 <code>customize</code> 会返回 <code>InvalidParameter</code>。</li><li><strong>3.0 系列</strong>：<code>multi_shot=true</code> 时必填。<ul><li><code>intelligence</code>：智能分镜，模型自动规划镜头。</li><li><code>customize</code>：自定义分镜，使用 <code>multi_prompt</code> 指定每段的提示词和时长。</li></ul></li></ul><p><strong>multi_prompt</strong> <code>array</code> （条件必填）</p><ul><li><strong>4.5 Preview、4.0 Flash 和 4.0</strong>：传入此参数会返回 <code>InvalidParameter</code>。</li><li><strong>3.0 系列</strong>：<code>shot_type=customize</code> 时必填，每个数组元素对应一个分镜片段。</li></ul><a id="accordion-属性-3"></a><section><p>属性</p><div><p><strong>index</strong> <code>integer</code> <strong>（必选）</strong></p><p>分镜片段索引，分镜数量为1～6个，索引从1开始。</p><p><strong>prompt</strong> <code>string</code> <strong>（必选）</strong></p><p>对应片段的提示词，支持中英文，不超过512个字符，超过自动截断。</p><p><strong>duration</strong> <code>integer</code> <strong>（必选）</strong></p><p>对应片段的时长，单位为秒。</p><p>取值为[1, <code>parameters.duration</code>]之间的整数。</p></div></section><p><strong>element_list</strong> <code>array</code> （可选）</p><p>视频中使用的主体列表。以下模型不支持主体，请省略此参数。4.5 Preview 传入非空列表会返回 <code>InvalidParameter</code>。</p><ul><li><code>kling/kling-v4.5-preview-video-generation</code></li><li><code>kling/kling-v4-flash-video-generation</code></li><li><code>kling/kling-v4-video-generation</code></li><li><code>kling/kling-v3-turbo-video-generation</code></li></ul><a id="accordion-属性-4"></a><section><p>属性</p><div><p><strong>element_id</strong> <code>integer</code> （条件必填）</p><p>传<code>element_list</code>时必填，表示主体ID。请在<a href="kling-object-ids.md#entity-library">可灵-官方主体库</a>获取主体ID。</p><p>4.0 Flash 全能参考模型可使用官方主体库中的主体 ID 或主体创建接口返回的主体 ID。已绑定音色的主体可直接使用。主体数量和素材总数限制见 <code>media</code>。</p><p>4.0 Omni 模型最多传7个主体，其中视频角色主体最多3个；视频角色主体与输入视频合计不超过5个，视频角色主体的时长计入视频总时长。图片、视频、主体、音色合计不超过15个。主体 ID 仅可来自官方主体库，不支持主体创建接口。</p><p>3.0 模型的主体个数限制（<code>element_list</code> 数组长度限制）：</p><ul><li>图生视频-基于首帧：最多支持3个主体。</li><li>图生视频-基于首尾帧：最多支持3个主体。</li><li>参考生视频（<code>type=refer</code>）：参考图片与多图主体数量之和不得超过7。</li><li>参考生视频（<code>type=feature+refer</code>）：参考图片与多图主体数量之和不得超过4。</li><li>视频输入场景（omni模型）：支持视频类型主体，最多1个。引用视频类型主体后，不可再传参考图/图片类型主体。</li></ul></div></section><p><strong>voice_list</strong> <code>array</code> （可选，适用于4.0模型）</p><p>4.5 Preview 和两个 4.0 Flash 模型均不支持非空的 <code>voice_list</code>，传入会返回 <code>InvalidParameter</code>。</p><p>音色列表，最多3个；已绑定音色的主体不占此数量。每项的 <code>voice_id</code> 为必填音色 ID，仅可来自<a href="kling-object-ids.md#voice-library">官方音色库</a>，不支持音色定制接口。可在 <code>prompt</code> 中通过 <code>&lt;&lt;&lt;voice_1&gt;&gt;&gt;</code>、<code>&lt;&lt;&lt;voice_2&gt;&gt;&gt;</code> 等标记，按 <code>voice_list</code> 顺序引用音色。</p></div></section><p><strong>parameters</strong> <code>object</code> （可选）</p><p>视频生成参数。如设置生成模式、画面比例、视频时长、是否生成音频等。</p><a id="accordion-属性-5"></a><section><p>属性</p><div><p><strong>resolution</strong> <code>string</code> （可选，仅适用于 4.5 Preview）</p><p>选择输出清晰度。</p><ul><li><code>1080p</code>（默认）：生成正片。</li><li><code>480p</code>：生成样片。样片转正片时不可传此值。</li></ul><p><strong>dynamic_range</strong> <code>string</code> （可选）</p><p>4.5 Preview 仅支持 <code>sdr</code>，可省略。传入 <code>hdr</code> 会返回 <code>InvalidParameter</code>。</p><p><strong>mode</strong> <code>string</code> （可选）</p><ul><li><strong>4.5 Preview</strong>：使用 <code>resolution</code> 指定清晰度，请省略 <code>mode</code>。传入 <code>pro</code> 不影响请求，传入 <code>std</code> 或 <code>4k</code> 会返回 <code>InvalidParameter</code>。</li><li><strong>4.0 Flash</strong>：仅支持 <code>std</code>（默认，720P）。传入 <code>pro</code> 或 <code>4k</code> 会报错。</li><li><strong>4.0</strong>：支持 <code>std</code>（标准模式，720P）、<code>pro</code>（默认，专业模式，1080P）和 <code>4k</code>（4K）。</li><li><strong>3.0 系列</strong>：默认 <code>pro</code>（1080P），也可选 <code>std</code>（720P）。除 3.0 Turbo 外，其他 3.0 模型还支持 <code>4k</code>（4K）。</li></ul><p><strong>aspect_ratio</strong> <code>string</code> （条件必填）</p><p><strong>4.5 Preview</strong></p><p>文生视频支持 <code>21:9</code>、<code>16:9</code>、<code>9:16</code>、<code>1:1</code>、<code>4:3</code> 和 <code>3:4</code>。不传时先按提示词指定的比例生成，未指定则使用 <code>16:9</code>。图生视频忽略该参数，比例跟随首帧。样片转正片时不可传。</p><p><strong>4.0 Flash 和 4.0</strong></p><p>4.0 系列模型可选 <code>21:9</code>、<code>16:9</code>、<code>9:16</code>、<code>1:1</code>：</p><ul><li><code>kling/kling-v4-flash-video-generation</code>：文生视频时，未指定比例则按提示词生成，提示词未指定时使用 <code>16:9</code>。传入首帧时忽略此参数，沿用首帧比例。</li><li><code>kling/kling-v4-flash-omni-reference-video-generation</code>：可显式指定比例。不传时依次采用提示词指定的比例、待编辑视频、首帧、尾帧、唯一一段特征参考视频的比例。均不适用时使用 <code>16:9</code>。</li><li><code>kling/kling-v4-video-generation</code>：文生视频时生效；不传则先按提示词中的比例描述生成，未指明时使用 <code>16:9</code>。传入帧图时此参数不生效，比例依次跟随首帧、中间帧首张、尾帧。</li><li><code>kling/kling-v4-omni-reference-video-generation</code>：可显式指定；不传则先按提示词中的比例描述，未指明时依次跟随待编辑视频、首帧、中间帧首张、尾帧，均无时使用 <code>16:9</code>。</li></ul><p><strong>3.0</strong></p><p>3.0 模型的可选值：</p><ul><li><code>16:9</code>：默认值。</li><li><code>9:16</code></li><li><code>1:1</code></li></ul><p>3.0 模型的以下场景必须填写：</p><ul><li>文生视频：必须设置。</li><li>参考生视频（<code>type=feature</code>、<code>type=feature+refer</code>、<code>type=refer</code>）：必须设置。</li></ul><a id="accordion-3-0-模型其他场景无需设置"></a><section><p>3.0 模型其他场景无需设置</p><div><ul><li>图生视频-基于首帧：以首帧的宽高比为基准，无需填写。</li><li>图生视频-基于首尾帧：以首帧的宽高比为基准，无需填写。</li><li>参考生视频（<code>type=feature+first_frame</code>）：以首帧的宽高比为基准，无需填写。</li><li>视频编辑：以输入视频的宽高比为基准，无需填写。</li></ul></div></section><p><strong>duration</strong> <code>integer</code> （可选）</p><p>生成视频的时长，单位为秒。请填写整数，例如 <code>5</code>。</p><ul><li><strong>4.5 Preview</strong>：3～45 秒。未传时按提示词指定的时长生成，提示词未指定时默认 30 秒。建议明确指定时长。样片转正片时不可传。</li><li><strong>4.0 Flash</strong>：3～20 秒。</li><li><strong>4.0</strong>：3～30 秒。</li><li><strong>3.0 系列</strong>：3～15 秒，默认 5 秒。3.0 Omni 传入视频时有以下例外。<ul><li><code>type=feature</code>：3～10 秒，默认 5 秒。</li><li><code>type=base</code>：此参数不生效。输出时长跟随输入视频，按输入视频时长四舍五入取整计费。</li></ul></li></ul><p>4.0 Flash 和 4.0 未传 <code>duration</code> 时，优先使用提示词指定的时长。若提示词未指定，全能参考模型有待编辑视频时沿用该视频时长，其他情况默认 10 秒。</p><div><div><p><strong>重要</strong>4.5 Preview 按实际输出时长计费。4.0 Flash 和 4.0 无视频输入时按输出时长计费，有视频输入时的计费时长为 max（输入视频总时长，输出视频时长）+ 输出视频时长。3.0 系列除上述视频编辑场景外，按输出时长计费。详情请参见<a href="../../../model-user-guide/test-1/model-pricing.md#9cb8313752li4">模型价格</a>。</p></div></div><p><strong>audio</strong> <code>boolean</code> （可选）</p><ul><li><strong>4.5 Preview</strong>：固定生成有声视频，忽略 <code>audio</code>。设置 <code>parameters.keep_original_sound=true</code> 会返回 <code>InvalidParameter</code>。</li><li><strong>4.0 Flash</strong>：默认生成音频，忽略 <code>audio</code>。全能参考模型可通过下方的 <code>keep_original_sound</code> 保留原声。</li><li><strong>4.0 和 3.0 Turbo</strong>：固定生成有声视频，忽略 <code>audio</code>。</li><li><strong>3.0 和 3.0 Omni</strong>：<code>false</code>（默认）生成无声视频，<code>true</code> 根据视频内容生成背景音乐或音效。3.0 Omni 传入 <code>base</code> 或 <code>feature</code> 视频时只能设置为 <code>false</code>。是否生成音频会影响费用，详情请参见<a href="https://bailian.console.aliyun.com/cn-beijing/model/market">百炼控制台</a>。</li></ul><p><strong>keep_original_sound</strong> <code>boolean</code> （可选）</p><p>仅 <code>kling/kling-v4-flash-omni-reference-video-generation</code> 支持。默认值为 <code>false</code>，由模型生成音频。设为 <code>true</code> 时不生成新音频，优先保留待编辑视频（<code>base</code>）的原声。未传入 <code>base</code> 时，保留第一段特征参考视频（<code>feature</code>）的原声。若两种视频均未传入，或使用 <code>kling/kling-v4-flash-video-generation</code> 并将此参数设为 <code>true</code>，则返回 <code>InvalidParameter</code>。</p><p><strong>watermark</strong> <code>boolean</code> （可选）</p><p>是否同时生成含水印的视频。3.0 模型的水印位于视频右下角，文案固定为”可灵AI”。4.5 Preview、4.0 系列和 3.0 模型设置为 <code>true</code> 时，响应中均额外返回 <code>watermark_video_url</code> 字段。</p><ul><li><code>false</code>：默认值，不生成含水印的视频。</li><li><code>true</code>：同时生成含水印的视频。</li></ul></div></section></td><td><a id="sec-tabs"></a><section><a id="kling-4-5-preview-生成样片"></a><section><a id="kling-4-5-preview-生成样片-h4"></a><h4>Kling 4.5 Preview 生成样片</h4><p>本示例将 <code>resolution</code> 设为 <code>480p</code>，生成样片。任务成功后，保存查询结果中的 <code>output.id</code>，用于转正片。</p><p>如需直接生成 1080P 正片，将 <code>resolution</code> 设为 <code>1080p</code> 或省略该参数即可。</p><a id="code-block"></a><pre class="language-bash"><code># 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID。
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;kling/kling-v4.5-preview-video-generation&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;清晨的阳光照亮山谷，镜头缓慢掠过松林，远处传来鸟鸣。&quot;
    },
    &quot;parameters&quot;: {
        &quot;resolution&quot;: &quot;480p&quot;,
        &quot;duration&quot;: 10
    }
}'
</code></pre></section><a id="kling-4-5-preview-样片转正片"></a><section><a id="kling-4-5-preview-样片转正片-h4"></a><h4>Kling 4.5 Preview 样片转正片</h4><p>支持模型：<code>kling/kling-v4.5-preview-video-generation</code></p><p>将 <code>draft-xxxxxxxx</code> 替换为样片生成成功后返回的 <code>output.id</code>。提交后，使用新的 <code>output.task_id</code> 查询 1080P 正片。</p><a id="code-block-2"></a><pre class="language-bash"><code># 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID。
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;kling/kling-v4.5-preview-video-generation&quot;,
    &quot;input&quot;: {
        &quot;draft_id&quot;: &quot;draft-xxxxxxxx&quot;
    }
}'
</code></pre></section><a id="文生视频"></a><section><a id="文生视频-h4"></a><h4>文生视频</h4><p>支持模型：4.0 Flash、4.0 和 3.0 系列的全部模型。</p><a id="code-block-3"></a><pre class="language-bash"><code># 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID。
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;kling/kling-v4-flash-video-generation&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;一只小猫在月光下奔跑&quot;
    },
    &quot;parameters&quot;: {
        &quot;mode&quot;: &quot;std&quot;,
        &quot;aspect_ratio&quot;: &quot;16:9&quot;,
        &quot;duration&quot;: 5,
        &quot;watermark&quot;: true
    }
}'
</code></pre></section><a id="图生视频"></a><section><a id="图生视频-h4"></a><h4>图生视频</h4><p>支持模型：4.0 Flash、4.0 和 3.0 系列的全部模型。</p><p>以下示例使用首尾帧。仅使用首帧时，删除 <code>last_frame</code> 对象。请替换图片 URL。</p><p><code>kling/kling-v4-flash-video-generation</code> 和 <code>kling/kling-v3-turbo-video-generation</code> 仅支持首帧，其他模型支持首尾帧。</p><a id="code-block-4"></a><pre class="language-bash"><code># 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID。
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;kling/kling-v4-flash-omni-reference-video-generation&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;镜头从近景缓慢拉远，人物站在海边看向远处，头发被海风吹动，海浪声渐强&quot;,
        &quot;media&quot;: [
            {&quot;type&quot;: &quot;first_frame&quot;, &quot;url&quot;: &quot;https://example.com/first.jpeg&quot;},
            {&quot;type&quot;: &quot;last_frame&quot;, &quot;url&quot;: &quot;https://example.com/last.jpeg&quot;}
        ]
    },
    &quot;parameters&quot;: {
        &quot;mode&quot;: &quot;std&quot;,
        &quot;duration&quot;: 10,
        &quot;watermark&quot;: false
    }
}'
</code></pre></section><a id="参考生视频"></a><section><a id="参考生视频-h4"></a><h4>参考生视频</h4><p>支持以下模型，示例使用第一个模型。</p><ul><li><code>kling/kling-v4-flash-omni-reference-video-generation</code></li><li><code>kling/kling-v4-omni-reference-video-generation</code></li><li><code>kling/kling-v3-omni-video-generation</code></li></ul><p>请替换视频 URL 和<a href="kling-object-ids.md">主体 ID</a>。</p><a id="code-block-5"></a><pre class="language-bash"><code># 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID。
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;kling/kling-v4-flash-omni-reference-video-generation&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;让&lt;&lt;&lt;element_1&gt;&gt;&gt;模仿&lt;&lt;&lt;video_1&gt;&gt;&gt;中的动作，从画面左侧走向镜头，整体保持电影感夜景氛围&quot;,
        &quot;media&quot;: [
            {&quot;type&quot;: &quot;feature&quot;, &quot;url&quot;: &quot;https://example.com/reference.mp4&quot;}
        ],
        &quot;element_list&quot;: [
            {&quot;element_id&quot;: 148}
        ]
    },
    &quot;parameters&quot;: {
        &quot;mode&quot;: &quot;std&quot;,
        &quot;duration&quot;: 10,
        &quot;aspect_ratio&quot;: &quot;16:9&quot;,
        &quot;watermark&quot;: false
    }
}'
</code></pre></section><a id="视频编辑"></a><section><a id="视频编辑-h4"></a><h4>视频编辑</h4><p>支持以下模型，示例使用第一个模型。</p><ul><li><code>kling/kling-v4-flash-omni-reference-video-generation</code>：设置 <code>parameters.keep_original_sound=true</code> 保留原声。</li><li><code>kling/kling-v4-omni-reference-video-generation</code>：不支持保留原声，请省略 <code>parameters.keep_original_sound</code>。</li><li><code>kling/kling-v3-omni-video-generation</code>：如需保留原声，在 <code>input.media</code> 的视频对象中设置 <code>keep_original_sound=&quot;yes&quot;</code>，并设置 <code>parameters.audio=false</code>。请省略 <code>parameters.keep_original_sound</code>。</li></ul><p>请替换示例中的视频 URL。</p><a id="code-block-6"></a><pre class="language-bash"><code># 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID。
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;kling/kling-v4-flash-omni-reference-video-generation&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;将&lt;&lt;&lt;video_1&gt;&gt;&gt;中的天空改为晴朗的蓝天，保持人物和镜头运动不变。&quot;,
        &quot;media&quot;: [
            {
                &quot;type&quot;: &quot;base&quot;,
                &quot;url&quot;: &quot;https://example.com/input.mp4&quot;
            }
        ]
    },
    &quot;parameters&quot;: {
        &quot;mode&quot;: &quot;std&quot;,
        &quot;keep_original_sound&quot;: true
    }
}'
</code></pre></section><a id="自定义分镜"></a><section><a id="自定义分镜-h4"></a><h4>自定义分镜</h4><p>支持模型：3.0 Turbo、3.0、3.0 Omni。</p><a id="code-block-7"></a><pre class="language-bash"><code># 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID。
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;model&quot;: &quot;kling/kling-v3-video-generation&quot;,
    &quot;input&quot;: {
        &quot;prompt&quot;: &quot;&quot;,
        &quot;multi_shot&quot;: true,
        &quot;shot_type&quot;: &quot;customize&quot;,
        &quot;multi_prompt&quot;: [
            {
                &quot;index&quot;: 1,
                &quot;prompt&quot;: &quot;雾岭镇比地图上更小，山雾像棉絮一样堵在街口。邮局背后果然有三棵槐树，第三棵树根旁的泥土被人动过。&quot;,
                &quot;duration&quot;: 5
            },
            {
                &quot;index&quot;: 2,
                &quot;prompt&quot;: &quot;林澈蹲下挖出一个铁盒，里面除了一把生锈的钥匙，还有一盘老旧的录音带。录音机是邮局借的，按下播放键时，父亲的声音从沙沙杂音里爬出来：“如果你听到这段话，说明你已经走到我走过的路上了。&quot;,
                &quot;duration&quot;: 5
            }
        ],
        &quot;media&quot;: [],
        &quot;element_list&quot;: []
    },
    &quot;parameters&quot;: {
        &quot;mode&quot;: &quot;pro&quot;,
        &quot;duration&quot;: 10,
        &quot;audio&quot;: true,
        &quot;aspect_ratio&quot;: &quot;9:16&quot;,
        &quot;watermark&quot;: true
    }
}'
</code></pre></section></section></td></tr></tbody></table>

<table><tbody><tr><td><a id="kl365a0h4rsp1"></a><a id="kl361a0sersp1"></a><h4>响应参数</h4><p><strong>output</strong> <code>object</code></p><p>任务输出信息。</p><a id="accordion-属性-6"></a><section><p>属性</p><div><p><strong>task_id</strong> <code>string</code></p><p>任务ID。查询有效期24小时。</p><p><strong>task_status</strong> <code>string</code></p><p>任务状态。</p><a id="accordion-枚举值"></a><section><p>枚举值</p><div><ul><li>PENDING：任务排队中</li><li>RUNNING：任务处理中</li><li>SUCCEEDED：任务执行成功</li><li>FAILED：任务执行失败</li><li>CANCELED：任务已取消</li><li>UNKNOWN：任务不存在或状态未知</li></ul></div></section></div></section><p><strong>request_id</strong><code>string</code></p><p>请求唯一标识。可用于请求明细溯源和问题排查。</p><p><strong>code</strong><code>string</code></p><p>请求失败的错误码。请求成功时不会返回此参数，详情请参见<a href="../../preparations/error-code.md">错误码</a>。</p><p><strong>message</strong><code>string</code></p><p>请求失败的详细信息。请求成功时不会返回此参数，详情请参见<a href="../../preparations/error-code.md">错误码</a>。</p></td><td><a id="sec-tabs-2"></a><section><a id="成功响应"></a><section><a id="成功响应-h4"></a><h4>成功响应</h4><p>请保存 task_id，用于查询任务状态与结果。</p><a id="code-block-8"></a><pre class="language-json"><code>{
    &quot;output&quot;: {
        &quot;task_status&quot;: &quot;PENDING&quot;,
        &quot;task_id&quot;: &quot;0385dc79-5ff8-4d82-bcb6-xxxxxx&quot;
    },
    &quot;request_id&quot;: &quot;4909100c-7b5a-9f92-bfe5-xxxxxx&quot;
}
</code></pre></section><a id="异常响应"></a><section><a id="异常响应-h4"></a><h4>异常响应</h4><p>创建任务失败，请参见<a href="../../preparations/error-code.md">错误码</a>进行解决。</p><a id="code-block-9"></a><pre class="language-json"><code>{
    &quot;code&quot;: &quot;InvalidApiKey&quot;,
    &quot;message&quot;: &quot;No API-key provided.&quot;,
    &quot;request_id&quot;: &quot;7438d53d-6eb8-4596-8835-xxxxxx&quot;
}
</code></pre></section></section></td></tr></tbody></table>

<a id="步骤2-根据任务id查询结果"></a>

<a id="kl401a0h3stp2"></a>

<a id="kl400a0step2"></a>

### 步骤2：根据任务ID查询结果

**北京地域**：`GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}`

> **说明**
>
> -   **轮询建议**：视频生成过程约需数分钟，建议采用**轮询**机制，并设置合理的查询间隔（如 15 秒）来获取结果。
> -   **任务状态流转**：PENDING（排队中）→ RUNNING（处理中）→ SUCCEEDED（成功）/ FAILED（失败）。
> -   **task\_id 有效期**：**24小时**，超时后将无法查询结果，接口将返回任务状态为`UNKNOWN`。
> -   **RPS 限制**：查询接口默认RPS为20。如需更高频查询或事件通知，建议[配置异步任务回调](../../more-about-models/async-task-api.md)。
> -   **更多操作**：如需批量查询、取消任务等操作，请参见[管理异步任务](../../more-about-models/manage-asynchronous-tasks.md)。

<table><tbody><tr><td><a id="kl424a0h4qr01"></a><a id="kl420a0secqry"></a><h4>请求参数</h4><a id="kl434a0h5qr01"></a><h5>请求头（Headers）</h5><p><strong>Authorization</strong><code>string</code><strong>（必选）</strong></p><p>请求身份认证。接口使用阿里云百炼API Key进行身份认证。示例值：Bearer sk-xxxx。</p><a id="kl440a0h5qr02"></a><h5>URL路径参数（Path parameters）</h5><p><strong>task_id</strong> <code>string</code><strong>（必选）</strong></p><p>任务ID。</p></td><td><a id="sec-tabs-3"></a><section><a id="查询任务结果"></a><section><a id="查询任务结果-h4"></a><h4>查询任务结果</h4><p>将<code>{task_id}</code>完整替换为上一步接口返回的<code>task_id</code>的值。<code>task_id</code>查询有效期为24小时，并请将<code>{WorkspaceId}</code>替换为真实的<a href="../../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain">业务空间ID</a>。</p><a id="code-block-10"></a><pre class="language-bash"><code>curl -X GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id} \
--header &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot;
</code></pre></section></section></td></tr></tbody></table>

<table><tbody><tr><td><a id="kl448a0h4qrs1"></a><a id="kl444a0seqrsp"></a><h4>响应参数</h4><p><strong>output</strong><code>object</code></p><p>任务输出信息。</p><a id="accordion-属性-7"></a><section><p>属性</p><div><p><strong>task_id</strong> <code>string</code></p><p>任务ID。查询有效期24小时。</p><p><strong>task_status</strong> <code>string</code></p><p>任务状态。</p><a id="accordion-枚举值-2"></a><section><p>枚举值</p><div><ul><li>PENDING：任务排队中</li><li>RUNNING：任务处理中</li><li>SUCCEEDED：任务执行成功</li><li>FAILED：任务执行失败</li><li>CANCELED：任务已取消</li><li>UNKNOWN：任务不存在或状态未知</li></ul></div></section><strong>轮询过程中的状态流转：</strong><ul><li>PENDING（排队中） → RUNNING（处理中）→ SUCCEEDED（成功）/ FAILED（失败）。</li><li>初次查询状态通常为 PENDING（排队中）或 RUNNING（处理中）。</li><li>当状态变为 SUCCEEDED 时，响应中将包含生成的视频URL。</li><li>若状态为 FAILED，请检查错误信息并重试。</li><li>若状态为 CANCELED，表示任务已取消，如需继续请重新提交任务。</li><li>若状态为 UNKNOWN，表示任务不存在或状态未知，可能在 task_id 不存在或超过 24 小时有效期后出现。</li></ul><p><strong>submit_time</strong> <code>string</code></p><p>任务提交时间。格式为 YYYY-MM-DD HH:mm:ss.SSS。</p><p><strong>scheduled_time</strong> <code>string</code></p><p>任务执行时间。格式为 YYYY-MM-DD HH:mm:ss.SSS。</p><p><strong>end_time</strong> <code>string</code></p><p>任务完成时间。格式为 YYYY-MM-DD HH:mm:ss.SSS。</p><p><strong>id</strong> <code>string</code></p><p>仅 4.5 Preview 的 480P 样片任务成功时返回。将此值传给 <code>input.draft_id</code> 可转为正片。1080P 正片不返回此字段。</p><p><strong>video_url</strong><code>string</code></p><p>视频URL。仅在 task_status 为 SUCCEEDED 时返回。</p><p>视频格式为MP4（H.264 编码）。视频链接有效期30天，但不建议将其作为长期存储依赖，请及时下载。</p><p><strong>watermark_video_url</strong><code>string</code></p><p>带水印的视频URL，仅在 task_status 为 SUCCEEDED 且启用水印时返回。</p><p>视频格式为MP4（H.264 编码）。视频链接有效期30天，但不建议将其作为长期存储依赖，请及时下载。</p><p><strong>orig_prompt</strong> <code>string</code></p><p>原始输入的prompt，对应请求参数<code>prompt</code>。</p><p><strong>code</strong><code>string</code></p><p>请求失败的错误码。请求成功时不会返回此参数，详情请参见<a href="../../preparations/error-code.md">错误码</a>。</p><p><strong>message</strong><code>string</code></p><p>请求失败的详细信息。请求成功时不会返回此参数，详情请参见<a href="../../preparations/error-code.md">错误码</a>。</p></div></section><p><strong>usage</strong> <code>object</code></p><p>输出信息统计，只对成功的结果计数。</p><a id="accordion-属性-8"></a><section><p>属性</p><div><p><strong>duration</strong> <code>number</code></p><p>计费时长（秒）。</p><ul><li><strong>4.5 Preview</strong>：等于输出视频时长，保留两位小数。样片转正片时按正片时长计费。</li><li><strong>4.0 Flash 和 4.0</strong>：无视频输入时等于输出视频时长。有视频输入时为 max（输入视频总时长，输出视频时长）+ 输出视频时长。4.0 Flash 保留两位小数。</li><li><strong>3.0 系列</strong>：通常等于输出视频时长。3.0 Omni 编辑视频（<code>base</code>）时，按输入视频时长四舍五入取整。</li></ul><p><strong>input_video_duration</strong> <code>number</code></p><p>输入视频总时长（秒），保留两位小数。4.5 Preview 固定为 <code>0.00</code>。4.0 系列统计特征参考视频、待编辑视频和视频角色主体的总时长，无视频输入时为 <code>0.00</code>。</p><p><strong>output_video_duration</strong> <code>number</code></p><p>4.5 Preview 和 4.0 系列生成的视频时长（秒），保留两位小数。</p><p><strong>reference_type</strong> <code>string</code></p><p>4.0 系列模型存在视频输入（特征参考视频、待编辑视频、视频角色主体任一）时返回 <code>video</code>；无视频输入时不返回该字段。</p><p><strong>size</strong> <code>string</code></p><p>生成视频的分辨率。示例值：1280*720。</p><p><strong>fps</strong> <code>integer</code></p><p>生成视频的帧率。4.5 Preview 和 4.0 Flash 固定为 24 fps。</p><p><strong>SR</strong> <code>string</code></p><p>生成视频的分辨率档位。4.5 Preview 返回 <code>&quot;480&quot;</code> 或 <code>&quot;1080&quot;</code>。4.0 Flash 固定返回 <code>&quot;720&quot;</code>。支持 4K 的模型在 <code>mode=4k</code> 时返回 <code>&quot;4k&quot;</code>。3.0 Turbo 仅返回 <code>&quot;720&quot;</code> 或 <code>&quot;1080&quot;</code>。</p><p><strong>audio</strong> <code>boolean</code></p><p>生成的视频是否有声。4.5 Preview、4.0 Flash、4.0 和 3.0 Turbo 固定返回 <code>true</code>。4.0 Flash 全能参考模型保留原声时也返回 <code>true</code>。示例值：<code>false</code>。</p><p><strong>credits_consumed</strong> <code>number</code></p><p>4.5 Preview 任务消耗的积分数，最多保留三位小数，仅在任务成功时返回。</p><p><strong>video_count</strong> <code>integer</code></p><p>生成视频的数量。固定为1。</p></div></section><p><strong>request_id</strong><code>string</code></p><p>请求唯一标识。可用于请求明细溯源和问题排查。</p></td><td><a id="sec-tabs-4"></a><section><a id="4-5-preview-样片"></a><section><a id="4-5-preview-样片-h4"></a><h4>4.5 Preview 样片</h4><p>将 <code>output.id</code> 传给转正片请求的 <code>input.draft_id</code>。</p><a id="code-block-11"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;4bc303c5-547b-470e-8640-xxxxxxxxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;0385dc79-5ff8-4d82-bcb6-xxxxxx&quot;,
        &quot;task_status&quot;: &quot;SUCCEEDED&quot;,
        &quot;submit_time&quot;: &quot;2026-12-25 15:53:34.236&quot;,
        &quot;scheduled_time&quot;: &quot;2026-12-25 15:53:34.309&quot;,
        &quot;end_time&quot;: &quot;2026-12-25 15:54:20.367&quot;,
        &quot;video_url&quot;: &quot;https://example.com/draft.mp4&quot;,
        &quot;id&quot;: &quot;draft-xxxxxxxx&quot;
    },
    &quot;usage&quot;: {
        &quot;video_count&quot;: 1,
        &quot;SR&quot;: &quot;480&quot;,
        &quot;duration&quot;: 10.00,
        &quot;input_video_duration&quot;: 0.00,
        &quot;output_video_duration&quot;: 10.00,
        &quot;size&quot;: &quot;854*480&quot;,
        &quot;audio&quot;: true,
        &quot;fps&quot;: 24
    }
}
</code></pre></section><a id="4-5-preview-正片"></a><section><a id="4-5-preview-正片-h4"></a><h4>4.5 Preview 正片</h4><p>直接生成正片和样片转正片的返回结构相同，均不返回 <code>output.id</code>。</p><a id="code-block-12"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;7ff40537-0fe6-48ae-9c03-xxxxxxxxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;de11d0fc-0dc0-4f5e-83db-xxxxxxxxxxxx&quot;,
        &quot;task_status&quot;: &quot;SUCCEEDED&quot;,
        &quot;submit_time&quot;: &quot;2026-12-25 16:53:34.236&quot;,
        &quot;scheduled_time&quot;: &quot;2026-12-25 16:53:34.309&quot;,
        &quot;end_time&quot;: &quot;2026-12-25 16:54:20.367&quot;,
        &quot;video_url&quot;: &quot;https://example.com/final.mp4&quot;
    },
    &quot;usage&quot;: {
        &quot;video_count&quot;: 1,
        &quot;SR&quot;: &quot;1080&quot;,
        &quot;duration&quot;: 10.00,
        &quot;input_video_duration&quot;: 0.00,
        &quot;output_video_duration&quot;: 10.00,
        &quot;size&quot;: &quot;1920*1080&quot;,
        &quot;audio&quot;: true,
        &quot;fps&quot;: 24
    }
}
</code></pre></section><a id="4-0-flash-和-4-0"></a><section><a id="4-0-flash-和-4-0-h4"></a><h4>4.0 Flash 和 4.0</h4><p>以 4.0 Flash 全能参考模型保留原声的视频编辑请求为例。输入视频为 8 秒，未指定输出时长，生成视频沿用输入时长。计费时长为 max(8, 8) + 8 = 16 秒。保留原声时，<code>usage.audio</code> 仍为 <code>true</code>。</p><p>无视频输入时，<code>input_video_duration</code> 为 <code>0.00</code>，不返回 <code>reference_type</code>。</p><a id="code-block-13"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;ea7b236d-be36-9a46-857f-xxxxxxxxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;17cd1b4f-9c48-462b-8186-xxxxxxxxxxxx&quot;,
        &quot;task_status&quot;: &quot;SUCCEEDED&quot;,
        &quot;submit_time&quot;: &quot;2026-12-25 15:53:34.236&quot;,
        &quot;scheduled_time&quot;: &quot;2026-12-25 15:53:34.309&quot;,
        &quot;end_time&quot;: &quot;2026-12-25 15:54:20.367&quot;,
        &quot;video_url&quot;: &quot;https://example.com/output.mp4&quot;
    },
    &quot;usage&quot;: {
        &quot;video_count&quot;: 1,
        &quot;SR&quot;: &quot;720&quot;,
        &quot;duration&quot;: 16.00,
        &quot;input_video_duration&quot;: 8.00,
        &quot;output_video_duration&quot;: 8.00,
        &quot;reference_type&quot;: &quot;video&quot;,
        &quot;size&quot;: &quot;1280*720&quot;,
        &quot;audio&quot;: true,
        &quot;fps&quot;: 24
    }
}
</code></pre></section><a id="3-0-任务执行成功"></a><section><a id="3-0-任务执行成功-h4"></a><h4>3.0 任务执行成功</h4><a id="code-block-14"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;340f0d7d-bf7e-4c8f-9c03-xxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;24f5c51e-d67b-44dc-9acb-xxxxxx&quot;,
        &quot;task_status&quot;: &quot;SUCCEEDED&quot;,
        &quot;submit_time&quot;: &quot;2026-03-27 21:30:32.575&quot;,
        &quot;scheduled_time&quot;: &quot;2026-03-27 21:30:32.603&quot;,
        &quot;end_time&quot;: &quot;2026-03-27 21:31:09.177&quot;,
        &quot;video_url&quot;: &quot;https://v4-fdl.kechuangai.com/ksc2/xxx.mp4?xxxx&quot;,
        &quot;watermark_video_url&quot;: &quot;https://v2-fdl.kechuangai.com/ksc2/xxx.mp4?xxxx&quot;
    },
    &quot;usage&quot;: {
        &quot;duration&quot;: 5,
        &quot;size&quot;: &quot;1280*720&quot;,
        &quot;fps&quot;: 24,
        &quot;video_count&quot;: 1,
        &quot;audio&quot;: false,
        &quot;SR&quot;: &quot;720&quot;
    }
}
</code></pre></section><a id="任务执行失败"></a><section><a id="任务执行失败-h4"></a><h4>任务执行失败</h4><p>若任务执行失败，task_status将置为 FAILED，并提供错误码和信息。请参见<a href="../../preparations/error-code.md">错误码</a>进行解决。</p><a id="code-block-15"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;e5d70b02-ebd3-98ce-9fe8-759d7d7b107d&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;86ecf553-d340-4e21-af6e-a0c6a421c010&quot;,
        &quot;task_status&quot;: &quot;FAILED&quot;,
        &quot;code&quot;: &quot;InvalidParameter&quot;,
        &quot;message&quot;: &quot;The parameter is invalid xxxxxx&quot;
    }
}
</code></pre></section><a id="任务查询过期"></a><section><a id="任务查询过期-h4"></a><h4>任务查询过期</h4><p>task_id查询有效期为 24 小时，超时后将无法查询，返回以下报错信息。</p><a id="code-block-16"></a><pre class="language-json"><code>{
    &quot;request_id&quot;: &quot;a4de7c32-7057-9f82-8581-xxxxxx&quot;,
    &quot;output&quot;: {
        &quot;task_id&quot;: &quot;502a00b1-19d9-4839-a82f-xxxxxx&quot;,
        &quot;task_status&quot;: &quot;UNKNOWN&quot;
    }
}
</code></pre></section></section></td></tr></tbody></table>

<a id="错误码"></a>

<a id="OajFO"></a>

<a id="b3533d7d91okm"></a>

## 错误码

如果模型调用失败并返回报错信息，请参见[错误码](../../preparations/error-code.md)进行解决。
