# agent development amb api reference

全妙（AiMiaoBi）API 是百炼平台面向内容创作、智能审校及多媒体处理场景提供的标准化 OpenAPI 服务，采用 RPC 签名风格。该接口体系覆盖了从基础配置、文件管理到深度写作、视频混剪等全链路功能，支持通过多语言 SDK 或自签名方式接入，旨在为开发者提供高效、稳定的 AI 内容生成能力。

## 1. 核心功能模块

根据 [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md)，全妙 API 主要划分为以下业务域：

*   **通用基础设施**：包括 Token 获取、异步任务管理（提交/查询/取消）、文件上传下载配置及通用 CRUD 操作。
*   **妙笔（创作与审校）**：
    *   **文章创作**：支持 AI 帮写、智能写作、分步骤大纲写作、润色、续写、扩写、缩写及中英翻译。
    *   **文体仿写**：提供内容特点分析、自定义文体保存与管理。
    *   **智能审校**：涵盖规则库管理、词库管理、事实性审核及视频审校。
    *   **多媒体处理**：支持视频混剪、智能配图生成。
*   **妙策（热点与选题）**：提供选题热点挖掘、自定义话题分析、新闻播报及企业 VOC（用户之声）挖掘。
*   **妙搜与妙读**：支持数据源管理、智能搜索、文档抽取、问答及摘要生成。
*   **高级生成**：包含深度写作、PPT 自动生成及标书生成。

## 2. 关键参数与调用规范

### 认证与安全
在使用 API 前，必须准备阿里云账号及访问密钥（AccessKey）。建议遵循最小权限原则，创建仅具备 API 访问权限的 RAM 用户并配置相应的权限策略。RAM Code 为 `aimiaobi`，授权粒度为操作级。具体权限定义可参考 [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md)。

> **注意**：阿里云账号 AccessKey 泄露风险极高，严禁在生产环境直接使用主账号密钥。务必使用 RAM 用户密钥进行 API 调用。

### 服务接入点
目前全妙 API 主要部署在华北2（北京）地域。开发者需根据网络环境选择公网或 VPC 接入地址：

| 地域名称 | 地域ID | 公网接入地址 | VPC接入地址 |
| :--- | :--- | :--- | :--- |
| 华北2（北京） | cn-beijing | aimiaobi.cn-beijing.aliyuncs.com | aimiaobi-vpc.cn-beijing.aliyuncs.com |

详细接入点信息请参见 [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)。

### 典型工作流示例：文件上传
对于需要上传素材的场景（如自定义规则库、视频混剪素材），标准流程如下：
1.  调用 `GenerateUploadConfig` 获取 OSS 临时鉴权信息（PostUrl, Key, Signature 等）及 `fileKey`。
2.  客户端使用返回的配置直接上传文件至 OSS。
3.  后续业务接口（如 `SubmitAuditNote`）使用 `fileKey` 作为入参引用已上传的文件。

## 3. 版本变更与兼容性

API 处于持续迭代中，开发者需关注接口参数的变动。近期重要变更包括：

*   **新增 PPT 相关接口**：2025-12-19 新增了 `GetPptConfig`、`BindPptArtifact`、`InitiatePptCreation` 等接口，完善了 PPT 自动化生成链路。
*   **文本润色接口调整**：`RunTextPolishing` 接口在 2025-12-25 和 2025-12-29 连续两次更新了错误码及入参结构。
*   **数据集管理优化**：`GetDatasetDocument` 接口的入参和返回结构发生变更，且新增了该接口以支持更细粒度的文档查询。

所有历史变更记录详见 [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md)。

> **注意**：由于 `RunTextPolishing` 等高频接口近期频繁变更入参，建议在集成时增加对错误码 `InvalidParameter` 的处理逻辑，并定期查阅官方变更日志以保持兼容性。

## 4. 开发建议

*   **优先使用 SDK**：阿里云已封装 Java、Python、Go 等多语言 SDK，建议直接通过 [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) 中的链接下载 SDK，避免自行实现复杂的 RPC 签名机制。
*   **异步任务轮询**：对于耗时较长的操作（如视频混剪、深度写作），请使用 `SubmitAsyncTask` 提交任务，并通过 `QueryAsyncTask` 轮询状态，避免同步请求超时。
*   **反馈闭环**：利用 `FeedbackDialogue` 接口上报模型生成质量，有助于优化后续推理效果。

## 来源文档

- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)


