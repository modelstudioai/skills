---
source_url: https://help.aliyun.com/zh/model-studio/happyshrimp-guide
---

# HappyShrimp-音乐生成

使用 HappyShrimp 2.0 根据提示词或自定义歌词生成歌曲，参考音频翻唱歌曲，或编辑指定片段。通过异步 API 查询任务并下载 MP3 或 WAV 音频。

提示词编写方法请参见[**HappyShrimp 音乐生成Prompt指南**](../../../use-cases/happyshrimp-music-generation-prompt-guide.md)。

<a id="适用范围"></a>

<a id="hsg-scope"></a>

## 适用范围

-   仅支持华北2（北京）地域。
-   调用前，请[开通模型](../../model-activation-usage-and-refund.md)，并确保账号余额充足。
-   [获取并配置 API Key](../../../../model-api-reference/preparations/get-api-key.md)，将其设置为环境变量 `DASHSCOPE_API_KEY`。

> **说明**
>
> HappyShrimp 仅支持业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，不支持 `dashscope.aliyuncs.com`。请将示例中的 `{WorkspaceId}` 替换为华北2（北京）的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并使用同一地域的 API Key。

<a id="模型能力"></a>

<a id="hsg-capabilities"></a>

## 模型能力

`happyshrimp-2.0` 通过同一个接口支持[文生音乐](#hsg-text)、[参考生音乐](#hsg-reference)和[音乐编辑](#hsg-edit)。以下参数均位于请求体的 `input` 对象中。

<table><thead><tr><th colspan="2">任务类型</th><th>触发方式</th><th>使用说明</th></tr></thead><tbody><tr><td rowspan="3">文生音乐</td><td>模型生成歌词</td><td>仅传入 <code>prompt</code>，不传 <code>lyrics</code> 和 <code>ref_audios</code></td><td>根据提示词创作歌词并生成歌曲</td></tr><tr><td>自定义歌词</td><td>传入 <code>prompt</code> 和 <code>lyrics</code>，不传 <code>ref_audios</code></td><td>可用 <code>[Verse]</code> 和 <code>[Chorus]</code> 标记主歌和副歌</td></tr><tr><td>纯音乐</td><td>在 <code>prompt</code> 中指定纯音乐、无人声，不传 <code>lyrics</code> 和 <code>ref_audios</code></td><td>可按时间段描述乐器和情绪变化</td></tr><tr><td rowspan="3">参考生音乐</td><td>旋律参考</td><td rowspan="3">通过 <code>ref_audios</code> 传入 1～3 条音频，在 <code>prompt</code> 中按顺序用“音频1”“音频2”“音频3”指定各自的用途</td><td>保留原曲旋律，改变曲风或音色</td></tr><tr><td>音色参考</td><td>指定演唱音色，可用于翻唱</td></tr><tr><td>组合参考</td><td>分别参考不同音频的旋律、音色或曲风</td></tr><tr><td rowspan="2">音乐编辑</td><td>修改歌词</td><td rowspan="2">通过 <code>ref_audios</code> 传入原曲，在 <code>prompt</code> 中指定修改位置和内容</td><td>写明原词和替换词</td></tr><tr><td>修改旋律</td><td>指出要修改的乐句和期望的旋律走向</td></tr></tbody></table>

<a id="支持的任务"></a>

<a id="hsg-tasks"></a>

## 支持的任务

<a id="文生音乐"></a>

<a id="hsg-text"></a>

### 文生音乐

在 `input.prompt` 中描述主题、曲风、乐器和唱法，即可生成歌曲。可通过 `input.lyrics` 指定歌词。生成配乐时，可指定纯音乐和各段时长，实际时长和转场时间可能略有偏差。

| 提示词 | 生成音频 |
| --- | --- |
| 写一段 60 秒影视配乐，纯音乐无人声。0:00 到 0:30 是安静克制的竹笛与古筝独奏，带一点孤寂和悬念；0:30 到 0:32 用一声低沉大鼓过渡；0:32 到 1:00 切入宏大燃向国风摇滚，弦乐群、电吉他与唢呐层层推高，情绪拉满。 | 古风转摇滚（60 秒）<br><br>0:30 听鼓声过渡，0:32 转入摇滚。 |
| 为科幻短片《失联的八秒》写一段完整的 4 分钟电影配乐，纯器乐，无歌词、无演唱、无旁白。……2:40 到 2:48 整整八秒没有配乐，只有微弱的无线电底噪。……（节选，完整提示词见下方） | 《失联的八秒》（4 分钟）<br><br>从 2:40 开始，留意配乐中断 8 秒后响起的电子信号。 |

<a id="accordion-查看-失联的八秒-的完整提示词"></a>

查看《失联的八秒》的完整提示词

为科幻短片《失联的八秒》写一段完整的 4 分钟电影配乐，纯器乐，无歌词、无演唱、无旁白。0:00 太空舱里，八音盒独奏一句清晰的四音旋律，前三音逐级上行，第四音落回第一个音并拉长。0:32 加入钟表般的电子脉冲和低音弦乐，飞船开始返航。1:20 引擎点火，一声低沉轰鸣带出快速弦乐和重鼓，节奏不断加紧。2:40 信号中断，所有乐器、鼓点和引擎声同时切断。2:40 到 2:48 整整八秒没有配乐，只有微弱的无线电底噪。2:48 响起清晰的两短一长三声电子信号。2:52 信号声消失，圆号独自吹出开头八音盒的同一句四音旋律，随后整组弦乐与大鼓加入，推向明亮壮阔的高潮。3:40 飞船落地，乐队齐停，只剩开头的八音盒按原速再奏一遍。3:58 咔哒一声合上盒盖，余下两秒完全安静，4:00 结束。

以下代码生成 60 秒古风转摇滚配乐。

<a id="sec-tabs"></a>

<a id="curl"></a>

<a id="curl-h4"></a>

#### curl

**步骤1：创建任务获取任务 ID**

<a id="code-block"></a>

```bash
curl --request POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/music-generation/music-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H 'Content-Type: application/json' \
    -d '{
    "model": "happyshrimp-2.0",
    "input": {
        "prompt": "写一段 60 秒影视配乐，纯音乐无人声。0:00 到 0:30 是安静克制的竹笛与古筝独奏，带一点孤寂和悬念；0:30 到 0:32 用一声低沉大鼓过渡；0:32 到 1:00 切入宏大燃向国风摇滚，弦乐群、电吉他与唢呐层层推高，情绪拉满。"
    }
}'
```

**步骤2：根据任务 ID 获取结果**

将 `{task_id}` 替换为创建任务时返回的 `output.task_id`，使用同一业务空间和 API Key 查询任务。

<a id="code-block-2"></a>

```bash
curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
    --header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**使用自定义歌词生成歌曲**

将步骤 1 请求体中的 `input` 对象替换为以下内容，再按步骤 2 查询结果。在 `prompt` 中描述曲风和唱法，在 `lyrics` 中用 `\n` 换行。副歌要唱两遍，就在歌词中写两遍。

<a id="code-block-3"></a>

```json
{
    "prompt": "创作一首轻快的校园民谣。主歌用木吉他轻拨，副歌改为扫弦，加入鼓点和合唱。",
    "lyrics": "[Verse]\n放学铃声绕过操场\n风把书页翻到下一章\n[Chorus]\n沿着河堤一路唱\n把今天唱给明天听"
}
```

<a id="参考生音乐"></a>

<a id="hsg-reference"></a>

### 参考生音乐

在 `input.ref_audios` 中传入参考音频，在 `input.prompt` 中按顺序用“音频1”“音频2”等指明要参考的旋律、音色或曲风。如需逐字保留歌词，请通过 `input.lyrics` 传入完整歌词（含重复段落）。

使用多条参考音频时，如果调整了 `ref_audios` 中的顺序，请同步调整提示词中的音频编号。参考音色时，建议选用人声清晰、底噪少的样本。

| 参考音频 | 提示词 | 生成音频 |
| --- | --- | --- |
| 音频1：中文 Trap 歌曲 | 只参考音频1的曲风和律动，写一首关于老面馆清晨开门的中文歌。主歌、副歌和桥段的歌词与旋律全部重写。 | 沿用曲风，重写词曲 |
| 音频1：《恭喜恭喜》中文原曲 | 参考音频1，把参考中的中文演唱换成韩语演唱，保留主旋律和乐句落点。围绕春节街坊串门、互道祝福，用韩语创作全新歌词，全曲只用韩语演唱。不沿用或翻译原词。改编成韩式 Trot，手风琴挑起轻快的两拍节奏，弹跳的贝斯和短促铜管交替应答，主唱在长音做清楚的滑音和颤音，副歌明亮有力。 | 韩语 Trot 版<br><br>对比两版的主旋律，留意手风琴和铜管带来的节奏变化。 |

以下代码以中文 Trap 歌曲为参考，生成一首描写老面馆清晨开门的中文歌。

<a id="sec-tabs-2"></a>

<a id="curl-2"></a>

<a id="curl-2-h4"></a>

#### curl

**步骤1：创建任务获取任务 ID**

<a id="code-block-4"></a>

```bash
curl --request POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/music-generation/music-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H 'Content-Type: application/json' \
    -d '{
    "model": "happyshrimp-2.0",
    "input": {
        "prompt": "只参考音频1的曲风和律动，写一首关于老面馆清晨开门的中文歌。主歌、副歌和桥段的歌词与旋律全部重写。",
        "ref_audios": [
            {
                "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9459.mp3"
            }
        ]
    }
}'
```

**步骤2：根据任务 ID 获取结果**

将 `{task_id}` 替换为创建任务时返回的 `output.task_id`，使用同一业务空间和 API Key 查询任务。

<a id="code-block-5"></a>

```bash
curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
    --header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="音乐编辑"></a>

<a id="hsg-edit"></a>

### 音乐编辑

将原曲传入 `input.ref_audios`，在 `input.prompt` 中说明要修改的歌词或旋律，以及需要保留的部分。

同一句歌词出现多次时，在提示词中指定段落或时间点，例如“只修改第一遍副歌”。建议一次只改一处，试听修改处前后两句，检查衔接是否自然。

| 原曲 | 提示词 | 生成音频 |
| --- | --- | --- |
| 照亮你熟悉的脸庞<br><br>从 1:05 开始试听《好久不见》的第一遍副歌。 | 把音频1第一遍副歌里“照亮你熟悉的脸庞”的“你”改成“我”，唱成“照亮我熟悉的脸庞”。其他字、旋律、声线和伴奏都照旧。 | 照亮我熟悉的脸庞<br><br>从 1:05 开始试听，原词“你”改为“我”。 |
| 《最后一束花》原曲 | 把第一遍副歌最后一句“把疲惫都交给温柔的自己”的旋律改得更有起伏一点，把情绪推起来，再自然接回下一段“晚风轻轻吹”。只改这句的唱法走向，歌词、声线、伴奏和后面的副歌都不动。 | 副歌末句修改版<br><br>从 1:12 开始，对比第一遍副歌末句的旋律起伏。 |

以下代码将《好久不见》第一遍副歌中的“你”改为“我”。

<a id="sec-tabs-3"></a>

<a id="curl-3"></a>

<a id="curl-3-h4"></a>

#### curl

**步骤1：创建任务获取任务 ID**

<a id="code-block-6"></a>

```bash
curl --request POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/music-generation/music-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H 'Content-Type: application/json' \
    -d '{
    "model": "happyshrimp-2.0",
    "input": {
        "prompt": "把音频1第一遍副歌里“照亮你熟悉的脸庞”的“你”改成“我”，唱成“照亮我熟悉的脸庞”。其他字、旋律、声线和伴奏都照旧。",
        "ref_audios": [
            {
                "url": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9423.mp3"
            }
        ]
    }
}'
```

**步骤2：根据任务 ID 获取结果**

将 `{task_id}` 替换为创建任务时返回的 `output.task_id`，使用同一业务空间和 API Key 查询任务。

<a id="code-block-7"></a>

```bash
curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
    --header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="输入素材"></a>

<a id="hsg-inputs"></a>

## 输入素材

-   **提示词与歌词**：`prompt` 和 `lyrics` 各支持最多 5000 个字符。超长提示词会被截断。
-   **参考音频**：可传入 1～3 条 MP3 或 WAV 音频。每条时长 10 秒至 10 分钟，大小 320 KB～25 MB，采样率 16～48 kHz。
-   **传入方式**：将公网可访问的 HTTP(S) URL 或完整的 Base64 数据 URI 填入 `ref_audios` 每一项的 `url` 字段。MP3 的数据 URI 格式为 `data:audio/mpeg;base64,{base64_data}`。不支持本地文件路径或不带前缀的 Base64 字符串。
-   **音频片段（可选）**：在同一条参考音频中同时设置 `start_ms` 和 `end_ms`，单位为毫秒。例如，设为 `10000` 和 `30000` 表示仅参考原音频的第 10 秒至第 30 秒。要指定原曲中需要修改的位置，请在 `prompt` 中描述。
-   **素材授权**：请确保有权使用输入素材。涉及他人的声音、歌曲或歌词时，请先取得相应授权。

<a id="输出音频"></a>

<a id="hsg-output"></a>

## 输出音频

-   **时长**：10 秒至 10 分钟。
-   **格式**：同一首作品提供 MP3（默认码率 192 kbps）和 WAV（16-bit PCM）两种格式。
-   **采样率与声道**：44.1 kHz，双声道。
-   **歌名与歌词**：`output.title` 为歌名。人声歌曲还返回歌词 `output.lyrics` 和逐句时间戳 `output.timed_lyrics`，纯音乐不返回这两个字段。
-   **可听水印**：默认在歌曲结尾添加“当前内容由AI生成”。将 `parameters.enable_aigc_watermark` 设为 `false` 可关闭水印。
-   **下载链接**：`output.audio_url` 为 MP3 地址，`output.raw_audio_url` 为 WAV 地址。两个链接的有效期均为 **24 小时**，请及时下载并保存。

<a id="计费与限流"></a>

<a id="hsg-billing"></a>

## 计费与限流

计费规则：输入不计费，按输出音乐的首数计费，与音乐时长无关。输出单价取决于是否传入参考音频。传入参考音频后，增加参考音频条数不加价。任务成功后，API 返回同一首音乐的 MP3 和 WAV 两种格式的下载链接，仅按 1 首计费。

详情请参见[模型计费](../../../test-1/model-pricing.md#happyshrimp-pricing)和[限流](../../../get-started-with-models/rate-limit.md#happyshrimp-rate-limit)。

<a id="api-文档"></a>

<a id="hsg-api"></a>

## API 文档

[HappyShrimp-音乐生成 API 参考](../../../../_short/happyshrimp-music-generation-api-reference-6609851a0adb2028.md)

<a id="常见问题"></a>

<a id="hsg-faq"></a>

## 常见问题

<a id="q-如何指定生成音频的时长"></a>

<a id="hsg-duration"></a>

### Q：如何指定生成音频的时长？

**A：** 在 `input.prompt` 中指定期望的总时长（**10 秒至 10 分钟**），也可指定各段的起止时间。例如：“生成一段 60 秒的纯音乐，前 30 秒用竹笛和古筝，接下来 2 秒用鼓声过渡，最后 28 秒转为摇滚。”

实际时长和转场时间可能与提示词略有偏差。任务成功后，可通过 `usage.output_audio_duration` 查看实际时长（秒）。
