# agent development development documentation

本页对应百炼平台「应用中心 → 全妙轻应用系列」下的**开发文档**入口。该文档本身是一个导航型索引页，用于将开发者引导至轻应用开发所需的两类核心资料：最佳实践与 API 参考。它不包含具体的接口签名或参数定义，实际开发时需继续下钻到子页面。

## 文档定位与内容范围

根据 [开发文档](../../raw/_short/development-documentation-05f9ea0ad8bd2014.md)，该入口下仅挂载两个子文档：

| 子文档 | 原始文件 | 面向的问题 |
| --- | --- | --- |
| 最佳实践 | `development-documentation/light-application-best-practices.md` | 轻应用的典型使用场景、端到端接入流程与推荐用法 |
| API 参考 | `development-documentation/api-reference-1.md` | 接口调用方式、请求/响应结构与参数定义 |

因此，本页可视为「全妙轻应用系列」开发资料的目录节点，而非功能说明书。

> **注意**：[开发文档](../../raw/_short/development-documentation-05f9ea0ad8bd2014.md) 的正文只有两条链接，未列出支持的模型清单、模型版本、计费方式或地域信息。任何关于「支持哪些模型」的结论都不能从本页推得，需以 API 参考子页和百炼模型列表为准。

## 关键参数

原始索引页未定义任何参数。开发者需要关注的参数（如模型标识、鉴权凭证、输入输出字段、流式开关、超时与限流配置等）应在 `api-reference-1.md` 中查阅。

建议的下钻顺序：

1. 先读最佳实践，确认轻应用的调用形态（是应用级调用还是模型级调用）。
2. 再读 API 参考，确认必填参数、可选参数与默认值。
3. 最后回到本页确认是否还有其他分支文档被遗漏。

## 使用方式

1. 从应用中心进入「全妙轻应用系列」，打开 [开发文档](../../raw/_short/development-documentation-05f9ea0ad8bd2014.md) 节点。
2. 按上表选择分支：集成前看最佳实践，编码时查 API 参考。
3. 在本地或知识库中保留该索引页的相对路径，便于与同系列其他文档交叉跳转。

原始文档的 source_url 为 `https://help.aliyun.com/zh/model-studio/development-documentation`，可用于核对线上最新版本。

## 限制与注意事项

- **信息完整性有限**：本页为目录页，不具备独立指导开发的能力，不要将其内容当作接口契约。
- **相对路径易失效**：原文中的两条链接是相对路径（`development-documentation/...`），迁移或转载时需同步修正，否则会出现断链。
- **命名歧义**：`api-reference-1.md` 带有数字后缀，说明同系列可能存在多个 API 参考页面；引用时务必确认是全妙轻应用对应的那一份，避免误用其他应用的接口定义。
- **版本漂移**：轻应用系列迭代较快，索引页结构可能变化。以线上 source_url 的实际目录为准，本地副本仅作离线参考。

## 来源文档

- [开发文档](../../raw/_short/development-documentation-05f9ea0ad8bd2014.md) · [官网](https://help.aliyun.com/zh/model-studio/development-documentation)


