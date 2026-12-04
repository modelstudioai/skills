# coding plan guide

Coding Plan 是百炼平台面向编程场景的订阅套餐，用于在 AI 编码工具中调用模型能力。本页汇总旧版 Coding Plan 的文档入口与使用要点，帮助开发者快速定位所需信息。原始文档为目录型页面，具体规格以子文档为准。

## 文档结构

根据 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md)，该指南包含两个子页面：

| 子文档 | 内容范围 |
| --- | --- |
| Coding Plan 概述（`coding-plan-guide/coding-plan.md`） | 套餐定义、支持的模型与功能、额度与计费规则 |
| 常见问题（`coding-plan-guide/coding-plan-faq.md`） | 开通、调用失败、额度消耗等排查说明 |

> **注意**：原文标题明确标注为「旧版」。若你正在评估新接入方案，请先确认当前是否有新版 Coding Plan 或 Token Plan 替代，避免按旧版规则配置。

## 支持的模型与功能

原始目录页未列出模型清单与功能矩阵，相关细节需查阅 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 下的「Coding Plan 概述」子文档。接入前建议在该子文档中确认以下三项：

- 套餐覆盖的模型列表及版本（是否含推理/长上下文型号）。
- 可用的调用接口形态（[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)、原生 DashScope 接口或专用编码端点）。
- 是否支持流式输出、工具调用（Function Calling）等编码 Agent 常用能力。

## 关键参数

目录页本身不含参数表。实际配置时，请以概述子文档中的取值为准，重点关注：

- **鉴权**：API Key 的获取位置与作用域，是否与通用百炼 API Key 共用。
- **Base URL / Endpoint**：Coding Plan 可能使用独立端点，不能直接套用通用模型服务地址。
- **model 名称**：必须使用套餐内允许的模型标识，超出范围的模型名会调用失败。
- **额度维度**：区分按 Token、按请求数还是按时间窗口计量，以及重置周期。

## 使用方式

1. 在百炼控制台开通 Coding Plan，并确认套餐生效状态。
2. 创建或复用 API Key，记录 Base URL 与可用 model 名称。
3. 在编码工具（IDE 插件、CLI Agent 等）的自定义模型配置中填入上述三项。
4. 发起一次最小请求验证连通性，再逐步接入补全、对话、代码修改等场景。
5. 通过控制台用量页面观察额度消耗速率，据此调整上下文长度与请求频率。

## 限制和注意事项

- **版本风险**：本页对应旧版套餐，模型清单、端点与计费口径可能已变更，务必以线上最新文档为准。
- **信息完整性**：源页面仅为索引，未给出具体数值型限制（QPS、并发、单次最大 Token 等），不要凭经验假设默认值。
- **额度耗尽行为**：需确认超额后是直接拒绝请求还是降级/转按量计费，避免生产环境意外中断。
- **问题排查顺序**：先核对 Key 与端点，再核对 model 名称与套餐有效期，最后查阅 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 中的「常见问题」子文档。

## 来源文档

- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)


