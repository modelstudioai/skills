# agent development amb api reference

AI 妙笔（AiMiaoBi）是百炼平台提供的智能创作与内容处理解决方案，其 API 采用 RPC 签名风格，版本号为 `2023-08-01`。该接口体系覆盖了从文章生成、文体仿写、视频审校到 PPT 制作及深度写作等全链路场景，支持通过 SDK 或自签名方式接入。开发者需配置 RAM 权限并获取 AccessKey 后方可调用相关服务。

## 核心功能模块

根据 [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) 文档，主要功能划分为以下几类：

*   **通用基础能力**：包括授权 Token 获取 (`CreateToken`)、文件上传下载配置 (`GenerateUploadConfig`, `GenerateFileUrlByKey`) 以及[异步任务管理](../concepts/async-task-management.md) (`SubmitAsyncTask`, `QueryAsyncTask`)。
*   **妙笔-创作与审校**：支持 AI 帮写、智能写作、分步骤写作、中英翻译、润色、关键词抽取、标题/摘要生成等；同时提供文章审校（规则库、词库、事实性审核）及视频审校能力。
*   **妙策-选题与热点**：涵盖自定义数据源管理、选题热点分析、新闻播报及企业 VOC 挖掘。
*   **妙搜-智能搜索**：提供数据源管理及基于语义的智能搜索接口。
*   **妙读-文档处理**：针对长文档的基础操作、生成、抽取及问答能力。
*   **高级生成场景**：包括深度写作、PPT 自动生成（大纲、配置、绑定产物）、标书生成及视频混剪。

## 关键参数与接入配置

### 服务接入点
目前仅支持亚太地区的华北2（北京）地域。具体接入地址如下（参考 [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md)）：

| 地域名称 | 地域ID | 公网接入地址 | VPC接入地址 |
| :--- | :--- | :--- | :--- |
| 华北2（北京） | cn-beijing | aimiaobi.cn-beijing.aliyuncs.com | aimiaobi-vpc.cn-beijing.aliyuncs.com |

### 鉴权与安全
使用 API 前需准备阿里云账号及访问密钥（AccessKey）。建议遵循最小权限原则，创建仅具备 API 访问权限的 RAM 用户。RAM 代码为 `aimiaobi`，支持的授权粒度为操作级。常见操作如 `aimiaobi:RunWriting`（创建）、`aimiaobi:GetSmartAuditResult`（读取）等均需在权限策略中显式声明。

> **注意**：若现有 SDK 无法满足需求需进行自签名对接，由于签名机制复杂，官方建议加入服务钉钉群（147535001692）在专家指导下进行，预计耗时约 5 个工作日。

## 使用方式

1.  **SDK 调用**：推荐下载官方封装的多语言 SDK（Java, Python, Go 等），直接调用 OpenAPI，无需关心底层签名细节。
2.  **HTTP 请求**：若不使用 SDK，需按照 RPC 签名规范构造 HTTP 请求。
3.  **异步任务流程**：对于耗时较长的任务（如视频混剪、深度写作），通常遵循“提交任务 -> 轮询查询状态 -> 获取结果”的模式。例如，先调用 `SubmitAsyncTask` 或特定业务接口（如 `InitiatePptCreationV2`），随后通过 `QueryAsyncTask` 或专用查询接口（如 `GetAutoClipsTaskInfo`）获取进度和结果。

## 限制与注意事项

*   **文件上传依赖**：部分接口（如自定义规则库上传）要求先通过 `GenerateUploadConfig` 获取临时 OSS 鉴权信息，完成文件上传后，再使用返回的 `fileKey` 调用后续业务接口。
*   **版本迭代频繁**：API 处于快速迭代期。根据 [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md)，近期（2025年12月）新增了多个 PPT 生成相关接口（如 `GetPptConfig`, `BindPptArtifact`），且 `RunTextPolishing` 等接口的入参和错误码发生过变更。开发者应定期查阅最新变更集，避免使用已废弃的参数结构。
*   **资源删除不可逆**：调用 `DeleteAuditNote` 删除自定义规则库后无法找回，若有存档需求，请预先使用 `DownloadAuditNote` 保存结构化后的规则库。

## 来源文档

- [API参考](../../raw/_short/amb-api-reference-d72979fde6306ecc.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-api-reference)
- [API概览](../../raw/_short/api-aimiaobi-2023-08-01-overview-500da1a15e86ab2e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-overview)
- [服务接入点](../../raw/_short/api-aimiaobi-2023-08-01-endpoint-b7c4556c22ecded6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-endpoint)
- [授权信息](../../raw/_short/api-aimiaobi-2023-08-01-ram-dffffa31b6d090b1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-ram)
- [版本说明](../../raw/_short/api-aimiaobi-2023-08-01-changeset-c90bbbbf8d87e9d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-changeset)
- [API目录](../../raw/_short/api-aimiaobi-2023-08-01-dir-78d19d7992a915d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir)


