# agent development ai quan miao development document

本页整理百炼平台「AI 全妙」解决方案产品的开发文档入口与结构。原始文档 [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) 本身是一个目录型页面，仅给出 API 参考、最佳实践和更多三个下级入口，具体的模型能力、请求参数与调用示例均分散在子文档中。本页用于帮助开发者快速定位所需章节，并明确该入口页的信息边界。

## 文档定位

- 所属层级：应用用户指南 → Agent 开发 → 应用广场 → 全妙解决方案产品。
- 页面性质：导航索引页，不包含可直接复制运行的代码或参数表。
- 适用读者：需要在全妙解决方案（妙笔、妙策等）之上做二次开发或集成的工程师。

## 文档结构

根据 [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md)，正文由三个链接构成：

| 章节 | 子文档路径（相对入口页） | 用途 |
| --- | --- | --- |
| API 参考 | `ai-quan-miao-development-document/amb-api-reference.md` | 接口定义、请求/响应结构、鉴权与参数说明 |
| 最佳实践 | `ai-quan-miao-development-document/miaobi-and-miaoce-best-practices.md` | 妙笔（miaobi）与妙策（miaoce）的典型场景与调用范式 |
| 更多 | `ai-quan-miao-development-document/quanmiao-more.md` | 补充说明、扩展信息与关联资源 |

> **注意**：入口页未列出支持的模型清单、模型版本、计费方式与配额限制。这些信息不能从 [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) 推断，需进入 API 参考子文档或平台模型列表确认，避免按经验假设模型名与参数。

## 使用方式（推荐阅读路径）

1. **确认能力边界**：先读「最佳实践」子文档，确认妙笔 / 妙策各自覆盖的业务场景（如内容生成、选题策划类任务），判断是否匹配需求。
2. **对接接口**：进入「API 参考」子文档，获取 Endpoint、鉴权方式、请求体字段、返回结构与错误码，据此编写调用代码。
3. **补充信息**：通过「更多」子文档查找限流、异步任务、回调等入口页未展开的补充约定。
4. **回到索引核对**：若子文档链接失效或版本变更，以 [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) 的目录为准重新定位。

## 关键参数说明

入口页不提供参数表。开发时应从 API 参考子文档中提取以下类别的信息，并在代码中显式声明：

- 鉴权与调用地址：API Key / 访问凭证、Region 与 Endpoint。
- 业务标识：应用或解决方案标识（如妙笔、妙策对应的服务/应用 ID）。
- 生成控制：输入内容字段、输出格式、长度与风格类控制项。
- 任务模式：同步或异步调用、任务 ID 与结果查询方式（若接口支持）。

> **注意**：以上仅为参数分类清单，用于对照子文档核对，**不代表**入口页已定义这些字段。实际字段名、必填性与取值范围必须以 API 参考子文档为准。

## 限制与注意事项

- 该页面为目录页，不可作为接口契约依据；任何参数、模型名与返回结构都需回溯到子文档。
- 子文档路径为相对路径，迁移或离线阅读时容易断链，建议保留原始 `source_url`（`https://help.aliyun.com/zh/model-studio/ai-quan-miao-development-document`）以便对照线上最新版本。
- 「最佳实践」文件名同时包含 miaobi 与 miaoce，说明两个产品的实践合并在同一页；集成时注意区分各自的接口与限制，不要混用参数。
- 平台文档会随模型与接口迭代更新，若线上页面与本地副本不一致，以线上为准。

## 来源文档

- [开发文档](../../raw/_short/ai-quan-miao-development-document-47071b171a91b488.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-quan-miao-development-document)


