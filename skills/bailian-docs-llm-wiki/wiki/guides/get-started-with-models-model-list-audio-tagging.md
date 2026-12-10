# get started with models model list audio tagging

百炼平台的音频打标类目提供面向音频全要素理解的模型，支持语音转写、说话人识别、时间戳标注以及环境音/音效/音乐等非语音信息的感知与摘要。当前该类目下可用模型为 Qwen-Audio-3.1-Captioner，适用于复杂声学场景分析与大规模音频数据处理。

## 支持的模型

根据 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 页面，当前音频打标类目包含以下模型：

| 模型名称 | 说明 |
| --- | --- |
| qwen-audio-3.1-captioner | 新一代音频全要素转写与分离模型，支持说话人识别、时间戳、环境音/音效/音乐感知及说话人与背景音频分离 |

推理服务供应商为阿里云百炼。

## 核心能力

根据 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 文档，该模型在传统语音转写基础上增强了以下能力：

- **说话人识别**：区分不同说话人
- **时间戳标注**：输出音频片段的时间定位信息
- **非语音音频感知**：识别环境音、音效、音乐等多维音频信息并生成摘要
- **音频分离**：将说话人语音与背景音频进行分离

## 关键参数

### 上下文限制

> **注意**：原始文档中最大输入长度、最大输出长度和上下文长度的具体数值均未填写（为空），实际使用时请参考百炼控制台或 API 返回的限制信息。

### 计费（华北2-北京）

| 计费项 | 价格 | 单位 |
| --- | --- | --- |
| 输入 | 0.8 元 | 每百万 Token |
| 输出 | 2.7 元 | 每百万 Token |

以上为调用原价，不包含限时优惠等活动信息，活动详情请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看。

### 限流（华北2-北京）

| 参数 | 值 |
| --- | --- |
| 每分钟调用次数（RPM） | 600 |

## 使用方式

qwen-audio-3.1-captioner 通过 HTTP API 调用，具体接口规范参见 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 中的调用方式章节所链接的 API 参考文档。

## 限制和注意事项

- 当前仅支持华北2（北京）地域部署。
- RPM 上限为 600，高并发场景需做好请求调度。
- 上下文长度等关键参数在文档中尚未明确标注，建议在集成前通过实际调用确认输入音频时长和输出长度的边界。
- 该模型按 Token 计费，音频内容会被转换为 Token 进行计量，长音频处理时需关注成本。

## 来源文档

- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)
- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)


