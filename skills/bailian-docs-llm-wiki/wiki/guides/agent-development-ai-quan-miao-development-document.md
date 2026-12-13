# agent development ai quan miao development document

AI 全妙（Quanmiao）是百炼平台应用广场中「智能体开发」下的一组解决方案产品，其开发文档在百炼帮助中心以独立目录形式维护。当前 [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) 本身是一个**索引页（目录页）**，仅列出三类子文档入口：API 参考、最佳实践、更多。开发者需要进入对应子文档才能获取具体的接口定义、请求参数与调用示例。

## 文档定位与范围

- 所属层级：应用用户指南 → 智能体开发（agent-development）→ 应用广场（application-gallery）→ 全妙解决方案产品（quanmiao-solution-products）。
- 页面性质：导航型文档，不承载模型清单、参数表或代码示例。
- 上游来源：`https://help.aliyun.com/zh/model-studio/ai-quan-miao-development-document`。

因此，若需要确认「支持哪些模型」「有哪些必填参数」这类问题，应以 [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) 中链接的 API 参考子页为准，本页不做推断性补充。

## 内容结构

| 子文档 | 相对路径（相对于本目录页） | 用途 |
| --- | --- | --- |
| API 参考 | `ai-quan-miao-development-document/amb-api-reference.md` | 接口列表、请求/响应结构、鉴权与参数说明 |
| 最佳实践 | `ai-quan-miao-development-document/miaobi-and-miaoce-best-practices.md` | 妙笔（miaobi）与妙策（miaoce）两类能力的落地用法与组合示例 |
| 更多 | `ai-quan-miao-development-document/quanmiao-more.md` | 补充说明类内容（如计费、配额、常见问题等扩展信息） |

从子文档命名可以看出，全妙解决方案在开发侧至少覆盖 **妙笔** 与 **妙策** 两条能力线，且 API 参考以 `amb` 为前缀组织。

## 使用方式

推荐的阅读与接入顺序：

1. **确认能力边界**：先看最佳实践子页，明确妙笔 / 妙策分别解决什么任务、输入输出形态如何。
2. **对齐接口契约**：进入 API 参考子页，获取 endpoint、鉴权方式（百炼统一 API Key 体系）、请求体字段与返回结构。
3. **补充运行约束**：查阅「更多」子页，确认配额、限流、计费等运行期约束。
4. **回到索引页校验版本**：子文档可能随产品迭代增删，接入前回到 [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) 核对当前有效的子页列表。

## 关键参数

本索引页未定义任何参数。开发者需要在 API 参考子页中重点确认以下几类信息（此处仅列出应核对的项，不代表原文已给出取值）：

- 鉴权：API Key 的获取与传递方式、是否区分子产品。
- 路由：妙笔 / 妙策各自的接口路径与 HTTP 方法。
- 请求体：必填字段、可选字段、字段类型与取值范围。
- 响应：同步返回与流式（SSE）返回的差异、错误码语义。
- 调用限制：QPS、并发、单次输入长度上限。

## 限制和注意事项

> **注意**：本页为目录页，正文不含模型支持列表、参数表与示例代码。任何关于「支持的模型」「关键参数默认值」的结论都必须来自子文档，不能从本索引页推导。

> **注意**：子文档链接在原文中为相对路径（如 `ai-quan-miao-development-document/amb-api-reference.md`），迁移或离线阅读时容易失效；请以百炼帮助中心的实际发布结构为准。

> **注意**：`amb-api-reference`、`miaobi-and-miaoce-best-practices` 等命名反映的是抓取时点的文档组织方式，产品迭代后可能重命名或合并，接入前建议重新核对目录。

其他工程实践建议：

- 全妙属于应用层解决方案，与百炼基础模型 API 的调用契约不一定一致，不要直接复用通用文本生成接口的请求体。
- 妙笔与妙策面向不同任务，建议在代码中按能力拆分客户端封装，避免共用一套参数校验逻辑。

## 来源文档

- [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-quan-miao-development-document)


