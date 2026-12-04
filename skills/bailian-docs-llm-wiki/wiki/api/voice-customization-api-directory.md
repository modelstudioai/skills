# voice customization api directory

百炼平台的音色定制 API 提供两类核心能力：**音色复刻**与**音色设计**。开发者可通过这些接口基于已有音频样本复刻特定音色，或通过参数化描述生成全新音色，用于语音合成等下游场景。本文汇总音色定制相关 API 的入口、功能划分及使用要点。

## 支持的模型与功能

音色定制目前包含以下两个子模块：

| 功能 | 说明 | 参考文档 |
|------|------|----------|
| **音色复刻** | 基于用户提供的音频样本，提取并复刻目标说话人的音色特征，生成可用于语音合成的自定义音色 ID。 | [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) |
| **音色设计** | 通过文本描述或参数配置（如性别、年龄、语速、情感风格等），从零设计一个全新的合成音色。 | [音色设计](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) |

两个模块均属于 [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) API 目录下的子接口，共享统一的鉴权与调用规范。

## 关键参数

### 音色复刻

- **音频样本**：需提供符合格式要求的参考音频文件（通常为 WAV/MP3），时长和采样率需满足最低要求。
- **音色名称 / ID**：复刻成功后返回的唯一标识，后续在语音合成 API 中通过该 ID 引用自定义音色。
- **语言 / 方言标签**：部分模型支持指定音频对应的语种，以提升复刻精度。

### 音色设计

- **描述文本 / 属性参数**：用于定义目标音色的特征维度，如性别、年龄段、音调高低、语速快慢、情感倾向等。
- **试听音频**：设计完成后通常返回一段预览音频，供开发者确认效果后再正式注册音色。

> **注意**：具体参数名称、取值范围及必填项请以各子接口的详细文档为准——[音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) 和 [音色设计](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 中的字段定义可能存在差异。

## 使用方式

1. **鉴权**：使用百炼平台分配的 API Key，通过 HTTP Header 传递认证信息。
2. **调用流程**：
   - 音色复刻：上传音频 → 提交复刻任务 → 轮询/回调获取结果 → 拿到音色 ID。
   - 音色设计：提交设计参数 → 获取试听音频 → 确认后注册音色 → 拿到音色 ID。
3. **下游集成**：将获得的音色 ID 传入语音合成（TTS）API 的 `voice` 参数即可使用自定义音色进行合成。

完整的请求示例、响应结构及错误码请参阅 [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) 目录下对应子页面。

## 限制和注意事项

- **音频质量要求**：复刻所用音频应清晰、无背景噪声，否则可能影响音色还原度。
- **配额与并发**：音色定制任务通常有并发数和每日调用次数限制，超出配额会返回限流错误。
- **音色有效期**：自定义音色可能存在存储有效期，长期未使用的音色可能被自动清理，请关注平台公告。
- **合规要求**：上传的音频样本须确保已获得说话人授权，禁止用于伪造他人声音等违规用途。
- **模型兼容性**：并非所有 TTS 模型都支持自定义音色 ID，使用前请确认目标合成模型的兼容列表。

## 来源文档

- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)


