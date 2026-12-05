# get started with models model studio model list

百炼（Model Studio）平台提供覆盖文本、视觉、语音、视频及多模态等多种能力的大模型服务。本文档汇总平台当前支持的模型分类，帮助开发者快速定位所需模型并了解其基本使用方式与限制。完整的分类目录可参考 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md)。

## 支持的模型分类

百炼平台按能力维度将模型划分为以下类别，每个类别下包含多个具体模型版本：

| 分类 | 说明 |
|------|------|
| **文本生成** | 通用对话、代码生成、文案创作等文本类任务 |
| **视觉理解** | 图像内容识别、OCR、图表解析等多模态理解 |
| **图像生成** | 文生图、图像编辑等视觉创作任务 |
| **视频生成** | 文生视频、图生视频等动态内容生成 |
| **全模态** | 同时处理文本、图像、音频等多种输入的统一模型 |
| **语音识别** | 语音转文字（ASR），支持实时与离线场景 |
| **语音合成** | 文字转语音（TTS），支持多种音色与语种 |
| **音频打标** | 对音频内容进行标签化分析与分类 |
| **音频生成** | 音乐生成、音效合成等非语音类音频创作 |
| **语音转语音** | 端到端语音交互，无需中间文本转换 |
| **世界模型** | 面向物理仿真与环境理解的专用模型 |
| **3D 模型生成** | 从文本或图像生成三维模型资产 |
| **向量与重排序** | Embedding 向量化及 Rerank 重排序，用于检索增强 |
| **决策模型** | 面向规划、推理与工具调用的决策类模型 |

各分类的详细模型名称、版本及参数规格，请查阅对应子页面。完整索引见 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md)。

## 关键参数与选型建议

选择模型时需关注以下核心参数：

- **上下文长度（Context Window）**：决定单次请求可处理的最大 token 数，直接影响长文档处理和复杂对话能力。
- **输出长度上限（Max Output Tokens）**：部分模型对单次响应有独立限制，需根据业务场景确认。
- **计费单位**：不同模型的计价方式可能为 token、秒、张或次，调用前务必核实。
- **并发与速率限制（QPS/RPM）**：生产环境需评估配额是否满足吞吐需求。
- **模态支持**：确认模型接受的输入类型（纯文本 / 图文混合 / 音频等）与输出格式。

> **注意**：原始文档仅提供了分类导航链接，未包含各模型的具体参数数值。上述参数项为通用选型维度，实际值请以各分类子页面为准。建议在集成前通过 API 或控制台验证目标模型的实时规格。

## 使用方式

1. **确定模型类别**：根据业务需求在上表中定位对应分类。
2. **查阅子页面**：进入具体分类页获取可用模型 ID、版本号及详细参数。
3. **API 调用**：通过百炼 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK 发起请求，在 `model` 字段中填入目标模型标识。
4. **控制台体验**：可在百炼控制台的模型广场中在线试用，验证效果后再进行工程集成。

```python
# 示例：通过 OpenAI 兼容接口调用文本生成模型
from openai import OpenAI

client = OpenAI(
    api_key="your-dashscope-api-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

response = client.chat.completions.create(
    model="qwen-plus",  # 替换为目标模型 ID
    messages=[{"role": "user", "content": "你好"}]
)
print(response.choices[0].message.content)
```

> **注意**：示例中的 `qwen-plus` 仅为演示用途，实际可用模型 ID 以 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 各子页面公布的为准。模型版本会持续更新，旧版 ID 可能被废弃，请关注官方变更公告。

## 限制和注意事项

- **模型可用性变动**：平台会定期上线新模型并下线旧版本，已集成的模型 ID 可能失效，建议做好降级与版本管理策略。
- **地域与合规**：部分模型仅在特定地域可用，跨境调用需注意数据合规要求。
- **免费额度与计费**：新用户通常享有有限免费额度，超出后按量计费；不同模型的单价差异较大，批量调用前应做成本预估。
- **输入安全审核**：所有模型均内置内容安全过滤，触发敏感词时可能返回空结果或错误码，需在业务层做异常处理。
- **异步任务模型**：图像生成、视频生成、3D 生成等通常为异步接口，需轮询任务状态获取结果，不可按同步聊天接口的模式对接。
- **文档时效性**：本 Wiki 基于静态快照整理，若发现参数与实际 API 行为不一致，请以线上最新文档为准并及时反馈。

## 来源文档

- [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) · [官网](https://help.aliyun.com/zh/model-studio/model-studio-model-list)


