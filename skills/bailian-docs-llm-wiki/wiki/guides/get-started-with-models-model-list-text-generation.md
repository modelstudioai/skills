# get started with models model list text generation

百炼平台文本生成模型列表汇总了平台上可调用的全部大语言模型，涵盖通义千问（Qwen）系列、DeepSeek、Kimi、GLM、MiniMax 等主流模型家族。开发者可根据任务类型、性能需求和成本预算选择合适的模型进行文本生成、代码编写、翻译、角色扮演等场景的开发。完整模型清单参见[文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)。

## 支持的模型分类

### 通义千问（Qwen）系列

| 子类别 | 代表模型 | 适用场景 |
|--------|----------|----------|
| Max 旗舰 | qwen3.8-max, qwen3.7-max, qwen-max | 复杂推理、高质量生成 |
| Plus 均衡 | qwen3.7-plus, qwen3.6-plus, qwen3.5-plus, qwen-plus | 通用对话、性价比优先 |
| Flash 轻量 | qwen3.8-flash, qwen3.7-flash, qwen3.6-flash, qwen3.5-flash, qwen-flash | 低延迟、高吞吐 |
| 长文本 | qwen-long | 超长上下文处理 |
| 代码 | qwen3-coder-flash | 代码生成与补全 |
| 翻译 | qwen-mt-uni, qwen-mt-plus, qwen-mt-flash, qwen-mt-lite | 多语言机器翻译 |
| 文档 | qwen-doc-turbo | 文档理解与摘要 |
| 深度研究 | qwen-deep-research | 复杂问题深度分析 |
| 角色扮演 | qwen-plus-character, qwen-plus-character-ja, qwen-flash-character | 角色对话（含日语） |
| 开源 MoE/Dense | qwen4-35b-a3b, qwen3.8-2.4t-a95b, qwen3.8-27b, qwen3.6-27b, qwen3.5-122b-a10b 等 | 自部署或按需调用 |

### 第三方模型

| 厂商 | 代表模型 |
|------|----------|
| DeepSeek | deepseek-v4-pro, deepseek-v4.1-flash, deepseek-r1-distill-qwen-1.5b |
| Kimi (Moonshot) | kimi-k3.1-pro, kimi-k3, kimi-k2.7-code, kimi-k2.6, kimi-k2.5 |
| GLM (智谱) | glm-5.4, glm-5.3, glm-5.2, glm-5.1, glm-5 |
| MiniMax | MiniMax-M4, MiniMax-M3.1-Flash, MiniMax-M3, MiniMax-M2.7, MiniMax-M2.5 |
| 小米 MiMo | mimo-v2.6-pro-ultraspeed, mimo-v2.5-pro |
| 阶跃星辰 | step-5, step-5-preview, step-3.7-flash |
| 其他 | unisound-u2, Ling-3.1-flash, Xing4.1-Preview |

> **注意**：部分第三方模型存在多个供应商版本（如 `deepseek-v4-pro` 与 `vanchin/deepseek-v4-pro`，`glm-5.4` 与 `ZHIPU/GLM-5.4`），带前缀的版本由对应供应商托管，调用时需注意模型 ID 的完整写法。详见[文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)中的完整列表。

## 关键参数说明

调用文本生成模型时，核心请求参数包括：

- **model**（必填）：模型标识符，如 `qwen-max`、`deepseek-v4-pro`、`kimi/kimi-k3.1-pro`
- **messages**（必填）：对话消息数组，包含 `role`（system/user/assistant）和 `content`
- **temperature**：采样温度，控制输出随机性，范围通常 0–2
- **top_p**：核采样概率阈值
- **max_tokens**：最大输出 token 数
- **stream**：是否启用流式输出（布尔值）
- **stop**：停止序列，遇到指定字符串时终止生成

不同模型支持的具体参数和取值范围可能不同，请以各模型的独立文档为准。

## 使用方式

通过百炼平台 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用：

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-dashscope-api-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

response = client.chat.completions.create(
    model="qwen-max",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "你好"}
    ],
    stream=False
)
print(response.choices[0].message.content)
```

切换模型只需修改 `model` 字段为[文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)中列出的任意模型 ID。

## 限制和注意事项

1. **模型可用性**：带 `-preview` 后缀的模型为预览版，可能存在稳定性风险或随时下线。
2. **供应商前缀**：同一模型的不同供应商版本（如 `siliconflow/deepseek-v3.2` vs `vanchin/deepseek-v3.2-think`）在计费、限流和功能支持上可能有差异。
3. **上下文长度**：各模型支持的最大上下文窗口不同，`qwen-long` 专为长文本设计，其他模型请查阅各自文档确认限制。
4. **专用模型**：翻译模型（qwen-mt-*）、意图检测（tongyi-intent-detect-v3）、文档处理（qwen-doc-turbo）等为特定任务优化，不建议用于通用对话。
5. **版本迭代**：无版本后缀的模型名（如 `qwen-max`、`qwen-plus`）指向当前默认版本，底层模型可能随平台更新而变化；如需固定版本请使用带日期或版本号的具体模型 ID。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


