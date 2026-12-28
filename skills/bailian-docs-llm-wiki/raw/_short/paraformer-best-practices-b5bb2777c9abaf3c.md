---
source_url: https://help.aliyun.com/zh/model-studio/paraformer-best-practices
---

# 最佳实践

> **重要**
>
> Paraformer 文件转写仅支持华北2（北京）地域。调用转写 API 时，请使用该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。

<a id="预处理视频文件以提高文件转写效率-针对录音文件识别场景"></a>

<a id="c5dda0a0cf2x9"></a>

## 预处理视频文件以提高文件转写效率（针对录音文件识别场景）

虽然Paraformer语音识别API可以兼容视频文件，但由于视频文件尺寸通常较大、传输较为耗时，建议对其进行预处理，仅提取需要进行语音识别的音轨，并进行合理压缩，从而显著降低文件尺寸。这样做将大大加快视频文件转写的吞吐效率。在以下最佳实践中，展示了如何使用ffmpeg进行有关的预处理。

<a id="前提条件"></a>

<a id="MpVu6"></a>

### 前提条件

安装ffmpeg：[请前往ffmpeg官方网站](https://ffmpeg.org/)。

<a id="预处理视频文件"></a>

<a id="LkSEj"></a>

### 预处理视频文件

使用ffmpeg提取视频文件中的第一条音轨、降采样到16kHz、并压缩编码为opus文件。

<a id="code-block"></a>

```bash
ffmpeg -i input-video-file -ac 1 -ar 16000 -acodec libopus output-audio-file.opus
```

一般情况下，输出的音频文件将显著小于输入的视频文件的尺寸，接下去可向文件转写API提交该音频文件（以URL指定），获得语音识别结果。
