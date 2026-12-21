# get started with models model list text generation

百炼平台提供了丰富的文本生成模型列表，涵盖通义千问系列、DeepSeek、Kimi、GLM 等多个主流大语言模型。开发者可根据业务场景（如通用对话、代码生成、长文档处理、角色扮演等）选择合适的模型进行调用。本文档汇总了当前支持的所有文本生成模型及其分类索引。

## 支持的模型列表

根据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 文档，平台支持的模型按厂商和类型分类如下：

### 通义千问 (Qwen) 系列
| 模型名称 | 适用场景/备注 |
| :--- | :--- |
| qwen3.8-max | 旗舰版，最强综合能力 |
| qwen3.7-max | 高性能版本 |
| qwen-max | 经典旗舰版本 |
| qwen3.7-plus / qwen3.6-plus / qwen3.5-plus / qwen-plus | 平衡性能与成本的主力版本 |
| qwen3.8-flash / qwen3.7-flash / qwen3.6-flash / qwen3.5-flash / qwen-flash | 高速低成本版本，适合高并发场景 |
| qwen-plus-character / qwen-plus-character-ja / qwen-flash-character | 角色扮演专用模型 |
| qwen-long | 超长上下文窗口模型 |
| qwen3-coder-flash | 代码生成专用模型 |
| qwen-mt-uni / qwen-mt-plus / qwen-mt-flash / qwen-mt-lite | 机器翻译专用模型 |
| qwen-doc-turbo | 文档理解与分析模型 |
| qwen-deep-research | 深度研究模型 |
| tongyi-intent-detect-v3 | 意图识别模型 |
| tongyi-xiaomi-analysis-flash / pro | 小米生态分析模型 |
| qwen4-35b-a3b / qwen3.8-2.4t-a95b / qwen3.8-27b / qwen3.6-27b / qwen3.6-35b-a3b / qwen3.5-122b-a10b / qwen3.5-27b / qwen3.5-35b-a3b / qwen3.5-397b-a17b | 特定参数规模或架构的开源/内部版本 |

### DeepSeek 系列
| 模型名称 | 来源/备注 |
| :--- | :--- |
| deepseek-v4-pro | 官方直连 |
| deepseek-v4.1-flash | 官方直连 |
| vanchin/deepseek-v3.2-think | Vanchin 托管 |
| siliconflow/deepseek-v3.1-terminus | SiliconFlow 托管 |
| deepseek-r1-distill-qwen-1.5b | R1 蒸馏小模型 |
| vanchin/deepseek-ocr | OCR 专用 |
| siliconflow/deepseek-r1-0528 | SiliconFlow 托管 R1 |
| vanchin/deepseek-r1 | Vanchin 托管 R1 |
| vanchin/deepseek-v3.1-terminus | Vanchin 托管 |
| siliconflow/deepseek-v3.2 | SiliconFlow 托管 |
| siliconflow/deepseek-v3-0324 | SiliconFlow 托管 |
| vanchin/deepseek-v3 | Vanchin 托管 |
| vanchin/deepseek-v4-pro | Vanchin 托管 |
| vanchin/deepseek-v4.1-flash | Vanchin 托管 |

### Kimi (Moonshot) 系列
| 模型名称 | 来源/备注 |
| :--- | :--- |
| kimi-k3.1-pro | 官方直连 |
| kimi-k3 | 官方直连 |
| kimi-k2.7-code | 代码增强版 |
| kimi/kimi-k2.7-code-highspeed | Moonshot 托管高速版 |
| kimi-k2.6 / kimi-k2.5 | 官方直连 |
| kimi/kimi-k2.6 | Moonshot 托管 |
| kimi/kimi-k2.7-code | Moonshot 托管 |
| kimi/kimi-k3 | Moonshot 托管 |
| kimi/kimi-k3.1-pro | Moonshot 托管 |
| kimi/kimi-k3.1-pro-highspeed | Moonshot 托管高速版 |

### GLM (智谱) 系列
| 模型名称 | 来源/备注 |
| :--- | :--- |
| glm-5.4 / glm-5.3 / glm-5.2-fast-preview / glm-5.2 / glm-5.1 / glm-5 | 官方直连 |
| ZHIPU/GLM-5.3-Flash | Zhipu 托管 |
| ZHIPU/GLM-5.4 | Zhipu 托管 |
| ZHIPU/GLM-5.3-FlashX | Zhipu 托管 |
| ZHIPU/GLM-5.3 | Zhipu 托管 |
| ZHIPU/GLM-5.1 | Zhipu 托管 |
| ZHIPU/GLM-5.2 | Zhipu 托管 |
| ZHIPU/GLM-5 | Zhipu 托管 |

### MiniMax 及其他厂商
| 模型名称 | 厂商/备注 |
| :--- | :--- |
| MiniMax/MiniMax-M4 / M3.1-Flash / M3 / M2.7 / M2.5 | MiniMax 官方 |
| xiaomi/mimo-v2.6-pro-ultraspeed / mimo-v2.5-pro | 小米 |
| stepfun/step-3.7-flash / step-5 / step-5-preview | 阶跃星辰 |
| unisound/unisound-u2 | Unisound |
| antdigital/Ling-3.1-flash / ling-3.2-air | 蚂蚁数字科技 |
| Xing/Xing4.1-Preview | Xing |

> **注意**：部分模型存在“官方直连”与“第三方托管”（如 `vanchin/`, `siliconflow/`, `ZHIPU/` 前缀）两种接入方式。虽然模型核心能力相似，但不同渠道可能在限流策略、计费单价或响应延迟上存在差异，建议根据实际测试选择最优通道。具体参数请查阅各子模型详情页。

## 关键参数与限制

原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 仅提供了模型名称列表，未包含具体的技术参数细节。以下信息需参考各模型的独立文档页面获取：

| 属性 | 说明 | 状态 |
| :--- | :--- | :--- |
| 上下文长度 (Context Window) | 输入+输出的最大 Token 数 | **文档未提供**（需查看具体模型页） |
| 最大输出长度 (Max Output Tokens) | 单次请求允许生成的最大 Token 数 | **文档未提供**（需查看具体模型页） |
| 温度 (Temperature) | 控制随机性，范围通常为 0-2 | **文档未提供**（需查看具体模型页） |
| Top P | 核采样参数 | **文档未提供**（需查看具体模型页） |
| 价格 (Price) | 每千 Token 的输入/输出费用 | **文档未提供**（需查看具体模型页） |
| QPS/RPM 限制 | 每秒/每分钟请求数限制 | **文档未提供**（需查看具体模型页） |

## 使用方式

由于本页面为模型索引页，具体的 API 调用步骤需遵循百炼平台通用的文本生成接口规范。一般流程如下：

1.  **选择模型**：从上述列表中确定目标模型 ID（例如 `qwen-plus` 或 `deepseek-v4-pro`）。
2.  **配置参数**：在 API 请求体中指定 `model` 字段为选定的模型 ID，并设置 `messages` 数组。
3.  **发送请求**：调用百炼平台的 Chat Completion 接口。
4.  **解析响应**：处理返回的 JSON 数据，提取 `choices` 中的内容。

*注：详细的代码示例和参数定义请参考各模型对应的子文档链接，如 [qwen3.8-max](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation/qwen3-8-max.md)。*

## 注意事项

1.  **模型命名规范**：带有前缀（如 `kimi/`, `ZHIPU/`, `vanchin/`）的模型表示通过第三方服务商接入，无前缀的通常表示阿里云直接集成或官方合作版本。在计费和控制台展示时可能有所区分。
2.  **版本迭代**：列表中包含多个版本号（如 `qwen3.5`, `qwen3.6`, `qwen3.7`, `qwen3.8`），建议优先使用最新稳定版本以获得更好的性能和功能支持。旧版本可能会逐步下线。
3.  **特殊用途模型**：
    *   **代码生成**：推荐使用 `qwen3-coder-flash` 或 `kimi-k2.7-code`。
    *   **长文档处理**：推荐使用 `qwen-long`。
    *   **翻译任务**：推荐使用 `qwen-mt-*` 系列。
    *   **角色扮演**：推荐使用 `qwen-*-character` 系列。
4.  **信息时效性**：模型列表更新频繁，请以控制台实时显示的可用模型为准。若发现某模型无法调用，请检查其是否已下架或需要单独申请权限。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)
